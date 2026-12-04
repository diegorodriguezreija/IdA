"""Componente Impulso para S2."""

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.pieza import acotar
from ida.s2.comun import EXPLORACION
from ida.sistemas.motivacion import calma
from ida.sistemas.piezas import lugares, objetos


class Impulso(Componente):
    """Impulsos propios de S2 (decisión 10): Exploración, con intensidad cruda = apertura × la novedad
    máxima a la vista (lugares y objetos). Ya no modula acciones: el «no comas esto» lo resuelve la
    elección del objeto de las estrategias (C1).

    **M6-2, curiosidad que se apaga si no aprende.** La intensidad se multiplica por la curiosidad del soma
    (``Soma.curiosidad``, el progreso de aprendizaje reciente): explorar vale lo que el mundo está enseñando.

    **M6-2c, curiosidad solo en calma.** La curiosidad solo pesa en calma (``motivacion.calma``: los umbrales de la
    exploración); fuera de ella, la intensidad es la de antes de M6."""

    tipo = "Impulso"

    def reactiva(self, ctx: Contexto) -> None:
        novedad = max([lugar.rasgo("novedad") for lugar in lugares(ctx)] + [o.rasgo("novedad") for o in objetos(ctx)] + [0.0])
        curiosidad = ctx.soma.curiosidad if calma(ctx) else 1.0
        intensidad = acotar(ctx.arquetipo.apertura * novedad * curiosidad)
        self.registrar(ctx, self.pieza(ctx, EXPLORACION, arousal=intensidad,
                                       carga={"intensidad": round(intensidad, 4), "objetivo": 0.0, "rasgo": None}))
