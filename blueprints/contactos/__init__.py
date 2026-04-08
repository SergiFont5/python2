from flask import Blueprint

contactos_bp = Blueprint("contactos", __name__, url_prefix="/contactos")

from . import routes  # noqa: F401, E402
