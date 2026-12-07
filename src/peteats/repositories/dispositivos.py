from __future__ import annotations

from datetime import date
from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_remocao, executar_todos, executar_um


class DispositivoRepository:
    def inserir(
        self,
        conn: Connection,
        *,
        mac_address: str,
        modelo: str,
        firmware_versao: str,
        data_ativacao: date,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/dispositivo_inserir.sql",
            {
                "mac_address": mac_address,
                "modelo": modelo,
                "firmware_versao": firmware_versao,
                "data_ativacao": data_ativacao,
            },
        )
        assert row is not None
        return row

    def obter_por_id(self, conn: Connection, id_dispositivo: int) -> dict[str, Any] | None:
        return executar_um(
            conn,
            "consultas/dispositivo_por_id.sql",
            {"id_dispositivo": id_dispositivo},
        )

    def listar(
        self,
        conn: Connection,
        *,
        modelo: str | None,
        firmware_versao: str | None,
        limite: int,
        deslocamento: int,
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "consultas/dispositivo_listar.sql",
            {
                "modelo": modelo,
                "firmware_versao": firmware_versao,
                "limite": limite,
                "deslocamento": deslocamento,
            },
        )

    def atualizar(
        self,
        conn: Connection,
        id_dispositivo: int,
        *,
        modelo: str | None,
        firmware_versao: str | None,
    ) -> dict[str, Any] | None:
        return executar_um(
            conn,
            "consultas/dispositivo_atualizar.sql",
            {
                "id_dispositivo": id_dispositivo,
                "modelo": modelo,
                "firmware_versao": firmware_versao,
            },
        )

    def remover(self, conn: Connection, id_dispositivo: int) -> bool:
        row = executar_remocao(
            conn,
            "consultas/dispositivo_remover.sql",
            {"id_dispositivo": id_dispositivo},
        )
        return row is not None
