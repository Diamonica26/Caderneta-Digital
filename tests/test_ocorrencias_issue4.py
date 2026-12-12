from datetime import date, timedelta

import pytest

from app.extensions import db
from app.models import Aluno, Ocorrencia, OcorrenciaAluno, User

from .test_gestao import _aluno, _contar, _turma, app, client, coord  # noqa: F401

DESCRICAO = "Discussão no recreio que acabou em empurrões entre dois alunos."


@pytest.fixture
def alunos(app):
    t = _turma("10.ª A")
    return {
        "ana": _aluno("1", "Ana Silva", turma=t),
        "bruno": _aluno("2", "Bruno Costa", turma=t),
        "carla": _aluno("3", "Carla Dias", turma=t),
        "inativo": _aluno("4", "Dário Inativo", turma=t, ativo=False),
    }


def _dados(alunos, **extra):
    base = {
        "data_ocorrencia": date.today().isoformat(),
        "descricao": DESCRICAO,
        "intervenientes": [str(alunos["ana"].id)],
    }
    base.update(extra)
    return base


def _registar(coord, alunos, **extra):
    return coord.post("/coordenador/ocorrencias/nova", data=_dados(alunos, **extra))


# ------------------------------------------------------------ Acesso

@pytest.mark.parametrize("url", [
    "/coordenador/ocorrencias/", "/coordenador/ocorrencias/nova", "/coordenador/ocorrencias/1",
])
def test_ocorrencias_exigem_sessao(client, url):
    r = client.get(url)
    assert r.status_code == 302 and "/login" in r.headers["Location"]


def test_registar_exige_sessao(client, alunos):
    r = client.post("/coordenador/ocorrencias/nova", data=_dados(alunos))
    assert r.status_code == 302 and "/login" in r.headers["Location"]
    assert _contar(Ocorrencia) == 0


def test_coordenador_acede_as_ocorrencias(client):
    client.post("/login", data={"username": "coord", "password": "palavra-passe-1"})
    assert client.get("/coordenador/ocorrencias/").status_code == 200
    assert client.get("/coordenador/ocorrencias/nova").status_code == 200


def test_administrador_nao_acede_as_ocorrencias(client):
    client.post("/admin/login", data={"username": "admin", "password": "palavra-passe-1"})
    assert client.get("/coordenador/ocorrencias/").status_code == 403
    assert client.get("/coordenador/ocorrencias/nova").status_code == 403
    assert client.post("/coordenador/ocorrencias/nova", data={}).status_code == 403


# ------------------------------------------------------------ Registar

def test_registar_ocorrencia_guarda_tudo_e_vai_para_a_ficha(coord, alunos):
    r = _registar(
        coord, alunos,
        data_ocorrencia="2026-11-20",
        intervenientes=[str(alunos["ana"].id), str(alunos["bruno"].id)],
        testemunhas=[str(alunos["carla"].id)],
        outras_testemunhas="Prof. Mendes",
    )
    oc = db.session.execute(db.select(Ocorrencia)).scalar_one()
    assert r.status_code == 302 and r.headers["Location"].endswith(f"/coordenador/ocorrencias/{oc.id}")
    assert oc.data_ocorrencia == date(2026, 11, 20)
    assert oc.descricao == DESCRICAO
    assert [a.nome for a in oc.intervenientes] == ["Ana Silva", "Bruno Costa"]
    assert [a.nome for a in oc.testemunhas] == ["Carla Dias"]
    assert oc.outras_testemunhas == "Prof. Mendes"
    coord_id = db.session.execute(db.select(User).filter_by(username="coord")).scalar_one().id
    assert oc.registado_por_id == coord_id
    assert oc.criado_em is not None


def test_ficha_mostra_os_dados_registados(coord, alunos):
    _registar(coord, alunos, testemunhas=[str(alunos["carla"].id)], outras_testemunhas="Prof. Mendes")
    oc = db.session.execute(db.select(Ocorrencia)).scalar_one()
    html = coord.get(f"/coordenador/ocorrencias/{oc.id}").get_data(as_text=True)
    for texto in (DESCRICAO, "Ana Silva", "Carla Dias", "Prof. Mendes", "Coord"):
        assert texto in html


def test_testemunhas_sao_opcionais(coord, alunos):
    _registar(coord, alunos)
    oc = db.session.execute(db.select(Ocorrencia)).scalar_one()
    assert oc.testemunhas == [] and oc.outras_testemunhas is None


def test_alunos_repetidos_na_selecao_so_contam_uma_vez(coord, alunos):
    ana = str(alunos["ana"].id)
    _registar(coord, alunos, intervenientes=[ana, ana])
    assert _contar(OcorrenciaAluno) == 1


def test_descricao_e_aparada(coord, alunos):
    _registar(coord, alunos, descricao=f"   {DESCRICAO}   ")
    assert db.session.execute(db.select(Ocorrencia)).scalar_one().descricao == DESCRICAO


# ------------------------------------------------------------ Validação

def _recusada(coord, alunos, mensagem, **extra):
    r = _registar(coord, alunos, **extra)
    assert r.status_code == 200
    assert mensagem in r.get_data(as_text=True)
    assert _contar(Ocorrencia) == 0
    assert _contar(OcorrenciaAluno) == 0
    return r


def test_data_obrigatoria(coord, alunos):
    _recusada(coord, alunos, "data da ocorrência", data_ocorrencia="")


def test_data_invalida(coord, alunos):
    _recusada(coord, alunos, "data da ocorrência", data_ocorrencia="ontem")


def test_data_no_futuro_recusada(coord, alunos):
    amanha = (date.today() + timedelta(days=1)).isoformat()
    _recusada(coord, alunos, "no futuro", data_ocorrencia=amanha)


def test_data_de_hoje_aceite(coord, alunos):
    _registar(coord, alunos, data_ocorrencia=date.today().isoformat())
    assert _contar(Ocorrencia) == 1


def test_descricao_curta_recusada(coord, alunos):
    _recusada(coord, alunos, "mais detalhe", descricao="Briga.")


def test_descricao_so_com_espacos_recusada(coord, alunos):
    _recusada(coord, alunos, "mais detalhe", descricao=" " * 50)


def test_descricao_demasiado_longa_recusada(coord, alunos):
    _recusada(coord, alunos, "demasiado longa", descricao="x" * 5001)


def test_exige_pelo_menos_um_interveniente(coord, alunos):
    _recusada(coord, alunos, "pelo menos um aluno interveniente", intervenientes=[])


def test_aluno_nao_pode_ser_interveniente_e_testemunha(coord, alunos):
    ana = str(alunos["ana"].id)
    _recusada(coord, alunos, "interveniente e testemunha", intervenientes=[ana], testemunhas=[ana])


def test_aluno_desactivado_recusado(coord, alunos):
    _recusada(coord, alunos, "desactivados", intervenientes=[str(alunos["inativo"].id)])


def test_aluno_inexistente_recusado(coord, alunos):
    _recusada(coord, alunos, "não existem", intervenientes=["9999"])


def test_selecao_invalida_recusada(coord, alunos):
    _recusada(coord, alunos, "inválida", intervenientes=["abc"])


def test_outras_testemunhas_demasiado_longas(coord, alunos):
    _recusada(coord, alunos, "demasiado longo", outras_testemunhas="x" * 301)


def test_erro_mantem_o_que_foi_escrito(coord, alunos):
    ana = str(alunos["ana"].id)
    r = _registar(coord, alunos, intervenientes=[ana], testemunhas=[ana],
                  outras_testemunhas="Prof. Mendes")
    html = r.get_data(as_text=True)
    assert DESCRICAO in html and "Prof. Mendes" in html
    assert f'value="{ana}" selected' in html


# ------------------------------------------------------------ Formulário

def test_formulario_so_lista_alunos_activos(coord, alunos):
    html = coord.get("/coordenador/ocorrencias/nova").get_data(as_text=True)
    assert "Ana Silva" in html and "Carla Dias" in html
    assert "Dário Inativo" not in html


# ------------------------------------------------------------ Consultar

def _criar(coord, alunos, data, aluno="ana", descricao=DESCRICAO):
    _registar(coord, alunos, data_ocorrencia=data, descricao=descricao,
              intervenientes=[str(alunos[aluno].id)])


def test_lista_vazia(coord):
    assert "Nenhuma ocorrência" in coord.get("/coordenador/ocorrencias/").get_data(as_text=True)


def test_lista_mostra_mais_recentes_primeiro(coord, alunos):
    _criar(coord, alunos, "2026-10-01", descricao="Ocorrência antiga com descrição suficiente.")
    _criar(coord, alunos, "2026-11-15", descricao="Ocorrência recente com descrição suficiente.")
    html = coord.get("/coordenador/ocorrencias/").get_data(as_text=True)
    assert html.index("Ocorrência recente") < html.index("Ocorrência antiga")
    assert "2 ocorrência(s)" in html


def test_filtro_por_nome_do_aluno(coord, alunos):
    _criar(coord, alunos, "2026-11-01", aluno="ana", descricao="Caso da Ana com descrição suficiente.")
    _criar(coord, alunos, "2026-11-02", aluno="bruno", descricao="Caso do Bruno com descrição suficiente.")
    html = coord.get("/coordenador/ocorrencias/?q=bruno").get_data(as_text=True)
    assert "Caso do Bruno" in html and "Caso da Ana" not in html


def test_filtro_por_numero_do_aluno(coord, alunos):
    _criar(coord, alunos, "2026-11-01", aluno="ana", descricao="Caso da Ana com descrição suficiente.")
    _criar(coord, alunos, "2026-11-02", aluno="bruno", descricao="Caso do Bruno com descrição suficiente.")
    html = coord.get("/coordenador/ocorrencias/?q=2").get_data(as_text=True)
    assert "Caso do Bruno" in html and "Caso da Ana" not in html


def test_filtro_encontra_tambem_testemunhas(coord, alunos):
    _registar(coord, alunos, testemunhas=[str(alunos["carla"].id)])
    assert "1 ocorrência(s)" in coord.get("/coordenador/ocorrencias/?q=carla").get_data(as_text=True)


def test_filtro_por_periodo(coord, alunos):
    _criar(coord, alunos, "2026-10-01", descricao="Caso de Outubro com descrição suficiente.")
    _criar(coord, alunos, "2026-11-15", descricao="Caso de Novembro com descrição suficiente.")
    html = coord.get("/coordenador/ocorrencias/?de=2026-11-01&ate=2026-11-30").get_data(as_text=True)
    assert "Caso de Novembro" in html and "Caso de Outubro" not in html


def test_data_de_filtro_invalida_e_ignorada(coord, alunos):
    _criar(coord, alunos, "2026-10-01")
    html = coord.get("/coordenador/ocorrencias/?de=lixo&ate=lixo").get_data(as_text=True)
    assert "1 ocorrência(s)" in html


def test_ocorrencia_inexistente_da_404(coord):
    assert coord.get("/coordenador/ocorrencias/999").status_code == 404


def test_html_na_descricao_nao_e_executado(coord, alunos):
    _registar(coord, alunos, descricao="<script>alert(1)</script> texto suficiente para validar.")
    oc = db.session.execute(db.select(Ocorrencia)).scalar_one()
    for url in ("/coordenador/ocorrencias/", f"/coordenador/ocorrencias/{oc.id}"):
        assert "<script>alert(1)</script>" not in coord.get(url).get_data(as_text=True)


def test_menu_tem_ligacao_para_ocorrencias(coord):
    assert "/coordenador/ocorrencias/" in coord.get("/coordenador/").get_data(as_text=True)
