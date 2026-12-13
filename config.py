import os


def _database_url():
    url = os.environ.get("DATABASE_URL", "sqlite:///caderneta.db")
    # Alguns serviços na nuvem ainda enviam "postgres://"; o SQLAlchemy quer "postgresql://"
    # Indica o controlador psycopg (versão 3), que é o que está no requirements.txt
    for prefixo in ("postgres://", "postgresql://"):
        if url.startswith(prefixo):
            return url.replace(prefixo, "postgresql+psycopg://", 1)
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-apenas-para-desenvolvimento")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    # A base de dados na nuvem fecha ligações paradas: testar antes de usar
    SQLALCHEMY_ENGINE_OPTIONS = {"pool_pre_ping": True}
    SESSION_COOKIE_SECURE = bool(os.environ.get("VERCEL"))
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
