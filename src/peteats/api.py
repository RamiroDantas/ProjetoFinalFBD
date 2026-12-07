from decimal import Decimal
from typing import Annotated

import psycopg
from fastapi import Depends, FastAPI, Query, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from peteats.db import (
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraNegocioError,
)
from peteats.schemas import (
    TAMANHO_PAGINA_MAXIMO,
    TAMANHO_PAGINA_PADRAO,
    CadastroPetCompletoCreate,
    CadastroPetCompletoOut,
    ComparativoMetaOut,
    ConsumoFiltro,
    ConsumoPorPetRelatorioOut,
    ConsumoPorTipoOut,
    DispositivoCreate,
    DispositivoFiltro,
    DispositivoOut,
    DispositivoUpdate,
    EspeciePet,
    Paginacao,
    PetCreate,
    PetFiltro,
    PetOut,
    PetUpdate,
    PlanoDietaCreate,
    PlanoDietaOut,
    RegistroConsumoCreate,
    RegistroConsumoOut,
    ResumoPetOut,
    TutorPetCreate,
    TipoAlimento,
    TutorPetOut,
    UsuarioCreate,
    UsuarioFiltro,
    UsuarioOut,
    UsuarioUpdate,
    formatar_erros_validacao,
)
from peteats.services import Servicos

STATUS_DOMINIO: dict[type[ErroDominio], int] = {
    NaoEncontrado: 404,
    Duplicidade: 409,
    ReferenciaInvalida: 409,
    DadosInvalidos: 422,
    RegraNegocioError: 422,
}


def obter_servicos(request: Request) -> Servicos:
    return request.app.state.servicos


Svc = Annotated[Servicos, Depends(obter_servicos)]


def obter_paginacao(
    pagina: Annotated[int, Query(ge=1, description="Página (começa em 1).")] = 1,
    tamanho: Annotated[
        int,
        Query(ge=1, le=TAMANHO_PAGINA_MAXIMO, description="Registros por página."),
    ] = TAMANHO_PAGINA_PADRAO,
) -> Paginacao:
    return Paginacao(pagina=pagina, tamanho=tamanho)


Pag = Annotated[Paginacao, Depends(obter_paginacao)]


def criar_app(conninfo: str | None = None) -> FastAPI:
    app = FastAPI(
        title="PETEATS API",
        version="0.1.0",
        description="API REST do sistema PETEATS integrada ao PostgreSQL com Psycopg 3.",
    )
    app.state.servicos = Servicos(conninfo)

    @app.exception_handler(ErroDominio)
    def tratar_erro_dominio(request: Request, exc: ErroDominio) -> JSONResponse:
        status = STATUS_DOMINIO.get(type(exc), 400)
        return JSONResponse(status_code=status, content={"erros": [str(exc)]})

    @app.exception_handler(RequestValidationError)
    def tratar_erro_requisicao(request: Request, exc: RequestValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"erros": formatar_erros_validacao(list(exc.errors()))},
        )

    @app.exception_handler(ValidationError)
    def tratar_erro_pydantic(request: Request, exc: ValidationError) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content={"erros": formatar_erros_validacao(list(exc.errors()))},
        )

    @app.exception_handler(psycopg.errors.UndefinedTable)
    def tratar_esquema_ausente(
        request: Request, exc: psycopg.errors.UndefinedTable
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={
                "erros": ["Esquema PETEATS não inicializado no banco de dados."]
            },
        )

    @app.exception_handler(psycopg.OperationalError)
    def tratar_banco_indisponivel(
        request: Request, exc: psycopg.OperationalError
    ) -> JSONResponse:
        return JSONResponse(
            status_code=503,
            content={"erros": ["Banco de dados temporariamente indisponível."]},
        )

    @app.get("/health")
    def health() -> dict[str, str]:
        return {"status": "ok"}

    @app.post("/usuarios", status_code=201)
    def criar_usuario(payload: UsuarioCreate, s: Svc) -> UsuarioOut:
        return s.usuarios.criar(payload)

    @app.get("/usuarios")
    def listar_usuarios(
        s: Svc, pag: Pag, nome: str | None = None, email: str | None = None
    ) -> list[UsuarioOut]:
        return s.usuarios.listar(UsuarioFiltro(nome=nome, email=email), pag)

    @app.get("/usuarios/{id_usuario}")
    def obter_usuario(id_usuario: int, s: Svc) -> UsuarioOut:
        return s.usuarios.obter(id_usuario)

    @app.patch("/usuarios/{id_usuario}")
    def atualizar_usuario(id_usuario: int, payload: UsuarioUpdate, s: Svc) -> UsuarioOut:
        return s.usuarios.atualizar(id_usuario, payload)

    @app.delete("/usuarios/{id_usuario}", status_code=204)
    def remover_usuario(id_usuario: int, s: Svc) -> None:
        s.usuarios.remover(id_usuario)

    @app.post("/pets", status_code=201)
    def criar_pet(payload: PetCreate, s: Svc) -> PetOut:
        return s.pets.criar(payload)

    @app.post("/pets/completo", status_code=201)
    def cadastrar_pet_completo(
        payload: CadastroPetCompletoCreate, s: Svc
    ) -> CadastroPetCompletoOut:
        return s.pets.cadastrar_pet_completo(payload)

    @app.get("/pets")
    def listar_pets(
        s: Svc, pag: Pag, especie: EspeciePet | None = None, nome: str | None = None
    ) -> list[PetOut]:
        return s.pets.listar(PetFiltro(especie=especie, nome=nome), pag)

    @app.get("/pets/{id_pet}")
    def obter_pet(id_pet: int, s: Svc) -> PetOut:
        return s.pets.obter(id_pet)

    @app.patch("/pets/{id_pet}")
    def atualizar_pet(id_pet: int, payload: PetUpdate, s: Svc) -> PetOut:
        return s.pets.atualizar(id_pet, payload)

    @app.delete("/pets/{id_pet}", status_code=204)
    def remover_pet(id_pet: int, s: Svc) -> None:
        s.pets.remover(id_pet)

    @app.post("/tutores", status_code=201)
    def vincular_tutor(payload: TutorPetCreate, s: Svc) -> TutorPetOut:
        return s.pets.vincular_tutor(payload)

    @app.post("/dispositivos", status_code=201)
    def criar_dispositivo(payload: DispositivoCreate, s: Svc) -> DispositivoOut:
        return s.dispositivos.criar(payload)

    @app.get("/dispositivos")
    def listar_dispositivos(
        s: Svc, pag: Pag, modelo: str | None = None, firmware_versao: str | None = None
    ) -> list[DispositivoOut]:
        return s.dispositivos.listar(
            DispositivoFiltro(modelo=modelo, firmware_versao=firmware_versao), pag
        )

    @app.get("/dispositivos/{id_dispositivo}")
    def obter_dispositivo(id_dispositivo: int, s: Svc) -> DispositivoOut:
        return s.dispositivos.obter(id_dispositivo)

    @app.patch("/dispositivos/{id_dispositivo}")
    def atualizar_dispositivo(
        id_dispositivo: int, payload: DispositivoUpdate, s: Svc
    ) -> DispositivoOut:
        return s.dispositivos.atualizar(id_dispositivo, payload)

    @app.delete("/dispositivos/{id_dispositivo}", status_code=204)
    def remover_dispositivo(id_dispositivo: int, s: Svc) -> None:
        s.dispositivos.remover(id_dispositivo)

    @app.get("/pets/{id_pet}/dietas")
    def listar_dietas(id_pet: int, s: Svc) -> list[PlanoDietaOut]:
        return s.planos_dieta.listar_por_pet(id_pet)

    @app.put("/pets/{id_pet}/dieta-ativa")
    def substituir_dieta_ativa(
        id_pet: int, payload: PlanoDietaCreate, s: Svc
    ) -> PlanoDietaOut:
        return s.planos_dieta.substituir_plano(id_pet, payload)

    @app.post("/consumos", status_code=201)
    def registrar_consumo(payload: RegistroConsumoCreate, s: Svc) -> RegistroConsumoOut:
        return s.consumos.registrar(payload)

    @app.post("/consumos/lote", status_code=201)
    def registrar_consumo_lote(
        payload: list[RegistroConsumoCreate], s: Svc
    ) -> list[RegistroConsumoOut]:
        return s.consumos.registrar_lote(payload)

    @app.get("/consumos")
    def listar_consumos(
        s: Svc,
        pag: Pag,
        id_pet: int | None = None,
        id_dispositivo: int | None = None,
        tipo_alimento: TipoAlimento | None = None,
    ) -> list[RegistroConsumoOut]:
        return s.consumos.listar(
            ConsumoFiltro(
                id_pet=id_pet, id_dispositivo=id_dispositivo, tipo_alimento=tipo_alimento
            ),
            pag,
        )

    @app.get("/relatorios/resumo-pets")
    def relatorio_resumo_pets(
        s: Svc, especie: EspeciePet | None = None
    ) -> list[ResumoPetOut]:
        return s.relatorios.resumo_pets(especie=especie)

    @app.get("/relatorios/consumo-por-pet")
    def relatorio_consumo_por_pet(
        s: Svc,
        minimo_eventos: Annotated[int, Query(ge=0)] = 0,
        consumo_minimo: Annotated[Decimal, Query(ge=0)] = Decimal("0"),
    ) -> list[ConsumoPorPetRelatorioOut]:
        return s.relatorios.consumo_por_pet(
            minimo_eventos=minimo_eventos,
            consumo_minimo=consumo_minimo,
        )

    @app.get("/relatorios/comparativo-meta")
    def relatorio_comparativo_meta(s: Svc) -> list[ComparativoMetaOut]:
        return s.relatorios.comparativo_meta_racao()

    @app.get("/relatorios/consumo-por-tipo")
    def relatorio_consumo_por_tipo(
        s: Svc,
        minimo_registros: Annotated[int, Query(ge=0)] = 1,
    ) -> list[ConsumoPorTipoOut]:
        return s.relatorios.consumo_por_tipo(minimo_registros=minimo_registros)

    return app


app = criar_app()
