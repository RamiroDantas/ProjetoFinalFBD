from __future__ import annotations

from peteats.db import RegraNegocioError, abrir_conexao
from peteats.repositories.consumos import ConsumoRepository
from peteats.schemas import ConsumoFiltro, Paginacao, RegistroConsumoCreate, RegistroConsumoOut


class ConsumoService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._repo = ConsumoRepository()

    def registrar(self, dados: RegistroConsumoCreate) -> RegistroConsumoOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._repo.inserir(
                    conn,
                    id_dispositivo=dados.id_dispositivo,
                    id_pet=dados.id_pet,
                    tipo_alimento=dados.tipo_alimento,
                    data_hora_inicio=dados.data_hora_inicio,
                    data_hora_fim=dados.data_hora_fim,
                    quantidade_consumida_gramas=dados.quantidade_consumida_gramas,
                )
        return RegistroConsumoOut.model_validate(row)

    def registrar_lote(self, itens: list[RegistroConsumoCreate]) -> list[RegistroConsumoOut]:
        if not itens:
            raise RegraNegocioError("Informe ao menos um registro de consumo no lote.")
        inseridos: list[RegistroConsumoOut] = []
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                for item in itens:
                    row = self._repo.inserir(
                        conn,
                        id_dispositivo=item.id_dispositivo,
                        id_pet=item.id_pet,
                        tipo_alimento=item.tipo_alimento,
                        data_hora_inicio=item.data_hora_inicio,
                        data_hora_fim=item.data_hora_fim,
                        quantidade_consumida_gramas=item.quantidade_consumida_gramas,
                    )
                    inseridos.append(RegistroConsumoOut.model_validate(row))
        return inseridos

    def listar(
        self,
        filtro: ConsumoFiltro | None = None,
        paginacao: Paginacao | None = None,
    ) -> list[RegistroConsumoOut]:
        filtro = filtro or ConsumoFiltro()
        paginacao = paginacao or Paginacao()
        with abrir_conexao(self._conninfo) as conn:
            rows = self._repo.listar(
                conn,
                id_pet=filtro.id_pet,
                id_dispositivo=filtro.id_dispositivo,
                tipo_alimento=filtro.tipo_alimento,
                limite=paginacao.limite,
                deslocamento=paginacao.deslocamento,
            )
        return [RegistroConsumoOut.model_validate(r) for r in rows]
