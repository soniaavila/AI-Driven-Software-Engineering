# Prompt solicitado na atividade acadêmica: criar a função validar_mudanca_status
# para controlar o avanço sequencial das demandas de TI entre suas etapas.


def validar_mudanca_status(status_atual, novo_status):
    """Valida se uma demanda pode avançar para a próxima etapa.

    Parâmetros:
        status_atual: etapa em que a demanda está atualmente.
        novo_status: etapa para a qual a demanda deseja mudar.

    Retorna:
        True quando o novo status é exatamente a próxima etapa;
        False quando a mudança é inválida ou algum status não existe.
    """

    # A tupla organiza as etapas na ordem do fluxo de desenvolvimento.
    # Cada posição representa uma etapa, começando pelo índice zero.
    etapas = (
        "Backlog",
        "Discovery",
        "Planejamento",
        "Desenvolvimento",
        "Code Review",
        "Testes",
        "Homologação",
        "Pronto para publicar",
        "Deploy",
    )

    # O operador "in" verifica se os dois status existem na sequência.
    # Se qualquer um deles não existir, a mudança é considerada inválida.
    if status_atual not in etapas or novo_status not in etapas:
        return False

    # O método index encontra a posição do status atual na sequência.
    indice_atual = etapas.index(status_atual)

    # O mesmo método encontra a posição do novo status na sequência.
    indice_novo = etapas.index(novo_status)

    # A mudança só é permitida quando o novo índice é exatamente o próximo
    # índice após o atual. Isso impede pular etapas e retornar ao passado.
    return indice_novo == indice_atual + 1