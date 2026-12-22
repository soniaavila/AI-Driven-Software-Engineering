import sqlite3

import pytest

import database


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_sprint_operacoes.db"
    database.inicializar_banco(db_path)
    return db_path


def avancar_para_deploy(demanda_id, db_path):
    status_atual = "Backlog"
    for novo_status in (
        "Discovery",
        "Planejamento",
        "Desenvolvimento",
        "Code Review",
        "Testes",
        "Homologação",
        "Pronto para publicar",
        "Deploy",
    ):
        assert database.atualizar_status(
            demanda_id,
            status_atual,
            novo_status,
            db_path,
        )
        status_atual = novo_status


def test_inicio_inclui_demandas_pendentes_e_exclui_deploy(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    pendente = database.criar_demanda(
        "Pendente",
        "Deve entrar",
        "Backlog",
        db_path,
    )
    concluida = database.criar_demanda(
        "Concluída",
        "Não deve entrar",
        "Deploy",
        db_path,
    )

    sprint = database.iniciar_sprint("2026-12-21", db_path)

    assert sprint["scope_inicial"] == 1
    associacoes = database.listar_demandas_sprint(sprint["id"], db_path)
    assert [item["demanda_id"] for item in associacoes] == [pendente["id"]]
    assert associacoes[0]["tipo_inclusao"] == "inicial"
    assert associacoes[0]["status_inicio"] == "Backlog"
    assert concluida["id"] not in [
        item["demanda_id"] for item in associacoes
    ]


def test_inicio_em_fim_de_semana_ajusta_para_segunda(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    sprint = database.iniciar_sprint("2026-12-26", db_path)

    assert sprint["data_inicio"] == "2026-12-28"
    assert sprint["data_fim_prevista"] == "2027-01-08"


def test_segunda_sprint_ativa_e_bloqueada(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.iniciar_sprint("2026-12-21", db_path)

    with pytest.raises(database.SprintOperationError):
        database.iniciar_sprint("2026-12-28", db_path)


def test_inclusao_manual_valida_nao_altera_scope(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)
    demanda = database.criar_demanda(
        "Manual",
        "Incluída depois",
        "Discovery",
        db_path,
    )

    assert database.incluir_demanda_na_sprint(demanda["id"], db_path)

    associacao = database.listar_demandas_sprint(
        sprint["id"],
        db_path,
    )[0]
    assert associacao["tipo_inclusao"] == "manual"
    assert associacao["status_inicio"] == "Discovery"
    assert database.obter_sprint_ativa(db_path)["scope_inicial"] == 0


def test_inclusao_duplicada_e_bloqueada(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)
    demanda = database.criar_demanda(
        "Duplicada",
        "Não pode repetir",
        "Backlog",
        db_path,
    )
    database.incluir_demanda_na_sprint(demanda["id"], db_path)

    with pytest.raises(database.SprintOperationError):
        database.incluir_demanda_na_sprint(demanda["id"], db_path)

    assert len(database.listar_demandas_sprint(sprint["id"], db_path)) == 1


def test_inclusao_de_demanda_em_deploy_e_bloqueada(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.iniciar_sprint("2026-12-21", db_path)
    demanda = database.criar_demanda(
        "Concluída",
        "Não pode entrar",
        "Deploy",
        db_path,
    )

    with pytest.raises(database.SprintOperationError):
        database.incluir_demanda_na_sprint(demanda["id"], db_path)


def test_finalizacao_registra_resumo_e_preserva_pendentes(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    concluida = database.criar_demanda(
        "Concluída",
        "Vai chegar ao Deploy",
        "Backlog",
        db_path,
    )
    pendente = database.criar_demanda(
        "Pendente",
        "Continua no quadro",
        "Backlog",
        db_path,
    )
    sprint = database.iniciar_sprint("2026-12-21", db_path)
    avancar_para_deploy(concluida["id"], db_path)

    resultado = database.finalizar_sprint(
        "2026-12-22 10:00:00",
        db_path,
    )

    assert resultado["concluidas"] == 1
    assert resultado["pendentes"] == 1
    assert database.obter_sprint_ativa(db_path) is None
    assert database.listar_sprints_encerradas(db_path)[0]["id"] == (
        sprint["id"]
    )
    assert database.listar_demandas(db_path) == [
        {
            "id": concluida["id"],
            "titulo": "Concluída",
            "descricao": "Vai chegar ao Deploy",
            "status": "Deploy",
        },
        {
            "id": pendente["id"],
            "titulo": "Pendente",
            "descricao": "Continua no quadro",
            "status": "Backlog",
        },
    ]
    associacoes = database.listar_demandas_sprint(sprint["id"], db_path)
    assert associacoes[0]["concluida_na_sprint"] == 1
    assert associacoes[1]["concluida_na_sprint"] == 0


def test_finalizacao_persiste_burndown(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.criar_demanda(
        "Demanda",
        "Escopo",
        "Backlog",
        db_path,
    )
    sprint = database.iniciar_sprint("2026-12-21", db_path)

    database.finalizar_sprint("2026-12-22 10:00:00", db_path)

    pontos = database.obter_burndown_sprint(sprint["id"], db_path)
    assert [ponto["dia"] for ponto in pontos] == [0, 1, 2]
    assert pontos[0]["trabalho_restante"] == 1
    assert pontos[0]["trabalho_ideal"] == 1
    assert pontos[2]["trabalho_ideal"] == 0.8


def test_encerramento_antecipado_nao_inventa_dias_futuros(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.criar_demanda(
        "Demanda",
        "Escopo",
        "Backlog",
        db_path,
    )
    sprint = database.iniciar_sprint("2026-12-21", db_path)

    database.finalizar_sprint("2026-12-22 10:00:00", db_path)

    pontos = database.obter_burndown_sprint(sprint["id"], db_path)
    assert max(ponto["dia"] for ponto in pontos) == 2
    assert len(pontos) == 3


def test_falha_ao_persistir_burndown_reverte_finalizacao(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.criar_demanda(
        "Demanda",
        "Escopo",
        "Backlog",
        db_path,
    )
    sprint = database.iniciar_sprint("2026-12-21", db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER falhar_burndown
            BEFORE INSERT ON sprint_burndown_dias
            BEGIN
                SELECT RAISE(ABORT, 'falha intencional');
            END
            """
        )

    with pytest.raises(database.DatabaseError):
        database.finalizar_sprint("2026-12-22 10:00:00", db_path)

    assert database.obter_sprint_ativa(db_path)["id"] == sprint["id"]
    associacoes = database.listar_demandas_sprint(sprint["id"], db_path)
    assert all(item["status_encerramento"] is None for item in associacoes)
    assert all(
        item["concluida_na_sprint"] is None for item in associacoes
    )
    assert database.obter_burndown_sprint(sprint["id"], db_path) == []
