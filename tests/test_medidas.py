"""Medidas (#7, #22), histórico (#20) e testemunhas/intervenientes (#21)."""
from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import DIRECAO, Interveniente, Medida

from .test_gestao import _aluno, _contar, _user, app, client, coord  # noqa: F401
from .test_historico_ocorrencias import _ocorrencia


@pytest.fixture
def caso(coord):
    ana, bruno = _aluno("1", "Ana Silva"), _aluno("2", "Bruno Costa")
    oc = _ocorrencia(date.today() - timedelta(days=5), [ana], testemunhas=[bruno])
    return coord, oc, ana, bruno


def _medida(cliente, oc, aluno, **extra):
    dados = {
        "aluno_id": str(aluno.id), "tipo": "advertencia_escrita",
        "descricao": "Advertência registada na caderneta.", "responsavel": "Prof. Teste",
        "data_aplicacao": date.today().isoformat(),
    }
    dados.update(extra)
    return cliente.post(f"/coordenador/ocorrencias/{oc.id}/medidas", data=dados)


def _entrar_como(client, username):
    client.post("/logout")
    url = "/admin/login" if username == "admin" else "/login"
    client.post(url, data={"username": username, "password": "palavra-passe-1"})


def test_registar_medida_e_ver_nas_pendentes(caso):
    coord, oc, ana, _ = caso
    assert _medida(coord, oc, ana).status_code == 302
    medida = db.session.execute(db.select(Medida)).scalar_one()
    assert medida.estado == "pendente" and medida.responsavel == "Prof. Teste"
    assert "Ana Silva" in coord.get("/coordenador/ocorrencias/medidas/pendentes").get_data(as_text=True)


@pytest.mark.parametrize("extra", [
    {"descricao": " "}, {"responsavel": ""}, {"tipo": "x"}, {"data_aplicacao": ""},
    {"data_aplicacao": "2000-01-01"},
    {"data_aplicacao": (date.today() + timedelta(days=1)).isoformat()},
])
def test_medida_invalida_nao_e_guardada(caso, extra):
    coord, oc, ana, _ = caso
    assert _medida(coord, oc, ana, **extra).status_code == 200
    assert _contar(Medida) == 0


def test_testemunha_nao_recebe_medida(caso):
    coord, oc, _, bruno = caso
    _medida(coord, oc, bruno)
    assert _contar(Medida) == 0


def test_erro_na_medida_mantem_o_que_foi_escrito(caso):
    coord, oc, ana, _ = caso
    html = _medida(coord, oc, ana, responsavel="").get_data(as_text=True)
    assert "Advertência registada na caderneta." in html


def test_estado_e_nota_aparecem_no_historico(caso):
    coord, oc, ana, _ = caso
    _medida(coord, oc, ana)
    medida = db.session.execute(db.select(Medida)).scalar_one()
    coord.post(f"/coordenador/ocorrencias/medidas/{medida.id}/estado",
               data={"estado": "cumprida", "nota": "Confirmado pelo professor."})
    html = coord.get(f"/coordenador/ocorrencias/historico/{ana.id}").get_data(as_text=True)
    assert "Cumprida" in html and "Confirmado pelo professor." in html
    pendentes = coord.get("/coordenador/ocorrencias/medidas/pendentes").get_data(as_text=True)
    assert "Não há medidas pendentes" in pendentes


def test_acrescentar_e_remover_professor(caso):
    coord, oc, _, _ = caso
    coord.post(f"/coordenador/ocorrencias/{oc.id}/intervenientes",
               data={"nome": "Prof. Mendes", "tipo_pessoa": "professor", "papel": "testemunha"})
    pessoa = db.session.execute(db.select(Interveniente)).scalar_one()
    assert "Prof. Mendes" in coord.get(f"/coordenador/ocorrencias/{oc.id}").get_data(as_text=True)
    coord.post(f"/coordenador/ocorrencias/{oc.id}/intervenientes/{pessoa.id}/remover")
    assert _contar(Interveniente) == 0


def test_direcao_so_consulta(caso):
    cliente, oc, ana, _ = caso
    _user("direcao", DIRECAO)
    _entrar_como(cliente, "direcao")
    assert cliente.get(f"/coordenador/ocorrencias/historico/{ana.id}").status_code == 200
    html = cliente.get(f"/coordenador/ocorrencias/{oc.id}").get_data(as_text=True)
    assert "Registar medida" not in html and "/coordenador/alunos/" not in html
    assert _medida(cliente, oc, ana).status_code == 403
    assert cliente.get("/coordenador/alunos").status_code == 403
    assert _contar(Medida) == 0


def test_administrador_nao_acede_ao_historico(caso):
    cliente, _, ana, _ = caso
    _entrar_como(cliente, "admin")
    assert cliente.get("/coordenador/ocorrencias/historico").status_code == 403
    assert cliente.get(f"/coordenador/ocorrencias/historico/{ana.id}").status_code == 403
    assert "Histórico de ocorrências" not in cliente.get(f"/coordenador/alunos/{ana.id}").get_data(as_text=True)
