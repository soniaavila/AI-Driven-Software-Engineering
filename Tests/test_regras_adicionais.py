import pytest

from regras import validar_mudanca_status


ETAPAS_OFICIAIS = (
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

TRANSICOES_VALIDAS = tuple(
    zip(ETAPAS_OFICIAIS, ETAPAS_OFICIAIS[1:])
)

CASOS_SALTOS = tuple(
    (ETAPAS_OFICIAIS[indice_atual], ETAPAS_OFICIAIS[indice_novo])
    for indice_atual in range(len(ETAPAS_OFICIAIS))
    for indice_novo in range(len(ETAPAS_OFICIAIS))
    if indice_novo > indice_atual + 1
)

CASOS_RETORNOS = tuple(
    (ETAPAS_OFICIAIS[indice_atual], ETAPAS_OFICIAIS[indice_novo])
    for indice_atual in range(len(ETAPAS_OFICIAIS))
    for indice_novo in range(len(ETAPAS_OFICIAIS))
    if indice_novo < indice_atual
)

CASOS_PERMANENCIA = tuple(
    (etapa, etapa)
    for etapa in ETAPAS_OFICIAIS
)

VALORES_INVALIDOS = (
    "Status inexistente",
    "",
    "   ",
    None,
    123,
    ["Backlog"],
)


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    TRANSICOES_VALIDAS,
)
def test_transicoes_validas_entre_etapas_oficiais(
    status_atual,
    novo_status,
):
    assert validar_mudanca_status(status_atual, novo_status) is True


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    CASOS_SALTOS,
)
def test_saltos_de_etapas_nao_sao_permitidos(
    status_atual,
    novo_status,
):
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    CASOS_RETORNOS,
)
def test_retornos_no_fluxo_normal_nao_sao_permitidos(
    status_atual,
    novo_status,
):
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    CASOS_PERMANENCIA,
)
def test_permanencia_na_mesma_etapa_nao_e_permitida(
    status_atual,
    novo_status,
):
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize("valor_invalido", VALORES_INVALIDOS)
def test_status_atual_invalido_retorna_false(valor_invalido):
    assert validar_mudanca_status(valor_invalido, "Discovery") is False


@pytest.mark.parametrize("valor_invalido", VALORES_INVALIDOS)
def test_novo_status_invalido_retorna_false(valor_invalido):
    assert validar_mudanca_status("Backlog", valor_invalido) is False


def test_devolucao_de_testes_para_desenvolvimento_nao_e_fluxo_normal():
    assert validar_mudanca_status("Testes", "Desenvolvimento") is False
