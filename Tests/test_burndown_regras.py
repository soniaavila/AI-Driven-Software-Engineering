from datetime import date

import pytest

from regras import (
    calcular_linha_ideal_burndown,
    calcular_linha_real_burndown,
    gerar_dias_uteis_sprint,
)


def test_gera_dez_dias_uteis():
    dias = gerar_dias_uteis_sprint("2026-12-21")

    assert len(dias) == 10
    assert dias[0] == date(2026, 12, 21)
    assert dias[-1] == date(2027, 1, 1)
    assert all(dia.weekday() < 5 for dia in dias)


@pytest.mark.parametrize(
    ("data_inicial", "primeiro_dia"),
    [
        ("2026-12-26", date(2026, 12, 28)),
        ("2026-12-27", date(2026, 12, 28)),
    ],
)
def test_inicio_no_fim_de_semana_avanca_para_segunda(data_inicial, primeiro_dia):
    assert gerar_dias_uteis_sprint(data_inicial)[0] == primeiro_dia


def test_dia_1_e_dia_10_correspondem_ao_primeiro_e_decimo_dia_util():
    dias = gerar_dias_uteis_sprint(date(2026, 12, 21))

    assert dias[0] == date(2026, 12, 21)
    assert dias[9] == date(2027, 1, 1)


def test_linha_ideal_tem_11_pontos_do_dia_zero_ao_dia_dez():
    pontos = calcular_linha_ideal_burndown(10)

    assert [ponto["dia"] for ponto in pontos] == list(range(11))
    assert [ponto["trabalho_ideal"] for ponto in pontos] == [
        10,
        9,
        8,
        7,
        6,
        5,
        4,
        3,
        2,
        1,
        0,
    ]


def test_linha_ideal_com_escopo_zero():
    pontos = calcular_linha_ideal_burndown(0)

    assert len(pontos) == 11
    assert all(ponto["trabalho_ideal"] == 0 for ponto in pontos)


def test_linha_ideal_reduz_proporcionalmente_sem_arredondamento():
    pontos = calcular_linha_ideal_burndown(7)

    assert [ponto["trabalho_ideal"] for ponto in pontos] == pytest.approx(
        [7, 6.3, 5.6, 4.9, 4.2, 3.5, 2.8, 2.1, 1.4, 0.7, 0]
    )


def test_transicao_real_para_deploy_remove_demanda():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 10:00:00",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert [ponto["trabalho_restante"] for ponto in pontos[:3]] == [1, 1, 0]


def test_devolucao_testes_para_desenvolvimento_continua_contando():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Testes",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Desenvolvimento",
            "criado_em": "2026-12-21 10:00:00",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert all(ponto["trabalho_restante"] == 1 for ponto in pontos)


def test_inclusao_manual_antes_do_inicio_conta_no_dia_zero():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-20 10:00:00",
            "tipo_inclusao": "manual",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert pontos[0]["trabalho_restante"] == 1


@pytest.mark.parametrize(
    ("incluido_em", "indice_ponto"),
    [
        ("2026-12-21 10:00:00", 1),
        ("2026-12-23 10:00:00", 3),
        ("2026-12-22 00:00:00", 2),
    ],
)
def test_inclusao_manual_comeca_a_contar_a_partir_da_inclusao(
    incluido_em,
    indice_ponto,
):
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": incluido_em,
            "tipo_inclusao": "manual",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert pontos[indice_ponto]["trabalho_restante"] == 1
    assert pontos[indice_ponto - 1]["trabalho_restante"] == 0


def test_inclusao_manual_apos_o_horario_do_ponto_nao_conta():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-22 00:00:00",
            "tipo_inclusao": "manual",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert pontos[1]["trabalho_restante"] == 0
    assert pontos[2]["trabalho_restante"] == 1


def test_eventos_posteriores_ao_dia_analisado_nao_sao_aplicados():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-25 10:00:00",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert pontos[2]["trabalho_restante"] == 1
    assert pontos[5]["trabalho_restante"] == 0


def test_sem_historico_nao_cria_eventos_ficticios():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Desenvolvimento",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert len(pontos) == 11
    assert all(ponto["trabalho_restante"] == 1 for ponto in pontos)


def test_dia_zero_contabiliza_inclusao_inicial_com_horario_posterior():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 10:00:00",
            "tipo_inclusao": "inicial",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert pontos[0]["trabalho_restante"] == 1


def test_dia_zero_nao_contabiliza_inclusao_manual_apos_inicio():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 10:00:00",
            "tipo_inclusao": "manual",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        [],
    )

    assert pontos[0]["trabalho_restante"] == 0


def test_dois_eventos_sucessivos_sao_aplicados_em_ordem():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 10:00:00",
        },
        {
            "demanda_id": 1,
            "status_destino": "Desenvolvimento",
            "criado_em": "2026-12-23 10:00:00",
        },
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert [ponto["trabalho_restante"] for ponto in pontos[:4]] == [1, 1, 0, 1]


def test_eventos_mesmo_horario_respeitam_ordem_recebida():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 10:00:00",
        },
        {
            "demanda_id": 1,
            "status_destino": "Desenvolvimento",
            "criado_em": "2026-12-22 10:00:00",
        },
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert pontos[2]["trabalho_restante"] == 1


def test_eventos_sao_ordenados_cronologicamente():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Desenvolvimento",
            "criado_em": "2026-12-23 10:00:00",
        },
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 10:00:00",
        },
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert [ponto["trabalho_restante"] for ponto in pontos[:4]] == [1, 1, 0, 1]


def test_evento_anterior_a_inclusao_manual_e_ignorado():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-23 10:00:00",
            "tipo_inclusao": "manual",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 10:00:00",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert pontos[3]["trabalho_restante"] == 1


def test_evento_posterior_ao_fim_do_dia_nao_e_aplicado():
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": "2026-12-21 00:00:00",
            "tipo_inclusao": "inicial",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": "2026-12-22 00:00:00",
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert pontos[1]["trabalho_restante"] == 1
    assert pontos[2]["trabalho_restante"] == 0


@pytest.mark.parametrize(
    ("data_inicial", "data_aware"),
    [
        ("2026-12-21 10:00:00", "2026-12-21T10:00:00+00:00"),
        ("2026-12-21 10:00:00", "2026-12-21T12:00:00+02:00"),
    ],
)
def test_datas_aware_e_naive_sao_comparadas_sem_type_error(
    data_inicial,
    data_aware,
):
    demandas = [
        {
            "demanda_id": 1,
            "status_inicio": "Backlog",
            "incluido_em": data_inicial,
            "tipo_inclusao": "manual",
        }
    ]
    eventos = [
        {
            "demanda_id": 1,
            "status_destino": "Deploy",
            "criado_em": data_aware,
        }
    ]

    pontos = calcular_linha_real_burndown(
        "2026-12-21",
        demandas,
        eventos,
    )

    assert pontos[1]["trabalho_restante"] == 0
