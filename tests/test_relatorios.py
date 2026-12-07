from __future__ import annotations

from decimal import Decimal

from fastapi.testclient import TestClient

from peteats.schemas import PetCreate
from peteats.services import Servicos


def test_relatorio_consumo_por_pet_left_join_e_having(servicos: Servicos) -> None:
    # Cria um pet sem nenhum evento de consumo para comprovar o LEFT JOIN
    pet_sem_consumo = servicos.pets.criar(
        PetCreate(nome="SemConsumo", especie="Gato", raca="SRD", peso_kg=Decimal("3.20"))
    )

    todos = servicos.relatorios.consumo_por_pet(minimo_eventos=0, consumo_minimo=Decimal("0"))
    por_id = {item.id_pet: item for item in todos}
    assert pet_sem_consumo.id_pet in por_id
    assert por_id[pet_sem_consumo.id_pet].total_eventos == 0
    assert por_id[pet_sem_consumo.id_pet].total_consumido_gramas == Decimal("0")

    # HAVING filtrando consumo >= 100g e pelo menos 1 evento
    filtrados = servicos.relatorios.consumo_por_pet(
        minimo_eventos=1, consumo_minimo=Decimal("100")
    )
    assert pet_sem_consumo.id_pet not in {item.id_pet for item in filtrados}
    assert len(filtrados) == 4  # Rex (160), Max (150), Thor (120), Bidu (100)
    assert all(item.total_consumido_gramas >= Decimal("100") for item in filtrados)


def test_relatorio_visao_vw_resumo_pet_e_api(client: TestClient) -> None:
    resp = client.get("/relatorios/resumo-pets", params={"especie": "Cao"})
    assert resp.status_code == 200
    dados = resp.json()
    assert len(dados) == 5
    assert all(item["especie"] == "Cao" for item in dados)

    thor = next(item for item in dados if item["nome_pet"] == "Thor")
    assert thor["quantidade_eventos"] == 1
    assert Decimal(thor["total_racao_consumida_gramas"]) == Decimal("120.00")
    assert "Ana Souza" in (thor["tutores"] or "")
    assert "Bruno Lima" in (thor["tutores"] or "")


def test_relatorio_comparativo_meta_e_por_tipo(client: TestClient) -> None:
    r_meta = client.get("/relatorios/comparativo-meta")
    assert r_meta.status_code == 200
    assert len(r_meta.json()) == 10

    r_tipo = client.get("/relatorios/consumo-por-tipo", params={"minimo_registros": 1})
    assert r_tipo.status_code == 200
    tipos = {item["tipo_alimento"] for item in r_tipo.json()}
    assert tipos == {"Agua", "Racao"}
