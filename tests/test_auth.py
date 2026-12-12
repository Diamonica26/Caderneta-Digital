import pytest

from app import create_app
from app.extensions import db
from app.models import ADMIN, COORDENADOR, User


class TestConfig:
    TESTING = True
    SECRET_KEY = "teste"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False


def _criar(username, perfil, password="palavra-passe-1", ativo=True):
    u = User(nome=username.title(), username=username, perfil=perfil, ativo=ativo)
    u.set_password(password)
    db.session.add(u)
    db.session.commit()
    return u


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        _criar("admin", ADMIN)
        _criar("coord", COORDENADOR)
        _criar("inativo", COORDENADOR, ativo=False)
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


def entrar(client, username, password="palavra-passe-1", **kw):
    # O Administrador tem o seu próprio endereço de início de sessão
    url = "/admin/login" if username == "admin" else "/login"
    return client.post(url, data={"username": username, "password": password}, **kw)


def test_pagina_protegida_sem_sessao_vai_para_login(client):
    r = client.get("/admin/")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_login_correcto_admin_vai_para_administracao(client):
    r = entrar(client, "admin")
    assert r.status_code == 302 and r.headers["Location"].endswith("/admin/")


def test_login_correcto_coordenador_vai_para_turno(client):
    r = entrar(client, "coord")
    assert r.headers["Location"].endswith("/coordenador/")


def test_palavra_passe_errada(client):
    r = entrar(client, "admin", "errada", follow_redirects=True)
    assert "incorrectos" in r.get_data(as_text=True)


def test_utilizador_inexistente_mesma_mensagem(client):
    r = entrar(client, "ninguem", follow_redirects=True)
    assert "incorrectos" in r.get_data(as_text=True)


def test_conta_desactivada_nao_entra(client):
    r = entrar(client, "inativo", follow_redirects=True)
    assert "incorrectos" in r.get_data(as_text=True)
    assert client.get("/coordenador/").status_code == 302


def test_coordenador_nao_acede_a_administracao(client):
    entrar(client, "coord")
    assert client.get("/admin/").status_code == 403
    assert client.get("/admin/utilizadores").status_code == 403
    assert client.post("/admin/utilizadores/novo", data={}).status_code == 403


def test_admin_acede_a_ambas_as_areas(client):
    entrar(client, "admin")
    assert client.get("/admin/").status_code == 200
    assert client.get("/coordenador/").status_code == 200


def test_logout_termina_sessao(client):
    entrar(client, "admin")
    assert client.post("/logout").status_code == 302
    assert client.get("/admin/").status_code == 302


def test_next_externo_e_ignorado(client):
    r = client.post("/admin/login?next=https://evil.example", data={"username": "admin", "password": "palavra-passe-1"})
    assert r.headers["Location"].endswith("/admin/")
    client.post("/logout")
    r = client.post("/login?next=//evil.example", data={"username": "coord", "password": "palavra-passe-1"})
    assert r.headers["Location"].endswith("/coordenador/")


def test_next_interno_e_respeitado(client):
    r = client.post("/admin/login?next=/admin/utilizadores", data={"username": "admin", "password": "palavra-passe-1"})
    assert r.headers["Location"].endswith("/admin/utilizadores")


def test_admin_cria_utilizador_e_ele_consegue_entrar(client):
    entrar(client, "admin")
    client.post("/admin/utilizadores/novo", data={
        "nome": "Maria", "username": "Maria", "password": "outra-palavra-1", "perfil": COORDENADOR})
    client.post("/logout")
    r = entrar(client, "maria", "outra-palavra-1")
    assert r.headers["Location"].endswith("/coordenador/")


def test_criar_utilizador_valida_palavra_passe_curta_e_duplicado(client, app):
    entrar(client, "admin")
    client.post("/admin/utilizadores/novo", data={"nome": "X", "username": "x", "password": "curta", "perfil": ADMIN})
    client.post("/admin/utilizadores/novo", data={"nome": "A", "username": "admin", "password": "palavra-passe-1", "perfil": ADMIN})
    assert db.session.query(User).count() == 3


def test_admin_nao_desactiva_a_propria_conta(client):
    entrar(client, "admin")
    admin_id = db.session.execute(db.select(User).filter_by(username="admin")).scalar_one().id
    client.post(f"/admin/utilizadores/{admin_id}/alternar")
    assert db.session.get(User, admin_id).ativo is True


def test_palavra_passe_nao_fica_em_texto_simples(app):
    u = db.session.execute(db.select(User).filter_by(username="admin")).scalar_one()
    assert "palavra-passe-1" not in u.password_hash


def test_csrf_activo_em_producao(tmp_path):
    class Cfg(TestConfig):
        WTF_CSRF_ENABLED = True
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{tmp_path}/t.db"

    app = create_app(Cfg)
    r = app.test_client().post("/login", data={"username": "a", "password": "b"})
    assert r.status_code == 400
