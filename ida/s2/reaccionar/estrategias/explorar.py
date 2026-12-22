"""Estrategia Explorar para S2."""

from typing import List, Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s2.comun import EXPLORACION
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida
from ida.sistemas import exploracion as mod_exp
from ida.sistemas.motivacion import (
    CALMA_PELIGRO,
    algo_con_valor_a_la_vista,
    anotar_cara,
    calma,
    cautela,
    necesidad_urgente,
    peligro_presente,
)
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
    peligrosa, para probarla (``Cuerpo.ir_a_la_frontera``).

    **Fase 3, paso 1 (F2-15, cara ii, parte a): buscar por necesidad.** En un mundo que deja esperar, sirve también a
    los impulsos de las necesidades que algo del mundo satisface (con ``rasgo``) cuando su urgencia u supera 0,3, no hay
    nada con valor para esa necesidad a la vista (ni lo que se cree que la satisface ni lo no probado), no hay peligro
    presente (alarma < ``CALMA_PELIGRO``) y ``RecordarComida`` no tiene a dónde ir (lo recordado va primero). Entonces no
    depende de la calma: en cada latido propone, con probabilidad u, ir hacia el mismo destino de la exploración (la
    frontera de lo visto, o el lugar más nuevo), con la fuerza de la fase ``BUSCAR`` de ``Alimentarse``. Por necesidad no
    se agota (``agotable_para``): sin la alternancia de 10 en 10 latidos. La actividad del animal privado (Richter, 1922;
    Campbell y Sheffield, 1953) que se amplía con la necesidad. Ablación: ``BUSCAR_POR_NECESIDAD`` = False."""

    nombre = "explorar"
    impulsos = (EXPLORACION,)
    prioridad = 10
    BUSCAR_POR_NECESIDAD = True   # fase 3, paso 1 (False: la ablación de la cara ii en los mundos que dejan esperar)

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
        # Paso 4 (B2): hacia la frontera de lo visto, si el cuerpo la ofrece; si no, el lugar vecino más nuevo.
        frontera = ctx.espacio.ir_a_la_frontera(ctx) if ctx.con_experiencia else None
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

    # --- fase 3, paso 1: buscar por necesidad -------------------------------------------------------------------------
    def sirve(self, impulso: str, rasgo: Optional[str]) -> bool:
        return super().sirve(impulso, rasgo) or (self.BUSCAR_POR_NECESIDAD and rasgo is not None)

    @staticmethod
    def recordado(ctx: Contexto, impulso: str, rasgo: str) -> bool:
        """Si ``RecordarComida`` tiene a dónde ir por este impulso (lo recordado va primero)."""
        if rasgo != RecordarComida.rasgo:
            return False
        imp = ctx.onda.ef("Impulso").get(impulso)
        return RecordarComida().elegible(ctx, impulso, float(imp.carga["intensidad"]) if imp is not None else 0.0)

    def _por_necesidad(self, ctx: Contexto, impulso: str) -> Optional[Tuple[str, float]]:
        """(rasgo, u) si este latido busca por la necesidad de ``impulso``; si no, None."""
        if not self.BUSCAR_POR_NECESIDAD or impulso == EXPLORACION or Verbo.ESPERAR not in ctx.verbos:
            return None
        urgente = necesidad_urgente(ctx, impulso)
        if urgente is None or peligro_presente(ctx) >= CALMA_PELIGRO:
            return None
        rasgo, _ = urgente
        if algo_con_valor_a_la_vista(ctx, impulso, rasgo) or self.recordado(ctx, impulso, rasgo):
            return None
        if self._nuevo(ctx) is not None:
            return urgente
        if mod_exp.MODOS_EXPLORACION and ctx.espacio.con_espacio and ctx.espacio.posicion(ctx.ubicacion()) is not None and lugares(ctx):
            return urgente
        return None

    def agotable_para(self, impulso: str) -> bool:
        return impulso == EXPLORACION or not self.BUSCAR_POR_NECESIDAD

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        if impulso != EXPLORACION:
            return self._por_necesidad(ctx, impulso) is not None
        return self._calma(ctx) and (self._util(ctx) is not None or self._nuevo(ctx) is not None)

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> List[Propuesta]:
        impulso = str(estrategia.carga.get("impulso", EXPLORACION))
        if impulso != EXPLORACION:
            urgente = self._por_necesidad(ctx, impulso)
            if urgente is None:
                return []
            nuevo = self._nuevo(ctx)
            if nuevo is not None:
                if not ctx.azar.probabilidad(urgente[1]):
                    return []
                anotar_cara(ctx, "ii_a", impulso, recordado=self.recordado(ctx, impulso, urgente[0]))
                ganas = 0.25 + 0.75 * urgente[1]
                return [Propuesta(Verbo.MOVER, nuevo.id, acotar(0.2 + 0.3 * ganas), 0.5, "buscar por necesidad",
                                  clase=nuevo.clase)]
            if mod_exp.MODOS_EXPLORACION:
                evitar = cautela(ctx)[1]
                permitidos = [lugar for lugar in lugares(ctx) if lugar.id not in evitar]
                paso_modo, modo = mod_exp.elegir_paso_modo(ctx, permitidos, urgente[1])
                if paso_modo is not None:
                    anotar_cara(ctx, "ii_a", impulso, recordado=self.recordado(ctx, impulso, urgente[0]))
                    ganas = 0.25 + 0.75 * urgente[1]
                    return [Propuesta(Verbo.MOVER, paso_modo.id, acotar(0.2 + 0.3 * ganas), 0.5,
                                      f"buscar por necesidad ({modo})", clase=paso_modo.clase)]
            return []
        apertura = ctx.arquetipo.apertura
        propuestas = []
        nuevo = self._nuevo(ctx)
        if nuevo is None and mod_exp.MODOS_EXPLORACION:
            evitar = cautela(ctx)[1]
            permitidos = [lugar for lugar in lugares(ctx) if lugar.id not in evitar]
            nuevo, _ = mod_exp.elegir_paso_modo(ctx, permitidos, 0.0)
        if nuevo is not None:
            propuestas.append(Propuesta(Verbo.MOVER, nuevo.id, acotar(0.15 + 0.25 * apertura * nuevo.rasgo("novedad")), 0.5,
                                        "curiosidad: explorar", clase=nuevo.clase))
        util = self._util(ctx)
        if util is not None:
            propuestas.append(Propuesta(Verbo.COGER, util.id, acotar(0.2 + 0.3 * apertura * util.rasgo("recurso")), 0.5,
                                        f"curiosidad: coger {util.clase}", clase=util.clase))
        return propuestas
