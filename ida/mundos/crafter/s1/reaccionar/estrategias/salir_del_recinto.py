"""SalirDelRecinto: estrategia de las necesidades «de fuera» para abrir el recinto."""

from typing import Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import ConPropuestas
from ida.nucleo.pieza import Pieza
from ida.s1.reaccionar.estrategias.proteger import (
    COBIJO,
    Proteger,
    _proponer_abrir,
    luz_actual,
    puede_abrir_recinto,
    recinto as recinto,
    riesgo_exterior as riesgo_exterior,
)


class SalirDelRecinto(ConPropuestas):
    """Estrategia general de las necesidades «de fuera» (las que declaran un ``rasgo``: se satisfacen con algo del mundo):
    dentro de un recinto, abrirlo cuando el déficit de la necesidad pesa más que quedarse.

    Comparte con ``Proteger`` la regla única de apertura ``puede_abrir_recinto`` (encargo 59), usando
    ``Perfil.escala.luz_minima_salida`` y ``Proteger.DEFICIT_EMERGENCIA``.
    """

    nombre = "salir_del_recinto"
    cualquier_impulso = True
    prioridad = 60

    # Interruptor de ablación propio (si cualquiera de ``SALIR_SEGURO`` o ``Proteger.SALIR_SEGURO`` es False,
    # reproduce la regla de main).
    SALIR_SEGURO = True
    LUZ_MINIMA_SALIDA = 0.85
    DEFICIT_EMERGENCIA = Proteger.DEFICIT_EMERGENCIA

    @staticmethod
    def _luz(ctx: Contexto) -> Optional[float]:
        return luz_actual(ctx)

    @staticmethod
    def _deficit(ctx: Contexto, impulso: str) -> Optional[float]:
        fuera = {n.nombre for n in ctx.perfil.necesidades if n.rasgo} - {COBIJO}
        p = ctx.onda.ef("Impulso").get(impulso)
        if impulso not in fuera or p is None:
            return None
        return float(p.carga.get("deficit", p.carga["intensidad"]))

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        r = recinto(ctx)
        deficit = self._deficit(ctx, impulso)
        if r is None or not r.carga["dentro"] or not r.carga["abrir"] or deficit is None:
            return False
        cobijo, _, _ = Proteger._intensidades(ctx)
        return puede_abrir_recinto(ctx, deficit, cobijo, salir_seguro=self.SALIR_SEGURO and Proteger.SALIR_SEGURO)

    def decidir(self, ctx: Contexto, estrategia: Optional[Pieza] = None) -> None:
        r = recinto(ctx)
        impulso = str(estrategia.carga.get("impulso", "")) if estrategia is not None else ""
        deficit = self._deficit(ctx, impulso)
        if r is None or deficit is None or not r.carga["abrir"]:
            return
        cobijo, _, _ = Proteger._intensidades(ctx)
        _proponer_abrir(self, ctx, r.carga, "salir del recinto", impulso, deficit, cobijo)
