import sqlite3

import pytest

from database import (
    DatabaseError,
    MigrationConflictError,
    atualizar_status,
    criar_demanda,
    inicializar_banco,
    listar_demandas,
    listar_demandas_migracao_pendente,
    migrar_demandas,
    recuperar_demandas_migracao_pendente,
)


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_teste.db"
    inicializar_banco(db_path)
    return db_path


def test_inicializa_banco_e_pode_ser_repetido(tmp_path):
    db_path = tmp_path / "conecta_teste.db"

    inicializar_banco(db_path)
    inicializar_banco(db_path)

    assert listar_demandas(db_path) == []
    assert listar_demandas_migracao_pendente(db_path) == []


def test_cadastra_demanda_e_gera_ids_unicos(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    primeira = criar_demanda("Demanda 1", "Descrição 1", "Backlog", db_path)
    segunda = criar_demanda("Demanda 2", "Descrição 2", "Backlog", db_path)

    assert primeira == {
        "id": 1,
        "titulo": "Demanda 1",
        "descricao": "Descrição 1",
        "status": "Backlog",
    }
    assert segunda["id"] != primeira["id"]
    assert listar_demandas(db_path) == [primeira, segunda]


def test_demandas_sao_recuperadas_apos_reabrir_conexao(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda(
        "Persistência",
        "Deve permanecer no banco",
        "Discovery",
        db_path,
    )

    assert listar_demandas(db_path) == [demanda]


def test_atualiza_status_e_rejeita_status_atual_desatualizado(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Fluxo", "Atualização de status", "Backlog", db_path)

    assert atualizar_status(demanda["id"], "Backlog", "Discovery", db_path) is True
    assert atualizar_status(demanda["id"], "Backlog", "Planejamento", db_path) is False
    assert listar_demandas(db_path)[0]["status"] == "Discovery"


def test_migracao_preserva_ids_e_e_idempotente(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    legado = [
        {
            "id": 12,
            "titulo": "Legada",
            "descricao": "Demanda em memória",
            "status": "Testes",
        }
    ]

    migrar_demandas(legado, db_path)
    migrar_demandas(legado, db_path)

    assert listar_demandas(db_path) == legado
    proxima = criar_demanda("Nova", "ID não deve colidir", "Backlog", db_path)
    assert proxima["id"] > legado[0]["id"]


def test_migracao_deduplica_ids_legados_com_conteudo_identico(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    legado = {
        "id": 7,
        "titulo": "Repetida",
        "descricao": "Mesmo conteúdo",
        "status": "Backlog",
    }

    migrar_demandas([legado, legado.copy()], db_path)

    assert listar_demandas(db_path) == [legado]
    assert listar_demandas_migracao_pendente(db_path) == []


def test_migracao_reverte_todos_os_inserts_se_um_registro_falhar(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    legadas = [
        {
            "id": 1,
            "titulo": "Válida",
            "descricao": "Deve ser revertida junto com a transação",
            "status": "Backlog",
        },
        {
            "id": 2,
            "titulo": None,
            "descricao": "Viola a restrição NOT NULL",
            "status": "Discovery",
        },
    ]

    with pytest.raises(DatabaseError):
        migrar_demandas(legadas, db_path)

    assert listar_demandas(db_path) == []
    assert listar_demandas_migracao_pendente(db_path) == []


def test_conflito_na_migracao_preserva_dados_sem_sobrescrever(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    migrar_demandas(
        [
            {
                "id": 1,
                "titulo": "Existente",
                "descricao": "Registro no banco",
                "status": "Backlog",
            }
        ],
        db_path,
    )

    legadas = [
        {
            "id": 2,
            "titulo": "Nova legada",
            "descricao": "Deve ser preservada",
            "status": "Discovery",
        },
        {
            "id": 1,
            "titulo": "Conflitante",
            "descricao": "Não pode sobrescrever",
            "status": "Testes",
        },
    ]
    with pytest.raises(MigrationConflictError, match="IDs conflitantes: 1"):
        migrar_demandas(legadas, db_path)
    with pytest.raises(MigrationConflictError, match="IDs conflitantes: 1"):
        migrar_demandas(legadas, db_path)

    pendentes = listar_demandas_migracao_pendente(db_path)
    assert listar_demandas(db_path) == [
        {
            "id": 1,
            "titulo": "Existente",
            "descricao": "Registro no banco",
            "status": "Backlog",
        }
    ]
    assert pendentes == [
        {
            "id": 1,
            "id_legado": 2,
            "titulo": "Nova legada",
            "descricao": "Deve ser preservada",
            "status": "Discovery",
        },
        {
            "id": 2,
            "id_legado": 1,
            "titulo": "Conflitante",
            "descricao": "Não pode sobrescrever",
            "status": "Testes",
        },
    ]


def test_recupera_conflitos_sem_sobrescrever_e_sem_duplicar_ids(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    original = {
        "id": 1,
        "titulo": "Original",
        "descricao": "Registro que já estava no banco",
        "status": "Backlog",
    }
    migrar_demandas([original], db_path)

    legadas = [
        {
            "id": 2,
            "titulo": "ID livre",
            "descricao": "Deve manter o ID legado",
            "status": "Discovery",
        },
        {
            "id": 1,
            "titulo": "ID conflitante",
            "descricao": "Deve receber outro ID",
            "status": "Testes",
        },
    ]
    with pytest.raises(MigrationConflictError):
        migrar_demandas(legadas, db_path)

    recuperadas = recuperar_demandas_migracao_pendente(db_path)

    assert recuperadas == [
        {"id_pendencia": 1, "id_legado": 2, "id_recuperada": 2},
        {"id_pendencia": 2, "id_legado": 1, "id_recuperada": 3},
    ]
    assert listar_demandas(db_path) == [
        original,
        {
            "id": 2,
            "titulo": "ID livre",
            "descricao": "Deve manter o ID legado",
            "status": "Discovery",
        },
        {
            "id": 3,
            "titulo": "ID conflitante",
            "descricao": "Deve receber outro ID",
            "status": "Testes",
        },
    ]
    assert listar_demandas_migracao_pendente(db_path) == []
    assert recuperar_demandas_migracao_pendente(db_path) == []

    proxima = criar_demanda("Depois", "Sem colisão", "Backlog", db_path)
    assert proxima["id"] == 4


def test_recuperacao_reverte_toda_a_transacao_se_um_insert_falhar(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    migrar_demandas(
        [
            {
                "id": 1,
                "titulo": "Original",
                "descricao": "Registro no banco",
                "status": "Backlog",
            }
        ],
        db_path,
    )
    legadas = [
        {
            "id": 2,
            "titulo": "Recuperável",
            "descricao": "Primeiro na fila",
            "status": "Discovery",
        },
        {
            "id": 1,
            "titulo": "Falha ao recuperar",
            "descricao": "O gatilho interrompe a inserção",
            "status": "Testes",
        },
    ]
    with pytest.raises(MigrationConflictError):
        migrar_demandas(legadas, db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER falhar_recuperacao
            BEFORE INSERT ON demandas
            WHEN NEW.titulo = 'Falha ao recuperar'
            BEGIN
                SELECT RAISE(ABORT, 'falha intencional de teste');
            END
            """
        )

    with pytest.raises(DatabaseError):
        recuperar_demandas_migracao_pendente(db_path)

    assert listar_demandas(db_path) == [
        {
            "id": 1,
            "titulo": "Original",
            "descricao": "Registro no banco",
            "status": "Backlog",
        }
    ]
    assert len(listar_demandas_migracao_pendente(db_path)) == 2
