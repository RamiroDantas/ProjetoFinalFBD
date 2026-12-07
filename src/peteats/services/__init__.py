from peteats.services.banco import BancoService
from peteats.services.consumos import ConsumoService
from peteats.services.dispositivos import DispositivoService
from peteats.services.pets import PetService
from peteats.services.planos_dieta import PlanoDietaService
from peteats.services.relatorios import RelatorioService
from peteats.services.usuarios import UsuarioService


class Servicos:

    def __init__(self, conninfo: str | None = None) -> None:
        self.conninfo = conninfo
        self.banco = BancoService(conninfo)
        self.usuarios = UsuarioService(conninfo)
        self.pets = PetService(conninfo)
        self.dispositivos = DispositivoService(conninfo)
        self.planos_dieta = PlanoDietaService(conninfo)
        self.consumos = ConsumoService(conninfo)
        self.relatorios = RelatorioService(conninfo)


__all__ = [
    "BancoService",
    "ConsumoService",
    "DispositivoService",
    "PetService",
    "PlanoDietaService",
    "RelatorioService",
    "Servicos",
    "UsuarioService",
]
