from __future__ import annotations

from typing import Any

from psycopg import Connection

from peteats.repositories.base import executar_remocao, executar_todos, executar_um


class UsuarioRepository:
    def inserir(
        self,
        conn: Connection,
        *,
        nome: str,
        email: str,
        hash_senha: str,
        telefone: str | None,
    ) -> dict[str, Any]:
        row = executar_um(
            conn,
            "consultas/usuario_inserir.sql",
            {
                "nome": nome,
                "email": email,
                "hash_senha": hash_senha,
                "telefone": telefone,
            },
        )
        assert row is not None
        return row

    def obter_por_id(self, conn: Connection, id_usuario: int) -> dict[str, Any] | None:
        return executar_um(conn, "consultas/usuario_por_id.sql", {"id_usuario": id_usuario})

    def obter_por_email(self, conn: Connection, email: str) -> dict[str, Any] | None:
        return executar_um(conn, "consultas/usuario_por_email.sql", {"email": email})

    def listar(
        self,
        conn: Connection,
        *,
        nome: str | None,
        email: str | None,
        limite: int,
        deslocamento: int,
    ) -> list[dict[str, Any]]:
        return executar_todos(
            conn,
            "consultas/usuario_listar.sql",
            {"nome": nome, "email": email, "limite": limite, "deslocamento": deslocamento},
        )

    def atualizar(
        self,
        conn: Connection,
        id_usuario: int,
        *,
        nome: str | None,
        email: str | None,
        telefone: str | None,
        atualizar_telefone: bool,
    ) -> dict[str, Any] | None:
        return executar_um(
            conn,
            "consultas/usuario_atualizar.sql",
            {
                "id_usuario": id_usuario,
                "nome": nome,
                "email": email,
                "telefone": telefone,
                "atualizar_telefone": atualizar_telefone,
            },
        )

    def remover(self, conn: Connection, id_usuario: int) -> bool:
        row = executar_remocao(conn, "consultas/usuario_remover.sql", {"id_usuario": id_usuario})
        return row is not None
