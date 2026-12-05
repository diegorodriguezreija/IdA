"""Estrategia Explorar para S2."""

from typing import List, Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s2.comun import EXPLORACION
from ida.sistemas.motivacion import calma, camino_conocido, cautela
from ida.sistemas.piezas import al_alcance, lugares, mejor, objetos


class Explorar(Definicion):
    """Exploración (antes ``Curiosidad``): sin peligro (< 0,3) ni mucha hambre (< 0,6), recorrer el
    lugar más nuevo (ponderado por lo que se recuerda de él) y coger lo útil al alcance. Son dos
    acciones de la misma fase: las propone las dos y decide el Tribunal, como antes.

    **Paso 4 (B2), exploración hacia la frontera.** Si el cuerpo ofrece la frontera de lo visto
    (``Cuerpo.ir_a_la_frontera``), el lugar a recorrer es el primer paso hacia el lugar conocido más cercano que linda con
    lo no visto; si no la ofrece, o ya se está en ella, el más nuevo de los vecinos, como antes. Búsqueda de información
    con inhibición de retorno: lo ya visto deja de atraer. Explorar no ve coordenadas: el cuerpo le da el lugar. **Paso
    4b:** el destino del cuerpo puede ser también una casilla de una clase vista que nunca ha pisado y que no sabe
    peligrosa, para probarla (``Cuerpo.ir_a_la_frontera``). **Paso 5b, la frontera cede ante un plan:** no se pide la
    frontera (ni lo no probado) mientras una estrategia activa tenga un plan de S3 hacia algo localizado
    (``motivacion.camino_conocido``); entonces, el vecino más nuevo, como antes del paso 4. Explotar con camino conocido y
    explorar sin él (inspirado en Daw y colaboradores, 2006)."""

    nombre = "explorar"
    impulsos = (EXPLORACION,)
    prioridad = 10

    @staticmethod
    def _calma(ctx: Contexto) -> bool:
        return calma(ctx)

    @staticmethod
    def _nuevo(ctx: Contexto) -> Optional[Pieza]:
        def puntuar(lugar: Pieza) -> float:
            s = lugar.rasgo("novedad") - lugar.rasgo("peligro")
            if ctx.con_experiencia and ctx.memoria.activa:
                s += max(-0.4, min(0.3, ctx.memoria.valor_lugar(lugar.id) * 0.15))
            return s

        evitar = cautela(ctx)[1]
        permitidos = [lugar for lugar in lugares(ctx) if lugar.id not in evitar]
        # Paso 4 (B2): hacia la frontera de lo visto, si el cuerpo la ofrece; si no, el lugar vecino más nuevo. Paso 5b: no
        # con un plan de S3 hacia algo localizado.
        frontera = ctx.espacio.ir_a_la_frontera(ctx) if ctx.con_experiencia and not camino_conocido(ctx) else None
        paso = next((lugar for lugar in permitidos if lugar.id == frontera and lugar.rasgo("peligro") < 0.5), None)
        if paso is not None:
            return paso
        nuevo = mejor(permitidos, puntuar)
        return nuevo if nuevo is not None and nuevo.rasgo("novedad") > 0.0 and nuevo.rasgo("peligro") < 0.5 else None

    @staticmethod
    def _util(ctx: Contexto) -> Optional[Pieza]:
        if ctx.soma.cargando is not None:
            return None
        return mejor([o for o in objetos(ctx) if al_alcance(o) and o.rasgo("recurso") >= 0.4 and o.rasgo("peligro") < 0.3],
                     lambda o: o.rasgo("recurso") + o.rasgo("novedad"))

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        return self._calma(ctx) and (self._util(ctx) is not None or self._nuevo(ctx) is not None)

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> List[Propuesta]:
        apertura = ctx.arquetipo.apertura
        propuestas = []
        nuevo = self._nuevo(ctx)
        if nuevo is not None:
            propuestas.append(Propuesta(Verbo.MOVER, nuevo.id, acotar(0.15 + 0.25 * apertura * nuevo.rasgo("novedad")), 0.5,
                                        "curiosidad: explorar", clase=nuevo.clase))
        util = self._util(ctx)
        if util is not None:
            propuestas.append(Propuesta(Verbo.COGER, util.id, acotar(0.2 + 0.3 * apertura * util.rasgo("recurso")), 0.5,
                                        f"curiosidad: coger {util.clase}", clase=util.clase))
        return propuestas
