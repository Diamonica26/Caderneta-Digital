from datetime import date, timedelta

import pytest

from app import create_app
from app.extensions import db
from app.models import ADMIN, COORDENADOR, Aluno, Turma, User


class TestConfig:
    TESTING = True
    SECRET_KEY = "teste"
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    WTF_CSRF_ENABLED = False


def _user(username, perfil):
    u = User(nome=username.title(), username=username, perfil=perfil)
    u.set_password("palavra-passe-1")
    db.session.add(u)
    db.session.commit()


def _turma(nome="10.ª A", ano="2026/2027", turno="manha", ativa=True):
    t = Turma(nome=nome, ano_letivo=ano, turno=turno, ativa=ativa)
    db.session.add(t)
    db.session.commit()
    return t


def _aluno(numero="001", nome="Ana Silva", turma=None, ativo=True):
    a = Aluno(numero=numero, nome=nome, turma_id=turma.id if turma else None, ativo=ativo)
    db.session.add(a)
    db.session.commit()
    return a


def _contar(modelo):
    return db.session.query(modelo).count()


@pytest.fixture
def app():
    app = create_app(TestConfig)
    with app.app_context():
        db.create_all()
        _user("admin", ADMIN)
        _user("coord", COORDENADOR)
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def coord(client):
    client.post("/login", data={"username": "coord", "password": "palavra-passe-1"})
    return client


# ------------------------------------------------------------ Acesso

@pytest.mark.parametrize("url", [
    "/coordenador/turmas", "/coordenador/alunos", "/coordenador/alunos/novo",
])
def test_paginas_de_gestao_exigem_sessao(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_coordenador_e_admin_acedem_a_gestao(client):
    for username in ("coord", "admin"):
        caminho = "/admin/login" if username == "admin" else "/login"
        client.post(caminho, data={"username": username, "password": "palavra-passe-1"})
        assert client.get("/coordenador/turmas").status_code == 200
        assert client.get("/coordenador/alunos").status_code == 200
        client.post("/logout")


def test_escrita_sem_sessao_nao_altera_nada(client):
    client.post("/coordenador/turmas/nova", data={"nome": "X", "ano_letivo": "2026/2027", "turno": "manha"})
    client.post("/coordenador/alunos/novo", data={"numero": "1", "nome": "X"})
    assert _contar(Turma) == 0 and _contar(Aluno) == 0


# ------------------------------------------------------------ Turmas

def test_criar_turma(coord):
    r = coord.post("/coordenador/turmas/nova",
                   data={"nome": "10.ª A", "ano_letivo": "2026/2027", "turno": "manha"},
                   follow_redirects=True)
    assert "criada" in r.get_data(as_text=True)
    assert _contar(Turma) == 1


@pytest.mark.parametrize("dados", [
    {"nome": "", "ano_letivo": "2026/2027", "turno": "manha"},
    {"nome": "10.ª A", "ano_letivo": "2026/2027", "turno": "madrugada"},
    {"nome": "10.ª A", "ano_letivo": "2026", "turno": "manha"},
    {"nome": "10.ª A", "ano_letivo": "2026/2030", "turno": "manha"},
])
def test_turma_invalida_nao_e_criada(coord, dados):
    coord.post("/coordenador/turmas/nova", data=dados)
    assert _contar(Turma) == 0


def test_turma_duplicada_no_mesmo_ano_e_recusada_mas_noutro_ano_nao(coord):
    _turma()
    coord.post("/coordenador/turmas/nova", data={"nome": "10.ª A", "ano_letivo": "2026/2027", "turno": "tarde"})
    assert _contar(Turma) == 1
    coord.post("/coordenador/turmas/nova", data={"nome": "10.ª A", "ano_letivo": "2027/2028", "turno": "manha"})
    assert _contar(Turma) == 2


def test_editar_turma(coord):
    t = _turma()
    coord.post(f"/coordenador/turmas/{t.id}/editar",
               data={"nome": "10.ª B", "ano_letivo": "2026/2027", "turno": "noite"})
    db.session.refresh(t)
    assert (t.nome, t.turno) == ("10.ª B", "noite")


def test_editar_turma_para_nome_ja_existente_e_recusado(coord):
    _turma("10.ª A")
    b = _turma("10.ª B")
    coord.post(f"/coordenador/turmas/{b.id}/editar",
               data={"nome": "10.ª A", "ano_letivo": "2026/2027", "turno": "manha"})
    db.session.refresh(b)
    assert b.nome == "10.ª B"


def test_turma_com_alunos_activos_nao_se_desactiva(coord):
    t = _turma()
    _aluno(turma=t)
    coord.post(f"/coordenador/turmas/{t.id}/alternar")
    db.session.refresh(t)
    assert t.ativa is True


def test_turma_sem_alunos_activos_desactiva_e_reactiva(coord):
    t = _turma()
    _aluno(turma=t, ativo=False)
    coord.post(f"/coordenador/turmas/{t.id}/alternar")
    db.session.refresh(t)
    assert t.ativa is False
    coord.post(f"/coordenador/turmas/{t.id}/alternar")
    db.session.refresh(t)
    assert t.ativa is True


def test_detalhe_da_turma_lista_os_alunos(coord):
    t = _turma()
    _aluno("001", "Ana Silva", turma=t)
    texto = coord.get(f"/coordenador/turmas/{t.id}").get_data(as_text=True)
    assert "Ana Silva" in texto


def test_turma_inexistente_da_404(coord):
    assert coord.get("/coordenador/turmas/999").status_code == 404


# ------------------------------------------------------------ Alunos

def test_registar_aluno_com_todos_os_campos(coord):
    t = _turma()
    r = coord.post("/coordenador/alunos/novo", data={
        "numero": "2026001", "nome": "  Ana Silva  ", "data_nascimento": "2010-05-17",
        "turma_id": str(t.id), "encarregado_nome": "Rui Silva", "encarregado_contacto": "923000000",
    }, follow_redirects=True)
    assert "registado" in r.get_data(as_text=True)
    a = db.session.execute(db.select(Aluno)).scalar_one()
    assert a.nome == "Ana Silva" and a.turma_id == t.id and a.data_nascimento == date(2010, 5, 17)


def test_registar_aluno_so_com_o_essencial(coord):
    coord.post("/coordenador/alunos/novo", data={"numero": "1", "nome": "Ana"})
    a = db.session.execute(db.select(Aluno)).scalar_one()
    assert a.turma_id is None and a.data_nascimento is None and a.encarregado_nome is None


def test_numero_de_processo_duplicado_e_recusado(coord):
    _aluno("001")
    coord.post("/coordenador/alunos/novo", data={"numero": "001", "nome": "Outro"})
    assert _contar(Aluno) == 1


@pytest.mark.parametrize("extra", [
    {"data_nascimento": "17/05/2010"},
    {"data_nascimento": (date.today() + timedelta(days=1)).isoformat()},
    {"turma_id": "999"},
    {"turma_id": "abc"},
])
def test_aluno_com_dados_invalidos_nao_e_criado(coord, extra):
    coord.post("/coordenador/alunos/novo", data={"numero": "1", "nome": "Ana", **extra})
    assert _contar(Aluno) == 0


def test_nao_se_pode_colocar_aluno_numa_turma_desactivada(coord):
    t = _turma(ativa=False)
    coord.post("/coordenador/alunos/novo", data={"numero": "1", "nome": "Ana", "turma_id": str(t.id)})
    assert _contar(Aluno) == 0


def test_formulario_mantem_os_valores_quando_ha_erro(coord):
    r = coord.post("/coordenador/alunos/novo", data={"numero": "1", "nome": "Ana Silva", "data_nascimento": "lixo"})
    assert 'value="Ana Silva"' in r.get_data(as_text=True)


def test_editar_aluno_muda_de_turma(coord):
    a10, b10 = _turma("10.ª A"), _turma("10.ª B")
    a = _aluno(turma=a10)
    coord.post(f"/coordenador/alunos/{a.id}/editar",
               data={"numero": "001", "nome": "Ana Silva", "turma_id": str(b10.id)})
    db.session.refresh(a)
    assert a.turma_id == b10.id


def test_editar_aluno_pode_manter_o_proprio_numero(coord):
    a = _aluno("001", "Ana")
    coord.post(f"/coordenador/alunos/{a.id}/editar", data={"numero": "001", "nome": "Ana Maria"})
    db.session.refresh(a)
    assert a.nome == "Ana Maria"


def test_editar_aluno_nao_pode_usar_numero_de_outro(coord):
    _aluno("001", "Ana")
    b = _aluno("002", "Bruno")
    coord.post(f"/coordenador/alunos/{b.id}/editar", data={"numero": "001", "nome": "Bruno"})
    db.session.refresh(b)
    assert b.numero == "002"


def test_aluno_pode_ficar_na_turma_entretanto_desactivada(coord):
    t = _turma()
    a = _aluno(turma=t)
    t.ativa = False
    db.session.commit()
    coord.post(f"/coordenador/alunos/{a.id}/editar",
               data={"numero": "001", "nome": "Ana Maria", "turma_id": str(t.id)})
    db.session.refresh(a)
    assert a.nome == "Ana Maria" and a.turma_id == t.id


def test_desactivar_e_reactivar_aluno_nao_apaga_dados(coord):
    a = _aluno()
    coord.post(f"/coordenador/alunos/{a.id}/alternar")
    db.session.refresh(a)
    assert a.ativo is False and _contar(Aluno) == 1
    coord.post(f"/coordenador/alunos/{a.id}/alternar")
    db.session.refresh(a)
    assert a.ativo is True


# ------------------------------------------------------------ Lista e filtros

def test_lista_por_omissao_so_mostra_activos(coord):
    _aluno("001", "Ana Ativa")
    _aluno("002", "Bruno Inativo", ativo=False)
    texto = coord.get("/coordenador/alunos").get_data(as_text=True)
    assert "Ana Ativa" in texto and "Bruno Inativo" not in texto
    assert "Bruno Inativo" in coord.get("/coordenador/alunos?estado=todos").get_data(as_text=True)
    assert "Bruno Inativo" in coord.get("/coordenador/alunos?estado=desactivados").get_data(as_text=True)


def test_pesquisa_por_nome_e_por_numero(coord):
    _aluno("2026001", "Ana Silva")
    _aluno("2026002", "Bruno Costa")
    por_nome = coord.get("/coordenador/alunos?q=silva").get_data(as_text=True)
    assert "Ana Silva" in por_nome and "Bruno Costa" not in por_nome
    por_numero = coord.get("/coordenador/alunos?q=2026002").get_data(as_text=True)
    assert "Bruno Costa" in por_numero and "Ana Silva" not in por_numero


def test_filtro_por_turma_e_sem_turma(coord):
    t = _turma()
    _aluno("001", "Ana Na Turma", turma=t)
    _aluno("002", "Bruno Solto")
    na_turma = coord.get(f"/coordenador/alunos?turma={t.id}").get_data(as_text=True)
    assert "Ana Na Turma" in na_turma and "Bruno Solto" not in na_turma
    sem = coord.get("/coordenador/alunos?turma=sem").get_data(as_text=True)
    assert "Bruno Solto" in sem and "Ana Na Turma" not in sem


def test_pesquisa_nao_e_vulneravel_a_html(coord):
    r = coord.get("/coordenador/alunos?q=<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in r.get_data(as_text=True)


# ------------------------------------------------------------ Início

def test_pagina_inicial_mostra_totais(coord):
    t = _turma()
    _aluno("001", turma=t)
    _aluno("002")
    _aluno("003", ativo=False)
    texto = coord.get("/coordenador/").get_data(as_text=True)
    assert "turma(s) activa(s)" in texto
    assert "<strong>2</strong><span>aluno(s) activo(s)</span>" in texto
    assert "<strong>1</strong><span>sem turma</span>" in texto


# ------------------------------------------------------------ Consulta do aluno

def test_consultar_aluno_mostra_todos_os_dados(coord):
    t = _turma(nome="10.ª B", turno="tarde")
    a = Aluno(numero="2026009", nome="Bruno Costa", data_nascimento=date(2010, 5, 17),
              encarregado_nome="Rui Costa", encarregado_contacto="923111222", turma_id=t.id)
    db.session.add(a)
    db.session.commit()
    html = coord.get(f"/coordenador/alunos/{a.id}").get_data(as_text=True)
    for texto in ("Bruno Costa", "2026009", "17/05/2010", "10.ª B", "2026/2027",
                  "Tarde", "Rui Costa", "923111222"):
        assert texto in html


def test_consultar_aluno_sem_turma_nem_data(coord):
    a = _aluno("5", "Sem Dados")
    html = coord.get(f"/coordenador/alunos/{a.id}").get_data(as_text=True)
    assert "Sem turma" in html


def test_consultar_aluno_inexistente_da_404(coord):
    assert coord.get("/coordenador/alunos/999").status_code == 404


def test_consultar_aluno_exige_sessao(client):
    a = _aluno("6")
    r = client.get(f"/coordenador/alunos/{a.id}")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_lista_de_alunos_tem_ligacao_para_a_ficha(coord):
    a = _aluno("7", "Carla Dias")
    html = coord.get("/coordenador/alunos").get_data(as_text=True)
    assert f"/coordenador/alunos/{a.id}" in html


def test_idade_calculada_a_partir_da_data_de_nascimento(app):
    hoje = date.today()
    a = Aluno(numero="1", nome="X", data_nascimento=date(hoje.year - 12, hoje.month, hoje.day))
    assert a.idade == 12
    assert Aluno(numero="2", nome="Y").idade is None


def test_aluno_com_html_no_nome_nao_executa_na_ficha(coord):
    a = _aluno("8", "<script>alert(1)</script>")
    html = coord.get(f"/coordenador/alunos/{a.id}").get_data(as_text=True)
    assert "<script>alert(1)</script>" not in html


# ------------------------------------------------------------ Duplicados (nome + data)

def _registar(coord, numero, nome, nasc):
    return coord.post("/coordenador/alunos/novo", data={
        "numero": numero, "nome": nome, "data_nascimento": nasc})


def test_mesmo_nome_e_data_de_nascimento_com_outro_numero_e_recusado(coord):
    _registar(coord, "1", "Ana Silva", "2010-05-17")
    r = _registar(coord, "2", "  ana silva ", "2010-05-17")
    assert _contar(Aluno) == 1
    assert "duplicado" in r.get_data(as_text=True)


def test_mesmo_nome_com_data_diferente_e_aceite(coord):
    _registar(coord, "1", "Ana Silva", "2010-05-17")
    _registar(coord, "2", "Ana Silva", "2011-01-02")
    assert _contar(Aluno) == 2


def test_mesmo_nome_sem_data_de_nascimento_e_aceite(coord):
    _registar(coord, "1", "Ana Silva", "2010-05-17")
    _registar(coord, "2", "Ana Silva", "")
    assert _contar(Aluno) == 2


def test_editar_aluno_para_ficar_igual_a_outro_e_recusado(coord):
    _registar(coord, "1", "Ana Silva", "2010-05-17")
    b = _aluno("2", "Bia Lopes")
    coord.post(f"/coordenador/alunos/{b.id}/editar", data={
        "numero": "2", "nome": "Ana Silva", "data_nascimento": "2010-05-17"})
    assert db.session.get(Aluno, b.id).nome == "Bia Lopes"


def test_editar_aluno_sem_mudar_nome_e_data_continua_a_funcionar(coord):
    _registar(coord, "1", "Ana Silva", "2010-05-17")
    a = db.session.execute(db.select(Aluno)).scalar_one()
    coord.post(f"/coordenador/alunos/{a.id}/editar", data={
        "numero": "1", "nome": "Ana Silva", "data_nascimento": "2010-05-17",
        "encarregado_nome": "Rui"})
    assert db.session.get(Aluno, a.id).encarregado_nome == "Rui"
