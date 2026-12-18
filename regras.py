"""Regras de validação do fluxo de demandas do Conecta."""


def validar_mudanca_status(status_atual, novo_status):
    """Valida se uma demanda pode avançar para a próxima etapa.

    Parâmetros:
        status_atual: etapa em que a demanda está atualmente.
        novo_status: etapa para a qual a demanda deseja mudar.

    Retorna:
        True quando o novo status é exatamente a próxima etapa;
        False quando a mudança é inválida ou algum status não existe.
    """

    # A posição de cada etapa define a ordem permitida do fluxo.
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

    if status_atual not in etapas or novo_status not in etapas:
        return False

    indice_atual = etapas.index(status_atual)
    indice_novo = etapas.index(novo_status)

    # Apenas a etapa imediatamente seguinte é aceita, impedindo pular etapas
    # ou retornar para uma etapa anterior.
    return indice_novo == indice_atual + 1


def validar_devolucao_testes(status_atual, novo_status):
    """Valida a exceção de devolução de Testes para Desenvolvimento.

    Parâmetros:
        status_atual: etapa em que a demanda está atualmente.
        novo_status: etapa para a qual a demanda deseja retornar.

    Retorna:
        ``True`` somente quando a transição é exatamente
        ``Testes`` → ``Desenvolvimento``; caso contrário, ``False``.

    Essa regra não altera o fluxo normal, que continua avançando uma etapa
    por vez.
    """
    return status_atual == "Testes" and novo_status == "Desenvolvimento"


def validar_dados_bug(titulo, descricao):
    """Valida os dados obrigatórios usados para registrar um bug.

    Parâmetros:
        titulo: título informado para o bug.
        descricao: descrição detalhada do problema encontrado.

    Retorna:
        ``True`` quando ambos os valores são textos não vazios após remover
        espaços das extremidades; caso contrário, ``False``.
    """
    if not isinstance(titulo, str) or not isinstance(descricao, str):
        return False

    return bool(titulo.strip()) and bool(descricao.strip())