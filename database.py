from contextlib import contextmanager
import sqlite3
from pathlib import Path
from typing import Iterator


DB_PATH = Path(__file__).resolve().with_name("conecta.db")


class DatabaseError(RuntimeError):
    """Erro ao acessar ou alterar os dados persistidos."""


class MigrationConflictError(DatabaseError):
    """Um ID legado conflita com dados já persistidos."""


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
    with _connection(db_path) as connection:
        cursor = connection.execute(
            """
            INSERT INTO demandas (titulo, descricao, status)
            VALUES (?, ?, ?)
            """,
            (titulo, descricao, status),
        )
        demanda_id = cursor.lastrowid
    return {
        "id": demanda_id,
        "titulo": titulo,
        "descricao": descricao,
        "status": status,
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
