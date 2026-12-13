import os

import click
from flask import Flask, flash, redirect, render_template, request, url_for

from config import Config

from .extensions import csrf, db, login_manager
from .models import ADMIN, COORDENADOR, DIRECAO, PERFIS, User


def create_app(config_object=Config):
    # Na Vercel os ficheiros estáticos têm de estar em public/; localmente o Flask lê-os de lá
    app = Flask(__name__, static_folder="../public/static", static_url_path="/static")
    app.config.from_object(config_object)

    if os.environ.get("VERCEL") and not os.environ.get("SECRET_KEY"):
        raise RuntimeError("Define a variável SECRET_KEY na Vercel.")

    db.init_app(app)
    csrf.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = "auth.login"

    @login_manager.unauthorized_handler
    def sem_sessao():
        """O Administrador tem o seu próprio endereço de início de sessão."""
        flash("Inicia sessão para aceder a esta página.", "erro")
        destino = "auth.login_admin" if request.path.startswith("/admin") else "auth.login"
        return redirect(url_for(destino, next=request.full_path.rstrip("?")))

    from . import admin, auth, coordenador, ocorrencias

    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(coordenador.bp)
    app.register_blueprint(ocorrencias.bp)

    @app.errorhandler(403)
    def proibido(_e):
        return render_template("403.html"), 403

    @app.errorhandler(404)
    def nao_encontrado(_e):
        return render_template("404.html"), 404

    @app.after_request
    def cabecalhos(resp):
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        return resp

    with app.app_context():
        db.create_all()

    _registar_comandos(app)
    return app


def _registar_comandos(app):
    @app.cli.command("criar-utilizador")
    @click.option("--nome", prompt=True)
    @click.option("--username", prompt=True)
    @click.option("--perfil", type=click.Choice([ADMIN, COORDENADOR, DIRECAO]), prompt=True)
    @click.password_option()
    def criar_utilizador(nome, username, perfil, password):
        """Cria um utilizador (usa para criar o primeiro Administrador)."""
        username = username.strip().lower()
        if len(password) < 8:
            raise click.ClickException("A palavra-passe tem de ter pelo menos 8 caracteres.")
        if db.session.execute(db.select(User).filter_by(username=username)).scalar_one_or_none():
            raise click.ClickException("Esse utilizador já existe.")
        user = User(nome=nome.strip(), username=username, perfil=perfil)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        click.echo(f"Utilizador «{username}» ({PERFIS[perfil]}) criado.")
