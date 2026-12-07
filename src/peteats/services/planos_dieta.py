from __future__ import annotations

from peteats.db import NaoEncontrado, RegraNegocioError, abrir_conexao
from peteats.repositories.pets import PetRepository
from peteats.repositories.planos_dieta import PlanoDietaRepository
from peteats.schemas import PlanoDietaCreate, PlanoDietaOut


class PlanoDietaService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._pet_repo = PetRepository()
        self._plano_repo = PlanoDietaRepository()

    def listar_por_pet(self, id_pet: int) -> list[PlanoDietaOut]:
        with abrir_conexao(self._conninfo) as conn:
            if self._pet_repo.obter_por_id(conn, id_pet) is None:
                raise NaoEncontrado("Pet", id_pet)
            rows = self._plano_repo.listar_por_pet(conn, id_pet)
        return [PlanoDietaOut.model_validate(r) for r in rows]

    def substituir_plano(self, id_pet: int, dados: PlanoDietaCreate) -> PlanoDietaOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                if self._pet_repo.obter_por_id(conn, id_pet) is None:
                    raise NaoEncontrado("Pet", id_pet)

                self._plano_repo.desativar_ativos_do_pet(conn, id_pet)

                if dados.meta_comida_gramas == 0 and dados.meta_agua_ml == 0:
                    raise RegraNegocioError(
                        "O novo plano de dieta deve definir ao menos uma meta positiva (comida ou água)."
                    )

                novo = self._plano_repo.inserir(
                    conn,
                    id_pet=id_pet,
                    meta_comida_gramas=dados.meta_comida_gramas,
                    meta_agua_ml=dados.meta_agua_ml,
                    data_vigencia=dados.data_vigencia,
                    ativo=True,
                )
        return PlanoDietaOut.model_validate(novo)
