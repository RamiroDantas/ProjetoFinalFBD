from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Any

import psycopg
from pydantic import BaseModel, ValidationError

from peteats.db import (
    DadosInvalidos,
    Duplicidade,
    ErroDominio,
    NaoEncontrado,
    ReferenciaInvalida,
    RegraNegocioError,
)
from peteats.schemas import (
    TAMANHO_PAGINA_PADRAO,
    CadastroPetCompletoCreate,
    ConsumoFiltro,
    DispositivoCreate,
    DispositivoFiltro,
    DispositivoUpdate,
    Paginacao,
    PetCreate,
    PetFiltro,
    PetUpdate,
    PlanoDietaCreate,
    RegistroConsumoCreate,
    UsuarioCreate,
    UsuarioFiltro,
    UsuarioUpdate,
    formatar_erros_validacao,
)
from peteats.services import Servicos

# 2 = erro de argumentos (gerado pelo próprio argparse)
EXIT_OK = 0
EXIT_VALIDACAO = 3
EXIT_NAO_ENCONTRADO = 4
EXIT_CONFLITO = 5
EXIT_BANCO = 6


def _serializar(obj: Any) -> Any:
    if isinstance(obj, BaseModel):
        return obj.model_dump(mode="json")
    if isinstance(obj, list):
        return [_serializar(item) for item in obj]
    return obj


def _exibir(resultado: Any, como_json: bool) -> None:
    if resultado is None:
        return
    if como_json:
        print(json.dumps(_serializar(resultado), ensure_ascii=False, indent=2, default=str))
        return
    if isinstance(resultado, str):
        print(resultado)
        return
    if isinstance(resultado, list):
        if not resultado:
            print("(nenhum registro)")
            return
        linhas = [_serializar(item) for item in resultado]
        colunas = list(linhas[0].keys())
        larguras = [
            max(len(col), *(len(str(linha.get(col, ""))) for linha in linhas))
            for col in colunas
        ]
        fmt = "  ".join(f"{{:<{w}}}" for w in larguras)
        print(fmt.format(*colunas))
        print(fmt.format(*("-" * w for w in larguras)))
        for linha in linhas:
            print(fmt.format(*(str(linha.get(col, "")) for col in colunas)))
        return
    dados = _serializar(resultado)
    if isinstance(dados, dict):
        for chave, valor in dados.items():
            print(f"{chave}: {valor}")
        return
    print(dados)


def _campos_informados(ns: argparse.Namespace, nomes: list[str]) -> dict[str, Any]:
    return {nome: getattr(ns, nome) for nome in nomes if getattr(ns, nome) is not None}


def _remover(remover, recurso: str, id_: int) -> str:
    remover(id_)
    return f"{recurso} {id_} removido."


def _decimal(valor: str) -> Decimal:
    try:
        return Decimal(valor.replace(",", "."))
    except InvalidOperation:
        raise argparse.ArgumentTypeError(f"número decimal inválido: {valor!r}") from None


def _add_paginacao(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--pagina", type=int, default=1, help="Página (começa em 1).")
    parser.add_argument(
        "--tamanho",
        type=int,
        default=TAMANHO_PAGINA_PADRAO,
        help=f"Registros por página (1 a 100, padrão {TAMANHO_PAGINA_PADRAO}).",
    )


def _paginacao(a: argparse.Namespace) -> Paginacao:
    return Paginacao(pagina=a.pagina, tamanho=a.tamanho)


def construir_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="peteats",
        description="CLI do sistema PETEATS integrada ao PostgreSQL.",
    )
    parser.add_argument("--json", action="store_true", help="Exibe a saída em JSON.")
    recursos = parser.add_subparsers(dest="recurso", required=True, metavar="RECURSO")

    def subgrupo(nome: str, ajuda: str) -> argparse._SubParsersAction:
        sp = recursos.add_parser(nome, help=ajuda)
        return sp.add_subparsers(dest="acao", required=True, metavar="ACAO")

    g_banco = subgrupo("banco", "Inicialização e carga do banco PETEATS")
    c = g_banco.add_parser(
        "inicializar",
        help="Cria esquema, tabelas, restrições e visão (sem sobrescrever o que já existe).",
    )
    c.add_argument(
        "--recriar",
        action="store_true",
        help="Apaga o esquema peteats (e TODOS os dados) e o cria de novo.",
    )
    c.set_defaults(handler=lambda s, a, dsn: s.banco.inicializar(recriar=a.recriar))

    c = g_banco.add_parser("povoar", help="Insere os dados iniciais (sem duplicar os existentes).")
    c.set_defaults(handler=lambda s, a, dsn: s.banco.povoar())

    g_usr = subgrupo("usuario", "CRUD de usuários")
    c = g_usr.add_parser("criar", help="Cadastra um usuário.")
    c.add_argument("--nome", required=True)
    c.add_argument("--email", required=True)
    c.add_argument("--hash-senha", required=True, dest="hash_senha")
    c.add_argument("--telefone")
    c.set_defaults(
        handler=lambda s, a, dsn: s.usuarios.criar(
            UsuarioCreate(
                nome=a.nome,
                email=a.email,
                hash_senha=a.hash_senha,
                telefone=a.telefone,
            )
        )
    )

    c = g_usr.add_parser("listar", help="Lista usuários com filtros opcionais e paginação.")
    c.add_argument("--nome", help="Parte do nome (sem diferenciar maiúsculas).")
    c.add_argument("--email", help="Parte do e-mail (sem diferenciar maiúsculas).")
    _add_paginacao(c)
    c.set_defaults(
        handler=lambda s, a, dsn: s.usuarios.listar(
            UsuarioFiltro(nome=a.nome, email=a.email), _paginacao(a)
        )
    )

    c = g_usr.add_parser("obter", help="Obtém usuário por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(handler=lambda s, a, dsn: s.usuarios.obter(a.id))

    c = g_usr.add_parser("atualizar", help="Atualiza campos de um usuário.")
    c.add_argument("id", type=int)
    c.add_argument("--nome")
    c.add_argument("--email")
    c.add_argument("--telefone")
    c.set_defaults(
        handler=lambda s, a, dsn: s.usuarios.atualizar(
            a.id,
            UsuarioUpdate(**_campos_informados(a, ["nome", "email", "telefone"])),
        )
    )

    c = g_usr.add_parser("remover", help="Remove usuário por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(
        handler=lambda s, a, dsn: _remover(s.usuarios.remover, "Usuário", a.id)
    )

    g_pet = subgrupo("pet", "CRUD de pets e cadastro transacional completo")
    c = g_pet.add_parser("criar", help="Cadastra um pet.")
    c.add_argument("--nome", required=True)
    c.add_argument("--especie", required=True, choices=["Cao", "Gato"])
    c.add_argument("--raca")
    c.add_argument("--data-nascimento", dest="data_nascimento")
    c.add_argument("--peso-kg", dest="peso_kg")
    c.set_defaults(
        handler=lambda s, a, dsn: s.pets.criar(
            PetCreate(
                nome=a.nome,
                especie=a.especie,
                raca=a.raca,
                data_nascimento=a.data_nascimento,
                peso_kg=a.peso_kg,
            )
        )
    )

    c = g_pet.add_parser("listar", help="Lista pets com filtros opcionais e paginação.")
    c.add_argument("--especie", choices=["Cao", "Gato"])
    c.add_argument("--nome", help="Parte do nome (sem diferenciar maiúsculas).")
    _add_paginacao(c)
    c.set_defaults(
        handler=lambda s, a, dsn: s.pets.listar(
            PetFiltro(especie=a.especie, nome=a.nome), _paginacao(a)
        )
    )

    c = g_pet.add_parser("obter", help="Obtém pet por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(handler=lambda s, a, dsn: s.pets.obter(a.id))

    c = g_pet.add_parser("atualizar", help="Atualiza campos de um pet.")
    c.add_argument("id", type=int)
    c.add_argument("--nome")
    c.add_argument("--especie", choices=["Cao", "Gato"])
    c.add_argument("--raca")
    c.add_argument("--data-nascimento", dest="data_nascimento")
    c.add_argument("--peso-kg", dest="peso_kg")
    c.set_defaults(
        handler=lambda s, a, dsn: s.pets.atualizar(
            a.id,
            PetUpdate(
                **_campos_informados(
                    a, ["nome", "especie", "raca", "data_nascimento", "peso_kg"]
                )
            ),
        )
    )

    c = g_pet.add_parser("remover", help="Remove pet por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(handler=lambda s, a, dsn: _remover(s.pets.remover, "Pet", a.id))

    c = g_pet.add_parser(
        "cadastrar-completo",
        help="Transação multi-tabela: cria pet, vincula tutor e cria plano de dieta ativo.",
    )
    c.add_argument("--tutor-id", type=int, required=True, dest="tutor_id")
    c.add_argument("--permissao", default="Principal", choices=["Principal", "Compartilhado", "Convidado"])
    c.add_argument("--nome", required=True)
    c.add_argument("--especie", required=True, choices=["Cao", "Gato"])
    c.add_argument("--raca")
    c.add_argument("--peso-kg", dest="peso_kg")
    c.add_argument("--meta-comida", required=True, dest="meta_comida")
    c.add_argument("--meta-agua", required=True, dest="meta_agua")
    c.set_defaults(
        handler=lambda s, a, dsn: s.pets.cadastrar_pet_completo(
            CadastroPetCompletoCreate(
                id_usuario_tutor=a.tutor_id,
                tipo_permissao=a.permissao,
                pet=PetCreate(
                    nome=a.nome,
                    especie=a.especie,
                    raca=a.raca,
                    peso_kg=a.peso_kg,
                ),
                plano_dieta=PlanoDietaCreate(
                    meta_comida_gramas=a.meta_comida,
                    meta_agua_ml=a.meta_agua,
                    data_vigencia=date.today(),
                ),
            )
        )
    )

    g_disp = subgrupo("dispositivo", "CRUD de dispositivos")
    c = g_disp.add_parser("criar", help="Cadastra um dispositivo.")
    c.add_argument("--mac", required=True)
    c.add_argument("--modelo", required=True)
    c.add_argument("--firmware", required=True)
    c.add_argument("--data-ativacao", dest="data_ativacao")
    c.set_defaults(
        handler=lambda s, a, dsn: s.dispositivos.criar(
            DispositivoCreate(
                mac_address=a.mac,
                modelo=a.modelo,
                firmware_versao=a.firmware,
                data_ativacao=a.data_ativacao or date.today(),
            )
        )
    )

    c = g_disp.add_parser("listar", help="Lista dispositivos com filtros opcionais e paginação.")
    c.add_argument("--modelo", help="Parte do modelo (sem diferenciar maiúsculas).")
    c.add_argument("--firmware", dest="firmware_versao", help="Versão exata do firmware.")
    _add_paginacao(c)
    c.set_defaults(
        handler=lambda s, a, dsn: s.dispositivos.listar(
            DispositivoFiltro(modelo=a.modelo, firmware_versao=a.firmware_versao),
            _paginacao(a),
        )
    )

    c = g_disp.add_parser("obter", help="Obtém dispositivo por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(handler=lambda s, a, dsn: s.dispositivos.obter(a.id))

    c = g_disp.add_parser("atualizar", help="Atualiza modelo ou firmware do dispositivo.")
    c.add_argument("id", type=int)
    c.add_argument("--modelo")
    c.add_argument("--firmware", dest="firmware_versao")
    c.set_defaults(
        handler=lambda s, a, dsn: s.dispositivos.atualizar(
            a.id,
            DispositivoUpdate(**_campos_informados(a, ["modelo", "firmware_versao"])),
        )
    )

    c = g_disp.add_parser("remover", help="Remove dispositivo por ID.")
    c.add_argument("id", type=int)
    c.set_defaults(
        handler=lambda s, a, dsn: _remover(s.dispositivos.remover, "Dispositivo", a.id)
    )

    g_dieta = subgrupo("dieta", "Planos de dieta de um pet")
    c = g_dieta.add_parser("listar", help="Lista planos de dieta de um pet.")
    c.add_argument("--pet-id", type=int, required=True, dest="pet_id")
    c.set_defaults(handler=lambda s, a, dsn: s.planos_dieta.listar_por_pet(a.pet_id))

    c = g_dieta.add_parser(
        "substituir",
        help="Transação: desativa plano ativo anterior e cria novo plano ativo.",
    )
    c.add_argument("--pet-id", type=int, required=True, dest="pet_id")
    c.add_argument("--meta-comida", required=True, dest="meta_comida")
    c.add_argument("--meta-agua", required=True, dest="meta_agua")
    c.add_argument("--data-vigencia", dest="data_vigencia")
    c.set_defaults(
        handler=lambda s, a, dsn: s.planos_dieta.substituir_plano(
            a.pet_id,
            PlanoDietaCreate(
                meta_comida_gramas=a.meta_comida,
                meta_agua_ml=a.meta_agua,
                data_vigencia=a.data_vigencia or date.today(),
            ),
        )
    )

    g_cons = subgrupo("consumo", "Registros de consumo")
    c = g_cons.add_parser("registrar", help="Registra um evento de consumo.")
    c.add_argument("--dispositivo-id", type=int, required=True, dest="dispositivo_id")
    c.add_argument("--pet-id", type=int, required=True, dest="pet_id")
    c.add_argument("--tipo", required=True, choices=["Racao", "Agua"])
    c.add_argument("--inicio", required=True, help="ISO-8601, ex.: 2026-09-10T07:00:00")
    c.add_argument("--fim", required=True, help="ISO-8601, ex.: 2026-09-10T07:05:00")
    c.add_argument("--quantidade", required=True)
    c.set_defaults(
        handler=lambda s, a, dsn: s.consumos.registrar(
            RegistroConsumoCreate(
                id_dispositivo=a.dispositivo_id,
                id_pet=a.pet_id,
                tipo_alimento=a.tipo,
                data_hora_inicio=a.inicio,
                data_hora_fim=a.fim,
                quantidade_consumida_gramas=a.quantidade,
            )
        )
    )

    c = g_cons.add_parser("listar", help="Lista registros de consumo com filtros e paginação.")
    c.add_argument("--pet-id", type=int, dest="pet_id")
    c.add_argument("--dispositivo-id", type=int, dest="dispositivo_id")
    c.add_argument("--tipo", choices=["Racao", "Agua"])
    _add_paginacao(c)
    c.set_defaults(
        handler=lambda s, a, dsn: s.consumos.listar(
            ConsumoFiltro(id_pet=a.pet_id, id_dispositivo=a.dispositivo_id, tipo_alimento=a.tipo),
            _paginacao(a),
        )
    )

    g_rel = subgrupo("relatorio", "Consultas analíticas e visão vw_resumo_pet")
    c = g_rel.add_parser("resumo-pets", help="Consulta a visão vw_resumo_pet.")
    c.add_argument("--especie", choices=["Cao", "Gato"])
    c.set_defaults(handler=lambda s, a, dsn: s.relatorios.resumo_pets(especie=a.especie))

    c = g_rel.add_parser(
        "consumo-por-pet",
        help="Relatório com LEFT JOIN, GROUP BY e HAVING (pets com ou sem consumo).",
    )
    c.add_argument("--min-eventos", type=int, default=0, dest="min_eventos")
    c.add_argument("--consumo-minimo", type=_decimal, default=Decimal("0"), dest="consumo_minimo")
    c.set_defaults(
        handler=lambda s, a, dsn: s.relatorios.consumo_por_pet(
            minimo_eventos=a.min_eventos,
            consumo_minimo=a.consumo_minimo,
        )
    )

    c = g_rel.add_parser("comparativo-meta", help="Compara consumo de ração com a meta ativa.")
    c.set_defaults(handler=lambda s, a, dsn: s.relatorios.comparativo_meta_racao())

    c = g_rel.add_parser("consumo-por-tipo", help="Média/mín/máx por tipo de alimento.")
    c.add_argument("--min-registros", type=int, default=1, dest="min_registros")
    c.set_defaults(
        handler=lambda s, a, dsn: s.relatorios.consumo_por_tipo(minimo_registros=a.min_registros)
    )

    return parser


def executar(argv: list[str] | None = None, conninfo: str | None = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    servicos = Servicos(conninfo)

    try:
        resultado = args.handler(servicos, args, conninfo)
        _exibir(resultado, args.json)
        return EXIT_OK
    except ValidationError as exc:
        print("Erro de validação:", file=sys.stderr)
        for msg in formatar_erros_validacao(exc.errors()):
            print(f" - {msg}", file=sys.stderr)
        return EXIT_VALIDACAO
    except (ValueError, InvalidOperation) as exc:
        print(f"Erro de validação: {exc}", file=sys.stderr)
        return EXIT_VALIDACAO
    except DadosInvalidos as exc:
        print(f"Erro de dados: {exc}", file=sys.stderr)
        return EXIT_VALIDACAO
    except NaoEncontrado as exc:
        print(f"Não encontrado: {exc}", file=sys.stderr)
        return EXIT_NAO_ENCONTRADO
    except (Duplicidade, ReferenciaInvalida, RegraNegocioError, ErroDominio) as exc:
        print(f"Erro de negócio/integridade: {exc}", file=sys.stderr)
        return EXIT_CONFLITO
    except psycopg.errors.UndefinedTable:
        print(
            "Erro: esquema PETEATS não encontrado. Execute: peteats banco inicializar",
            file=sys.stderr,
        )
        return EXIT_BANCO
    except psycopg.OperationalError as exc:
        print(f"Erro: banco de dados indisponível ({exc}).", file=sys.stderr)
        return EXIT_BANCO


def main(argv: list[str] | None = None) -> None:
    sys.exit(executar(argv))


if __name__ == "__main__":
    main()
