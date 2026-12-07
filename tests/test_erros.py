from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from peteats.cli import EXIT_CONFLITO, EXIT_VALIDACAO, executar
from peteats.db import (
    DadosInvalidos,
    Duplicidade,
    ReferenciaInvalida,
    abrir_conexao,
    tratar_erros_banco,
)
from peteats.schemas import DispositivoCreate, UsuarioCreate
from peteats.services import Servicos


def test_traducao_unique_email(servicos: Servicos) -> None:
    with pytest.raises(Duplicidade, match="e-mail"):
        servicos.usuarios.criar(
            UsuarioCreate(
                nome="Outra Ana",
                email="ana@email.com",
                hash_senha="hash_dup_001",
            )
        )


def test_traducao_unique_mac_address(servicos: Servicos) -> None:
    with pytest.raises(Duplicidade, match="endereço MAC"):
        servicos.dispositivos.criar(
            DispositivoCreate(
                mac_address="00:1A:2B:3C:4D:01",
                modelo="PETEATS One",
                firmware_versao="1.0.0",
                data_ativacao=date(2026, 10, 1),
            )
        )


def test_traducao_fk_delete_restrict_dispositivo(servicos: Servicos) -> None:
    # Dispositivo 1 tem registro de consumo associado (ON DELETE RESTRICT)
    with pytest.raises(ReferenciaInvalida, match="registros de consumo vinculados"):
        servicos.dispositivos.remover(1)


def test_traducao_check_constraints_direto_no_banco(dsn_povoado: str) -> None:
    with abrir_conexao(dsn_povoado) as conn:
        with pytest.raises(DadosInvalidos, match="peso do pet"):
            with conn.transaction():
                with tratar_erros_banco():
                    conn.execute(
                        "INSERT INTO peteats.pet (nome, especie, peso_kg) VALUES ('X', 'Cao', -2)"
                    )

        with pytest.raises(DadosInvalidos, match="término deve ser maior ou igual"):
            with conn.transaction():
                with tratar_erros_banco():
                    conn.execute(
                        """
                        INSERT INTO peteats.registro_consumo
                            (id_dispositivo, id_pet, tipo_alimento, data_hora_inicio, data_hora_fim, quantidade_consumida_gramas)
                        VALUES (1, 1, 'Racao', %s, %s, %s)
                        """,
                        (
                            datetime(2026, 10, 10, 10, 0, 0),
                            datetime(2026, 10, 10, 9, 0, 0),
                            Decimal("10.00"),
                        ),
                    )


def test_api_status_404_409_422(client: TestClient) -> None:
    # 404
    r404 = client.get("/usuarios/999999")
    assert r404.status_code == 404
    assert "não encontrado" in r404.json()["erros"][0].lower()

    # 409
    r409 = client.post(
        "/usuarios",
        json={
            "nome": "Duplicado",
            "email": "ana@email.com",
            "hash_senha": "hash_valido_123",
        },
    )
    assert r409.status_code == 409
    assert "e-mail" in r409.json()["erros"][0].lower()

    # 422
    r422 = client.post(
        "/pets",
        json={
            "nome": "Rex Inválido",
            "especie": "Peixe",
            "peso_kg": "-5",
        },
    )
    assert r422.status_code == 422
    assert len(r422.json()["erros"]) >= 1


def test_cli_codigos_saida_erro(dsn_povoado: str) -> None:
    # Conflito de duplicidade -> código 5
    code_dup = executar(
        [
            "usuario",
            "criar",
            "--nome",
            "Duplicada",
            "--email",
            "ana@email.com",
            "--hash-senha",
            "hash_1234",
        ],
        conninfo=dsn_povoado,
    )
    assert code_dup == EXIT_CONFLITO

    # Validação Pydantic -> código 3
    code_val = executar(
        [
            "usuario",
            "criar",
            "--nome",
            "Email Ruim",
            "--email",
            "sem-arroba",
            "--hash-senha",
            "hash_1234",
        ],
        conninfo=dsn_povoado,
    )
    assert code_val == EXIT_VALIDACAO
