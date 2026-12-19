from datetime import date, datetime

TIPOS_TESTE = ["piscada", "esquerda", "direita", "cima", "baixo", "normal"]

CONDICOES = ["Voluntário sem deficiência", "ELA", "Paraplegia", "Tetraplegia", "Locked-in", "Outra"]

def calcular_assertividade(acertos, total):

    if not total or total <= 0:
        return 0.0
    return round(acertos / total * 100, 1)

def converter_inteiro(valor, campo):
    texto = (valor or "").strip()
    if not texto:
        return None, f"{campo} é obrigatório."
    try:
        return int(texto), None
    except ValueError:
        return None, f"{campo} deve ser um número inteiro (recebido: '{texto}')."

def validar_usuario(form):

    erros = []
    nome = (form.get("nome") or "").strip()
    condicao = (form.get("condicao") or "").strip()
    if not nome:
        erros.append("O nome é obrigatório e não pode conter apenas espaços.")
    if condicao not in CONDICOES:
        erros.append("Selecione uma condição.")
    idade, erro = converter_inteiro(form.get("idade"), "A idade")
    if erro:
        erros.append(erro)
    elif not 0 <= idade <= 120:
        erros.append("A idade deve estar entre 0 e 120 anos.")
    return {"nome": nome, "idade": idade, "condicao": condicao}, erros

def validar_avaliacao(form):
    
    erros = []
    usuario_id, erro = converter_inteiro(form.get("usuario_id"), "O usuário")
    if erro:
        erros.append("Selecione um usuário.")

    tipo = (form.get("tipo_teste") or "").strip()
    if tipo not in TIPOS_TESTE:
        erros.append("Selecione um tipo de teste válido.")

    data_teste = None
    texto_data = (form.get("data_teste") or "").strip()
    if not texto_data:
        erros.append("A data do teste é obrigatória.")
    else:
        try:
            data_teste = datetime.strptime(texto_data, "%Y-%m-%d").date()
            if data_teste > date.today():
                erros.append("A data do teste não pode estar no futuro.")
        except ValueError:
            erros.append("Data inválida. Use o formato AAAA-MM-DD.")

    total, erro_total = converter_inteiro(form.get("total_tentativas"), "O total de tentativas")
    acertos, erro_acertos = converter_inteiro(form.get("acertos"), "O número de acertos")
    if erro_total:
        erros.append(erro_total)
    elif total <= 0:
        erros.append("O total de tentativas deve ser maior que zero.")
    if erro_acertos:
        erros.append(erro_acertos)
    elif acertos < 0:
        erros.append("O número de acertos não pode ser negativo.")
    if not erro_total and not erro_acertos and total > 0 and acertos > total:
        erros.append("Regra de negócio: acertos não pode ser maior que o total de tentativas.")

    dados = {
        "usuario_id": usuario_id,
        "data_teste": data_teste,
        "tipo_teste": tipo,
        "total_tentativas": total,
        "acertos": acertos,
        "observacoes": (form.get("observacoes") or "").strip(),
        "sugestao_melhoria": (form.get("sugestao_melhoria") or "").strip(),
    }
    return dados, erros
