from flask_login import UserMixin
from werkzeug.security import check_password_hash, generate_password_hash

from .extensions import db, login_manager

ADMIN = "administrador"
COORDENADOR = "coordenador"

PERFIS = {
    ADMIN: "Administrador",
    COORDENADOR: "Coordenador de turno",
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


@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))
