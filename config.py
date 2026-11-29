import os


def _database_url():
    url = os.environ.get("DATABASE_URL", "sqlite:///caderneta.db")
    # Alguns serviços na nuvem ainda enviam "postgres://"; o SQLAlchemy quer "postgresql://"
    if url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql://", 1)
    return url


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-apenas-para-desenvolvimento")
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"
