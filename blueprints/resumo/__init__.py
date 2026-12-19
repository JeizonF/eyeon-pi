from flask import Blueprint

resumo_bp = Blueprint("resumo", __name__, template_folder="templates")

from blueprints.resumo import routes
