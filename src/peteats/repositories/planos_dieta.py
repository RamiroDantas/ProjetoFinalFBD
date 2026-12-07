from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_comando, executar_todos, executar_um


class PlanoDietaRepository:
    def inserir(
        self,
        conn: Connection,
        *,
        id_pet: int,
        meta_comida_gramas: Decimal,
        meta_agua_ml: Decimal,
        data_vigencia: date,
        ativo: bool = True,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/plano_dieta_inserir.sql",
            {
                "id_pet": id_pet,
                "meta_comida_gramas": meta_comida_gramas,
                "meta_agua_ml": meta_agua_ml,
                "data_vigencia": data_vigencia,
                "ativo": ativo,
            },
        )
        assert row is not None
        return row

    def desativar_ativos_do_pet(self, conn: Connection, id_pet: int) -> int:
        return executar_comando(
            conn,
            "consultas/plano_dieta_desativar_ativos.sql",
            {"id_pet": id_pet},
        )

    def listar_por_pet(self, conn: Connection, id_pet: int) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "consultas/plano_dieta_listar_por_pet.sql",
            {"id_pet": id_pet},
        )
