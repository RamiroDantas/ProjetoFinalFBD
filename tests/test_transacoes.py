from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest

from peteats.db import ReferenciaInvalida, RegraNegocioError, abrir_conexao
from peteats.schemas import (
    CadastroPetCompletoCreate,
    PetCreate,
    PlanoDietaCreate,
    RegistroConsumoCreate,
)
from peteats.services import Servicos


def _contar_linhas(dsn: str, tabela: str) -> int:
    with abrir_conexao(dsn) as conn:
        row = conn.execute(f"SELECT COUNT(*) AS total FROM peteats.{tabela}").fetchone()
        assert row is not None
        return int(row["total"])


def test_cadastrar_pet_completo_sucesso(servicos: Servicos, dsn_povoado: str) -> None:
    pets_antes = _contar_linhas(dsn_povoado, "pet")
    tutores_antes = _contar_linhas(dsn_povoado, "tutor_pet")
    dietas_antes = _contar_linhas(dsn_povoado, "plano_dieta")

    resultado = servicos.pets.cadastrar_pet_completo(
        CadastroPetCompletoCreate(
            id_usuario_tutor=1,
            tipo_permissao="Principal",
            pet=PetCreate(nome="Kiko", especie="Gato", raca="SRD", peso_kg=Decimal("4.10")),
            plano_dieta=PlanoDietaCreate(
                meta_comida_gramas=Decimal("60.00"),
                meta_agua_ml=Decimal("240.00"),
                data_vigencia=date(2026, 10, 10),
            ),
        )
    )

    assert resultado.pet.nome == "Kiko"
    assert resultado.tutor.id_pet == resultado.pet.id_pet
    assert resultado.plano_dieta.id_pet == resultado.pet.id_pet
    assert resultado.plano_dieta.ativo is True

    assert _contar_linhas(dsn_povoado, "pet") == pets_antes + 1
    assert _contar_linhas(dsn_povoado, "tutor_pet") == tutores_antes + 1
    assert _contar_linhas(dsn_povoado, "plano_dieta") == dietas_antes + 1


def test_cadastrar_pet_completo_rollback_tutor_inexistente(
    servicos: Servicos, dsn_povoado: str
) -> None:
    pets_antes = _contar_linhas(dsn_povoado, "pet")
    tutores_antes = _contar_linhas(dsn_povoado, "tutor_pet")
    dietas_antes = _contar_linhas(dsn_povoado, "plano_dieta")

    with pytest.raises(ReferenciaInvalida, match="usuário tutor"):
        servicos.pets.cadastrar_pet_completo(
            CadastroPetCompletoCreate(
                id_usuario_tutor=999999,
                tipo_permissao="Principal",
                pet=PetCreate(nome="Fantasma", especie="Cao", peso_kg=Decimal("10.00")),
                plano_dieta=PlanoDietaCreate(
                    meta_comida_gramas=Decimal("200.00"),
                    meta_agua_ml=Decimal("800.00"),
                    data_vigencia=date(2026, 10, 10),
                ),
            )
        )

    # Nada deve ter sido gravado em nenhuma tabela
    assert _contar_linhas(dsn_povoado, "pet") == pets_antes
    assert _contar_linhas(dsn_povoado, "tutor_pet") == tutores_antes
    assert _contar_linhas(dsn_povoado, "plano_dieta") == dietas_antes


def test_cadastrar_pet_completo_rollback_regra_negocio(
    servicos: Servicos, dsn_povoado: str
) -> None:
    pets_antes = _contar_linhas(dsn_povoado, "pet")
    tutores_antes = _contar_linhas(dsn_povoado, "tutor_pet")
    dietas_antes = _contar_linhas(dsn_povoado, "plano_dieta")

    with pytest.raises(RegraNegocioError, match="meta positiva"):
        servicos.pets.cadastrar_pet_completo(
            CadastroPetCompletoCreate(
                id_usuario_tutor=1,
                tipo_permissao="Principal",
                pet=PetCreate(nome="ZeroMeta", especie="Gato", peso_kg=Decimal("3.50")),
                plano_dieta=PlanoDietaCreate(
                    meta_comida_gramas=Decimal("0"),
                    meta_agua_ml=Decimal("0"),
                    data_vigencia=date(2026, 10, 10),
                ),
            )
        )

    assert _contar_linhas(dsn_povoado, "pet") == pets_antes
    assert _contar_linhas(dsn_povoado, "tutor_pet") == tutores_antes
    assert _contar_linhas(dsn_povoado, "plano_dieta") == dietas_antes


def test_substituir_plano_dieta_sucesso_e_rollback(
    servicos: Servicos, dsn_povoado: str
) -> None:
    novo = servicos.planos_dieta.substituir_plano(
        1,
        PlanoDietaCreate(
            meta_comida_gramas=Decimal("380.00"),
            meta_agua_ml=Decimal("1600.00"),
            data_vigencia=date(2026, 10, 15),
        ),
    )
    assert novo.ativo is True
    planos = servicos.planos_dieta.listar_por_pet(1)
    ativos = [p for p in planos if p.ativo]
    assert len(ativos) == 1
    assert ativos[0].id_dieta == novo.id_dieta

    # Falha na substituição: plano ativo anterior deve continuar ativo após rollback
    with pytest.raises(RegraNegocioError):
        servicos.planos_dieta.substituir_plano(
            1,
            PlanoDietaCreate(
                meta_comida_gramas=Decimal("0"),
                meta_agua_ml=Decimal("0"),
                data_vigencia=date(2026, 10, 20),
            ),
        )

    planos_pos_erro = servicos.planos_dieta.listar_por_pet(1)
    ativos_pos_erro = [p for p in planos_pos_erro if p.ativo]
    assert len(ativos_pos_erro) == 1
    assert ativos_pos_erro[0].id_dieta == novo.id_dieta


def test_registrar_lote_consumo_rollback_total(servicos: Servicos, dsn_povoado: str) -> None:
    consumos_antes = _contar_linhas(dsn_povoado, "registro_consumo")

    lote_com_falha = [
        RegistroConsumoCreate(
            id_dispositivo=1,
            id_pet=1,
            tipo_alimento="Racao",
            data_hora_inicio=datetime(2026, 10, 10, 8, 0, 0),
            data_hora_fim=datetime(2026, 10, 10, 8, 5, 0),
            quantidade_consumida_gramas=Decimal("50.00"),
        ),
        RegistroConsumoCreate(
            id_dispositivo=99999,  # FK inexistente no segundo item
            id_pet=1,
            tipo_alimento="Agua",
            data_hora_inicio=datetime(2026, 10, 10, 9, 0, 0),
            data_hora_fim=datetime(2026, 10, 10, 9, 2, 0),
            quantidade_consumida_gramas=Decimal("80.00"),
        ),
    ]

    with pytest.raises(ReferenciaInvalida, match="dispositivo"):
        servicos.consumos.registrar_lote(lote_com_falha)

    # Primeiro registro também deve ter sido revertido
    assert _contar_linhas(dsn_povoado, "registro_consumo") == consumos_antes
