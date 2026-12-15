# PROMPT UTILIZADO NO GITHUB COPILOT:
#
# Crie testes automatizados para a função validar_mudanca_status,
# utilizando Pytest.
#
# Importe a função do arquivo regras.py.
#
# Crie testes para verificar:
# 1. Backlog para Discovery.
# 2. Desenvolvimento para Code Review.
# 3. Tentativa de pular etapas.
# 4. Tentativa de voltar para uma etapa anterior.
# 5. Permanecer no mesmo status.
# 6. Utilizar um status inexistente.
#
# Utilize assert para validar os resultados esperados.
# Inclua comentários em português explicando cada teste.
# Não altere o arquivo regras.py.

import pytest

from regras import validar_mudanca_status


def test_mudanca_valida_de_backlog_para_discovery():
    # Verifica se é permitido avançar da primeira etapa para a segunda.
    assert validar_mudanca_status("Backlog", "Discovery") is True


def test_mudanca_valida_de_desenvolvimento_para_code_review():
    # Verifica se é permitido avançar para a etapa imediatamente seguinte.
    assert validar_mudanca_status("Desenvolvimento", "Code Review") is True


def test_mudanca_invalida_pulando_etapas():
    # Verifica que Backlog não pode avançar diretamente para Testes.
    assert validar_mudanca_status("Backlog", "Testes") is False


def test_mudanca_invalida_retornando_para_etapa_anterior():
    # Verifica que uma demanda não pode voltar de Testes para Desenvolvimento.
    assert validar_mudanca_status("Testes", "Desenvolvimento") is False


def test_mudanca_invalida_permanecendo_em_backlog():
    # Verifica que permanecer no mesmo status não é uma mudança permitida.
    assert validar_mudanca_status("Backlog", "Backlog") is False


def test_mudanca_invalida_com_status_inexistente():
    # Verifica que um status fora das etapas do fluxo é rejeitado.
    assert validar_mudanca_status("Backlog", "Status inexistente") is False


@pytest.mark.parametrize("entrada_invalida", [None, 123, ["Backlog"]])
def test_status_atual_com_tipo_invalido(entrada_invalida):
    # Verifica que None, números e listas não são aceitos como status atual.
    assert validar_mudanca_status(entrada_invalida, "Discovery") is False


@pytest.mark.parametrize("entrada_invalida", [None, 123, ["Discovery"]])
def test_novo_status_com_tipo_invalido(entrada_invalida):
    # Verifica que None, números e listas não são aceitos como novo status.
    assert validar_mudanca_status("Backlog", entrada_invalida) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("Backlog", "Discovery"),
        ("Discovery", "Planejamento"),
        ("Planejamento", "Desenvolvimento"),
        ("Desenvolvimento", "Code Review"),
        ("Code Review", "Testes"),
        ("Testes", "Homologação"),
        ("Homologação", "Pronto para publicar"),
        ("Pronto para publicar", "Deploy"),
    ],
)
def test_todas_as_mudancas_validas(status_atual, novo_status):
    # Verifica todas as mudanças consecutivas do fluxo de desenvolvimento.
    assert validar_mudanca_status(status_atual, novo_status) is True


def test_status_atual_inexistente():
    # Verifica que um status atual fora das etapas do fluxo é rejeitado.
    assert validar_mudanca_status("Status inexistente", "Discovery") is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("Deploy", "Deploy"),
        ("Deploy", "Backlog"),
    ],
)
def test_limite_do_fluxo_no_deploy(status_atual, novo_status):
    # Verifica que a última etapa não permite mudança para outra etapa.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("", "Discovery"),
        ("Backlog", ""),
        ("", ""),
    ],
)
def test_strings_vazias_sao_invalidas(status_atual, novo_status):
    # Verifica que strings vazias não são aceitas em nenhum dos parâmetros.
    assert validar_mudanca_status(status_atual, novo_status) is False


@pytest.mark.parametrize(
    ("status_atual", "novo_status"),
    [
        ("backlog", "Discovery"),
        (" Backlog", "Discovery"),
        ("Backlog ", "Discovery"),
        ("Backlog", "discovery"),
        ("Backlog", " Discovery"),
        ("Backlog", "Discovery "),
    ],
)
def test_status_exigem_correspondencia_exata(status_atual, novo_status):
    # Verifica que caixa diferente ou espaços alteram o nome do status.
    assert validar_mudanca_status(status_atual, novo_status) is False