import sqlite3
from datetime import datetime

import pytest

from database import (
    DatabaseError,
    atualizar_status,
    criar_demanda,
    devolver_demanda_para_correcao,
    inicializar_banco,
    listar_demandas,
    listar_historico,
)


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_bug_teste.db"
    inicializar_banco(db_path)
    return db_path


def test_avancos_normais_registram_origem_destino_e_data_hora(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Fluxo", "Avanços normais", "Backlog", db_path)

    assert atualizar_status(demanda["id"], "Backlog", "Discovery", db_path)
    assert atualizar_status(demanda["id"], "Discovery", "Planejamento", db_path)

    historico = listar_historico(demanda["id"], db_path)
    assert [item["tipo_evento"] for item in historico] == [
        "avanco_status",
        "avanco_status",
    ]
    assert [
        (item["status_origem"], item["status_destino"])
        for item in historico
    ] == [
        ("Backlog", "Discovery"),
        ("Discovery", "Planejamento"),
    ]
    assert all(item["titulo_bug"] is None for item in historico)
    assert all(item["descricao_bug"] is None for item in historico)
    assert all(datetime.fromisoformat(item["criado_em"]) for item in historico)


def test_devolucao_registra_bug_e_persiste_apos_reabrir_banco(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Correção", "Falha encontrada", "Testes", db_path)

    assert devolver_demanda_para_correcao(
        demanda["id"],
        "Erro ao salvar",
        "A confirmação não aparece.",
        db_path,
    )

    assert listar_demandas(db_path)[0]["status"] == "Desenvolvimento"
    historico = listar_historico(demanda["id"], db_path)
    assert len(historico) == 1
    assert historico[0]["tipo_evento"] == "devolucao_testes"
    assert historico[0]["status_origem"] == "Testes"
    assert historico[0]["status_destino"] == "Desenvolvimento"
    assert historico[0]["titulo_bug"] == "Erro ao salvar"
    assert historico[0]["descricao_bug"] == "A confirmação não aparece."
    assert datetime.fromisoformat(historico[0]["criado_em"])


def test_devolucao_rejeita_demanda_que_nao_esta_em_testes(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Sem devolução", "Status inválido", "Code Review", db_path)

    assert devolver_demanda_para_correcao(
        demanda["id"],
        "Bug",
        "Descrição",
        db_path,
    ) is False
    assert listar_demandas(db_path)[0]["status"] == "Code Review"
    assert listar_historico(demanda["id"], db_path) == []


def test_falha_ao_inserir_historico_reverte_avanco(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Rollback", "Avanço atomico", "Backlog", db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER falhar_historico_avanco
            BEFORE INSERT ON historico_demandas
            BEGIN
                SELECT RAISE(ABORT, 'falha intencional');
            END
            """
        )

    with pytest.raises(DatabaseError):
        atualizar_status(demanda["id"], "Backlog", "Discovery", db_path)

    assert listar_demandas(db_path)[0]["status"] == "Backlog"
    assert listar_historico(demanda["id"], db_path) == []


def test_falha_ao_inserir_historico_reverte_devolucao(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    demanda = criar_demanda("Rollback", "Devolução atomica", "Testes", db_path)

    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER falhar_historico_devolucao
            BEFORE INSERT ON historico_demandas
            BEGIN
                SELECT RAISE(ABORT, 'falha intencional');
            END
            """
        )

    with pytest.raises(DatabaseError):
        devolver_demanda_para_correcao(
            demanda["id"],
            "Bug",
            "Descrição",
            db_path,
        )

    assert listar_demandas(db_path)[0]["status"] == "Testes"
    assert listar_historico(demanda["id"], db_path) == []
