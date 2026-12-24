# Gerado com apoio do GitHub Copilot.
# Objetivo: validar a função calcular_linha_ideal_burndown(),
# incluindo fórmula, pontos do Burndown e entradas inválidas.

from decimal import Decimal

import pytest

from regras import calcular_linha_ideal_burndown


def test_linha_ideal_com_escopo_zero():
    pontos = calcular_linha_ideal_burndown(0)

    assert isinstance(pontos, list)
    assert len(pontos) == 11
    assert [ponto["dia"] for ponto in pontos] == list(range(11))
    assert [ponto["trabalho_ideal"] for ponto in pontos] == [0] * 11


@pytest.mark.parametrize(
    ("scope_inicial", "resultado_esperado"),
    [
        (
            1,
            [1, 0.9, 0.8, 0.7, 0.6, 0.5, 0.4, 0.3, 0.2, 0.1, 0],
        ),
        (
            5,
            [5, 4.5, 4, 3.5, 3, 2.5, 2, 1.5, 1, 0.5, 0],
        ),
        (
            10,
            [10, 9, 8, 7, 6, 5, 4, 3, 2, 1, 0],
        ),
        (
            20,
            [20, 18, 16, 14, 12, 10, 8, 6, 4, 2, 0],
        ),
    ],
)
def test_linha_ideal_preserva_formula_e_resultados(
    scope_inicial,
    resultado_esperado,
):
    pontos = calcular_linha_ideal_burndown(scope_inicial)

    assert isinstance(pontos, list)
    assert len(pontos) == 11
    assert [ponto["dia"] for ponto in pontos] == list(range(11))

    assert all(
        set(ponto) == {"dia", "trabalho_ideal"}
        for ponto in pontos
    )

    trabalhos = [ponto["trabalho_ideal"] for ponto in pontos]
    assert trabalhos == pytest.approx(resultado_esperado)

    for ponto in pontos:
        dia = ponto["dia"]
        trabalho_esperado = scope_inicial * (10 - dia) / 10
        assert ponto["trabalho_ideal"] == pytest.approx(trabalho_esperado)


@pytest.mark.parametrize(
    "valor_invalido",
    [
        pytest.param(True, id="booleano-verdadeiro"),
        pytest.param(False, id="booleano-falso"),
        pytest.param(-1, id="inteiro-negativo"),
        pytest.param(-10, id="inteiro-negativo-maior"),
        pytest.param("10", id="texto"),
        pytest.param("-10", id="texto-negativo"),
        pytest.param(10.0, id="float-inteiro"),
        pytest.param(10.5, id="float-decimal"),
        pytest.param(Decimal("10"), id="decimal"),
        pytest.param(None, id="none"),
        pytest.param([], id="lista-vazia"),
        pytest.param([10], id="lista-com-conteudo"),
        pytest.param({}, id="dicionario-vazio"),
        pytest.param({"scope": 10}, id="dicionario-com-conteudo"),
    ],
)
def test_linha_ideal_rejeita_entradas_invalidas(valor_invalido):
    with pytest.raises(ValueError) as erro:
        calcular_linha_ideal_burndown(valor_invalido)

    assert str(erro.value) == (
        "O scope_inicial deve ser um inteiro não negativo."
    )
