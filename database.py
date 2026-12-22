from contextlib import contextmanager
from datetime import date, datetime, timezone
import sqlite3
from pathlib import Path
from typing import Iterator

from regras import (
    calcular_linha_ideal_burndown,
    calcular_linha_real_burndown,
    gerar_dias_uteis_sprint,
)


DB_PATH = Path(__file__).resolve().with_name("conecta.db")

COLUNAS_DEMANDAS_COMPLETAS = (
    ("origem_solicitacao", "TEXT"),
    ("numero_chamado", "TEXT"),
    ("solicitante", "TEXT"),
    ("categoria", "TEXT"),
    ("prioridade", "TEXT"),
    ("equipe_responsavel", "TEXT"),
    ("responsavel_demanda", "TEXT"),
    ("necessidade_identificada", "TEXT"),
    ("objetivo", "TEXT"),
    ("solucao_proposta", "TEXT"),
    ("observacoes_ux", "TEXT"),
    ("estimativa_pontos", "INTEGER"),
    ("impedimentos", "TEXT"),
    ("atrasos", "TEXT"),
    ("observacoes", "TEXT"),
)


class DatabaseError(RuntimeError):
    """Erro ao acessar ou alterar os dados persistidos."""


class MigrationConflictError(DatabaseError):
    """Um ID legado conflita com dados já persistidos."""


class SprintOperationError(DatabaseError):
    """Uma operação de Sprint não pode ser concluída."""


def _normalizar_datetime(valor) -> datetime:
    """Normaliza datas ISO para datetime naive em UTC."""
    if isinstance(valor, datetime):
        convertido = valor
    elif isinstance(valor, date):
        convertido = datetime.combine(valor, datetime.min.time())
    elif isinstance(valor, str):
        try:
            convertido = datetime.fromisoformat(valor)
        except ValueError:
            convertido = datetime.combine(
                date.fromisoformat(valor),
                datetime.min.time(),
            )
    else:
        raise TypeError("A data e hora deve ser date, datetime ou texto ISO.")

    if convertido.tzinfo is not None:
        convertido = convertido.astimezone(timezone.utc).replace(tzinfo=None)
    return convertido


def _formatar_timestamp(valor) -> str:
    """Formata uma data para o padrão local usado pelo SQLite."""
    return _normalizar_datetime(valor).isoformat(sep=" ", timespec="seconds")


@contextmanager
def _connection(db_path: Path = DB_PATH) -> Iterator[sqlite3.Connection]:
    """Abre uma conexão SQLite e garante seu fechamento.

    Parâmetros:
        db_path: caminho do arquivo SQLite que será utilizado.

    A conexão usa ``row_factory`` para permitir acesso aos campos por nome.
    Erros SQLite são convertidos em ``DatabaseError`` para manter o contrato
    de acesso ao banco consistente para as demais funções.
    """
    connection = None
    try:
        connection = sqlite3.connect(db_path, timeout=5)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            yield connection
    except sqlite3.Error as exc:
        raise DatabaseError(f"Falha ao acessar o banco SQLite: {exc}") from exc
    finally:
        if connection is not None:
            connection.close()


def inicializar_banco(db_path: Path = DB_PATH) -> None:
    """Cria as tabelas e estruturas necessárias ao Conecta.

    Parâmetros:
        db_path: caminho do arquivo SQLite que será inicializado.

    As instruções ``CREATE TABLE IF NOT EXISTS`` tornam a inicialização
    idempotente. Também verifica a coluna de recuperação já existente para
    manter compatibilidade com bancos criados por versões anteriores.
    """
    with _connection(db_path) as connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS demandas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS demandas_migracao_pendente (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                id_legado INTEGER NOT NULL,
                titulo TEXT NOT NULL,
                descricao TEXT NOT NULL,
                status TEXT NOT NULL,
                id_recuperada INTEGER,
                UNIQUE (id_legado, titulo, descricao, status)
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS historico_demandas (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                demanda_id INTEGER NOT NULL,
                tipo_evento TEXT NOT NULL,
                status_origem TEXT NOT NULL,
                status_destino TEXT NOT NULL,
                titulo_bug TEXT,
                descricao_bug TEXT,
                criado_em TEXT NOT NULL
                    DEFAULT (datetime('now', 'localtime'))
            )
            """
        )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS indice_historico_demandas_demanda_id
            ON historico_demandas (demanda_id, id)
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sprints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                data_inicio TEXT NOT NULL,
                data_fim_prevista TEXT NOT NULL,
                encerrada_em TEXT,
                status TEXT NOT NULL
                    CHECK (status IN ('ativa', 'encerrada')),
                scope_inicial INTEGER NOT NULL
                    CHECK (scope_inicial >= 0),
                CHECK (
                    (status = 'ativa' AND encerrada_em IS NULL)
                    OR
                    (status = 'encerrada' AND encerrada_em IS NOT NULL)
                )
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sprint_demandas (
                sprint_id INTEGER NOT NULL,
                demanda_id INTEGER NOT NULL,
                incluido_em TEXT NOT NULL
                    DEFAULT (datetime('now', 'localtime')),
                tipo_inclusao TEXT NOT NULL
                    CHECK (tipo_inclusao IN ('inicial', 'manual')),
                status_inicio TEXT NOT NULL,
                status_encerramento TEXT,
                concluida_na_sprint INTEGER
                    CHECK (
                        concluida_na_sprint IS NULL
                        OR concluida_na_sprint IN (0, 1)
                    ),
                PRIMARY KEY (sprint_id, demanda_id),
                FOREIGN KEY (sprint_id)
                    REFERENCES sprints (id)
                    ON DELETE RESTRICT,
                FOREIGN KEY (demanda_id)
                    REFERENCES demandas (id)
                    ON DELETE RESTRICT,
                CHECK (
                    (status_encerramento IS NULL
                        AND concluida_na_sprint IS NULL)
                    OR
                    (status_encerramento IS NOT NULL
                        AND concluida_na_sprint IS NOT NULL)
                )
            )
            """
        )
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS sprint_burndown_dias (
                sprint_id INTEGER NOT NULL,
                dia INTEGER NOT NULL
                    CHECK (dia BETWEEN 0 AND 10),
                data_referencia TEXT NOT NULL,
                trabalho_restante INTEGER NOT NULL
                    CHECK (trabalho_restante >= 0),
                trabalho_ideal REAL NOT NULL
                    CHECK (trabalho_ideal >= 0),
                PRIMARY KEY (sprint_id, dia),
                FOREIGN KEY (sprint_id)
                    REFERENCES sprints (id)
                    ON DELETE RESTRICT
            )
            """
        )
        connection.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS indice_sprint_ativa
            ON sprints (status)
            WHERE status = 'ativa'
            """
        )
        connection.execute("BEGIN IMMEDIATE")
        colunas_demandas = {
            row["name"]
            for row in connection.execute("PRAGMA table_info(demandas)")
        }
        for nome_coluna, tipo_coluna in COLUNAS_DEMANDAS_COMPLETAS:
            if nome_coluna not in colunas_demandas:
                connection.execute(
                    "ALTER TABLE demandas "
                    f"ADD COLUMN {nome_coluna} {tipo_coluna}"
                )
        colunas_pendentes = {
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(demandas_migracao_pendente)"
            )
        }
        if "id_recuperada" not in colunas_pendentes:
            connection.execute(
                "ALTER TABLE demandas_migracao_pendente "
                "ADD COLUMN id_recuperada INTEGER"
            )


def listar_demandas(db_path: Path = DB_PATH) -> list[dict]:
    """Lista todas as demandas persistidas em ordem crescente de identificador.

    Parâmetros:
        db_path: caminho do arquivo SQLite.

    Retorna:
        Lista de dicionários contendo ``id``, ``titulo``, ``descricao`` e
        ``status``.
    """
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT id, titulo, descricao, status
            FROM demandas
            ORDER BY id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def listar_demandas_completas(db_path: Path = DB_PATH) -> list[dict]:
    """Lista todas as demandas com os campos completos."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                titulo,
                descricao,
                status,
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
            ORDER BY id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def listar_demandas_elegiveis_sprint(
    db_path: Path = DB_PATH,
) -> list[dict]:
    """Lista demandas pendentes que ainda não participam da Sprint ativa."""
    with _connection(db_path) as connection:
        sprint = connection.execute(
            """
            SELECT id
            FROM sprints
            WHERE status = 'ativa'
            """
        ).fetchone()
        if sprint is None:
            return []

        rows = connection.execute(
            """
            SELECT id, titulo, descricao, status
            FROM demandas
            WHERE status <> 'Deploy'
              AND NOT EXISTS (
                  SELECT 1
                  FROM sprint_demandas
                  WHERE sprint_id = ?
                    AND demanda_id = demandas.id
              )
            ORDER BY id
            """,
            (sprint["id"],),
        ).fetchall()
    return [dict(row) for row in rows]


def criar_demanda(
    titulo: str,
    descricao: str,
    status: str,
    db_path: Path = DB_PATH,
) -> dict:
    """Cria e persiste uma nova demanda.

    Parâmetros:
        titulo: título da demanda.
        descricao: descrição detalhada da demanda.
        status: etapa inicial da demanda.
        db_path: caminho do arquivo SQLite.

    Retorna:
        Dicionário da demanda criada, incluindo o identificador gerado pelo
        SQLite.
    """
    demanda = criar_demanda_completa(
        titulo,
        descricao,
        status,
        db_path,
    )
    return {
        "id": demanda["id"],
        "titulo": demanda["titulo"],
        "descricao": demanda["descricao"],
        "status": demanda["status"],
    }


def _validar_estimativa_pontos(estimativa_pontos) -> None:
    """Valida a estimativa usando somente os valores aceitos."""
    if estimativa_pontos is None:
        return
    if (
        type(estimativa_pontos) is not int
        or estimativa_pontos not in (1, 2, 3, 5, 7)
    ):
        raise ValueError(
            "A estimativa deve ser um inteiro igual a 1, 2, 3, 5 ou 7."
        )


def criar_demanda_completa(
    titulo: str,
    descricao: str,
    status: str,
    db_path: Path = DB_PATH,
    *,
    origem_solicitacao=None,
    numero_chamado=None,
    solicitante=None,
    categoria=None,
    prioridade=None,
    equipe_responsavel=None,
    responsavel_demanda=None,
    necessidade_identificada=None,
    objetivo=None,
    solucao_proposta=None,
    observacoes_ux=None,
    estimativa_pontos=None,
    impedimentos=None,
    atrasos=None,
    observacoes=None,
    associar_sprint_ativa=False,
) -> dict:
    """Cria uma demanda com os campos completos e associação opcional."""
    _validar_estimativa_pontos(estimativa_pontos)

    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        cursor = connection.execute(
            """
            INSERT INTO demandas (
                titulo,
                descricao,
                status,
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
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                titulo,
                descricao,
                status,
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
                observacoes,
            ),
        )
        demanda_id = cursor.lastrowid

        if associar_sprint_ativa:
            _incluir_demanda_na_sprint_em_transacao(
                connection,
                demanda_id,
            )

    return {
        "id": demanda_id,
        "titulo": titulo,
        "descricao": descricao,
        "status": status,
        "origem_solicitacao": origem_solicitacao,
        "numero_chamado": numero_chamado,
        "solicitante": solicitante,
        "categoria": categoria,
        "prioridade": prioridade,
        "equipe_responsavel": equipe_responsavel,
        "responsavel_demanda": responsavel_demanda,
        "necessidade_identificada": necessidade_identificada,
        "objetivo": objetivo,
        "solucao_proposta": solucao_proposta,
        "observacoes_ux": observacoes_ux,
        "estimativa_pontos": estimativa_pontos,
        "impedimentos": impedimentos,
        "atrasos": atrasos,
        "observacoes": observacoes,
    }


def listar_demandas_migracao_pendente(db_path: Path = DB_PATH) -> list[dict]:
    """Lista demandas preservadas após conflitos de migração.

    Parâmetros:
        db_path: caminho do arquivo SQLite.

    Retorna:
        Registros pendentes que ainda não foram recuperados.
    """
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT id, id_legado, titulo, descricao, status
            FROM demandas_migracao_pendente
            WHERE id_recuperada IS NULL
            ORDER BY id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def recuperar_demandas_migracao_pendente(db_path: Path = DB_PATH) -> list[dict]:
    """Recupera todas as demandas pendentes em uma única transação.

    Parâmetros:
        db_path: caminho do arquivo SQLite.

    Retorna:
        Lista com o identificador legado e o identificador efetivamente
        recuperado. Quando o ID legado estiver em conflito, um novo ID é
        gerado sem sobrescrever o registro existente.

    A transação é revertida por completo caso qualquer inserção falhe.
    """
    recuperadas = []

    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        pendentes = connection.execute(
            """
            SELECT id, id_legado, titulo, descricao, status
            FROM demandas_migracao_pendente
            WHERE id_recuperada IS NULL
            ORDER BY id
            """
        ).fetchall()

        for pendente in pendentes:
            existente = connection.execute(
                """
                SELECT id, titulo, descricao, status
                FROM demandas
                WHERE id = ?
                """,
                (pendente["id_legado"],),
            ).fetchone()

            dados_pendentes = (
                pendente["titulo"],
                pendente["descricao"],
                pendente["status"],
            )

            if existente is not None:
                dados_existentes = (
                    existente["titulo"],
                    existente["descricao"],
                    existente["status"],
                )
                if dados_existentes == dados_pendentes:
                    id_recuperada = existente["id"]
                else:
                    cursor = connection.execute(
                        """
                        INSERT INTO demandas (titulo, descricao, status)
                        VALUES (?, ?, ?)
                        """,
                        dados_pendentes,
                    )
                    id_recuperada = cursor.lastrowid
            else:
                connection.execute(
                    """
                    INSERT INTO demandas (id, titulo, descricao, status)
                    VALUES (?, ?, ?, ?)
                    """,
                    (pendente["id_legado"], *dados_pendentes),
                )
                id_recuperada = pendente["id_legado"]

            connection.execute(
                """
                UPDATE demandas_migracao_pendente
                SET id_recuperada = ?
                WHERE id = ? AND id_recuperada IS NULL
                """,
                (id_recuperada, pendente["id"]),
            )
            recuperadas.append(
                {
                    "id_pendencia": pendente["id"],
                    "id_legado": pendente["id_legado"],
                    "id_recuperada": id_recuperada,
                }
            )

    return recuperadas


def atualizar_status(
    demanda_id: int,
    status_atual: str,
    novo_status: str,
    db_path: Path = DB_PATH,
) -> bool:
    """Atualiza o status e registra o avanço normal atomicamente.

    Parâmetros:
        demanda_id: identificador da demanda.
        status_atual: status esperado antes da atualização.
        novo_status: próxima etapa do fluxo.
        db_path: caminho do arquivo SQLite.

    Retorna:
        ``True`` quando o status e o histórico foram gravados; ``False`` quando
        a demanda não existe ou seu status não corresponde ao valor esperado.

    ``BEGIN IMMEDIATE`` evita que duas sessões alterem a mesma demanda com
    base em informações antigas. O ``UPDATE`` condicional altera somente o
    registro que ainda possui ``status_atual``. Se a condição não for
    atendida, ocorre rollback. Caso contrário, o histórico é inserido na
    mesma transação; qualquer falha reverte também a mudança de status.
    """
    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        cursor = connection.execute(
            """
            UPDATE demandas
            SET status = ?
            WHERE id = ? AND status = ?
            """,
            (novo_status, demanda_id, status_atual),
        )
        if cursor.rowcount != 1:
            connection.rollback()
            return False

        connection.execute(
            """
            INSERT INTO historico_demandas (
                demanda_id,
                tipo_evento,
                status_origem,
                status_destino
            )
            VALUES (?, 'avanco_status', ?, ?)
            """,
            (demanda_id, status_atual, novo_status),
        )
    return True


def devolver_demanda_para_correcao(
    demanda_id: int,
    titulo_bug: str,
    descricao_bug: str,
    db_path: Path = DB_PATH,
) -> bool:
    """Devolve uma demanda de Testes para Desenvolvimento e registra o bug.

    Parâmetros:
        demanda_id: identificador da demanda.
        titulo_bug: título informado pelo usuário.
        descricao_bug: descrição completa do problema encontrado.
        db_path: caminho do arquivo SQLite.

    Retorna:
        ``True`` quando a devolução e o histórico foram gravados; ``False`` se
        a demanda não estiver em Testes.

    A atualização é condicional ao status ``Testes``. O status e o registro
    do histórico são gravados na mesma transação, garantindo que não exista
    devolução sem motivo registrado nem histórico sem mudança de status.
    """
    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        cursor = connection.execute(
            """
            UPDATE demandas
            SET status = 'Desenvolvimento'
            WHERE id = ? AND status = 'Testes'
            """,
            (demanda_id,),
        )
        if cursor.rowcount != 1:
            connection.rollback()
            return False

        connection.execute(
            """
            INSERT INTO historico_demandas (
                demanda_id,
                tipo_evento,
                status_origem,
                status_destino,
                titulo_bug,
                descricao_bug
            )
            VALUES (
                ?,
                'devolucao_testes',
                'Testes',
                'Desenvolvimento',
                ?,
                ?
            )
            """,
            (demanda_id, titulo_bug, descricao_bug),
        )
    return True


def listar_historico(
    demanda_id: int,
    db_path: Path = DB_PATH,
) -> list[dict]:
    """Lista o histórico de uma demanda em ordem cronológica.

    Parâmetros:
        demanda_id: identificador da demanda.
        db_path: caminho do arquivo SQLite.

    Retorna:
        Lista de movimentações ordenadas pelo identificador do registro. Cada
        item contém origem, destino, tipo, data/hora e dados opcionais do bug.
    """
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                demanda_id,
                tipo_evento,
                status_origem,
                status_destino,
                titulo_bug,
                descricao_bug,
                criado_em
            FROM historico_demandas
            WHERE demanda_id = ?
            ORDER BY id
            """,
            (demanda_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def migrar_demandas(demandas: list[dict], db_path: Path = DB_PATH) -> None:
    """Migra demandas da sessão para o SQLite preservando os IDs legados.

    Parâmetros:
        demandas: lista de dicionários com ``id``, ``titulo``, ``descricao`` e
            ``status``.
        db_path: caminho do arquivo SQLite.

    Quando há conflito de ID ou conteúdo, a migração é interrompida e os
    registros são preservados na tabela de pendências para recuperação
    posterior. A inserção dos dados válidos é feita em uma transação, de modo
    que uma falha não deixe uma migração parcial.
    """
    dados_por_id = {}
    conflitos = set()
    ids_existentes = set()

    for demanda in demandas:
        demanda_id = demanda["id"]
        dados_legados = (
            demanda["titulo"],
            demanda["descricao"],
            demanda["status"],
        )

        if demanda_id in dados_por_id:
            if dados_por_id[demanda_id] != dados_legados:
                conflitos.add(demanda_id)
            continue

        dados_por_id[demanda_id] = dados_legados

    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        for demanda_id, dados_legados in dados_por_id.items():
            existente = connection.execute(
                """
                SELECT id, titulo, descricao, status
                FROM demandas
                WHERE id = ?
                """,
                (demanda_id,),
            ).fetchone()

            if existente is not None:
                ids_existentes.add(demanda_id)
                dados_existentes = (
                    existente["titulo"],
                    existente["descricao"],
                    existente["status"],
                )
                if dados_existentes != dados_legados:
                    conflitos.add(demanda_id)

        if conflitos:
            connection.rollback()
        else:
            for demanda_id, dados_legados in dados_por_id.items():
                if demanda_id not in ids_existentes:
                    connection.execute(
                        """
                        INSERT INTO demandas (id, titulo, descricao, status)
                        VALUES (?, ?, ?, ?)
                        """,
                        (demanda_id, *dados_legados),
                    )

    if conflitos:
        with _connection(db_path) as connection:
            connection.execute("BEGIN IMMEDIATE")
            for demanda in demandas:
                connection.execute(
                    """
                    INSERT INTO demandas_migracao_pendente
                        (id_legado, titulo, descricao, status)
                    VALUES (?, ?, ?, ?)
                    ON CONFLICT (id_legado, titulo, descricao, status) DO NOTHING
                    """,
                    (
                        demanda["id"],
                        demanda["titulo"],
                        demanda["descricao"],
                        demanda["status"],
                    ),
                )

        ids_conflitantes = ", ".join(str(item) for item in sorted(conflitos))
        raise MigrationConflictError(
            "A migração foi interrompida. IDs conflitantes: "
            f"{ids_conflitantes}. Nenhum registro foi sobrescrito; "
            "a sessão foi preservada em demandas_migracao_pendente."
        )


def iniciar_sprint(
    data_inicio,
    db_path: Path = DB_PATH,
) -> dict:
    """Inicia uma Sprint e inclui automaticamente as demandas pendentes."""
    dias_uteis = gerar_dias_uteis_sprint(data_inicio)
    inicio = dias_uteis[0]
    fim_previsto = dias_uteis[-1]

    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        ativa = connection.execute(
            """
            SELECT id
            FROM sprints
            WHERE status = 'ativa'
            """
        ).fetchone()
        if ativa is not None:
            raise SprintOperationError("Já existe uma Sprint ativa.")

        demandas_pendentes = connection.execute(
            """
            SELECT id, status
            FROM demandas
            WHERE status <> 'Deploy'
            ORDER BY id
            """
        ).fetchall()
        scope_inicial = len(demandas_pendentes)

        cursor = connection.execute(
            """
            INSERT INTO sprints (
                data_inicio,
                data_fim_prevista,
                encerrada_em,
                status,
                scope_inicial
            )
            VALUES (?, ?, NULL, 'ativa', ?)
            """,
            (inicio.isoformat(), fim_previsto.isoformat(), scope_inicial),
        )
        sprint_id = cursor.lastrowid

        for demanda in demandas_pendentes:
            connection.execute(
                """
                INSERT INTO sprint_demandas (
                    sprint_id,
                    demanda_id,
                    tipo_inclusao,
                    status_inicio
                )
                VALUES (?, ?, 'inicial', ?)
                """,
                (sprint_id, demanda["id"], demanda["status"]),
            )

    return {
        "id": sprint_id,
        "data_inicio": inicio.isoformat(),
        "data_fim_prevista": fim_previsto.isoformat(),
        "encerrada_em": None,
        "status": "ativa",
        "scope_inicial": scope_inicial,
    }


def _incluir_demanda_na_sprint_em_transacao(
    connection: sqlite3.Connection,
    demanda_id: int,
) -> None:
    """Inclui uma demanda na Sprint ativa dentro da transação atual."""
    sprint = connection.execute(
        """
        SELECT id
        FROM sprints
        WHERE status = 'ativa'
        """
    ).fetchone()
    if sprint is None:
        raise SprintOperationError("Não há Sprint ativa.")

    demanda = connection.execute(
        """
        SELECT id, status
        FROM demandas
        WHERE id = ?
        """,
        (demanda_id,),
    ).fetchone()
    if demanda is None:
        raise SprintOperationError("Demanda não encontrada.")
    if demanda["status"] == "Deploy":
        raise SprintOperationError(
            "Uma demanda concluída não pode ser incluída."
        )

    existente = connection.execute(
        """
        SELECT 1
        FROM sprint_demandas
        WHERE sprint_id = ? AND demanda_id = ?
        """,
        (sprint["id"], demanda_id),
    ).fetchone()
    if existente is not None:
        raise SprintOperationError(
            "A demanda já está incluída nesta Sprint."
        )

    connection.execute(
        """
        INSERT INTO sprint_demandas (
            sprint_id,
            demanda_id,
            tipo_inclusao,
            status_inicio
        )
        VALUES (?, ?, 'manual', ?)
        """,
        (sprint["id"], demanda_id, demanda["status"]),
    )


def incluir_demanda_na_sprint(
    demanda_id: int,
    db_path: Path = DB_PATH,
) -> bool:
    """Inclui manualmente uma demanda pendente na Sprint ativa."""
    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        _incluir_demanda_na_sprint_em_transacao(connection, demanda_id)
    return True


def finalizar_sprint(
    encerrada_em=None,
    db_path: Path = DB_PATH,
) -> dict:
    """Encerra a Sprint ativa e persiste seu resumo e Burndown."""
    with _connection(db_path) as connection:
        connection.execute("BEGIN IMMEDIATE")
        sprint = connection.execute(
            """
            SELECT
                id,
                data_inicio,
                data_fim_prevista,
                scope_inicial
            FROM sprints
            WHERE status = 'ativa'
            """
        ).fetchone()
        if sprint is None:
            raise SprintOperationError("Não há Sprint ativa.")

        if encerrada_em is None:
            connection.execute(
                """
                UPDATE sprints
                SET
                    encerrada_em = datetime('now', 'localtime'),
                    status = 'encerrada'
                WHERE id = ? AND status = 'ativa'
                """,
                (sprint["id"],),
            )
        else:
            connection.execute(
                """
                UPDATE sprints
                SET
                    encerrada_em = ?,
                    status = 'encerrada'
                WHERE id = ? AND status = 'ativa'
                """,
                (_formatar_timestamp(encerrada_em), sprint["id"]),
            )

        encerramento = connection.execute(
            """
            SELECT encerrada_em
            FROM sprints
            WHERE id = ?
            """,
            (sprint["id"],),
        ).fetchone()
        timestamp_encerramento = encerramento["encerrada_em"]

        demandas = connection.execute(
            """
            SELECT
                sd.demanda_id,
                sd.status_inicio,
                sd.incluido_em,
                sd.tipo_inclusao,
                d.status AS status_atual
            FROM sprint_demandas AS sd
            JOIN demandas AS d ON d.id = sd.demanda_id
            WHERE sd.sprint_id = ?
            ORDER BY sd.demanda_id
            """,
            (sprint["id"],),
        ).fetchall()

        concluidas = 0
        pendentes = 0
        for demanda in demandas:
            concluida = demanda["status_atual"] == "Deploy"
            if concluida:
                concluidas += 1
            else:
                pendentes += 1
            connection.execute(
                """
                UPDATE sprint_demandas
                SET
                    status_encerramento = ?,
                    concluida_na_sprint = ?
                WHERE sprint_id = ? AND demanda_id = ?
                """,
                (
                    demanda["status_atual"],
                    int(concluida),
                    sprint["id"],
                    demanda["demanda_id"],
                ),
            )

        demanda_ids = [demanda["demanda_id"] for demanda in demandas]
        eventos = []
        if demanda_ids:
            placeholders = ", ".join("?" for _ in demanda_ids)
            eventos_rows = connection.execute(
                f"""
                SELECT
                    demanda_id,
                    status_destino,
                    criado_em
                FROM historico_demandas
                WHERE demanda_id IN ({placeholders})
                ORDER BY id
                """,
                demanda_ids,
            ).fetchall()
            limite_encerramento = _normalizar_datetime(
                timestamp_encerramento
            )
            eventos = [
                dict(evento)
                for evento in eventos_rows
                if _normalizar_datetime(evento["criado_em"])
                <= limite_encerramento
            ]

        dados_demandas = [
            {
                "demanda_id": demanda["demanda_id"],
                "status_inicio": demanda["status_inicio"],
                "incluido_em": demanda["incluido_em"],
                "tipo_inclusao": demanda["tipo_inclusao"],
            }
            for demanda in demandas
        ]
        pontos_reais = calcular_linha_real_burndown(
            sprint["data_inicio"],
            dados_demandas,
            eventos,
        )
        pontos_ideais = calcular_linha_ideal_burndown(
            sprint["scope_inicial"]
        )
        ideal_por_dia = {
            ponto["dia"]: ponto["trabalho_ideal"]
            for ponto in pontos_ideais
        }
        data_encerramento = _normalizar_datetime(
            timestamp_encerramento
        ).date()

        for ponto in pontos_reais:
            if (
                ponto["dia"] != 0
                and ponto["data_referencia"] > data_encerramento
            ):
                continue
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
                (
                    sprint["id"],
                    ponto["dia"],
                    ponto["data_referencia"].isoformat(),
                    ponto["trabalho_restante"],
                    ideal_por_dia[ponto["dia"]],
                ),
            )

    return {
        "id": sprint["id"],
        "encerrada_em": timestamp_encerramento,
        "concluidas": concluidas,
        "pendentes": pendentes,
    }


def obter_sprint_ativa(db_path: Path = DB_PATH) -> dict | None:
    """Recupera a Sprint ativa, quando existir."""
    with _connection(db_path) as connection:
        row = connection.execute(
            """
            SELECT
                id,
                data_inicio,
                data_fim_prevista,
                encerrada_em,
                status,
                scope_inicial
            FROM sprints
            WHERE status = 'ativa'
            """
        ).fetchone()
    return dict(row) if row is not None else None


def listar_demandas_sprint(
    sprint_id: int,
    db_path: Path = DB_PATH,
) -> list[dict]:
    """Lista as demandas associadas a uma Sprint."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                sd.sprint_id,
                sd.demanda_id,
                d.titulo,
                d.descricao,
                d.status,
                sd.incluido_em,
                sd.tipo_inclusao,
                sd.status_inicio,
                sd.status_encerramento,
                sd.concluida_na_sprint
            FROM sprint_demandas AS sd
            JOIN demandas AS d ON d.id = sd.demanda_id
            WHERE sd.sprint_id = ?
            ORDER BY sd.demanda_id
            """,
            (sprint_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def listar_sprints_encerradas(db_path: Path = DB_PATH) -> list[dict]:
    """Lista Sprints encerradas em ordem crescente de identificador."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                id,
                data_inicio,
                data_fim_prevista,
                encerrada_em,
                status,
                scope_inicial
            FROM sprints
            WHERE status = 'encerrada'
            ORDER BY id
            """
        ).fetchall()
    return [dict(row) for row in rows]


def obter_burndown_sprint(
    sprint_id: int,
    db_path: Path = DB_PATH,
) -> list[dict]:
    """Recupera os dados persistidos do Burndown de uma Sprint."""
    with _connection(db_path) as connection:
        rows = connection.execute(
            """
            SELECT
                sprint_id,
                dia,
                data_referencia,
                trabalho_restante,
                trabalho_ideal
            FROM sprint_burndown_dias
            WHERE sprint_id = ?
            ORDER BY dia
            """,
            (sprint_id,),
        ).fetchall()
    return [dict(row) for row in rows]
