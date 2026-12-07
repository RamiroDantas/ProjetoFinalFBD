from __future__ import annotations

from decimal import Decimal
from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_todos


class RelatorioRepository:
    def resumo_pets(self, conn: Connection, especie: str | None = None) -> list[dict[str, Any]]:
        return executar_todos(conn, "relatorios/resumo_pets.sql", {"especie": especie})

    def consumo_por_pet(
        self,
        conn: Connection,
        *,
        minimo_eventos: int = 0,
        consumo_minimo: Decimal = Decimal("0"),
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "relatorios/consumo_por_pet.sql",
            {
                "minimo_eventos": minimo_eventos,
                "consumo_minimo": consumo_minimo,
            },
        )

    def comparativo_meta_racao(self, conn: Connection) -> list[dict[str, Any]]:
        return executar_todos(conn, "relatorios/comparativo_meta_racao.sql")

    def consumo_por_tipo(
        self,
        conn: Connection,
        *,
        minimo_registros: int = 1,
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "relatorios/consumo_por_tipo.sql",
            {"minimo_registros": minimo_registros},
        )
