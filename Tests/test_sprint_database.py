import sqlite3

import pytest

import database


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_sprint_teste.db"
    database.inicializar_banco(db_path)
    return db_path


def inserir_sprint(
    db_path,
    *,
    status="ativa",
    encerrada_em=None,
    scope_inicial=0,
):
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO sprints (
                data_inicio,
                data_fim_prevista,
                encerrada_em,
                status,
                scope_inicial
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "2026-12-21",
                "2027-01-01",
                encerrada_em,
                status,
                scope_inicial,
            ),
        )


def test_cria_tabelas_e_restricoes_de_sprint(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    with sqlite3.connect(db_path) as connection:
        tabelas = {
            row[0]
            for row in connection.execute(
                """
                SELECT name
                FROM sqlite_master
                WHERE type = 'table'
                """
            )
        }
        colunas_sprints = {
            row[1] for row in connection.execute("PRAGMA table_info(sprints)")
        }
        colunas_sprint_demandas = {
            row[1]
            for row in connection.execute("PRAGMA table_info(sprint_demandas)")
        }
        colunas_burndown = {
            row[1]
            for row in connection.execute(
                "PRAGMA table_info(sprint_burndown_dias)"
            )
        }
        chave_sprint_demandas = {
            row[1]: row[5]
            for row in connection.execute(
                "PRAGMA table_info(sprint_demandas)"
            )
        }
        chaves_sprint_demandas = {
            row[2]
            for row in connection.execute(
                "PRAGMA foreign_key_list(sprint_demandas)"
            )
        }
        chaves_burndown = {
            row[2]
            for row in connection.execute(
                "PRAGMA foreign_key_list(sprint_burndown_dias)"
            )
        }

    assert {
        "sprints",
        "sprint_demandas",
        "sprint_burndown_dias",
    }.issubset(tabelas)
    assert colunas_sprints == {
        "id",
        "data_inicio",
        "data_fim_prevista",
        "encerrada_em",
        "status",
        "scope_inicial",
    }
    assert colunas_sprint_demandas == {
        "sprint_id",
        "demanda_id",
        "incluido_em",
        "tipo_inclusao",
        "status_inicio",
        "status_encerramento",
        "concluida_na_sprint",
    }
    assert colunas_burndown == {
        "sprint_id",
        "dia",
        "data_referencia",
        "trabalho_restante",
        "trabalho_ideal",
    }
    assert chave_sprint_demandas["sprint_id"] == 1
    assert chave_sprint_demandas["demanda_id"] == 2
    assert chaves_sprint_demandas == {"sprints", "demandas"}
    assert chaves_burndown == {"sprints"}


def test_inicializacao_repetida_mantem_schema(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    database.inicializar_banco(db_path)
    database.inicializar_banco(db_path)

    with sqlite3.connect(db_path) as connection:
        tabelas = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert {
        "sprints",
        "sprint_demandas",
        "sprint_burndown_dias",
    }.issubset(tabelas)


def test_permite_apenas_uma_sprint_ativa(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    inserir_sprint(db_path)

    with pytest.raises(sqlite3.IntegrityError):
        inserir_sprint(db_path)

    inserir_sprint(
        db_path,
        status="encerrada",
        encerrada_em="2026-12-22 10:00:00",
    )


def test_restricoes_check_rejeitam_valores_invalidos(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    with pytest.raises(sqlite3.IntegrityError):
        inserir_sprint(db_path, status="cancelada")

    with pytest.raises(sqlite3.IntegrityError):
        inserir_sprint(db_path, scope_inicial=-1)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            INSERT INTO sprints (
                data_inicio,
                data_fim_prevista,
                encerrada_em,
                status,
                scope_inicial
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "2026-12-21",
                "2027-01-01",
                "2026-12-22 10:00:00",
                "encerrada",
                0,
            ),
        )

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO sprint_burndown_dias (
                    sprint_id,
                    dia,
                    data_referencia,
                    trabalho_restante,
                    trabalho_ideal
                )
                VALUES (?, ?, ?, ?, ?)
                """,
                (1, 11, "2027-01-05", 0, 0),
            )


def test_tipo_inclusao_e_conclusao_sao_validados(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    inserir_sprint(db_path)
    demanda = database.criar_demanda(
        "Demanda",
        "Descrição",
        "Backlog",
        db_path,
    )

    with sqlite3.connect(db_path) as connection:
        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO sprint_demandas (
                    sprint_id,
                    demanda_id,
                    tipo_inclusao,
                    status_inicio
                )
                VALUES (?, ?, ?, ?)
                """,
                (1, demanda["id"], "automatica", "Backlog"),
            )

        with pytest.raises(sqlite3.IntegrityError):
            connection.execute(
                """
                INSERT INTO sprint_demandas (
                    sprint_id,
                    demanda_id,
                    tipo_inclusao,
                    status_inicio,
                    status_encerramento,
                    concluida_na_sprint
                )
                VALUES (?, ?, ?, ?, ?, ?)
                """,
                (1, demanda["id"], "inicial", "Backlog", "Deploy", 2),
            )


def test_chaves_estrangeiras_sao_habilitadas_por_conexao(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    with pytest.raises(database.DatabaseError):
        with database._connection(db_path) as connection:
            assert connection.execute("PRAGMA foreign_keys").fetchone()[0] == 1
            connection.execute(
                """
                INSERT INTO sprint_demandas (
                    sprint_id,
                    demanda_id,
                    tipo_inclusao,
                    status_inicio
                )
                VALUES (?, ?, ?, ?)
                """,
                (999, 999, "inicial", "Backlog"),
            )


def test_inicializacao_preserva_demandas_e_ids_existentes(tmp_path):
    db_path = tmp_path / "conecta_banco_antigo.db"

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE demandas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            INSERT INTO demandas (id, titulo, descricao, status)
            VALUES (?, ?, ?, ?)
            """,
            (7, "Demanda existente", "Preservar conteúdo", "Testes"),
        )

    database.inicializar_banco(db_path)

    assert database.listar_demandas(db_path) == [
        {
            "id": 7,
            "titulo": "Demanda existente",
            "descricao": "Preservar conteúdo",
            "status": "Testes",
        }
    ]

    nova = database.criar_demanda(
        "Nova demanda",
        "ID deve continuar a sequência",
        "Backlog",
        db_path,
    )
    assert nova["id"] > 7


def test_inicializacao_cria_historico_ausente_e_novas_tabelas(tmp_path):
    db_path = tmp_path / "conecta_sem_historico.db"

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE demandas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )

    database.inicializar_banco(db_path)

    with sqlite3.connect(db_path) as connection:
        tabelas = {
            row[0]
            for row in connection.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            )
        }

    assert "historico_demandas" in tabelas
    assert "sprints" in tabelas
    assert "sprint_demandas" in tabelas
    assert "sprint_burndown_dias" in tabelas
