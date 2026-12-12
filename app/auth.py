from urllib.parse import urlsplit

from flask import Blueprint, flash, redirect, render_template, request, url_for
from flask_login import current_user, login_user, logout_user

from .extensions import db
from .models import ADMIN, COORDENADOR, DIRECAO, User

bp = Blueprint("auth", __name__)


def home_para(user):
    if user.perfil == ADMIN:
        return url_for("admin.index")
    if user.perfil == DIRECAO:
        return url_for("ocorrencias.historico_busca")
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


def _entrar(perfis_permitidos, titulo):
    """Login de uma área: só aceita contas dos perfis dessa área."""
    if current_user.is_authenticated:
        return redirect(home_para(current_user))

    if request.method == "POST":
        username = request.form.get("username", "").strip().lower()
        password = request.form.get("password", "")
        user = db.session.execute(
            db.select(User).filter_by(username=username)
        ).scalar_one_or_none()

        senha_certa = bool(user) and user.check_password(password)
        # Mesma mensagem para utilizador inexistente, palavra-passe errada, conta
        # desactivada ou conta de outra área: assim não se revela que a conta existe.
        if senha_certa and user.ativo and user.perfil in perfis_permitidos:
            login_user(user)
            return redirect(_next_seguro(request.args.get("next")) or home_para(user))
        flash("Utilizador ou palavra-passe incorrectos.", "erro")

    return render_template("login.html", titulo=titulo)


@bp.route("/login", methods=["GET", "POST"])
def login():
    """Coordenador de turno e Direcção."""
    return _entrar((COORDENADOR, DIRECAO), "Entrar")


@bp.route("/admin/login", methods=["GET", "POST"])
def login_admin():
    """O Administrador entra por um caminho só dele."""
    return _entrar((ADMIN,), "Entrar como Administrador")


@bp.route("/logout", methods=["POST"])
def logout():
    era_admin = current_user.is_authenticated and current_user.perfil == ADMIN
    logout_user()
    flash("Sessão terminada.", "ok")
    return redirect(url_for("auth.login_admin" if era_admin else "auth.login"))


