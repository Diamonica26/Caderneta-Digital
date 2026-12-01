from functools import wraps

from flask import abort
from flask_login import current_user, login_required


def perfil_required(*perfis):
    """Só deixa passar utilizadores autenticados com um dos perfis indicados.
    Sem sessão -> vai para o login. Com sessão mas perfil errado -> 403."""

    def decorator(view):
        @wraps(view)
        @login_required
        def wrapped(*args, **kwargs):
            if current_user.perfil not in perfis:
                abort(403)
            return view(*args, **kwargs)

        return wrapped

    return decorator
