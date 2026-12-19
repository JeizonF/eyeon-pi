from sqlalchemy import select, func
from sqlalchemy.exc import IntegrityError
from database import nova_sessao
from models.entidades import Usuario, Avaliacao
from services.result import Result

def listar_usuarios():
    with nova_sessao() as session:
        statement = select(Usuario).order_by(Usuario.nome)
        return list(session.scalars(statement).all())

def criar_usuario(nome, idade, condicao):
    try:
        with nova_sessao() as session:
            usuario = Usuario(nome = nome, idade = idade, condicao = condicao)
            session.add(usuario)
            session.commit()
            session.refresh(usuario)
    except IntegrityError:
        return Result(False, "Ocorreu um erro, tente novamente")

    return Result(True, "Usuário cadastrado com sucesso.", usuario)

def excluir_usuario(id):
    with nova_sessao() as session:
        usuario = session.get(Usuario, id)

        if usuario is None:
            return Result(False, "Usuário não encontrado.")

        statement = select(func.count(Avaliacao.id)).where(Avaliacao.usuario_id == id)
        if session.scalar(statement) > 0:
            return Result(False, "Não é possível excluir um usuário que possui avaliações.")

        session.delete(usuario)
        session.commit()

    return Result(True, "Usuário excluído.")
