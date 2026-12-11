from datetime import date

from app.extensions import db
from app.models import Ocorrencia, OcorrenciaAluno, User

from .test_gestao import _aluno, _contar, _turma, app, client, coord  # noqa: F401


def _ocorrencia(data, intervenientes, testemunhas=(), descricao="Briga no recreio com várias pessoas."):
    coord_id = db.session.execute(db.select(User).filter_by(username="coord")).scalar_one().id
    oc = Ocorrencia(data_ocorrencia=data, descricao=descricao, registado_por_id=coord_id)
    for a in intervenientes:
        oc.participantes.append(OcorrenciaAluno(aluno_id=a.id, papel="interveniente"))
    for a in testemunhas:
        oc.participantes.append(OcorrenciaAluno(aluno_id=a.id, papel="testemunha"))
    db.session.add(oc)
    db.session.commit()
    return oc


def _ficha(coord, aluno):
    return coord.get(f"/coordenador/alunos/{aluno.id}").get_data(as_text=True)


# ------------------------------------------------------------ Associar vários alunos

def test_uma_ocorrencia_com_varios_alunos_de_turmas_diferentes(coord):
    a_turma, b_turma = _turma("10.ª A"), _turma("11.ª B")
    ana = _aluno("1", "Ana Silva", turma=a_turma)
    bruno = _aluno("2", "Bruno Costa", turma=b_turma)
    carla = _aluno("3", "Carla Dias", turma=b_turma)
    dino = _aluno("4", "Dino Reis", turma=a_turma)
    r = coord.post("/coordenador/ocorrencias/nova", data={
        "data_ocorrencia": date.today().isoformat(),
        "descricao": "Confusão no pátio entre alunos de duas turmas diferentes.",
        "intervenientes": [str(ana.id), str(bruno.id), str(carla.id)],
        "testemunhas": [str(dino.id)],
    })
    assert r.status_code == 302
    assert _contar(Ocorrencia) == 1
    assert _contar(OcorrenciaAluno) == 4
    oc = db.session.execute(db.select(Ocorrencia)).scalar_one()
    assert {a.turma.nome for a in oc.intervenientes} == {"10.ª A", "11.ª B"}
    html = coord.get(f"/coordenador/ocorrencias/{oc.id}").get_data(as_text=True)
    for texto in ("Ana Silva", "Bruno Costa", "Carla Dias", "Dino Reis", "10.ª A", "11.ª B"):
        assert texto in html


# ------------------------------------------------------------ Histórico do aluno

def test_ficha_sem_ocorrencias(coord):
    ana = _aluno("1", "Ana Silva")
    html = _ficha(coord, ana)
    assert "Histórico de ocorrências (0)" in html
    assert "não tem ocorrências registadas" in html


def test_ficha_lista_as_ocorrencias_com_ligacao_para_cada_uma(coord):
    ana = _aluno("1", "Ana Silva")
    antiga = _ocorrencia(date(2026, 10, 1), [ana], descricao="Ocorrência antiga de teste no corredor.")
    recente = _ocorrencia(date(2026, 11, 15), [ana], descricao="Ocorrência recente de teste na cantina.")
    html = _ficha(coord, ana)
    assert "Histórico de ocorrências (2)" in html
    assert f"/coordenador/ocorrencias/{antiga.id}" in html
    assert f"/coordenador/ocorrencias/{recente.id}" in html
    assert html.index("Ocorrência recente") < html.index("Ocorrência antiga")


def test_ficha_mostra_o_papel_do_aluno(coord):
    ana, bruno = _aluno("1", "Ana Silva"), _aluno("2", "Bruno Costa")
    _ocorrencia(date(2026, 11, 1), [ana], testemunhas=[bruno])
    assert "Interveniente" in _ficha(coord, ana)
    assert "Testemunha" in _ficha(coord, bruno)


def test_ficha_mostra_os_outros_alunos_envolvidos(coord):
    ana, bruno, carla = _aluno("1", "Ana Silva"), _aluno("2", "Bruno Costa"), _aluno("3", "Carla Dias")
    _ocorrencia(date(2026, 11, 1), [ana, bruno], testemunhas=[carla])
    html = _ficha(coord, ana)
    assert "Bruno Costa" in html and "Carla Dias" in html


def test_ocorrencia_aparece_na_ficha_de_cada_aluno_associado(coord):
    ana, bruno, carla = _aluno("1", "Ana Silva"), _aluno("2", "Bruno Costa"), _aluno("3", "Carla Dias")
    oc = _ocorrencia(date(2026, 11, 1), [ana, bruno])
    assert f"/coordenador/ocorrencias/{oc.id}" in _ficha(coord, ana)
    assert f"/coordenador/ocorrencias/{oc.id}" in _ficha(coord, bruno)
    assert f"/coordenador/ocorrencias/{oc.id}" not in _ficha(coord, carla)


def test_ficha_de_aluno_desactivado_mantem_o_historico(coord):
    ana = _aluno("1", "Ana Silva", ativo=False)
    _ocorrencia(date(2026, 11, 1), [ana])
    assert "Histórico de ocorrências (1)" in _ficha(coord, ana)


def test_historico_nao_executa_html_da_descricao(coord):
    ana = _aluno("1", "Ana Silva")
    _ocorrencia(date(2026, 11, 1), [ana], descricao="<script>alert(1)</script> descrição longa o bastante.")
    assert "<script>alert(1)</script>" not in _ficha(coord, ana)


def test_ligacao_da_ocorrencia_abre_a_ficha_da_ocorrencia(coord):
    ana = _aluno("1", "Ana Silva")
    oc = _ocorrencia(date(2026, 11, 1), [ana], descricao="Descrição específica desta ocorrência.")
    html = coord.get(f"/coordenador/ocorrencias/{oc.id}").get_data(as_text=True)
    assert "Descrição específica desta ocorrência." in html
    assert f"/coordenador/alunos/{ana.id}" in html      # e a ficha volta ao aluno


# ------------------------------------------------------------ Registar a partir da ficha

def test_ficha_tem_botao_para_registar_ocorrencia_com_o_aluno(coord):
    ana = _aluno("1", "Ana Silva")
    assert f"/coordenador/ocorrencias/nova?aluno={ana.id}" in _ficha(coord, ana)


def test_formulario_abre_com_o_aluno_ja_seleccionado(coord):
    ana, bruno = _aluno("1", "Ana Silva"), _aluno("2", "Bruno Costa")
    html = coord.get(f"/coordenador/ocorrencias/nova?aluno={ana.id}").get_data(as_text=True)
    assert f'value="{ana.id}" selected' in html
    assert f'value="{bruno.id}" selected' not in html


def test_parametro_aluno_invalido_e_ignorado(coord):
    _aluno("1", "Ana Silva")
    r = coord.get("/coordenador/ocorrencias/nova?aluno=abc")
    assert r.status_code == 200 and " selected" not in r.get_data(as_text=True)
