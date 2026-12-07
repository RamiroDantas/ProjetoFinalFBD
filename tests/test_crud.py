from __future__ import annotations

from datetime import date
from decimal import Decimal

import pytest
from fastapi.testclient import TestClient

from peteats.cli import EXIT_NAO_ENCONTRADO, EXIT_OK, executar
from peteats.db import NaoEncontrado
from peteats.schemas import (
    DispositivoCreate,
    DispositivoUpdate,
    PetCreate,
    PetUpdate,
    UsuarioCreate,
    UsuarioUpdate,
)
from peteats.services import Servicos


def test_crud_usuario_servico(servicos: Servicos) -> None:
    criado = servicos.usuarios.criar(
        UsuarioCreate(
            nome="Lucas Pereira",
            email="lucas@email.com",
            hash_senha="hash_lucas_123",
            telefone="85998887766",
        )
    )
    assert criado.id_usuario > 10
    assert criado.email == "lucas@email.com"

    obtido = servicos.usuarios.obter(criado.id_usuario)
    assert obtido.nome == "Lucas Pereira"

    atualizado = servicos.usuarios.atualizar(
        criado.id_usuario,
        UsuarioUpdate(nome="Lucas P. Silva", telefone=None),
    )
    assert atualizado.nome == "Lucas P. Silva"
    assert atualizado.telefone is None

    servicos.usuarios.remover(criado.id_usuario)
    with pytest.raises(NaoEncontrado):
        servicos.usuarios.obter(criado.id_usuario)


def test_crud_pet_via_api(client: TestClient) -> None:
    resp = client.post(
        "/pets",
        json={
            "nome": "Pipoca",
            "especie": "Cao",
            "raca": "Shih-tzu",
            "data_nascimento": "2024-01-10",
            "peso_kg": "5.40",
        },
    )
    assert resp.status_code == 201
    pet = resp.json()
    id_pet = pet["id_pet"]
    assert pet["nome"] == "Pipoca"

    resp_get = client.get(f"/pets/{id_pet}")
    assert resp_get.status_code == 200
    assert Decimal(resp_get.json()["peso_kg"]) == Decimal("5.40")

    resp_patch = client.patch(f"/pets/{id_pet}", json={"peso_kg": "5.80"})
    assert resp_patch.status_code == 200
    assert Decimal(resp_patch.json()["peso_kg"]) == Decimal("5.80")

    resp_del = client.delete(f"/pets/{id_pet}")
    assert resp_del.status_code == 204

    resp_404 = client.get(f"/pets/{id_pet}")
    assert resp_404.status_code == 404


def test_crud_dispositivo_servico(servicos: Servicos) -> None:
    disp = servicos.dispositivos.criar(
        DispositivoCreate(
            mac_address="aa:bb:cc:dd:ee:01",
            modelo="PETEATS Ultra",
            firmware_versao="2.0.0",
            data_ativacao=date(2026, 10, 1),
        )
    )
    assert disp.mac_address == "AA:BB:CC:DD:EE:01"

    atualizado = servicos.dispositivos.atualizar(
        disp.id_dispositivo,
        DispositivoUpdate(firmware_versao="2.1.0"),
    )
    assert atualizado.firmware_versao == "2.1.0"

    servicos.dispositivos.remover(disp.id_dispositivo)
    with pytest.raises(NaoEncontrado):
        servicos.dispositivos.obter(disp.id_dispositivo)


def test_cli_codigos_saida_basicos(dsn_povoado: str) -> None:
    assert executar(["--json", "pet", "listar"], conninfo=dsn_povoado) == EXIT_OK
    assert executar(["pet", "obter", "99999"], conninfo=dsn_povoado) == EXIT_NAO_ENCONTRADO
