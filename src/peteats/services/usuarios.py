from __future__ import annotations

from peteats.db import NaoEncontrado, RegraNegocioError, abrir_conexao
from peteats.repositories.usuarios import UsuarioRepository
from peteats.schemas import Paginacao, UsuarioCreate, UsuarioFiltro, UsuarioOut, UsuarioUpdate


class UsuarioService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._repo = UsuarioRepository()

    def criar(self, dados: UsuarioCreate) -> UsuarioOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._repo.inserir(
                    conn,
                    nome=dados.nome,
                    email=dados.email,
                    hash_senha=dados.hash_senha,
                    telefone=dados.telefone,
                )
        return UsuarioOut.model_validate(row)

    def obter(self, id_usuario: int) -> UsuarioOut:
        with abrir_conexao(self._conninfo) as conn:
            row = self._repo.obter_por_id(conn, id_usuario)
        if row is None:
            raise NaoEncontrado("Usuário", id_usuario)
        return UsuarioOut.model_validate(row)

    def listar(
        self,
        filtro: UsuarioFiltro | None = None,
        paginacao: Paginacao | None = None,
    ) -> list[UsuarioOut]:
        filtro = filtro or UsuarioFiltro()
        paginacao = paginacao or Paginacao()
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.listar(
                conn,
                nome=filtro.nome,
                email=filtro.email,
                limite=paginacao.limite,
                deslocamento=paginacao.deslocamento,
            )
        return [UsuarioOut.model_validate(r) for r in rows]

    def atualizar(self, id_usuario: int, dados: UsuarioUpdate) -> UsuarioOut:
        campos = dados.model_fields_set
        if not campos:
            raise RegraNegocioError("Informe ao menos um campo para atualizar o usuário.")
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._repo.atualizar(
                    conn,
                    id_usuario,
                    nome=dados.nome if "nome" in campos else None,
                    email=dados.email if "email" in campos else None,
                    telefone=dados.telefone if "telefone" in campos else None,
                    atualizar_telefone="telefone" in campos,
                )
        if row is None:
            raise NaoEncontrado("Usuário", id_usuario)
        return UsuarioOut.model_validate(row)

    def remover(self, id_usuario: int) -> None:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                removido = self._repo.remover(conn, id_usuario)
        if not removido:
            raise NaoEncontrado("Usuário", id_usuario)
