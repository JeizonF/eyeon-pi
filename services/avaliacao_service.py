from sqlalchemy import select
from sqlalchemy.orm import joinedload
from sqlalchemy.exc import IntegrityError
from database import nova_sessao
from models.entidades import Usuario, Avaliacao
from services.result import Result

def listar_avaliacoes(usuario_id = None, tipo = None):
    with nova_sessao() as session:
        statement = select(Avaliacao).options(joinedload(Avaliacao.usuario))

        if usuario_id is not None:
            statement = statement.where(Avaliacao.usuario_id == usuario_id)
        if tipo:
            statement = statement.where(Avaliacao.tipo_teste == tipo)

        statement = statement.order_by(Avaliacao.data_teste.desc(), Avaliacao.id.desc())
        return list(session.scalars(statement).all())

def buscar_avaliacao_por_id(id):
    with nova_sessao() as session:
        return session.get(Avaliacao, id)

def criar_avaliacao(dados):
    try:
        with nova_sessao() as session:
            if session.get(Usuario, dados['usuario_id']) is None:
                return Result(False, "O usuário selecionado não existe.")

            avaliacao = Avaliacao(**dados)
            session.add(avaliacao)
            session.commit()
            session.refresh(avaliacao)
    except IntegrityError:
        return Result(False, "Ocorreu um erro, tente novamente")

    return Result(True, "Avaliação salva com sucesso.", avaliacao)

def atualizar_avaliacao(id, dados):
    try:
        with nova_sessao() as session:
            avaliacao = session.get(Avaliacao, id)

            if avaliacao is None:
                return Result(False, "Avaliação não encontrada.")
            if session.get(Usuario, dados['usuario_id']) is None:
                return Result(False, "O usuário selecionado não existe.")

            for campo, valor in dados.items():
                setattr(avaliacao, campo, valor)

            session.commit()
            session.refresh(avaliacao)
    except IntegrityError:
        return Result(False, "Ocorreu um erro, tente novamente")

    return Result(True, "Avaliação salva com sucesso.", avaliacao)

def excluir_avaliacao(id):
    with nova_sessao() as session:
        avaliacao = session.get(Avaliacao, id)

        if avaliacao is None:
            return Result(False, "Avaliação não encontrada.")

        session.delete(avaliacao)
        session.commit()

    return Result(True, "Avaliação excluída.")
