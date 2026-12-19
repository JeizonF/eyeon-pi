from blueprints.usuario import usuario_bp
from flask import request, redirect, url_for, flash, render_template
from services import usuario_service as service
from services.validacao import *

@usuario_bp.route('/usuarios', methods=['GET'])
def listar():
    usuarios = service.listar_usuarios()
    return render_template('usuarios.html', usuarios=usuarios)

@usuario_bp.route('/usuarios/novo', methods=['GET', 'POST'])
def novo():
    if request.method == 'GET':
        return render_template('usuario_form.html', form={}, condicoes=CONDICOES)

    form = request.form.to_dict()
    dados, erros = validar_usuario(form)

    if erros:
        for erro in erros:
            flash(erro, 'error')
        return render_template('usuario_form.html', form=form, condicoes=CONDICOES)

    result = service.criar_usuario(**dados)

    if not result.success:
        flash(result.message, 'error')
        return render_template('usuario_form.html', form=form, condicoes=CONDICOES)

    flash(result.message, 'success')
    return redirect(url_for('usuario.listar'))

@usuario_bp.route('/usuarios/<int:id>/excluir', methods=['POST'])
def excluir(id):
    result = service.excluir_usuario(id)
    flash(result.message, 'success' if result.success else 'error')
    return redirect(url_for('usuario.listar'))
