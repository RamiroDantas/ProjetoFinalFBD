from __future__ import annotations

from datetime import date
from decimal import Decimal
from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_remocao, executar_todos, executar_um


class PetRepository:
    def inserir(
        self,
        conn: Connection,
        *,
        nome: str,
        especie: str,
        raca: str | None,
        data_nascimento: date | None,
        peso_kg: Decimal | None,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/pet_inserir.sql",
            {
                "nome": nome,
                "especie": especie,
                "raca": raca,
                "data_nascimento": data_nascimento,
                "peso_kg": peso_kg,
            },
        )
        assert row is not None
        return row

    def obter_por_id(self, conn: Connection, id_pet: int) -> dict[str, Any] | None:
        return executar_um(conn, "consultas/pet_por_id.sql", {"id_pet": id_pet})

    def listar(
        self,
        conn: Connection,
        *,
        especie: str | None,
        nome: str | None,
        limite: int,
        deslocamento: int,
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "consultas/pet_listar.sql",
            {"especie": especie, "nome": nome, "limite": limite, "deslocamento": deslocamento},
        )

    def atualizar(
        self,
        conn: Connection,
        id_pet: int,
        *,
        nome: str | None,
        especie: str | None,
        raca: str | None,
        atualizar_raca: bool,
        data_nascimento: date | None,
        atualizar_data_nascimento: bool,
        peso_kg: Decimal | None,
        atualizar_peso_kg: bool,
    ) -> dict[str, Any] | None:
        return executar_um(
            conn,
            "consultas/pet_atualizar.sql",
            {
                "id_pet": id_pet,
                "nome": nome,
                "especie": especie,
                "raca": raca,
                "atualizar_raca": atualizar_raca,
                "data_nascimento": data_nascimento,
                "atualizar_data_nascimento": atualizar_data_nascimento,
                "peso_kg": peso_kg,
                "atualizar_peso_kg": atualizar_peso_kg,
            },
        )

    def remover(self, conn: Connection, id_pet: int) -> bool:
        row = executar_remocao(conn, "consultas/pet_remover.sql", {"id_pet": id_pet})
        return row is not None

    def vincular_tutor(
        self,
        conn: Connection,
        *,
        id_usuario: int,
        id_pet: int,
        tipo_permissao: str,
        data_inicio: date,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/tutor_pet_inserir.sql",
            {
                "id_usuario": id_usuario,
                "id_pet": id_pet,
                "tipo_permissao": tipo_permissao,
                "data_inicio": data_inicio,
            },
        )
        assert row is not None
        return row

    def listar_tutores(self, conn: Connection, id_pet: int) -> list[dict[str, Any]]:
        return executar_todos(conn, "consultas/tutor_pet_por_pet.sql", {"id_pet": id_pet})
