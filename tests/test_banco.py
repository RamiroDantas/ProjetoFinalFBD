from __future__ import annotations

import pytest

from peteats.cli import EXIT_OK, EXIT_VALIDACAO, executar
from peteats.db import abrir_conexao
from peteats.services import BancoService, Servicos


def _definicao_visao(dsn: str) -> str:
    with abrir_conexao(dsn) as conn:
        row = conn.execute(
            "SELECT pg_get_viewdef('peteats.vw_resumo_pet'::regclass) AS d"
        ).fetchone()
    assert row is not None
    return row["d"]


def test_inicializar_nao_sobrescreve_visao(dsn_povoado: str) -> None:
    # se a visão fosse recriada o comentário sumiria
    with abrir_conexao(dsn_povoado) as conn:
        conn.execute("COMMENT ON VIEW peteats.vw_resumo_pet IS 'marcador'")
        conn.commit()

    mensagem = BancoService(dsn_povoado).inicializar()
    assert "nada foi sobrescrito" in mensagem

    with abrir_conexao(dsn_povoado) as conn:
        row = conn.execute(
            "SELECT obj_description('peteats.vw_resumo_pet'::regclass) AS c"
        ).fetchone()
    assert row is not None and row["c"] == "marcador"


def test_inicializar_recriar_apaga_dados(dsn_povoado: str) -> None:
    servicos = Servicos(dsn_povoado)
    assert servicos.pets.listar() != []

    mensagem = servicos.banco.inicializar(recriar=True)
    assert "recriado" in mensagem
    assert servicos.pets.listar() == []
    assert _definicao_visao(dsn_povoado)

    servicos.banco.povoar()
    assert len(servicos.pets.listar()) == 10


@pytest.mark.parametrize(
    "argv",
    [
        ["consumo", "registrar", "--dispositivo-id", "1", "--pet-id", "1", "--tipo", "Racao",
         "--inicio", "ontem", "--fim", "2026-09-10T07:05:00", "--quantidade", "10"],
        ["consumo", "registrar", "--dispositivo-id", "1", "--pet-id", "1", "--tipo", "Racao",
         "--inicio", "2026-09-10T07:00:00", "--fim", "2026-09-10T07:05:00", "--quantidade", "abc"],
    ],
)
def test_cli_entrada_invalida_sem_traceback(dsn_povoado: str, argv: list[str]) -> None:
    assert executar(argv, conninfo=dsn_povoado) == EXIT_VALIDACAO


def test_cli_decimal_invalido_no_relatorio(dsn_povoado: str) -> None:
    with pytest.raises(SystemExit) as exc:
        executar(["relatorio", "consumo-por-pet", "--consumo-minimo", "abc"], conninfo=dsn_povoado)
    assert exc.value.code == 2
    assert executar(
        ["relatorio", "consumo-por-pet", "--consumo-minimo", "100,5"], conninfo=dsn_povoado
    ) == EXIT_OK
