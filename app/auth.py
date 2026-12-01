from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from .extensions import db
from .models import ADMIN, User

bp = Blueprint("auth", __name__)


def home_para(user):
    if user.perfil == ADMIN:
        return url_for("admin.index")
    return url_for("coordenador.index")


def _next_seguro(destino):
    """Só aceita caminhos internos (evita redirecionar para sites externos)."""
    if destino and destino.startswith("/") and not destino.startswith("//") and not urlsplit(destino).netloc:
        return destino
    return None


@bp.route("/")
def index():
    if current_user.is_authenticated:
        return redirect(home_para(current_user))
    return redirect(url_for("auth.login"))


@bp.route("/login", methods=["GET", "POST"])
def login():
    if current_user.is_authenticated:
        return redirect(home_para(current_user))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        # Mesma mensagem para utilizador inexistente, palavra-passe errada ou conta desactivada
        if user and user.ativo and user.check_password(password):
            login_user(user)
            return redirect(_next_seguro(request.args.get("next")) or home_para(user))
        flash("Utilizador ou palavra-passe incorrectos.", "erro")

    return render_template("login.html")


@bp.route("/logout", methods=["POST"])
def logout():
    logout_user()
    flash("Sessão terminada.", "ok")
    return redirect(url_for("auth.login"))
