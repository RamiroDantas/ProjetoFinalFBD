from __future__ import annotations

from decimal import Decimal

from peteats.db import abrir_conexao
from peteats.repositories.relatorios import RelatorioRepository
from peteats.schemas import (
    ComparativoMetaOut,
    ConsumoPorPetRelatorioOut,
    ConsumoPorTipoOut,
    ResumoPetOut,
)


class RelatorioService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._repo = RelatorioRepository()

    def resumo_pets(self, especie: str | None = None) -> list[ResumoPetOut]:
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.resumo_pets(conn, especie=especie)
        return [ResumoPetOut.model_validate(r) for r in rows]

    def consumo_por_pet(
        self,
        *,
        minimo_eventos: int = 0,
        consumo_minimo: Decimal = Decimal("0"),
    ) -> list[ConsumoPorPetRelatorioOut]:
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.consumo_por_pet(
                conn,
                minimo_eventos=minimo_eventos,
                consumo_minimo=consumo_minimo,
            )
        return [ConsumoPorPetRelatorioOut.model_validate(r) for r in rows]

    def comparativo_meta_racao(self) -> list[ComparativoMetaOut]:
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.comparativo_meta_racao(conn)
        return [ComparativoMetaOut.model_validate(r) for r in rows]

    def consumo_por_tipo(self, minimo_registros: int = 1) -> list[ConsumoPorTipoOut]:
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.consumo_por_tipo(conn, minimo_registros=minimo_registros)
        return [ConsumoPorTipoOut.model_validate(r) for r in rows]
