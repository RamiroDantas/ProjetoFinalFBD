from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_todos, executar_um


class ConsumoRepository:
    def inserir(
        self,
        conn: Connection,
        *,
        id_dispositivo: int,
        id_pet: int,
        tipo_alimento: str,
        data_hora_inicio: datetime,
        data_hora_fim: datetime,
        quantidade_consumida_gramas: Decimal,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/consumo_inserir.sql",
            {
                "id_dispositivo": id_dispositivo,
                "id_pet": id_pet,
                "tipo_alimento": tipo_alimento,
                "data_hora_inicio": data_hora_inicio,
                "data_hora_fim": data_hora_fim,
                "quantidade_consumida_gramas": quantidade_consumida_gramas,
            },
        )
        assert row is not None
        return row

    def listar(
        self,
        conn: Connection,
        *,
        id_pet: int | None,
        id_dispositivo: int | None,
        tipo_alimento: str | None,
        limite: int,
        deslocamento: int,
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "consultas/consumo_listar.sql",
            {
                "id_pet": id_pet,
                "id_dispositivo": id_dispositivo,
                "tipo_alimento": tipo_alimento,
                "limite": limite,
                "deslocamento": deslocamento,
            },
        )
