from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from pydantic import ValidationError

from peteats.cli import EXIT_OK, EXIT_VALIDACAO, executar
from peteats.schemas import (
    ConsumoFiltro,
    DispositivoFiltro,
    Paginacao,
    PetFiltro,
    UsuarioFiltro,
)
from peteats.services import Servicos


def test_paginacao_usuarios(servicos: Servicos) -> None:
    pagina1 = servicos.usuarios.listar(paginacao=Paginacao(pagina=1, tamanho=4))
    pagina2 = servicos.usuarios.listar(paginacao=Paginacao(pagina=2, tamanho=4))
    pagina3 = servicos.usuarios.listar(paginacao=Paginacao(pagina=3, tamanho=4))
    pagina4 = servicos.usuarios.listar(paginacao=Paginacao(pagina=4, tamanho=4))

    assert [u.id_usuario for u in pagina1] == [1, 2, 3, 4]
    assert [u.id_usuario for u in pagina2] == [5, 6, 7, 8]
    assert [u.id_usuario for u in pagina3] == [9, 10]
    assert pagina4 == []


def test_filtros_usuario_pet_dispositivo_consumo(servicos: Servicos) -> None:
    usuarios = servicos.usuarios.listar(UsuarioFiltro(nome="ANA"))
    assert {u.nome for u in usuarios} == {"Ana Souza"}

    gatos_m = servicos.pets.listar(PetFiltro(especie="Gato", nome="m"))
    assert {p.nome for p in gatos_m} == {"Mimi", "Mel", "Amora"}

    minis = servicos.dispositivos.listar(DispositivoFiltro(modelo="mini"))
    assert {d.id_dispositivo for d in minis} == {6, 7, 10}

    agua = servicos.consumos.listar(ConsumoFiltro(tipo_alimento="Agua"))
    assert {c.id_consumo for c in agua} == {3, 6, 8}

    do_pet = servicos.consumos.listar(ConsumoFiltro(id_pet=1, id_dispositivo=1))
    assert [c.id_consumo for c in do_pet] == [1]


def test_paginacao_invalida_mensagem_pt() -> None:
    with pytest.raises(ValidationError):
        Paginacao(pagina=0)
    with pytest.raises(ValidationError):
        Paginacao(tamanho=101)


def test_api_listagem_filtros_e_paginacao(client: TestClient) -> None:
    resp = client.get("/pets", params={"especie": "Cao", "pagina": 2, "tamanho": 2})
    assert resp.status_code == 200
    assert [p["id_pet"] for p in resp.json()] == [5, 7]

    resp = client.get("/dispositivos", params={"modelo": "pro"})
    assert resp.status_code == 200
    assert {d["id_dispositivo"] for d in resp.json()} == {3, 4, 8}

    resp = client.get("/usuarios", params={"tamanho": 500})
    assert resp.status_code == 422
    assert "menor ou igual a 100" in resp.json()["erros"][0]


def test_cli_listagem_paginada(dsn_povoado: str) -> None:
    argv = ["--json", "usuario", "listar", "--pagina", "2", "--tamanho", "3"]
    assert executar(argv, conninfo=dsn_povoado) == EXIT_OK
    assert (
        executar(["pet", "listar", "--pagina", "0"], conninfo=dsn_povoado) == EXIT_VALIDACAO
    )
