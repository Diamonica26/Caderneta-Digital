from datetime import date

from flask import Blueprint, abort, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import perfil_required
from .extensions import db
from .models import (
    COORDENADOR, DIRECAO, ESTADOS_MEDIDA, PAPEIS, TIPOS_MEDIDA, TIPOS_PESSOA,
    Aluno, Interveniente, Medida, Ocorrencia, OcorrenciaAluno,
)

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


def _pagina_detalhe(oc, form_medida=None, form_pessoa=None, form_aluno=None):
    """Ficha da ocorrência. Os formulários mantêm o que foi escrito quando há um erro."""
    associados = {p.aluno_id for p in oc.participantes}
    return render_template(
        "ocorrencias/detalhe.html",
        oc=oc,
        form_medida=form_medida or {},
        form_pessoa=form_pessoa or {},
        form_aluno=form_aluno or {},
        alunos_disponiveis=[a for a in _alunos_ativos() if a.id not in associados],
        tipos_medida=TIPOS_MEDIDA,
        estados=ESTADOS_MEDIDA,
        tipos_pessoa=TIPOS_PESSOA,
        papeis=PAPEIS,
        hoje=date.today().isoformat(),
    )


@bp.route("/<int:ocorrencia_id>")
@perfil_required(COORDENADOR, DIRECAO)
def detalhe(ocorrencia_id):
    return _pagina_detalhe(db.get_or_404(Ocorrencia, ocorrencia_id))


# ---------------------------------------------------------------- Testemunhas e intervenientes

@bp.route("/<int:ocorrencia_id>/alunos", methods=["POST"])
@perfil_required(COORDENADOR)
def adicionar_aluno(ocorrencia_id):
    """Acrescenta um aluno, como interveniente ou testemunha, a uma ocorrência já registada."""
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    aluno_id = request.form.get("aluno_id", "")
    papel = request.form.get("papel", "")
    aluno = db.session.get(Aluno, int(aluno_id)) if aluno_id.isdigit() else None

    erro = None
    if papel not in PAPEIS:
        erro = "Escolhe o papel do aluno: interveniente ou testemunha."
    elif aluno is None or not aluno.ativo:
        erro = "Escolhe um aluno activo."
    elif any(p.aluno_id == aluno.id for p in oc.participantes):
        erro = "Esse aluno já está associado a esta ocorrência."
    if erro:
        flash(erro, "erro")
        return _pagina_detalhe(oc, form_aluno=request.form)

    oc.participantes.append(OcorrenciaAluno(aluno_id=aluno.id, papel=papel))
    db.session.commit()
    flash(f"{PAPEIS[papel]} «{aluno.nome}» acrescentado à ocorrência.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))


@bp.route("/<int:ocorrencia_id>/intervenientes", methods=["POST"])
@perfil_required(COORDENADOR)
def criar_interveniente(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    nome = request.form.get("nome", "").strip()
    tipo = request.form.get("tipo_pessoa", "")
    papel = request.form.get("papel", "")

    erro = None
    if not nome or len(nome) > 120:
        erro = "Escreve o nome da pessoa (até 120 caracteres)."
    elif tipo not in TIPOS_PESSOA or papel not in PAPEIS:
        erro = "Escolhe o tipo de pessoa e o papel."
    if erro:
        flash(erro, "erro")
        return _pagina_detalhe(oc, form_pessoa=request.form)

    oc.outros_participantes.append(Interveniente(nome=nome, tipo_pessoa=tipo, papel=papel))
    db.session.commit()
    flash("Pessoa acrescentada à ocorrência.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))


@bp.route("/<int:ocorrencia_id>/intervenientes/<int:pessoa_id>/remover", methods=["POST"])
@perfil_required(COORDENADOR)
def remover_interveniente(ocorrencia_id, pessoa_id):
    pessoa = db.get_or_404(Interveniente, pessoa_id)
    if pessoa.ocorrencia_id != ocorrencia_id:
        abort(404)
    db.session.delete(pessoa)
    db.session.commit()
    flash("Pessoa removida da ocorrência.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=ocorrencia_id))


# ---------------------------------------------------------------- Medidas

def _ler_medida(form, oc):
    """Valida o formulário de medida. Devolve (dados, erro)."""
    aluno_id = form.get("aluno_id", "")
    tipo = form.get("tipo", "")
    descricao = form.get("descricao", "").strip()
    responsavel = form.get("responsavel", "").strip()
    data = _data_ou_none(form.get("data_aplicacao", ""))

    if not aluno_id.isdigit() or int(aluno_id) not in {a.id for a in oc.intervenientes}:
        return None, "Escolhe um aluno interveniente nesta ocorrência."
    if tipo not in TIPOS_MEDIDA:
        return None, "Escolhe o tipo de medida."
    if not descricao or len(descricao) > 1000:
        return None, "Descreve a medida (até 1000 caracteres)."
    if not responsavel or len(responsavel) > 120:
        return None, "Indica o responsável pela medida (até 120 caracteres)."
    if data is None:
        return None, "Indica a data de aplicação."
    if data < oc.data_ocorrencia or data > date.today():
        return None, "A data de aplicação tem de ficar entre a data da ocorrência e hoje."

    return {
        "aluno_id": int(aluno_id), "tipo": tipo, "descricao": descricao,
        "responsavel": responsavel, "data_aplicacao": data,
    }, None


@bp.route("/<int:ocorrencia_id>/medidas", methods=["POST"])
@perfil_required(COORDENADOR)
def criar_medida(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    dados, erro = _ler_medida(request.form, oc)
    if erro:
        flash(erro, "erro")
        return _pagina_detalhe(oc, form_medida=request.form)
    oc.medidas.append(Medida(**dados))
    db.session.commit()
    flash("Medida registada.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=oc.id))


@bp.route("/medidas/<int:medida_id>/estado", methods=["POST"])
@perfil_required(COORDENADOR)
def alterar_estado_medida(medida_id):
    medida = db.get_or_404(Medida, medida_id)
    estado = request.form.get("estado", "")
    nota = request.form.get("nota", "").strip()
    if estado not in ESTADOS_MEDIDA:
        flash("Escolhe um estado: pendente, cumprida ou não cumprida.", "erro")
    elif len(nota) > 500:
        flash("A nota é demasiado longa (máximo 500 caracteres).", "erro")
    else:
        medida.estado = estado
        medida.nota = nota or None
        db.session.commit()
        flash("Estado da medida actualizado.", "ok")
    return redirect(url_for("ocorrencias.detalhe", ocorrencia_id=medida.ocorrencia_id))


@bp.route("/medidas/pendentes")
@perfil_required(COORDENADOR)
def medidas_pendentes():
    medidas = db.session.execute(
        db.select(Medida).where(Medida.estado == "pendente")
        .order_by(Medida.data_aplicacao, Medida.id)
    ).scalars().all()
    return render_template("ocorrencias/medidas_pendentes.html", medidas=medidas)


# ---------------------------------------------------------------- Histórico do aluno

@bp.route("/historico")
@perfil_required(COORDENADOR, DIRECAO)
def historico_busca():
    q = request.args.get("q", "").strip()
    alunos = []
    if q:
        padrao = f"%{q}%"
        alunos = db.session.execute(
            db.select(Aluno)
            .where(db.or_(Aluno.nome.ilike(padrao), Aluno.numero.ilike(padrao)))
            .order_by(Aluno.nome)
        ).scalars().all()
    return render_template("ocorrencias/historico_busca.html", alunos=alunos, q=q)


@bp.route("/historico/<int:aluno_id>")
@perfil_required(COORDENADOR, DIRECAO)
def historico_aluno(aluno_id):
    aluno = db.get_or_404(Aluno, aluno_id)
    participacoes = db.session.execute(
        db.select(OcorrenciaAluno).filter_by(aluno_id=aluno.id)
    ).scalars().all()
    medidas = db.session.execute(db.select(Medida).filter_by(aluno_id=aluno.id)).scalars().all()

    registos = [(p.ocorrencia.data_ocorrencia, "ocorrencia", p) for p in participacoes]
    registos += [(m.data_aplicacao, "medida", m) for m in medidas]
    # Mais recentes primeiro, como nas restantes listas da aplicação
    registos.sort(key=lambda r: (r[0], r[2].id), reverse=True)
    return render_template(
        "ocorrencias/historico_aluno.html", aluno=aluno, registos=registos, papeis=PAPEIS
    )
