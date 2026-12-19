from datetime import date
from blueprints.avaliacao import avaliacao_bp
from flask import request, redirect, url_for, flash, render_template
from services import avaliacao_service as service, usuario_service
from services.validacao import validar_avaliacao, TIPOS_TESTE

#uso de ia
def renderizar_form(titulo, form, acao):
    return render_template('avaliacao_form.html', titulo=titulo, form=form, acao=acao,
                           usuarios=usuario_service.listar_usuarios(), tipos=TIPOS_TESTE)

@avaliacao_bp.route('/avaliacoes', methods=['GET'])
def listar():
    usuario_id = request.args.get('usuario_id', '').strip()
    tipo = request.args.get('tipo', '').strip()

    avaliacoes = service.listar_avaliacoes(
        usuario_id=int(usuario_id) if usuario_id.isdigit() else None,
        tipo=tipo if tipo in TIPOS_TESTE else None
    )
    return render_template('avaliacoes.html', avaliacoes=avaliacoes,
                           usuarios=usuario_service.listar_usuarios(), tipos=TIPOS_TESTE,
                           filtro={'usuario_id': usuario_id, 'tipo': tipo})

@avaliacao_bp.route('/avaliacoes/nova', methods=['GET', 'POST'])
def nova():
    acao = url_for('avaliacao.nova')

    if request.method == 'GET':
        return renderizar_form('Nova avaliação', {'data_teste': date.today().isoformat()}, acao)

    form = request.form.to_dict()
    dados, erros = validar_avaliacao(form)

    if erros:
        for erro in erros:
            flash(erro, 'error')
        return renderizar_form('Nova avaliação', form, acao)

    result = service.criar_avaliacao(dados)

    if not result.success:
        flash(result.message, 'error')
        return renderizar_form('Nova avaliação', form, acao)

    flash(result.message, 'success')
    return redirect(url_for('avaliacao.listar'))

@avaliacao_bp.route('/avaliacoes/<int:id>/editar', methods=['GET', 'POST'])
def editar(id):
    avaliacao = service.buscar_avaliacao_por_id(id)

    if avaliacao is None:
        flash('Avaliação não encontrada.', 'error')
        return redirect(url_for('avaliacao.listar'))

    acao = url_for('avaliacao.editar', id=id)

    if request.method == 'GET':
        form = {
            'usuario_id': str(avaliacao.usuario_id),
            'data_teste': avaliacao.data_teste.isoformat(),
            'tipo_teste': avaliacao.tipo_teste,
            'total_tentativas': str(avaliacao.total_tentativas),
            'acertos': str(avaliacao.acertos),
            'observacoes': avaliacao.observacoes,
            'sugestao_melhoria': avaliacao.sugestao_melhoria,
        }
        return renderizar_form('Editar avaliação', form, acao)

    form = request.form.to_dict()
    dados, erros = validar_avaliacao(form)

    if erros:
        for erro in erros:
            flash(erro, 'error')
        return renderizar_form('Editar avaliação', form, acao)

    result = service.atualizar_avaliacao(id, dados)

    if not result.success:
        flash(result.message, 'error')
        return renderizar_form('Editar avaliação', form, acao)

    flash(result.message, 'success')
    return redirect(url_for('avaliacao.listar'))

@avaliacao_bp.route('/avaliacoes/<int:id>/excluir', methods=['POST'])
def excluir(id):
    result = service.excluir_avaliacao(id)
    flash(result.message, 'success' if result.success else 'error')
    return redirect(url_for('avaliacao.listar'))
