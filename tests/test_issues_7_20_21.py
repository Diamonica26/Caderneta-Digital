"""Testes das issues #7 (medidas), #20 (histórico do aluno) e #21 (intervenientes e testemunhas)."""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import (
    ADMIN, DIRECAO, Interveniente, Medida, Ocorrencia, OcorrenciaAluno, User,
)

from .test_gestao import _aluno, _contar, _turma, app, client, coord  # noqa: F401

HOJE = date.today()
DESCR = "Discussão no recreio que acabou em empurrões entre dois alunos."


def _utilizador(username, perfil):
    u = User(nome=username.title(), username=username, perfil=perfil)
    u.set_password("palavra-passe-1")
    db.session.add(u)
    db.session.commit()


def _entrar_como(client, username):
    caminho = "/admin/login" if username == "admin" else "/login"
    client.post(caminho, data={"username": username, "password": "palavra-passe-1"})
    return client


@pytest.fixture
def direcao(client):
    _utilizador("direcao", DIRECAO)
    return _entrar_como(client, "direcao")


@pytest.fixture
def admin(client):
    return _entrar_como(client, "admin")        # o utilizador admin já existe na fixture


@pytest.fixture
def cenario(app):
    t = _turma("10.ª A")
    ana = _aluno("1", "Ana Silva", turma=t)
    bruno = _aluno("2", "Bruno Costa", turma=t)
    carla = _aluno("3", "Carla Dias", turma=t)       # só testemunha
    dino = _aluno("4", "Dino Reis", turma=t)         # fora da ocorrência
    coord_id = db.session.execute(db.select(User).filter_by(username="coord")).scalar_one().id
    oc = Ocorrencia(data_ocorrencia=HOJE - timedelta(days=5), descricao=DESCR, registado_por_id=coord_id)
    oc.participantes = [
        OcorrenciaAluno(aluno_id=ana.id, papel="interveniente"),
        OcorrenciaAluno(aluno_id=bruno.id, papel="interveniente"),
        OcorrenciaAluno(aluno_id=carla.id, papel="testemunha"),
    ]
    db.session.add(oc)
    db.session.commit()
    return {"oc": oc, "ana": ana, "bruno": bruno, "carla": carla, "dino": dino}


def _url(oc, resto=""):
    return f"/coordenador/ocorrencias/{oc.id}{resto}"


def _medida(c, aluno, **extra):
    dados = {"aluno_id": str(aluno.id), "tipo": "advertencia_oral",
             "descricao": "Advertência oral na presença do encarregado.",
             "data_aplicacao": (HOJE - timedelta(days=3)).isoformat()}
    dados.update(extra)
    return c.post(_url(c.oc, "/medidas"), data=dados)


# =============================================================== Issue 7: medidas

@pytest.fixture
def com_oc(coord, cenario):
    coord.oc = cenario["oc"]
    return coord


def test_registar_medida_associada_a_ocorrencia_e_ao_aluno(com_oc, cenario):
    r = _medida(com_oc, cenario["ana"], data_aplicacao=(HOJE - timedelta(days=2)).isoformat())
    assert r.status_code == 302
    m = db.session.execute(db.select(Medida)).scalar_one()
    assert m.ocorrencia_id == cenario["oc"].id and m.aluno_id == cenario["ana"].id
    assert m.tipo == "advertencia_oral" and m.estado == "pendente"
    assert m.data_aplicacao == HOJE - timedelta(days=2)


def test_medida_aparece_na_ficha_da_ocorrencia(com_oc, cenario):
    _medida(com_oc, cenario["ana"])
    html = com_oc.get(_url(cenario["oc"])).get_data(as_text=True)
    assert "Ana Silva" in html and "Advertência oral na presença do encarregado." in html
    assert "pendente" in html.lower()


def test_medida_so_para_alunos_intervenientes(com_oc, cenario):
    _medida(com_oc, cenario["carla"])          # testemunha
    _medida(com_oc, cenario["dino"])           # fora da ocorrência
    assert _contar(Medida) == 0


def test_medida_recusa_dados_invalidos(com_oc, cenario):
    ana = cenario["ana"]
    _medida(com_oc, ana, data_aplicacao=(HOJE - timedelta(days=9)).isoformat())    # antes da ocorrência
    _medida(com_oc, ana, data_aplicacao=(HOJE + timedelta(days=1)).isoformat())    # futura
    _medida(com_oc, ana, data_aplicacao="amanhã")
    _medida(com_oc, ana, data_aplicacao="")
    _medida(com_oc, ana, descricao="   ")
    _medida(com_oc, ana, tipo="inventada")
    _medida(com_oc, ana, aluno_id="abc")
    _medida(com_oc, ana, descricao="x" * 1001)
    assert _contar(Medida) == 0


def test_medida_na_data_da_ocorrencia_e_aceite(com_oc, cenario):
    _medida(com_oc, cenario["ana"], data_aplicacao=cenario["oc"].data_ocorrencia.isoformat())
    assert _contar(Medida) == 1


def test_actualizar_estado_de_cumprimento(com_oc, cenario):
    _medida(com_oc, cenario["ana"])
    m = db.session.execute(db.select(Medida)).scalar_one()
    for estado in ("cumprida", "nao_cumprida", "pendente"):
        r = com_oc.post(f"/coordenador/ocorrencias/medidas/{m.id}/estado", data={"estado": estado})
        assert r.status_code == 302
        db.session.refresh(m)
        assert m.estado == estado


def test_estado_invalido_e_recusado(com_oc, cenario):
    _medida(com_oc, cenario["ana"])
    m = db.session.execute(db.select(Medida)).scalar_one()
    com_oc.post(f"/coordenador/ocorrencias/medidas/{m.id}/estado", data={"estado": "talvez"})
    db.session.refresh(m)
    assert m.estado == "pendente"


def test_estado_de_medida_inexistente_da_404(com_oc):
    assert com_oc.post("/coordenador/ocorrencias/medidas/999/estado", data={"estado": "cumprida"}).status_code == 404


def test_medida_numa_ocorrencia_inexistente_da_404(coord):
    assert coord.post("/coordenador/ocorrencias/999/medidas", data={}).status_code == 404


@pytest.mark.parametrize("quem", ["direcao", "admin"])
def test_so_o_coordenador_regista_medidas_e_altera_estado(client, cenario, quem):
    if quem == "direcao":
        _utilizador("direcao", DIRECAO)
    _entrar_como(client, quem)
    oc = cenario["oc"]
    r = client.post(_url(oc, "/medidas"), data={
        "aluno_id": str(cenario["ana"].id), "tipo": "suspensao", "descricao": "Suspensão de um dia.",
        "data_aplicacao": HOJE.isoformat()})
    assert r.status_code == 403
    m = Medida(ocorrencia_id=oc.id, aluno_id=cenario["ana"].id, tipo="outra",
               descricao="x", data_aplicacao=HOJE)
    db.session.add(m)
    db.session.commit()
    assert client.post(f"/coordenador/ocorrencias/medidas/{m.id}/estado", data={"estado": "cumprida"}).status_code == 403
    db.session.refresh(m)
    assert m.estado == "pendente"


def test_medida_sem_sessao_vai_para_o_login(client, cenario):
    r = client.post(_url(cenario["oc"], "/medidas"), data={})
    assert r.status_code == 302 and "/login" in r.headers["Location"]


# =============================================================== Issue 20: histórico

def _historico(c, aluno):
    return c.get(f"/coordenador/ocorrencias/historico/{aluno.id}")


def test_historico_mostra_ocorrencias_e_medidas_por_ordem_de_data(com_oc, cenario):
    ana, oc = cenario["ana"], cenario["oc"]
    coord_id = oc.registado_por_id
    recente = Ocorrencia(data_ocorrencia=HOJE - timedelta(days=1),
                         descricao="Ocorrência recente na cantina com testemunhas presentes.",
                         registado_por_id=coord_id)
    recente.participantes = [OcorrenciaAluno(aluno_id=ana.id, papel="interveniente")]
    db.session.add(recente)
    db.session.commit()
    _medida(com_oc, ana, tipo="suspensao", descricao="Suspensão de um dia lectivo.",
            data_aplicacao=(HOJE - timedelta(days=3)).isoformat())
    html = _historico(com_oc, ana).get_data(as_text=True)
    posicoes = [html.index(t) for t in ("Discussão no recreio", "Suspensão", "Ocorrência recente")]
    assert posicoes == sorted(posicoes)                      # 5 dias, 3 dias, 1 dia atrás


def test_historico_so_mostra_dados_do_aluno(com_oc, cenario):
    html = _historico(com_oc, cenario["dino"]).get_data(as_text=True)
    assert "Discussão no recreio" not in html


def test_historico_permite_abrir_cada_ocorrencia(com_oc, cenario):
    html = _historico(com_oc, cenario["ana"]).get_data(as_text=True)
    assert _url(cenario["oc"]) in html


def test_historico_inclui_medidas_do_aluno(com_oc, cenario):
    _medida(com_oc, cenario["ana"], descricao="Advertência escrita registada no processo.")
    assert "Advertência escrita registada no processo." in _historico(com_oc, cenario["ana"]).get_data(as_text=True)
    assert "Advertência escrita registada no processo." not in _historico(com_oc, cenario["bruno"]).get_data(as_text=True)


def test_historico_pesquisa_por_nome_e_numero(com_oc, cenario):
    assert "Ana Silva" in com_oc.get("/coordenador/ocorrencias/historico?q=ana").get_data(as_text=True)
    assert "Bruno Costa" in com_oc.get("/coordenador/ocorrencias/historico?q=2").get_data(as_text=True)
    assert "Ana Silva" not in com_oc.get("/coordenador/ocorrencias/historico?q=zzz").get_data(as_text=True)


def test_historico_de_aluno_inexistente_da_404(coord):
    assert coord.get("/coordenador/ocorrencias/historico/999").status_code == 404


def test_direcao_consulta_o_historico_e_abre_a_ocorrencia(direcao, cenario):
    assert direcao.get("/coordenador/ocorrencias/historico").status_code == 200
    html = _historico(direcao, cenario["ana"]).get_data(as_text=True)
    assert "Ana Silva" in html and _url(cenario["oc"]) in html
    assert direcao.get(_url(cenario["oc"])).status_code == 200


def test_direcao_so_pode_ver_nao_altera(direcao, cenario):
    oc = cenario["oc"]
    html = direcao.get(_url(oc)).get_data(as_text=True)
    assert "/medidas" not in html and "/intervenientes" not in html     # sem formulários
    assert direcao.post(_url(oc, "/intervenientes"), data={"nome": "X", "tipo_pessoa": "professor",
                                                           "papel": "testemunha"}).status_code == 403
    assert direcao.get("/coordenador/ocorrencias/nova").status_code == 403
    assert direcao.get("/coordenador/ocorrencias/").status_code == 403
    assert direcao.get("/coordenador/alunos").status_code == 403


def test_administrador_nao_acede_ao_historico(admin, cenario):
    assert admin.get("/coordenador/ocorrencias/historico").status_code == 403
    assert _historico(admin, cenario["ana"]).status_code == 403
    assert admin.get(_url(cenario["oc"])).status_code == 403


def test_administrador_nao_ve_ocorrencias_na_ficha_do_aluno_nem_no_menu(admin, cenario):
    html = admin.get(f"/coordenador/alunos/{cenario['ana'].id}").get_data(as_text=True)
    assert "Histórico de ocorrências" not in html and "Discussão no recreio" not in html
    assert "/coordenador/ocorrencias" not in html           # nem ligações no menu


def test_coordenador_ve_o_historico_na_ficha_do_aluno(com_oc, cenario):
    html = com_oc.get(f"/coordenador/alunos/{cenario['ana'].id}").get_data(as_text=True)
    assert "Histórico de ocorrências" in html
    assert f"/coordenador/ocorrencias/historico/{cenario['ana'].id}" in html


def test_historico_sem_sessao_vai_para_o_login(client, cenario):
    r = client.get(f"/coordenador/ocorrencias/historico/{cenario['ana'].id}")
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_historico_tem_marca_para_telemovel(com_oc, cenario):
    assert 'name="viewport"' in _historico(com_oc, cenario["ana"]).get_data(as_text=True)


# ====================================================== Issue 21: intervenientes e testemunhas

def _pessoa(c, **extra):
    dados = {"nome": "Prof. Maria Mendes", "tipo_pessoa": "professor", "papel": "testemunha"}
    dados.update(extra)
    return c.post(_url(c.oc, "/intervenientes"), data=dados)


def test_acrescentar_professor_funcionario_e_aluno_com_o_seu_papel(com_oc, cenario):
    _pessoa(com_oc, nome="Prof. Maria Mendes", tipo_pessoa="professor", papel="testemunha")
    _pessoa(com_oc, nome="Sr. João Pinto", tipo_pessoa="funcionario", papel="interveniente")
    _pessoa(com_oc, nome="Eva Lopes", tipo_pessoa="aluno", papel="testemunha")
    registos = {(p.nome, p.tipo_pessoa, p.papel) for p in db.session.execute(db.select(Interveniente)).scalars()}
    assert registos == {("Prof. Maria Mendes", "professor", "testemunha"),
                        ("Sr. João Pinto", "funcionario", "interveniente"),
                        ("Eva Lopes", "aluno", "testemunha")}


def test_participantes_aparecem_na_consulta_da_ocorrencia(com_oc, cenario):
    _pessoa(com_oc)
    html = com_oc.get(_url(cenario["oc"])).get_data(as_text=True)
    assert "Prof. Maria Mendes" in html


def test_ocorrencia_pode_ficar_sem_testemunhas(com_oc, cenario):
    assert _contar(Interveniente) == 0
    r = com_oc.get(_url(cenario["oc"]))
    assert r.status_code == 200 and "Sem testemunhas" in r.get_data(as_text=True)


@pytest.mark.parametrize("extra", [
    {"nome": ""}, {"nome": "   "}, {"nome": "x" * 121},
    {"tipo_pessoa": "visitante"}, {"papel": "espectador"}, {"papel": ""},
])
def test_participante_invalido_e_recusado(com_oc, extra):
    _pessoa(com_oc, **extra)
    assert _contar(Interveniente) == 0


def test_remover_participante(com_oc, cenario):
    _pessoa(com_oc)
    p = db.session.execute(db.select(Interveniente)).scalar_one()
    r = com_oc.post(_url(cenario["oc"], f"/intervenientes/{p.id}/remover"))
    assert r.status_code == 302 and _contar(Interveniente) == 0


def test_nao_se_remove_participante_de_outra_ocorrencia(com_oc, cenario):
    _pessoa(com_oc)
    p = db.session.execute(db.select(Interveniente)).scalar_one()
    outra = Ocorrencia(data_ocorrencia=HOJE, descricao="Outra ocorrência com descrição suficiente.",
                       registado_por_id=cenario["oc"].registado_por_id)
    db.session.add(outra)
    db.session.commit()
    r = com_oc.post(f"/coordenador/ocorrencias/{outra.id}/intervenientes/{p.id}/remover")
    assert r.status_code == 404 and _contar(Interveniente) == 1


@pytest.mark.parametrize("quem", ["direcao", "admin"])
def test_so_o_coordenador_regista_e_remove_participantes(client, cenario, quem):
    if quem == "direcao":
        _utilizador("direcao", DIRECAO)
    _entrar_como(client, quem)
    oc = cenario["oc"]
    r = client.post(_url(oc, "/intervenientes"), data={"nome": "Prof. X", "tipo_pessoa": "professor",
                                                       "papel": "testemunha"})
    assert r.status_code == 403 and _contar(Interveniente) == 0
    p = Interveniente(ocorrencia_id=oc.id, nome="Prof. Y", tipo_pessoa="professor", papel="testemunha")
    db.session.add(p)
    db.session.commit()
    assert client.post(_url(oc, f"/intervenientes/{p.id}/remover")).status_code == 403
    assert _contar(Interveniente) == 1


def test_nome_com_html_nao_e_executado(com_oc, cenario):
    _pessoa(com_oc, nome="<script>alert(1)</script>")
    assert "<script>alert(1)</script>" not in com_oc.get(_url(cenario["oc"])).get_data(as_text=True)


def test_tipo_e_estado_da_medida_aparecem_com_acentos(com_oc, cenario):
    _medida(com_oc, cenario["ana"])
    ficha = com_oc.get(_url(cenario["oc"])).get_data(as_text=True)
    historico = _historico(com_oc, cenario["ana"]).get_data(as_text=True)
    assert "Advertência oral" in ficha and "Advertência oral" in historico
    assert "Pendente" in historico
