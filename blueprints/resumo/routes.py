from blueprints.resumo import resumo_bp
from flask import render_template
from services import resumo_service

@resumo_bp.route('/')
def index():
    por_tipo = resumo_service.assertividade_por_tipo()
    por_usuario = resumo_service.avaliacoes_por_usuario()
    return render_template('resumo.html', por_tipo=por_tipo, por_usuario=por_usuario)
