import database


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_sprint_finalizacao_etapa5.db"
    database.inicializar_banco(db_path)
    return db_path


def test_nova_sprint_inclui_pendencias_antigas_e_novas(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    pendencia_antiga = database.criar_demanda(
        "Pendência antiga",
        "Permanece pendente",
        "Backlog",
        db_path,
    )
    concluida = database.criar_demanda(
        "Concluída",
        "Não deve entrar",
        "Deploy",
        db_path,
    )

    sprint_1 = database.iniciar_sprint("2026-12-21", db_path)
    resultado = database.finalizar_sprint(
        "2026-12-22 10:00:00",
        db_path,
    )

    assert resultado["concluidas"] == 0
    assert resultado["pendentes"] == 1
    assert database.obter_burndown_sprint(sprint_1["id"], db_path)

    demanda_nova = database.criar_demanda(
        "Demanda nova",
        "Criada depois da finalização",
        "Discovery",
        db_path,
    )
    sprint_2 = database.iniciar_sprint("2026-12-23", db_path)

    associacoes = database.listar_demandas_sprint(
        sprint_2["id"],
        db_path,
    )
    ids_participantes = [
        associacao["demanda_id"]
        for associacao in associacoes
    ]

    assert ids_participantes == [
        pendencia_antiga["id"],
        demanda_nova["id"],
    ]
    assert concluida["id"] not in ids_participantes
    assert sprint_2["scope_inicial"] == 2

    sprints_encerradas = database.listar_sprints_encerradas(db_path)
    assert [sprint["id"] for sprint in sprints_encerradas] == [
        sprint_1["id"]
    ]

    participantes_sprint_1 = database.listar_demandas_sprint(
        sprint_1["id"],
        db_path,
    )
    assert participantes_sprint_1[0]["demanda_id"] == (
        pendencia_antiga["id"]
    )
    assert participantes_sprint_1[0]["status_encerramento"] == "Backlog"
    assert participantes_sprint_1[0]["concluida_na_sprint"] == 0

    assert database.obter_burndown_sprint(sprint_1["id"], db_path)
