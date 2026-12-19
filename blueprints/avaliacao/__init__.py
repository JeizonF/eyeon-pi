from flask import Blueprint

avaliacao_bp = Blueprint("avaliacao", __name__, template_folder="templates")

from blueprints.avaliacao import routes
