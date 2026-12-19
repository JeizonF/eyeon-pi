#uso de ia em todo o seed por se algo mais facil

from datetime import date, timedelta
from database import nova_sessao, criar_banco
from models.entidades import Usuario, Avaliacao

def popular_banco():
    
    usuarios = [
        Usuario(nome="Ana Beatriz Lima", idade=28, condicao="voluntária sem deficiência"),
        Usuario(nome="Carlos Eduardo Rocha", idade=45, condicao="esclerose lateral amiotrófica (simulado)"),
        Usuario(nome="Mariana Souza", idade=34, condicao="paraplegia (simulado)"),
        Usuario(nome="Pedro Henrique Alves", idade=22, condicao="voluntário sem deficiência"),
    ]

    # (usuário, dias atrás, tipo, tentativas, acertos, observações, sugestão de melhoria)
    avaliacoes = [
        ("Ana Beatriz Lima", 14, "piscada", 50, 48, "Quase sem erros.", "Manter limiar atual."),
        ("Ana Beatriz Lima", 14, "esquerda", 40, 35, "Confundiu com normal algumas vezes.", "Aumentar janela de amostras."),
        ("Ana Beatriz Lima", 13, "cima", 40, 28, "Ruído de piscada natural.", "Filtrar piscadas naturais antes do SVM."),
        ("Carlos Eduardo Rocha", 10, "piscada", 50, 44, "Fadiga após 30 tentativas.", "Sessões mais curtas."),
        ("Carlos Eduardo Rocha", 10, "baixo", 30, 19, "Sinal fraco em movimento vertical.", "Reposicionar eletrodos e recalibrar."),
        ("Carlos Eduardo Rocha", 9, "normal", 20, 15, "Erros no tempo entre piscadas.", "Ajustar tempo limite do código normal."),
        ("Mariana Souza", 7, "direita", 40, 34, "Bom desempenho.", "Coletar mais dados de treino."),
        ("Mariana Souza", 7, "cima", 40, 26, "Confundiu com baixo.", "Incluir mais amostras de treino para cima/baixo."),
        ("Mariana Souza", 6, "esquerda", 40, 36, "", "Nenhuma."),
        ("Pedro Henrique Alves", 4, "piscada", 60, 59, "Excelente.", "Nenhuma."),
        ("Pedro Henrique Alves", 3, "baixo", 40, 27, "Deriva do sinal ao longo do teste.", "Normalizar o sinal por sessão."),
        ("Pedro Henrique Alves", 2, "normal", 25, 21, "Algumas letras repetidas.", "Adicionar confirmação visual no OLED."),
    ]

    with nova_sessao() as session:

        if session.query(Usuario).count() == 0:
            session.add_all(usuarios)
            session.flush()

        if session.query(Avaliacao).count() == 0:
            por_nome = {u.nome: u for u in session.query(Usuario).all()}
            for nome, dias, tipo, total, acertos, obs, sugestao in avaliacoes:
                avaliacao = Avaliacao(
                    data_teste = date.today() - timedelta(days=dias),
                    tipo_teste = tipo,
                    total_tentativas = total,
                    acertos = acertos,
                    observacoes = obs,
                    sugestao_melhoria = sugestao,
                    usuario = por_nome[nome]
                )
                session.add(avaliacao)

        session.commit()

if __name__ == "__main__":
    criar_banco()
    popular_banco()
