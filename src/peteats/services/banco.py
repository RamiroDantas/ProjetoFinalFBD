from __future__ import annotations

from peteats.db import abrir_conexao
from peteats.repositories.banco import BancoRepository


class BancoService:
    def __init__(self, conninfo: str | None = None) -> None:
        self._conninfo = conninfo
        self._repo = BancoRepository()

    def inicializar(self, recriar: bool = False) -> str:
        # sem recriar nada é sobrescrito; com recriar, o DROP e o CREATE ficam na mesma transação
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                existia = self._repo.esquema_existe(conn)
                if recriar:
                    self._repo.remover_esquema(conn)
                self._repo.criar_esquema(conn)

        if recriar:
            return "Esquema PETEATS apagado e recriado (todos os dados anteriores foram removidos)."
        if existia:
            return (
                "Esquema PETEATS já existia: objetos ausentes foram criados e nada foi "
                "sobrescrito. Use --recriar para apagar e recriar."
            )
        return "Esquema PETEATS criado."

    def povoar(self) -> str:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                self._repo.povoar(conn)
        return "Dados iniciais carregados (registros já existentes foram mantidos)."

    def limpar(self) -> str:
        with abrir_conexao(self._conninfo) as conn:
            with conn.transaction():
                self._repo.limpar(conn)
        return "Dados removidos de todas as tabelas."
