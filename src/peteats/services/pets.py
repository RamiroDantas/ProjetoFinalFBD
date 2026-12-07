from __future__ import annotations

from datetime import date

from peteats.db import NaoEncontrado, RegraNegocioError, abrir_conexao
from peteats.repositories.pets import PetRepository
from peteats.repositories.planos_dieta import PlanoDietaRepository
from peteats.schemas import (
    CadastroPetCompletoCreate,
    CadastroPetCompletoOut,
    Paginacao,
    PetCreate,
    PetFiltro,
    PetOut,
    PetUpdate,
    PlanoDietaOut,
    TutorPetCreate,
    TutorPetOut,
)


class PetService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._pet_repo = PetRepository()
        self._plano_repo = PlanoDietaRepository()

    def criar(self, dados: PetCreate) -> PetOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._pet_repo.inserir(
                    conn,
                    nome=dados.nome,
                    especie=dados.especie,
                    raca=dados.raca,
                    data_nascimento=dados.data_nascimento,
                    peso_kg=dados.peso_kg,
                )
        return PetOut.model_validate(row)

    def obter(self, id_pet: int) -> PetOut:
        with abrir_conexao(self._conninfo) as conn:
            row = self._pet_repo.obter_por_id(conn, id_pet)
        if row is None:
            raise NaoEncontrado("Pet", id_pet)
        return PetOut.model_validate(row)

    def listar(
        self,
        filtro: PetFiltro | None = None,
        paginacao: Paginacao | None = None,
    ) -> list[PetOut]:
        filtro = filtro or PetFiltro()
        paginacao = paginacao or Paginacao()
        with abrir_conexao(self._conninfo) as conn:
            rows = self._pet_repo.listar(
                conn,
                especie=filtro.especie,
                nome=filtro.nome,
                limite=paginacao.limite,
                deslocamento=paginacao.deslocamento,
            )
        return [PetOut.model_validate(r) for r in rows]

    def atualizar(self, id_pet: int, dados: PetUpdate) -> PetOut:
        campos = dados.model_fields_set
        if not campos:
            raise RegraNegocioError("Informe ao menos um campo para atualizar o pet.")
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._pet_repo.atualizar(
                    conn,
                    id_pet,
                    nome=dados.nome if "nome" in campos else None,
                    especie=dados.especie if "especie" in campos else None,
                    raca=dados.raca if "raca" in campos else None,
                    atualizar_raca="raca" in campos,
                    data_nascimento=dados.data_nascimento if "data_nascimento" in campos else None,
                    atualizar_data_nascimento="data_nascimento" in campos,
                    peso_kg=dados.peso_kg if "peso_kg" in campos else None,
                    atualizar_peso_kg="peso_kg" in campos,
                )
        if row is None:
            raise NaoEncontrado("Pet", id_pet)
        return PetOut.model_validate(row)

    def remover(self, id_pet: int) -> None:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                removido = self._pet_repo.remover(conn, id_pet)
        if not removido:
            raise NaoEncontrado("Pet", id_pet)

    def vincular_tutor(self, dados: TutorPetCreate) -> TutorPetOut:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                row = self._pet_repo.vincular_tutor(
                    conn,
                    id_usuario=dados.id_usuario,
                    id_pet=dados.id_pet,
                    tipo_permissao=dados.tipo_permissao,
                    data_inicio=dados.data_inicio,
                )
        return TutorPetOut.model_validate(row)

    def cadastrar_pet_completo(
        self, dados: CadastroPetCompletoCreate
    ) -> CadastroPetCompletoOut:
        # pet + tutor + plano numa transação só; qualquer erro desfaz tudo
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                pet_row = self._pet_repo.inserir(
                    conn,
                    nome=dados.pet.nome,
                    especie=dados.pet.especie,
                    raca=dados.pet.raca,
                    data_nascimento=dados.pet.data_nascimento,
                    peso_kg=dados.pet.peso_kg,
                )
                id_pet = pet_row["id_pet"]

                tutor_row = self._pet_repo.vincular_tutor(
                    conn,
                    id_usuario=dados.id_usuario_tutor,
                    id_pet=id_pet,
                    tipo_permissao=dados.tipo_permissao,
                    data_inicio=date.today(),
                )

                if dados.plano_dieta.meta_comida_gramas == 0 and dados.plano_dieta.meta_agua_ml == 0:
                    raise RegraNegocioError(
                        "O plano de dieta deve definir ao menos uma meta positiva (comida ou água)."
                    )

                plano_row = self._plano_repo.inserir(
                    conn,
                    id_pet=id_pet,
                    meta_comida_gramas=dados.plano_dieta.meta_comida_gramas,
                    meta_agua_ml=dados.plano_dieta.meta_agua_ml,
                    data_vigencia=dados.plano_dieta.data_vigencia,
                    ativo=True,
                )

        return CadastroPetCompletoOut(
            pet=PetOut.model_validate(pet_row),
            tutor=TutorPetOut.model_validate(tutor_row),
            plano_dieta=PlanoDietaOut.model_validate(plano_row),
        )
