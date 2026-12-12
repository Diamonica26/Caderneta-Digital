from datetime import date, datetime

from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager

ADMIN = "administrador"
COORDENADOR = "coordenador"
DIRECAO = "direcao"

PERFIS = {
    ADMIN: "Administrador",
    COORDENADOR: "Coordenador de turno",
    DIRECAO: "Direcção",
}

TURNOS = {
    "manha": "Manhã",
    "tarde": "Tarde",
    "noite": "Noite",
}


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(120), nullable=False)
    username = db.Column(db.String(50), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    perfil = db.Column(db.String(20), nullable=False)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    @property
    def perfil_nome(self):
        return PERFIS.get(self.perfil, self.perfil)

    @property
    def is_active(self):  # Flask-Login: contas desactivadas não entram
        return self.ativo


class Turma(db.Model):
    __tablename__ = "turmas"
    __table_args__ = (db.UniqueConstraint("nome", "ano_letivo", name="uq_turma_nome_ano"),)

    id = db.Column(db.Integer, primary_key=True)
    nome = db.Column(db.String(50), nullable=False)  # ex.: "10.ª A"
    ano_letivo = db.Column(db.String(9), nullable=False)  # ex.: "2026/2027"
    turno = db.Column(db.String(10), nullable=False)
    ativa = db.Column(db.Boolean, nullable=False, default=True)

    alunos = db.relationship("Aluno", back_populates="turma", order_by="Aluno.nome")

    @property
    def turno_nome(self):
        return TURNOS.get(self.turno, self.turno)

    @property
    def total_alunos_ativos(self):
        return sum(1 for a in self.alunos if a.ativo)


class Aluno(db.Model):
    __tablename__ = "alunos"

    id = db.Column(db.Integer, primary_key=True)
    numero = db.Column(db.String(30), unique=True, nullable=False, index=True)  # nº de processo
    nome = db.Column(db.String(120), nullable=False)
    data_nascimento = db.Column(db.Date, nullable=True)
    encarregado_nome = db.Column(db.String(120), nullable=True)
    encarregado_contacto = db.Column(db.String(40), nullable=True)
    turma_id = db.Column(db.Integer, db.ForeignKey("turmas.id"), nullable=True, index=True)
    ativo = db.Column(db.Boolean, nullable=False, default=True)

    turma = db.relationship("Turma", back_populates="alunos")

    @property
    def idade(self):
        if not self.data_nascimento:
            return None
        hoje = date.today()
        n = self.data_nascimento
        return hoje.year - n.year - ((hoje.month, hoje.day) < (n.month, n.day))


PAPEIS = {
    "interveniente": "Interveniente",
    "testemunha": "Testemunha",
}


TIPOS_PESSOA = {
    "professor": "Professor",
    "funcionario": "Funcionário",
}

TIPOS_MEDIDA = {
    "advertencia_oral": "Advertência oral",
    "advertencia_escrita": "Advertência escrita",
    "suspensao": "Suspensão",
    "outra": "Outra medida",
}

ESTADOS_MEDIDA = {
    "pendente": "Pendente",
    "cumprida": "Cumprida",
    "nao_cumprida": "Não cumprida",
}


class Ocorrencia(db.Model):
    __tablename__ = "ocorrencias"

    id = db.Column(db.Integer, primary_key=True)
    data_ocorrencia = db.Column(db.Date, nullable=False, index=True)
    descricao = db.Column(db.Text, nullable=False)
    # Testemunhas que não são alunos (professores, funcionários...), em texto livre
    outras_testemunhas = db.Column(db.String(300), nullable=True)
    registado_por_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    criado_em = db.Column(db.DateTime, nullable=False, default=datetime.now)

    registado_por = db.relationship("User")
    participantes = db.relationship(
        "OcorrenciaAluno", back_populates="ocorrencia", cascade="all, delete-orphan"
    )

    medidas = db.relationship(
        "Medida", back_populates="ocorrencia", cascade="all, delete-orphan",
        order_by="Medida.data_aplicacao",
    )
    outros_participantes = db.relationship(
        "Interveniente", cascade="all, delete-orphan", order_by="Interveniente.nome"
    )

    def _alunos(self, papel):
        return sorted(
            (p.aluno for p in self.participantes if p.papel == papel), key=lambda a: a.nome
        )

    @property
    def intervenientes(self):
        return self._alunos("interveniente")

    @property
    def testemunhas(self):
        return self._alunos("testemunha")


class OcorrenciaAluno(db.Model):
    """Liga um aluno a uma ocorrência, como interveniente ou como testemunha."""

    __tablename__ = "ocorrencia_alunos"
    __table_args__ = (
        db.UniqueConstraint("ocorrencia_id", "aluno_id", name="uq_ocorrencia_aluno"),
    )

    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey("ocorrencias.id"), nullable=False, index=True)
    aluno_id = db.Column(db.Integer, db.ForeignKey("alunos.id"), nullable=False, index=True)
    papel = db.Column(db.String(15), nullable=False)

    ocorrencia = db.relationship("Ocorrencia", back_populates="participantes")
    aluno = db.relationship("Aluno")


class Interveniente(db.Model):
    """Professor ou funcionário que interveio numa ocorrência ou a testemunhou."""

    __tablename__ = "ocorrencia_intervenientes"

    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey("ocorrencias.id"), nullable=False, index=True)
    nome = db.Column(db.String(120), nullable=False)
    tipo_pessoa = db.Column(db.String(20), nullable=False)
    papel = db.Column(db.String(15), nullable=False)


class Medida(db.Model):
    """Medida aplicada a um aluno na sequência de uma ocorrência."""

    __tablename__ = "medidas"

    id = db.Column(db.Integer, primary_key=True)
    ocorrencia_id = db.Column(db.Integer, db.ForeignKey("ocorrencias.id"), nullable=False, index=True)
    aluno_id = db.Column(db.Integer, db.ForeignKey("alunos.id"), nullable=False, index=True)
    tipo = db.Column(db.String(30), nullable=False)
    descricao = db.Column(db.String(1000), nullable=False)
    responsavel = db.Column(db.String(120), nullable=False)
    data_aplicacao = db.Column(db.Date, nullable=False, index=True)
    estado = db.Column(db.String(20), nullable=False, default="pendente")
    nota = db.Column(db.String(500), nullable=True)

    ocorrencia = db.relationship("Ocorrencia", back_populates="medidas")
    aluno = db.relationship("Aluno")

    @property
    def tipo_nome(self):
        return TIPOS_MEDIDA.get(self.tipo, self.tipo)

    @property
    def estado_nome(self):
        return ESTADOS_MEDIDA.get(self.estado, self.estado)


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
