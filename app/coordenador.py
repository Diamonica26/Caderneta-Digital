import re
from datetime import date, datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import perfil_required
from .extensions import db
from .models import ADMIN, COORDENADOR, PAPEIS, TURNOS, Aluno, Ocorrencia, OcorrenciaAluno, Turma

bp = Blueprint("coordenador", __name__, url_prefix="/coordenador")

ANO_LETIVO_RE = re.compile(r"^(\d{4})/(\d{4})$")


# ---------------------------------------------------------------- Início

@bp.route("/")
@perfil_required(COORDENADOR, ADMIN)
def index():
    total_turmas = db.session.query(Turma).filter_by(ativa=True).count()
    total_alunos = db.session.query(Aluno).filter_by(ativo=True).count()
    sem_turma = db.session.query(Aluno).filter_by(ativo=True, turma_id=None).count()
    return render_template(
        "coordenador/index.html",
        total_turmas=total_turmas,
        total_alunos=total_alunos,
        sem_turma=sem_turma,
    )


# ---------------------------------------------------------------- Turmas

def _ler_turma(form, turma_id=None):
    """Valida o formulário de turma. Devolve (dados, erro)."""
    nome = form.get("nome", "").strip()
    ano = form.get("ano_letivo", "").strip()
    turno = form.get("turno", "")

    if not nome or turno not in TURNOS:
        return None, "Preenche o nome da turma e escolhe um turno válido."
    m = ANO_LETIVO_RE.match(ano)
    if not m or int(m.group(2)) != int(m.group(1)) + 1:
        return None, "O ano lectivo tem de ter o formato 2026/2027."

    repetida = db.session.execute(
        db.select(Turma).filter_by(nome=nome, ano_letivo=ano)
    ).scalar_one_or_none()
    if repetida and repetida.id != turma_id:
        return None, "Já existe uma turma com esse nome neste ano lectivo."
    return {"nome": nome, "ano_letivo": ano, "turno": turno}, None


@bp.route("/turmas")
@perfil_required(COORDENADOR, ADMIN)
def turmas():
    lista = db.session.execute(
        db.select(Turma).order_by(Turma.ano_letivo.desc(), Turma.nome)
    ).scalars().all()
    return render_template("coordenador/turmas.html", turmas=lista, turnos=TURNOS)


@bp.route("/turmas/nova", methods=["POST"])
@perfil_required(COORDENADOR, ADMIN)
def nova_turma():
    dados, erro = _ler_turma(request.form)
    if erro:
        flash(erro, "erro")
    else:
        db.session.add(Turma(**dados))
        db.session.commit()
        flash(f"Turma «{dados['nome']}» criada.", "ok")
    return redirect(url_for("coordenador.turmas"))


@bp.route("/turmas/<int:turma_id>")
@perfil_required(COORDENADOR, ADMIN)
def turma_detalhe(turma_id):
    turma = db.get_or_404(Turma, turma_id)
    return render_template("coordenador/turma_detalhe.html", turma=turma, turnos=TURNOS)


@bp.route("/turmas/<int:turma_id>/editar", methods=["POST"])
@perfil_required(COORDENADOR, ADMIN)
def editar_turma(turma_id):
    turma = db.get_or_404(Turma, turma_id)
    dados, erro = _ler_turma(request.form, turma_id=turma.id)
    if erro:
        flash(erro, "erro")
    else:
        turma.nome = dados["nome"]
        turma.ano_letivo = dados["ano_letivo"]
        turma.turno = dados["turno"]
        db.session.commit()
        flash("Turma actualizada.", "ok")
    return redirect(url_for("coordenador.turma_detalhe", turma_id=turma.id))


@bp.route("/turmas/<int:turma_id>/alternar", methods=["POST"])
@perfil_required(COORDENADOR, ADMIN)
def alternar_turma(turma_id):
    turma = db.get_or_404(Turma, turma_id)
    if turma.ativa and turma.total_alunos_ativos:
        flash("Não podes desactivar uma turma que ainda tem alunos activos. "
              "Muda-os de turma primeiro.", "erro")
    else:
        turma.ativa = not turma.ativa
        db.session.commit()
        flash(f"Turma «{turma.nome}» {'activada' if turma.ativa else 'desactivada'}.", "ok")
    return redirect(url_for("coordenador.turmas"))


# ---------------------------------------------------------------- Alunos

def _turmas_disponiveis(aluno=None):
    """Turmas activas (mais a turma actual do aluno, se entretanto foi desactivada)."""
    q = db.select(Turma).order_by(Turma.ano_letivo.desc(), Turma.nome)
    turmas = [t for t in db.session.execute(q).scalars() if t.ativa]
    if aluno and aluno.turma and aluno.turma not in turmas:
        turmas.append(aluno.turma)
    return turmas


def _ler_aluno(form, aluno_id=None):
    """Valida o formulário de aluno. Devolve (dados, erro)."""
    numero = form.get("numero", "").strip()
    nome = form.get("nome", "").strip()
    nascimento_txt = form.get("data_nascimento", "").strip()
    enc_nome = form.get("encarregado_nome", "").strip()
    enc_contacto = form.get("encarregado_contacto", "").strip()
    turma_txt = form.get("turma_id", "").strip()

    if not numero or not nome:
        return None, "Preenche o número de processo e o nome do aluno."

    nascimento = None
    if nascimento_txt:
        try:
            nascimento = datetime.strptime(nascimento_txt, "%Y-%m-%d").date()
        except ValueError:
            return None, "A data de nascimento não é válida."
        if nascimento >= date.today():
            return None, "A data de nascimento tem de ser anterior a hoje."

    turma_id = None
    if turma_txt:
        turma = db.session.get(Turma, int(turma_txt)) if turma_txt.isdigit() else None
        if turma is None:
            return None, "A turma escolhida não existe."
        if not turma.ativa:
            actual = db.session.get(Aluno, aluno_id).turma_id if aluno_id else None
            if turma.id != actual:
                return None, "A turma escolhida está desactivada."
        turma_id = turma.id

    repetido = db.session.execute(
        db.select(Aluno).filter_by(numero=numero)
    ).scalar_one_or_none()
    if repetido and repetido.id != aluno_id:
        return None, "Já existe um aluno com esse número de processo."

    if nascimento:
        homonimo = db.session.execute(
            db.select(Aluno).where(
                db.func.lower(Aluno.nome) == nome.lower(),
                Aluno.data_nascimento == nascimento,
            )
        ).scalars().first()
        if homonimo and homonimo.id != aluno_id:
            return None, (f"Já existe um aluno com o mesmo nome e data de nascimento "
                          f"(nº {homonimo.numero}). Confirma se não é um registo duplicado.")

    return {
        "numero": numero,
        "nome": nome,
        "data_nascimento": nascimento,
        "encarregado_nome": enc_nome or None,
        "encarregado_contacto": enc_contacto or None,
        "turma_id": turma_id,
    }, None


@bp.route("/alunos")
@perfil_required(COORDENADOR, ADMIN)
def alunos():
    q = request.args.get("q", "").strip()
    turma_txt = request.args.get("turma", "").strip()
    estado = request.args.get("estado", "activos")

    consulta = db.select(Aluno).order_by(Aluno.nome)
    if q:
        padrao = f"%{q}%"
        consulta = consulta.where(db.or_(Aluno.nome.ilike(padrao), Aluno.numero.ilike(padrao)))
    if turma_txt == "sem":
        consulta = consulta.where(Aluno.turma_id.is_(None))
    elif turma_txt.isdigit():
        consulta = consulta.where(Aluno.turma_id == int(turma_txt))
    if estado == "activos":
        consulta = consulta.where(Aluno.ativo.is_(True))
    elif estado == "desactivados":
        consulta = consulta.where(Aluno.ativo.is_(False))

    lista = db.session.execute(consulta).scalars().all()
    todas_turmas = db.session.execute(
        db.select(Turma).order_by(Turma.ano_letivo.desc(), Turma.nome)
    ).scalars().all()
    return render_template(
        "coordenador/alunos.html",
        alunos=lista, turmas=todas_turmas, q=q, turma_sel=turma_txt, estado=estado,
    )


@bp.route("/alunos/novo", methods=["GET", "POST"])
@perfil_required(COORDENADOR, ADMIN)
def novo_aluno():
    if request.method == "POST":
        dados, erro = _ler_aluno(request.form)
        if erro:
            flash(erro, "erro")
        else:
            db.session.add(Aluno(**dados))
            db.session.commit()
            flash(f"Aluno «{dados['nome']}» registado.", "ok")
            return redirect(url_for("coordenador.alunos"))
    return render_template(
        "coordenador/aluno_form.html", aluno=None, form=request.form,
        turmas=_turmas_disponiveis(),
    )


@bp.route("/alunos/<int:aluno_id>")
@perfil_required(COORDENADOR, ADMIN)
def aluno_detalhe(aluno_id):
    aluno = db.get_or_404(Aluno, aluno_id)
    historico = []
    if current_user.perfil == COORDENADOR:       # o Administrador não vê ocorrências
        historico = db.session.execute(
            db.select(OcorrenciaAluno)
            .join(Ocorrencia, Ocorrencia.id == OcorrenciaAluno.ocorrencia_id)
            .where(OcorrenciaAluno.aluno_id == aluno.id)
            .order_by(Ocorrencia.data_ocorrencia.desc(), Ocorrencia.id.desc())
        ).scalars().all()
    return render_template(
        "coordenador/aluno_detalhe.html", aluno=aluno, historico=historico, papeis=PAPEIS
    )


@bp.route("/alunos/<int:aluno_id>/editar", methods=["GET", "POST"])
@perfil_required(COORDENADOR, ADMIN)
def editar_aluno(aluno_id):
    aluno = db.get_or_404(Aluno, aluno_id)
    if request.method == "POST":
        dados, erro = _ler_aluno(request.form, aluno_id=aluno.id)
        if erro:
            flash(erro, "erro")
        else:
            for campo, valor in dados.items():
                setattr(aluno, campo, valor)
            db.session.commit()
            flash("Dados do aluno actualizados.", "ok")
            return redirect(url_for("coordenador.alunos"))
    return render_template(
        "coordenador/aluno_form.html", aluno=aluno, form=request.form,
        turmas=_turmas_disponiveis(aluno),
    )


@bp.route("/alunos/<int:aluno_id>/alternar", methods=["POST"])
@perfil_required(COORDENADOR, ADMIN)
def alternar_aluno(aluno_id):
    aluno = db.get_or_404(Aluno, aluno_id)
    aluno.ativo = not aluno.ativo
    db.session.commit()
    flash(f"Aluno «{aluno.nome}» {'activado' if aluno.ativo else 'desactivado'}.", "ok")
    return redirect(url_for("coordenador.alunos"))

