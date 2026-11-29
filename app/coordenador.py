from flask import Blueprint, render_template

from .decorators import perfil_required
from .models import ADMIN, COORDENADOR

bp = Blueprint("coordenador", __name__, url_prefix="/coordenador")


@bp.route("/")
@perfil_required(COORDENADOR, ADMIN)
def index():
    return render_template("coordenador/index.html")
