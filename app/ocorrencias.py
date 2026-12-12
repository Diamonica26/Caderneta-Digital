from datetime import date
from flask import abort

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import perfil_required
from .extensions import db
from .models import (COORDENADOR, DIRECAO, Aluno, Ocorrencia, OcorrenciaAluno, Medida, Interveniente, TIPOS_MEDIDA, ESTADOS_MEDIDA)

bp = Blueprint("ocorrencias", __name__, url_prefix="/coordenador/ocorrencias")

MIN_DESCRICAO = 20      # uma ocorrência tem de ser descrita com algum detalhe
MAX_DESCRICAO = 5000


def _data_ou_none(texto):
    try:
        return date.fromisoformat(texto)
    except ValueError:
        return None


def _alunos_ativos():
    return db.session.execute(
        db.select(Aluno).where(Aluno.ativo.is_(True)).order_by(Aluno.nome)
    ).scalars().all()


def _ler_ids(form, campo):
    """Lê uma lista de ids de aluno (sem repetidos). Devolve (ids, erro)."""
    ids = []
    for valor in form.getlist(campo):
        if not valor.isdigit():
            return None, "Seleção de alunos inválida."
        if int(valor) not in ids:
            ids.append(int(valor))
    return ids, None


def _ler_ocorrencia(form):
    """Valida o formulário. Devolve (dados, erro)."""
    data = _data_ou_none(form.get("data_ocorrencia", "").strip())
    descricao = form.get("descricao", "").strip()
    outras = form.get("outras_testemunhas", "").strip()

    if data is None:
        return None, "Indica a data da ocorrência."
    if data > date.today():
        return None, "A data da ocorrência não pode ser no futuro."
    if len(descricao) < MIN_DESCRICAO:
        return None, f"Descreve o acontecimento com mais detalhe (mínimo {MIN_DESCRICAO} caracteres)."
    if len(descricao) > MAX_DESCRICAO:
        return None, f"A descrição é demasiado longa (máximo {MAX_DESCRICAO} caracteres)."
    if len(outras) > 300:
        return None, "O campo de outras testemunhas é demasiado longo (máximo 300 caracteres)."

    intervenientes, erro = _ler_ids(form, "intervenientes")
    if erro:
        return None, erro
    testemunhas, erro = _ler_ids(form, "testemunhas")
    if erro:
        return None, erro

    if not intervenientes:
        return None, "Identifica pelo menos um aluno interveniente."
    if set(intervenientes) & set(testemunhas):
        return None, "Um aluno não pode ser interveniente e testemunha na mesma ocorrência."

    todos = set(intervenientes) | set(testemunhas)
    validos = {
        a.id for a in db.session.execute(
            db.select(Aluno).where(Aluno.id.in_(todos), Aluno.ativo.is_(True))
        ).scalars()
    }
    if validos != todos:
        return None, "Há alunos seleccionados que não existem ou estão desactivados."

    return {
        "data_ocorrencia": data,
        "descricao": descricao,
        "outras_testemunhas": outras or None,
        "intervenientes": intervenientes,
        "testemunhas": testemunhas,
    }, None


@bp.route("/")
@perfil_required(COORDENADOR)
def lista():
    q = request.args.get("q", "").strip()
    de = request.args.get("de", "").strip()
    ate = request.args.get("ate", "").strip()

    consulta = db.select(Ocorrencia).order_by(Ocorrencia.data_ocorrencia.desc(), Ocorrencia.id.desc())
    if q:
        padrao = f"%{q}%"
        consulta = consulta.where(Ocorrencia.id.in_(
            db.select(OcorrenciaAluno.ocorrencia_id)
            .join(Aluno, Aluno.id == OcorrenciaAluno.aluno_id)
            .where(db.or_(Aluno.nome.ilike(padrao), Aluno.numero.ilike(padrao)))
        ))
    if _data_ou_none(de):
        consulta = consulta.where(Ocorrencia.data_ocorrencia >= _data_ou_none(de))
    if _data_ou_none(ate):
        consulta = consulta.where(Ocorrencia.data_ocorrencia <= _data_ou_none(ate))

    ocorrencias = db.session.execute(consulta).scalars().all()
    return render_template("ocorrencias/lista.html", ocorrencias=ocorrencias, q=q, de=de, ate=ate)


@bp.route("/nova", methods=["GET", "POST"])
@perfil_required(COORDENADOR)
def nova():
    if request.method == "POST":
        dados, erro = _ler_ocorrencia(request.form)
        if erro:
            flash(erro, "erro")
        else:
            oc = Ocorrencia(
                data_ocorrencia=dados["data_ocorrencia"],
                descricao=dados["descricao"],
                outras_testemunhas=dados["outras_testemunhas"],
                registado_por_id=current_user.id,
            )
            for aluno_id in dados["intervenientes"]:
                oc.participantes.append(OcorrenciaAluno(aluno_id=aluno_id, papel="interveniente"))
            for aluno_id in dados["testemunhas"]:
                oc.participantes.append(OcorrenciaAluno(aluno_id=aluno_id, papel="testemunha"))
            db.session.add(oc)
            db.session.commit()
            flash("Ocorrência registada.", "ok")
            return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))

    sel_int = set(request.form.getlist("intervenientes"))
    if request.method == "GET" and request.args.get("aluno", "").isdigit():
        sel_int.add(request.args["aluno"])     # vem da ficha do aluno

    return render_template(
        "ocorrencias/form.html",
        alunos=_alunos_ativos(),
        form=request.form,
        sel_int=sel_int,
        sel_test=set(request.form.getlist("testemunhas")),
        hoje=date.today().isoformat(),
        min_descricao=MIN_DESCRICAO,
    )


@bp.route("/<int:ocorrencia_id>")
@perfil_required(COORDENADOR, DIRECAO)
def detalhe(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    return render_template("ocorrencias/detalhe.html", oc=oc, tipos_medida=TIPOS_MEDIDA, estados=ESTADOS_MEDIDA)

# Issue 20: histórico cronológico acessível ao coordenador e à Direcção.
@bp.route("/historico")
@perfil_required(COORDENADOR, DIRECAO)
def historico_busca():
    q = request.args.get("q", "").strip()
    alunos = []
    if q:
        padrao = f"%{q}%"
        alunos = db.session.execute(db.select(Aluno).where(
            db.or_(Aluno.nome.ilike(padrao), Aluno.numero.ilike(padrao))
        ).order_by(Aluno.nome)).scalars().all()
    return render_template("ocorrencias/historico_busca.html", alunos=alunos, q=q)

@bp.route("/historico/<int:aluno_id>")
@perfil_required(COORDENADOR, DIRECAO)
def historico_aluno(aluno_id):
    aluno = db.get_or_404(Aluno, aluno_id)
    registos = []
    for p in aluno.ocorrencias:
        registos.append((p.ocorrencia.data_ocorrencia, "ocorrencia", p.ocorrencia))
    for m in aluno.medidas:
        registos.append((m.data_aplicacao, "medida", m))
    registos.sort(key=lambda x: (x[0], x[2].id))
    return render_template("ocorrencias/historico_aluno.html", aluno=aluno, registos=registos, tipos_medida=TIPOS_MEDIDA, estados=ESTADOS_MEDIDA)

@bp.route("/<int:ocorrencia_id>/medidas", methods=["POST"])
@perfil_required(COORDENADOR)
def criar_medida(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    aluno_id = request.form.get("aluno_id", "")
    tipo = request.form.get("tipo", "")
    descricao = request.form.get("descricao", "").strip()
    try:
        data_aplicacao = date.fromisoformat(request.form.get("data_aplicacao", ""))
    except ValueError:
        data_aplicacao = None
    ids = {p.aluno_id for p in oc.participantes if p.papel == "interveniente"}
    if len(descricao) > 1000:
        flash("A descrição da medida é demasiado longa (máximo 1000 caracteres).", "erro")
        return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))
    if not aluno_id.isdigit() or int(aluno_id) not in ids or tipo not in TIPOS_MEDIDA or not descricao or not data_aplicacao or data_aplicacao < oc.data_ocorrencia or data_aplicacao > date.today():
        flash("Verifica o aluno (tem de ser interveniente), o tipo, a descrição e a data da medida.", "erro")
    else:
        db.session.add(Medida(ocorrencia_id=oc.id, aluno_id=int(aluno_id), tipo=tipo, descricao=descricao, data_aplicacao=data_aplicacao))
        db.session.commit()
        flash("Medida registada.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))

@bp.route("/medidas/<int:medida_id>/estado", methods=["POST"])
@perfil_required(COORDENADOR)
def atualizar_estado_medida(medida_id):
    medida = db.get_or_404(Medida, medida_id)
    estado = request.form.get("estado", "")
    if estado in ESTADOS_MEDIDA:
        medida.estado = estado
        db.session.commit()
        flash("Estado da medida actualizado.", "ok")
    else:
        flash("Estado inválido.", "erro")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=medida.ocorrencia_id))

@bp.route("/<int:ocorrencia_id>/intervenientes", methods=["POST"])
@perfil_required(COORDENADOR)
def criar_interveniente(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    nome = request.form.get("nome", "").strip()
    tipo = request.form.get("tipo_pessoa", "")
    papel = request.form.get("papel", "")
    if len(nome) > 120:
        flash("O nome é demasiado longo (máximo 120 caracteres).", "erro")
    elif not nome or tipo not in {"professor", "funcionario", "aluno"} or papel not in {"interveniente", "testemunha"}:
        flash("Indica um nome, tipo de pessoa e papel válidos.", "erro")
    else:
        db.session.add(Interveniente(ocorrencia_id=oc.id, nome=nome, tipo_pessoa=tipo, papel=papel))
        db.session.commit()
        flash("Participante acrescentado.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))

@bp.route("/<int:ocorrencia_id>/intervenientes/<int:participante_id>/remover", methods=["POST"])
@perfil_required(COORDENADOR)
def remover_interveniente(ocorrencia_id, participante_id):
    participante = db.get_or_404(Interveniente, participante_id)
    if participante.ocorrencia_id != ocorrencia_id:
        abort(404)
    db.session.delete(participante)
    db.session.commit()
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=ocorrencia_id))


