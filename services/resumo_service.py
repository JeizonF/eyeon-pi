from sqlalchemy import select, func
from database import nova_sessao
from models.entidades import Usuario, Avaliacao
from services.validacao import calcular_assertividade

def assertividade_por_tipo():
    with nova_sessao() as session:
        statement = (
            select(
                Avaliacao.tipo_teste,
                func.count(Avaliacao.id),
                func.sum(Avaliacao.acertos),
                func.sum(Avaliacao.total_tentativas)
            )
            .group_by(Avaliacao.tipo_teste)
        )
        linhas = [
            {"tipo": tipo, "qtd": qtd, "assertividade": calcular_assertividade(acertos, total)}
            for tipo, qtd, acertos, total in session.execute(statement).all()
        ]
    return sorted(linhas, key=lambda linha: linha["assertividade"])

def avaliacoes_por_usuario():
    with nova_sessao() as session:
        statement = (
            select(Usuario.nome, func.count(Avaliacao.id))
            .outerjoin(Avaliacao, Avaliacao.usuario_id == Usuario.id)
            .group_by(Usuario.id)
            .order_by(Usuario.nome)
        )
        return session.execute(statement).all()
