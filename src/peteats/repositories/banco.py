from __future__ import annotations

from psycopg import Connection

from peteats.db import executar_script_sql
from peteats.repositories.base import executar_um


class BancoRepository:
    def esquema_existe(self, conn: Connection) -> bool:
        row = executar_um(conn, "ddl/esquema_existe.sql")
        return bool(row and row["existe"])

    def remover_esquema(self, conn: Connection) -> None:
        executar_script_sql(conn, "ddl/remover_esquema.sql")

    def criar_esquema(self, conn: Connection) -> None:
        executar_script_sql(conn, "ddl/esquema.sql")

    def povoar(self, conn: Connection) -> None:
        executar_script_sql(conn, "ddl/dados.sql")

    def limpar(self, conn: Connection) -> None:
        executar_script_sql(conn, "ddl/limpar.sql")
