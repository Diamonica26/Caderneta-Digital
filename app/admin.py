from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user

from .decorators import perfil_required
from .extensions import db
from .models import ADMIN, PERFIS, User

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@perfil_required(ADMIN)
def index():
    total = db.session.query(User).count()
    return render_template("admin/index.html", total=total)


@bp.route("/utilizadores")
@perfil_required(ADMIN)
def utilizadores():
    users = db.session.execute(db.select(User).order_by(User.nome)).scalars().all()
    return render_template("admin/utilizadores.html", users=users, perfis=PERFIS)


@bp.route("/utilizadores/novo", methods=["POST"])
@perfil_required(ADMIN)
def novo_utilizador():
    nome = request.form.get("nome", "").strip()
    username = request.form.get("username", "").strip().lower()
    password = request.form.get("password", "")
    perfil = request.form.get("perfil", "")

    if not nome or not username or perfil not in PERFIS:
        flash("Preenche o nome, o utilizador e escolhe um perfil válido.", "erro")
    elif len(password) < 8:
        flash("A palavra-passe tem de ter pelo menos 8 caracteres.", "erro")
    elif db.session.execute(db.select(User).filter_by(username=username)).scalar_one_or_none():
        flash("Esse nome de utilizador já existe.", "erro")
    else:
        user = User(nome=nome, username=username, perfil=perfil)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        flash(f"Utilizador «{username}» criado.", "ok")
    return redirect(url_for("admin.utilizadores"))


@bp.route("/utilizadores/<int:user_id>/alternar", methods=["POST"])
@perfil_required(ADMIN)
def alternar_ativo(user_id):
    user = db.get_or_404(User, user_id)
    if user.id == current_user.id:
        flash("Não podes desactivar a tua própria conta.", "erro")
    else:
        user.ativo = not user.ativo
        db.session.commit()
        flash(f"Conta de «{user.username}» {'activada' if user.ativo else 'desactivada'}.", "ok")
    return redirect(url_for("admin.utilizadores"))
