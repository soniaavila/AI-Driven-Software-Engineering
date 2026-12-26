import pytest

from regras import validar_mudanca_status


ETAPAS = (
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

# Todas as oito mudanças consecutivas permitidas pelo fluxo.
TRANSICOES_VALIDAS = tuple(zip(ETAPAS, ETAPAS[1:]))

# Pares que avançam mais de uma etapa, incluindo a tentativa de pular duas
# ou mais etapas.
TRANSICOES_COM_PULOS = tuple(
    (ETAPAS[indice_atual], ETAPAS[indice_novo])
    for indice_atual in range(len(ETAPAS))
    for indice_novo in range(indice_atual + 2, len(ETAPAS))
)

# Retornos para etapas anteriores, excluindo Deploy porque esse cenário será
# coberto por um teste específico.
RETORNOS_INVALIDOS = tuple(
    (ETAPAS[indice_atual], ETAPAS[indice_novo])
    for indice_atual in range(1, len(ETAPAS) - 1)
    for indice_novo in range(indice_atual)
)

# Permanência em cada uma das nove etapas do fluxo.
PERMANENCIAS_INVALIDAS = tuple(
    (etapa, etapa)
    for etapa in ETAPAS
)

# Todas as tentativas de avançar a partir da última etapa.
AVANCOS_A_PARTIR_DE_DEPLOY = tuple(
    ("Deploy", etapa)
    for etapa in ETAPAS[:-1]
)


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    TRANSICOES_VALIDAS,
)
def test_todas_as_transicoes_validas(status_atual, novo_status):
    # Cada par representa uma passagem para a etapa imediatamente seguinte.
    assert validar_mudanca_status(status_atual, novo_status) is True


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    TRANSICOES_COM_PULOS,
)
def test_mudancas_que_pulam_etapas_sao_invalidas(status_atual, novo_status):
    # O fluxo deve rejeitar qualquer avanço que não seja para a etapa seguinte.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    RETORNOS_INVALIDOS,
)
def test_retornos_para_etapas_anteriores_sao_invalidos(
    status_atual,
    novo_status,
):
    # A função deve rejeitar o retorno para qualquer etapa anterior.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    PERMANENCIAS_INVALIDAS,
)
def test_permanencia_no_mesmo_status_e_invalida(status_atual, novo_status):
    # Permanecer em uma etapa não é uma mudança de status válida.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("Status inexistente", "Discovery"),
        ("Backlog", "Status inexistente"),
    ],
)
def test_status_inexistentes_sao_invalidos(status_atual, novo_status):
    # O status atual ou o novo status deve pertencer exatamente ao fluxo.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    "entrada_invalida",
    [None, 123, ["Backlog"], ""],
)
def test_status_atual_com_valor_invalido(entrada_invalida):
    # None, números, listas e strings vazias não são status válidos.
    assert validar_mudanca_status(entrada_invalida, "Discovery") is False


@pytest.mark.parametrize(
    "entrada_invalida",
    [None, 123, ["Discovery"], ""],
)
def test_novo_status_com_valor_invalido(entrada_invalida):
    # Cada tipo inválido também deve ser rejeitado no novo status.
    assert validar_mudanca_status("Backlog", entrada_invalida) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    AVANCOS_A_PARTIR_DE_DEPLOY,
)
def test_avancar_a_partir_de_deploy_e_invalido(status_atual, novo_status):
    # Deploy é a última etapa e não possui etapa seguinte.
    assert validar_mudanca_status(status_atual, novo_status) is False
