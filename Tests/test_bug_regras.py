import pytest

from regras import (
    validar_dados_bug,
    validar_devolucao_testes,
    validar_mudanca_status,
)


def test_devolucao_de_testes_para_desenvolvimento_e_valida():
    assert validar_devolucao_testes("Testes", "Desenvolvimento") is True


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("Desenvolvimento", "Testes"),
        ("Testes", "Code Review"),
        ("Testes", "Testes"),
        ("Testes", "Homologação"),
    ],
)
def test_devolucao_rejeita_transicoes_diferentes(status_atual, novo_status):
    assert validar_devolucao_testes(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("titulo", "descricao"),
    [
        ("Bug", "Descrição"),
        ("  Bug  ", "  Descrição  "),
    ],
)
def test_dados_bug_validos(titulo, descricao):
    assert validar_dados_bug(titulo, descricao) is True


@pytest.mark.parametrize(
    ("titulo", "descricao"),
    [
        ("", "Descrição"),
        ("Bug", " "),
        ("", ""),
        (None, "Descrição"),
        ("Bug", 123),
    ],
)
def test_dados_bug_invalidos(titulo, descricao):
    assert validar_dados_bug(titulo, descricao) is False


def test_fluxo_normal_continua_rejeitando_retorno_de_testes():
    assert validar_mudanca_status("Testes", "Desenvolvimento") is False
