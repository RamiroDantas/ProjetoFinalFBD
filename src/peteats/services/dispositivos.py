from __future__ import annotations

from peteats.db import NaoEncontrado, RegraNegocioError, abrir_conexao
from peteats.repositories.dispositivos import DispositivoRepository
from peteats.schemas import (
    DispositivoCreate,
    DispositivoFiltro,
    DispositivoOut,
    DispositivoUpdate,
    Paginacao,
)


class DispositivoService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._repo = DispositivoRepository()

    def criar(self, dados: DispositivoCreate) -> DispositivoOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._repo.inserir(
                    conn,
                    mac_address=dados.mac_address,
                    modelo=dados.modelo,
                    firmware_versao=dados.firmware_versao,
                    data_ativacao=dados.data_ativacao,
                )
        return DispositivoOut.model_validate(row)

    def obter(self, id_dispositivo: int) -> DispositivoOut:
        with abrir_conexao(self._conninfo) as conn:
            row = self._repo.obter_por_id(conn, id_dispositivo)
        if row is None:
            raise NaoEncontrado("Dispositivo", id_dispositivo)
        return DispositivoOut.model_validate(row)

    def listar(
        self,
        filtro: DispositivoFiltro | None = None,
        paginacao: Paginacao | None = None,
    ) -> list[DispositivoOut]:
        filtro = filtro or DispositivoFiltro()
        paginacao = paginacao or Paginacao()
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.listar(
                conn,
                modelo=filtro.modelo,
                firmware_versao=filtro.firmware_versao,
                limite=paginacao.limite,
                deslocamento=paginacao.deslocamento,
            )
        return [DispositivoOut.model_validate(r) for r in rows]

    def atualizar(self, id_dispositivo: int, dados: DispositivoUpdate) -> DispositivoOut:
        campos = dados.model_fields_set
        if not campos:
            raise RegraNegocioError("Informe ao menos um campo para atualizar o dispositivo.")
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._repo.atualizar(
                    conn,
                    id_dispositivo,
                    modelo=dados.modelo if "modelo" in campos else None,
                    firmware_versao=dados.firmware_versao if "firmware_versao" in campos else None,
                )
        if row is None:
            raise NaoEncontrado("Dispositivo", id_dispositivo)
        return DispositivoOut.model_validate(row)

    def remover(self, id_dispositivo: int) -> None:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                removido = self._repo.remover(conn, id_dispositivo)
        if not removido:
            raise NaoEncontrado("Dispositivo", id_dispositivo)
