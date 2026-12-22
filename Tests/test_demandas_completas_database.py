import sqlite3

import pytest

import database


COLUNAS_ESPERADAS = {
    "origem_solicitacao": "TEXT",
    "numero_chamado": "TEXT",
    "solicitante": "TEXT",
    "categoria": "TEXT",
    "prioridade": "TEXT",
    "equipe_responsavel": "TEXT",
    "responsavel_demanda": "TEXT",
    "necessidade_identificada": "TEXT",
    "objetivo": "TEXT",
    "solucao_proposta": "TEXT",
    "observacoes_ux": "TEXT",
    "estimativa_pontos": "INTEGER",
    "impedimentos": "TEXT",
    "atrasos": "TEXT",
    "observacoes": "TEXT",
}


def criar_tabela_demandas_antiga(db_path):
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
            VALUES (7, ?, ?, ?)
            """,
            ("Demanda antiga", "Preservar conteúdo", "Testes"),
        )


def obter_colunas(db_path):
    with sqlite3.connect(db_path) as connection:
        return {
            row[1]: row[2]
            for row in connection.execute("PRAGMA table_info(demandas)")
        }


def test_migracao_preserva_dados_e_cria_colunas_nulas(tmp_path):
    db_path = tmp_path / "conecta_banco_antigo.db"
    criar_tabela_demandas_antiga(db_path)

    database.inicializar_banco(db_path)

    colunas = obter_colunas(db_path)
    assert all(
        colunas.get(nome) == tipo
        for nome, tipo in COLUNAS_ESPERADAS.items()
    )
    with sqlite3.connect(db_path) as connection:
        demanda = connection.execute(
            """
            SELECT id, titulo, descricao, status
            FROM demandas
            WHERE id = 7
            """
        ).fetchone()
        valores_nulos = connection.execute(
            """
            SELECT
                origem_solicitacao,
                numero_chamado,
                solicitante,
                categoria,
                prioridade,
                equipe_responsavel,
                responsavel_demanda,
                necessidade_identificada,
                objetivo,
                solucao_proposta,
                observacoes_ux,
                estimativa_pontos,
                impedimentos,
                atrasos,
                observacoes
            FROM demandas
            WHERE id = 7
            """
        ).fetchone()
    assert demanda == (
        7,
        "Demanda antiga",
        "Preservar conteúdo",
        "Testes",
    )
    assert valores_nulos == (None,) * len(COLUNAS_ESPERADAS)


def test_migracao_e_idempotente(tmp_path):
    db_path = tmp_path / "conecta_idempotente.db"
    criar_tabela_demandas_antiga(db_path)

    database.inicializar_banco(db_path)
    database.inicializar_banco(db_path)

    colunas = obter_colunas(db_path)
    assert all(
        colunas.get(nome) == tipo
        for nome, tipo in COLUNAS_ESPERADAS.items()
    )
    assert len([
        nome
        for nome in colunas
        if nome in COLUNAS_ESPERADAS
    ]) == len(COLUNAS_ESPERADAS)


def test_migracao_completa_banco_parcialmente_migrado(tmp_path):
    db_path = tmp_path / "conecta_parcial.db"
    criar_tabela_demandas_antiga(db_path)
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            "ALTER TABLE demandas ADD COLUMN origem_solicitacao TEXT"
        )
        connection.execute(
            "ALTER TABLE demandas ADD COLUMN categoria TEXT"
        )

    database.inicializar_banco(db_path)

    colunas = obter_colunas(db_path)
    assert all(
        colunas.get(nome) == tipo
        for nome, tipo in COLUNAS_ESPERADAS.items()
    )


def test_falha_na_migracao_reverte_alter_tables(tmp_path, monkeypatch):
    db_path = tmp_path / "conecta_rollback.db"
    criar_tabela_demandas_antiga(db_path)
    connect_real = sqlite3.connect

    class ConexaoComFalha:
        def __init__(self, connection):
            self.connection = connection

        def __getattr__(self, nome):
            return getattr(self.connection, nome)

        def __setattr__(self, nome, valor):
            if nome == "connection":
                object.__setattr__(self, nome, valor)
            else:
                setattr(self.connection, nome, valor)

        def execute(self, comando, parametros=()):
            if comando.startswith("ALTER TABLE demandas ADD COLUMN"):
                if "numero_chamado" in comando:
                    raise sqlite3.OperationalError("falha simulada")
            return self.connection.execute(comando, parametros)

        def __enter__(self):
            self.connection.__enter__()
            return self

        def __exit__(self, exc_type, exc_value, traceback):
            return self.connection.__exit__(
                exc_type,
                exc_value,
                traceback,
            )

    def conectar_com_falha(*args, **kwargs):
        return ConexaoComFalha(connect_real(*args, **kwargs))

    monkeypatch.setattr(database.sqlite3, "connect", conectar_com_falha)

    with pytest.raises(database.DatabaseError, match="falha simulada"):
        database.inicializar_banco(db_path)

    colunas = obter_colunas(db_path)
    assert "origem_solicitacao" not in colunas
    assert "numero_chamado" not in colunas
    with sqlite3.connect(db_path) as connection:
        assert connection.execute(
            """
            SELECT id, titulo, descricao, status
            FROM demandas
            WHERE id = 7
            """
        ).fetchone() == (
            7,
            "Demanda antiga",
            "Preservar conteúdo",
            "Testes",
        )
