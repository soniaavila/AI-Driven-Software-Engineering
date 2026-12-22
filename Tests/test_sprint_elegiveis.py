import database


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_sprint_elegiveis.db"
    database.inicializar_banco(db_path)
    return db_path


def test_consulta_elegiveis_exclui_deploy_e_participantes(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)
    elegivel = database.criar_demanda(
        "Elegível",
        "Pode entrar manualmente",
        "Discovery",
        db_path,
    )
    database.criar_demanda(
        "Concluída",
        "Não pode entrar",
        "Deploy",
        db_path,
    )

    assert database.listar_demandas_elegiveis_sprint(db_path) == [
        {
            "id": elegivel["id"],
            "titulo": "Elegível",
            "descricao": "Pode entrar manualmente",
            "status": "Discovery",
        }
    ]

    database.incluir_demanda_na_sprint(elegivel["id"], db_path)

    assert database.listar_demandas_elegiveis_sprint(db_path) == []
    assert database.obter_sprint_ativa(db_path)["id"] == sprint["id"]


def test_consulta_elegiveis_sem_sprint_ativa_retorna_lista_vazia(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.criar_demanda(
        "Pendente",
        "Não há Sprint ativa",
        "Backlog",
        db_path,
    )

    assert database.listar_demandas_elegiveis_sprint(db_path) == []
