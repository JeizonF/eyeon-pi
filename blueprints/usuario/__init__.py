from flask import Blueprint

usuario_bp = Blueprint("usuario", __name__, template_folder="templates")

from blueprints.usuario import routes
