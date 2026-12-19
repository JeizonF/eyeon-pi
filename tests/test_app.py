#uso de ia em todo o teste

from datetime import date
from sqlalchemy import select, func
from database import nova_sessao
from models.entidades import Usuario, Avaliacao


def contar(entidade):
    with nova_sessao() as session:
        return session.scalar(select(func.count(entidade.id)))


def cadastrar_usuario(client, nome="Ana Teste", idade="30", condicao="voluntária"):
    return client.post("/usuarios/novo", data={"nome": nome, "idade": idade, "condicao": condicao},
                       follow_redirects=True)


def dados_avaliacao(usuario_id, **extra):
    dados = {"usuario_id": str(usuario_id), "data_teste": date.today().isoformat(), "tipo_teste": "piscada",
             "total_tentativas": "20", "acertos": "18", "observacoes": "", "sugestao_melhoria": ""}
    dados.update(extra)
    return dados


def test_t1_cadastro_valido_de_usuario(client):
    resposta = cadastrar_usuario(client)
    assert "Usuário cadastrado com sucesso." in resposta.get_data(as_text=True)
    assert contar(Usuario) == 1


def test_t2_nome_somente_espacos_e_rejeitado(client):
    resposta = cadastrar_usuario(client, nome="    ")
    assert "O nome é obrigatório" in resposta.get_data(as_text=True)
    assert contar(Usuario) == 0


def test_t3_idade_com_formato_invalido_e_rejeitada(client):
    resposta = cadastrar_usuario(client, idade="abc")
    assert "deve ser um número inteiro" in resposta.get_data(as_text=True)
    assert contar(Usuario) == 0


def test_t4_acertos_maior_que_tentativas_e_rejeitado(client):
    cadastrar_usuario(client)
    resposta = client.post("/avaliacoes/nova", data=dados_avaliacao(1, total_tentativas="10", acertos="15"),
                           follow_redirects=True)
    assert "acertos não pode ser maior" in resposta.get_data(as_text=True)
    assert contar(Avaliacao) == 0


def test_t5_avaliacao_valida_exibe_nome_do_usuario(client):
    cadastrar_usuario(client, nome="Maria Exemplo")
    client.post("/avaliacoes/nova", data=dados_avaliacao(1), follow_redirects=True)
    html = client.get("/avaliacoes").get_data(as_text=True)
    assert "Maria Exemplo" in html and "90.0%" in html


def test_t6_filtro_com_e_sem_correspondencia(client):
    cadastrar_usuario(client)
    client.post("/avaliacoes/nova", data=dados_avaliacao(1, tipo_teste="cima"))
    com = client.get("/avaliacoes?tipo=cima").get_data(as_text=True)
    sem = client.get("/avaliacoes?tipo=morse").get_data(as_text=True)
    assert "Ana Teste" in com
    assert "Nenhuma avaliação encontrada" in sem


def test_t7_nao_exclui_usuario_com_avaliacoes(client):
    cadastrar_usuario(client)
    client.post("/avaliacoes/nova", data=dados_avaliacao(1))
    resposta = client.post("/usuarios/1/excluir", follow_redirects=True)
    assert "Não é possível excluir" in resposta.get_data(as_text=True)
    assert contar(Usuario) == 1


def test_t8_editar_avaliacao(client):
    cadastrar_usuario(client)
    client.post("/avaliacoes/nova", data=dados_avaliacao(1))
    client.post("/avaliacoes/1/editar", data=dados_avaliacao(1, acertos="10", total_tentativas="20"))
    with nova_sessao() as session:
        assert session.get(Avaliacao, 1).acertos == 10


def test_t9_excluir_avaliacao(client):
    cadastrar_usuario(client)
    client.post("/avaliacoes/nova", data=dados_avaliacao(1))
    client.post("/avaliacoes/1/excluir")
    assert contar(Avaliacao) == 0
