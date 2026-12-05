from datetime import date

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import perfil_required
from .extensions import db
from .models import ADMIN, COORDENADOR, Aluno, Ocorrencia, OcorrenciaAluno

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
@perfil_required(COORDENADOR, ADMIN)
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
@perfil_required(COORDENADOR, ADMIN)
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
@perfil_required(COORDENADOR, ADMIN)
def detalhe(ocorrencia_id):
    oc = db.get_or_404(Ocorrencia, ocorrencia_id)
    return render_template("ocorrencias/detalhe.html", oc=oc)
