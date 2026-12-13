"""Issue #21: acrescentar um aluno, com o seu papel, a uma ocorrência já registada."""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import DIRECAO, Medida, Ocorrencia, OcorrenciaAluno, User

from .test_gestao import _aluno, _contar, _turma, app, client, coord  # noqa: F401

HOJE = date.today()


@pytest.fixture
def cenario(app):
    t = _turma("10.ª A")
    alunos = {
        "ana": _aluno("1", "Ana Silva", turma=t),
        "bruno": _aluno("2", "Bruno Costa", turma=t),
        "carla": _aluno("3", "Carla Dias", turma=_turma("11.ª B")),
        "inativo": _aluno("4", "Dário Inativo", turma=t, ativo=False),
    }
    coord_id = db.session.execute(db.select(User).filter_by(username="coord")).scalar_one().id
    oc = Ocorrencia(data_ocorrencia=HOJE - timedelta(days=4),
                    descricao="Discussão no recreio que acabou em empurrões entre dois alunos.",
                    registado_por_id=coord_id)
    oc.participantes = [OcorrenciaAluno(aluno_id=alunos["ana"].id, papel="interveniente")]
    db.session.add(oc)
    db.session.commit()
    alunos["oc"] = oc
    return alunos


def _url(c, resto=""):
    return f"/coordenador/ocorrencias/{c['oc'].id}{resto}"


def _acrescentar(client, c, aluno, papel="testemunha", **extra):
    dados = {"aluno_id": str(aluno.id), "papel": papel}
    dados.update(extra)
    return client.post(_url(c, "/alunos"), data=dados)


def _papeis(c):
    return {(p.aluno.nome, p.papel) for p in db.session.get(Ocorrencia, c["oc"].id).participantes}


def test_acrescentar_aluno_como_testemunha(coord, cenario):
    r = _acrescentar(coord, cenario, cenario["bruno"], "testemunha")
    assert r.status_code == 302 and r.headers["Location"].endswith(_url(cenario))
    assert _papeis(cenario) == {("Ana Silva", "interveniente"), ("Bruno Costa", "testemunha")}
    html = coord.get(_url(cenario)).get_data(as_text=True)
    assert "Bruno Costa" in html


def test_aluno_de_outra_turma_pode_ser_acrescentado(coord, cenario):
    _acrescentar(coord, cenario, cenario["carla"], "interveniente")
    assert ("Carla Dias", "interveniente") in _papeis(cenario)


def test_aluno_acrescentado_como_interveniente_recebe_medida_e_tem_historico(coord, cenario):
    _acrescentar(coord, cenario, cenario["bruno"], "interveniente")
    r = coord.post(_url(cenario, "/medidas"), data={
        "aluno_id": str(cenario["bruno"].id), "tipo": "advertencia_oral",
        "descricao": "Advertência oral na presença do encarregado.", "responsavel": "Coord",
        "data_aplicacao": HOJE.isoformat()})
    assert r.status_code == 302 and _contar(Medida) == 1
    historico = coord.get(f"/coordenador/ocorrencias/historico/{cenario['bruno'].id}").get_data(as_text=True)
    assert _url(cenario) in historico


def test_testemunha_acrescentada_nao_pode_receber_medida(coord, cenario):
    _acrescentar(coord, cenario, cenario["bruno"], "testemunha")
    coord.post(_url(cenario, "/medidas"), data={
        "aluno_id": str(cenario["bruno"].id), "tipo": "advertencia_oral",
        "descricao": "Advertência oral na presença do encarregado.", "responsavel": "Coord",
        "data_aplicacao": HOJE.isoformat()})
    assert _contar(Medida) == 0


def test_aluno_ja_associado_e_recusado(coord, cenario):
    r = _acrescentar(coord, cenario, cenario["ana"], "testemunha")
    assert r.status_code == 200 and "já está associado" in r.get_data(as_text=True)
    assert _papeis(cenario) == {("Ana Silva", "interveniente")}          # o papel não mudou


@pytest.mark.parametrize("extra", [
    {"papel": ""}, {"papel": "espectador"}, {"aluno_id": ""}, {"aluno_id": "abc"}, {"aluno_id": "9999"},
])
def test_dados_invalidos_sao_recusados(coord, cenario, extra):
    r = _acrescentar(coord, cenario, cenario["bruno"], **extra)
    assert r.status_code == 200
    assert _contar(OcorrenciaAluno) == 1


def test_aluno_desactivado_e_recusado(coord, cenario):
    r = _acrescentar(coord, cenario, cenario["inativo"])
    assert r.status_code == 200 and "aluno activo" in r.get_data(as_text=True)
    assert _contar(OcorrenciaAluno) == 1


def test_erro_mantem_o_que_foi_escolhido(coord, cenario):
    r = _acrescentar(coord, cenario, cenario["ana"], "testemunha")
    html = r.get_data(as_text=True)
    assert 'value="testemunha" selected' in html


def test_formulario_so_lista_alunos_activos_ainda_nao_associados(coord, cenario):
    html = coord.get(_url(cenario)).get_data(as_text=True)
    zona = html[html.index("Acrescentar aluno"):]
    assert "Bruno Costa" in zona and "Carla Dias" in zona
    assert "Dário Inativo" not in zona
    assert 'value="%d"' % cenario["ana"].id not in zona.split("Professores e funcionários")[0]


def test_ocorrencia_inexistente_da_404(coord, cenario):
    assert coord.post("/coordenador/ocorrencias/999/alunos", data={}).status_code == 404


def test_sem_sessao_vai_para_o_login(client, cenario):
    r = _acrescentar(client, cenario, cenario["bruno"])
    assert r.status_code == 302 and "/login" in r.headers["Location"]
    assert _contar(OcorrenciaAluno) == 1


@pytest.mark.parametrize("quem", ["direcao", "admin"])
def test_so_o_coordenador_acrescenta_alunos(client, cenario, quem):
    if quem == "direcao":
        u = User(nome="Dir", username="direcao", perfil=DIRECAO)
        u.set_password("palavra-passe-1")
        db.session.add(u)
        db.session.commit()
    caminho = "/admin/login" if quem == "admin" else "/login"
    client.post(caminho, data={"username": quem, "password": "palavra-passe-1"})
    assert _acrescentar(client, cenario, cenario["bruno"]).status_code == 403
    assert _contar(OcorrenciaAluno) == 1


def test_direcao_nao_ve_o_formulario(client, cenario):
    u = User(nome="Dir", username="direcao", perfil=DIRECAO)
    u.set_password("palavra-passe-1")
    db.session.add(u)
    db.session.commit()
    client.post("/login", data={"username": "direcao", "password": "palavra-passe-1"})
    html = client.get(_url(cenario)).get_data(as_text=True)
    assert "Acrescentar aluno" not in html and "/alunos" not in html.split("</header>")[1]


def test_quando_todos_ja_estao_associados_aparece_aviso(coord, cenario):
    for chave in ("bruno", "carla"):
        _acrescentar(coord, cenario, cenario[chave], "testemunha")
    html = coord.get(_url(cenario)).get_data(as_text=True)
    assert "Todos os alunos activos já estão associados" in html
