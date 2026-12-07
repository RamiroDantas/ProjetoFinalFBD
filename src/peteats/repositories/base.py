from __future__ import annotations

from collections.abc import Mapping
from typing import Any

from psycopg import Connection

from peteats.db import carregar_sql, tratar_erros_banco


def executar_um(
    conn: Connection,
    arquivo_sql: str,
    params: Mapping[str, Any] | None = None,
) -> dict[str, Any] | None:
    sql = carregar_sql(arquivo_sql)
    with tratar_erros_banco():
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchone()


def executar_todos(
    conn: Connection,
    arquivo_sql: str,
    params: Mapping[str, Any] | None = None,
) -> list[dict[str, Any]]:
    sql = carregar_sql(arquivo_sql)
    with tratar_erros_banco():
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            return list(cur.fetchall())


def executar_comando(
    conn: Connection,
    arquivo_sql: str,
    params: Mapping[str, Any] | None = None,
) -> int:
    sql = carregar_sql(arquivo_sql)
    with tratar_erros_banco():
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.rowcount


def executar_remocao(
    conn: Connection,
    arquivo_sql: str,
    params: Mapping[str, Any] | None = None,
) -> dict[str, Any] | None:
    sql = carregar_sql(arquivo_sql)
    with tratar_erros_banco(remocao=True):
        with conn.cursor() as cur:
            cur.execute(sql, params or {})
            return cur.fetchone()
