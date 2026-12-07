from __future__ import annotations

import uuid
from collections.abc import Iterator

import psycopg
import pytest
from fastapi.testclient import TestClient
from psycopg import sql
from psycopg.conninfo import make_conninfo

from peteats.api import criar_app
from peteats.db import carregar_config
from peteats.services import BancoService, Servicos


@pytest.fixture(scope="session")
def conninfo_teste() -> Iterator[str]:
    cfg = carregar_config()
    nome_db = f"peteats_test_{uuid.uuid4().hex[:8]}"
    admin_dsn = make_conninfo(cfg.conninfo, dbname="postgres")

    with psycopg.connect(admin_dsn, autocommit=True) as conn:
        conn.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(nome_db)))

    test_dsn = make_conninfo(cfg.conninfo, dbname=nome_db)
    # rodar duas vezes não pode dar erro
    banco = BancoService(test_dsn)
    banco.inicializar()
    banco.inicializar()

    try:
        yield test_dsn
    finally:
        with psycopg.connect(admin_dsn, autocommit=True) as conn:
            conn.execute(
                sql.SQL("DROP DATABASE IF EXISTS {} WITH (FORCE)").format(sql.Identifier(nome_db))
            )


@pytest.fixture
def dsn_povoado(conninfo_teste: str) -> str:
    banco = BancoService(conninfo_teste)
    banco.limpar()
    banco.povoar()
    # nem duplicar dados
    banco.povoar()
    return conninfo_teste


@pytest.fixture
def servicos(dsn_povoado: str) -> Servicos:
    return Servicos(dsn_povoado)


@pytest.fixture
def client(dsn_povoado: str) -> Iterator[TestClient]:
    app = criar_app(dsn_povoado)
    with TestClient(app) as tc:
        yield tc
