import sqlite3

import pytest

import database


CAMPOS_COMPLETOS = {
    "origem_solicitacao": "Portal",
    "numero_chamado": "CH-123",
    "solicitante": "Cliente",
    "categoria": "Melhoria",
    "prioridade": "Alta",
    "equipe_responsavel": "Produto",
    "responsavel_demanda": "Ana",
    "necessidade_identificada": "Automatizar fluxo",
    "objetivo": "Reduzir tempo",
    "solucao_proposta": "Novo formulário",
    "observacoes_ux": "Manter linguagem simples",
    "estimativa_pontos": 5,
    "impedimentos": "Acesso externo",
    "atrasos": "Aguardando fornecedor",
    "observacoes": "Revisar antes da publicação",
}


def criar_banco_temporario(tmp_path):
    db_path = tmp_path / "conecta_demandas_completas.db"
    database.inicializar_banco(db_path)
    return db_path


def test_cadastra_demanda_completa_e_consulta_todos_os_campos(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    criada = database.criar_demanda_completa(
        "Cadastro completo",
        "Descrição completa",
        "Backlog",
        db_path,
        **CAMPOS_COMPLETOS,
    )

    esperado = {
        "id": criada["id"],
        "titulo": "Cadastro completo",
        "descricao": "Descrição completa",
        "status": "Backlog",
        **CAMPOS_COMPLETOS,
    }
    assert criada == esperado
    assert database.listar_demandas_completas(db_path) == [esperado]


def test_api_legada_mantem_retorno_e_consulta_antigos(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    criada = database.criar_demanda(
        "Legada",
        "Contrato antigo",
        "Backlog",
        db_path,
    )

    assert criada == {
        "id": 1,
        "titulo": "Legada",
        "descricao": "Contrato antigo",
        "status": "Backlog",
    }
    assert database.listar_demandas(db_path) == [criada]
    assert database.listar_demandas_completas(db_path) == [
        {
            **criada,
            **dict.fromkeys(CAMPOS_COMPLETOS),
        }
    ]


@pytest.mark.parametrize("estimativa", [1, 2, 3, 5, 7])
def test_estimativas_permitidas_sao_persistidas(tmp_path, estimativa):
    db_path = criar_banco_temporario(tmp_path)

    criada = database.criar_demanda_completa(
        "Estimativa válida",
        "Descrição",
        "Backlog",
        db_path,
        estimativa_pontos=estimativa,
    )

    assert criada["estimativa_pontos"] == estimativa
    assert database.listar_demandas_completas(db_path)[0][
        "estimativa_pontos"
    ] == estimativa


@pytest.mark.parametrize(
    "estimativa",
    [0, -1, 4, 6, 8, 1.0, True, False, "1"],
)
def test_estimativas_invalidas_sao_rejeitadas(tmp_path, estimativa):
    db_path = criar_banco_temporario(tmp_path)

    with pytest.raises(ValueError, match="1, 2, 3, 5 ou 7"):
        database.criar_demanda_completa(
            "Estimativa inválida",
            "Descrição",
            "Backlog",
            db_path,
            estimativa_pontos=estimativa,
        )

    assert database.listar_demandas(db_path) == []


def test_cadastro_sem_associacao_nao_altera_sprint(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)

    criada = database.criar_demanda_completa(
        "Sem associação",
        "Não entra na Sprint",
        "Backlog",
        db_path,
    )

    assert database.listar_demandas_sprint(sprint["id"], db_path) == []
    assert database.obter_sprint_ativa(db_path)["scope_inicial"] == 0
    assert criada["id"] == 1


def test_cadastro_associado_a_sprint_ativa_nao_altera_scope(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)

    criada = database.criar_demanda_completa(
        "Com associação",
        "Entra manualmente",
        "Discovery",
        db_path,
        associar_sprint_ativa=True,
    )

    associacao = database.listar_demandas_sprint(
        sprint["id"],
        db_path,
    )[0]
    assert associacao["demanda_id"] == criada["id"]
    assert associacao["tipo_inclusao"] == "manual"
    assert associacao["status_inicio"] == "Discovery"
    assert database.obter_sprint_ativa(db_path)["scope_inicial"] == 0


def test_associacao_sem_sprint_ativa_reverte_cadastro(tmp_path):
    db_path = criar_banco_temporario(tmp_path)

    with pytest.raises(database.SprintOperationError, match="Não há Sprint"):
        database.criar_demanda_completa(
            "Sem Sprint",
            "Cadastro deve ser revertido",
            "Backlog",
            db_path,
            associar_sprint_ativa=True,
        )

    assert database.listar_demandas(db_path) == []


def test_associacao_de_demanda_em_deploy_reverte_cadastro(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    database.iniciar_sprint("2026-12-21", db_path)

    with pytest.raises(database.SprintOperationError, match="concluída"):
        database.criar_demanda_completa(
            "Concluída",
            "Não pode ser associada",
            "Deploy",
            db_path,
            associar_sprint_ativa=True,
        )

    assert database.listar_demandas(db_path) == []
    assert database.obter_sprint_ativa(db_path)["scope_inicial"] == 0


def test_falha_na_associacao_reverte_cadastro_e_sprint(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    sprint = database.iniciar_sprint("2026-12-21", db_path)
    with sqlite3.connect(db_path) as connection:
        connection.execute(
            """
            CREATE TRIGGER falhar_associacao
            BEFORE INSERT ON sprint_demandas
            BEGIN
                SELECT RAISE(ABORT, 'falha intencional');
            END
            """
        )

    with pytest.raises(database.DatabaseError, match="falha intencional"):
        database.criar_demanda_completa(
            "Rollback",
            "Cadastro deve ser revertido",
            "Backlog",
            db_path,
            associar_sprint_ativa=True,
        )

    assert database.listar_demandas(db_path) == []
    assert database.listar_demandas_sprint(sprint["id"], db_path) == []
    assert database.obter_sprint_ativa(db_path)["scope_inicial"] == 0


def test_campos_completos_preservam_historico_e_identificadores(tmp_path):
    db_path = criar_banco_temporario(tmp_path)
    criada = database.criar_demanda_completa(
        "Histórico",
        "Campos completos",
        "Backlog",
        db_path,
        **CAMPOS_COMPLETOS,
    )

    assert database.atualizar_status(
        criada["id"],
        "Backlog",
        "Discovery",
        db_path,
    )

    assert database.listar_historico(criada["id"], db_path)[0][
        "status_destino"
    ] == "Discovery"
    assert database.listar_demandas_completas(db_path)[0] == {
        **criada,
        "status": "Discovery",
    }
    assert database.criar_demanda(
        "Próxima",
        "Sequência",
        "Backlog",
        db_path,
    )["id"] == criada["id"] + 1
