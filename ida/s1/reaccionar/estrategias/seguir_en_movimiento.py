"""Estrategia SeguirEnMovimiento."""

from typing import Dict, List, Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s1.sentir.valoracion import Valoracion
from ida.sistemas import exploracion as mod_exp
from ida.sistemas.motivacion import (
    CALMA_PELIGRO,
    algo_con_valor_a_la_vista,
    anotar_cara,
    necesidad_urgente,
    peligro_presente,
)
from ida.sistemas.piezas import lugares


class SeguirEnMovimiento(Definicion):
    """Último recurso de cualquier impulso en un mundo que no deja esperar: si ninguna otra estrategia
    es elegible, moverse al lugar menos malo (el más nutritivo y menos peligroso). Cede en cuanto
    otra estrategia del impulso vuelve a ser elegible. Antes era «el mal menor» de ``Accion``.

    **B14a: buscar lo que no se ve, guiado por la novedad.** Entre los lugares igual de buenos (mismo
    ``nutritivo − 1,5·peligro``), el más nuevo (rasgo ``novedad`` que pone ``Valoracion`` con el espacio del cuerpo): los
    lugares nuevos atraen y los recién visitados se evitan (inhibición de retorno; el bucle entre el hipocampo y el área
    tegmental ventral que empuja a lo desconocido, Lisman y Grace, 2005). Si aún quedan empatados, uno al azar (``ctx.azar``), no
    siempre el primero por su orden. La novedad solo desempata: no pesa contra lo nutritivo ni contra el peligro, así que
    no hace falta ningún parámetro. Sin novedad en los lugares (un mundo sin espacio), la elección es la de antes.

    **Fase 3, paso 1 (F2-15, cara ii, parte b): la necesidad amplía la búsqueda.** Si el impulso al que sirve es el de una
    necesidad que algo del mundo satisface, con urgencia u > 0,3, sin peligro presente (alarma < ``CALMA_PELIGRO``) y sin
    nada con valor para ella a la vista, en cada latido, con probabilidad u, el destino es el primer paso hacia la
    frontera de lo visto (``ir_a_la_frontera``, el de ``Explorar``) en lugar del vecino más nuevo: más lejos, y sin volver
    sobre lo visto mientras quede frontera. Con poca necesidad, casi como antes; con mucha, casi siempre a la frontera. Lo
    recordado va primero porque un último recurso cede ante cualquier estrategia elegible (``RecordarComida``). En un
    mundo sin necesidades con rasgo no cambia nada. Ablación: ``BUSCAR_POR_NECESIDAD`` = False."""

    nombre = "seguir_en_movimiento"
    cualquier_impulso = True
    ultimo_recurso = True
    BUSCAR_POR_NECESIDAD = True   # fase 3, paso 1 (False: la ablación de la cara ii en los mundos que no dejan esperar)

    @staticmethod
    def _clave(lugar: Pieza, orden: Dict[str, float]) -> Tuple[float, float]:
        """La clave de un lugar, con el valor con el que compite (orden, ``Valoracion.orden_lugares``; la memoria de
        trabajo sesga la competición, ``datos/evaluacion/fase2_paso2/DISENO.md``, H.14)."""
        return (orden[lugar.id] - 1.5 * lugar.rasgo("peligro"), lugar.rasgo("novedad"))

    @classmethod
    def _mejores(cls, ctx: Contexto) -> List[Pieza]:
        """Los lugares con la mejor clave (valor y, a igual valor, novedad), en su orden."""
        candidatos = lugares(ctx)
        if not candidatos:
            return []
        orden = Valoracion.orden_lugares(ctx, candidatos)
        if not any("novedad" in (lugar.carga.get("rasgos") or {}) for lugar in candidatos):
            primero = max(candidatos, key=lambda lugar: cls._clave(lugar, orden)[0])   # sin espacio: como antes de B14a
            return [primero]
        tope = max(cls._clave(lugar, orden) for lugar in candidatos)
        return [lugar for lugar in candidatos if cls._clave(lugar, orden) == tope]

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        return Verbo.ESPERAR not in ctx.verbos and bool(lugares(ctx))

    def _frontera_por_necesidad(self, ctx: Contexto, impulso: str) -> Optional[Pieza]:
        """El lugar hacia la frontera si este latido la necesidad amplía la búsqueda (parte b); si no, None."""
        if not self.BUSCAR_POR_NECESIDAD or not ctx.con_experiencia:
            return None
        urgente = necesidad_urgente(ctx, impulso)
        if urgente is None or peligro_presente(ctx) >= CALMA_PELIGRO or algo_con_valor_a_la_vista(ctx, impulso, urgente[0]):
            return None
        frontera = ctx.espacio.ir_a_la_frontera(ctx)
        paso = next((lugar for lugar in lugares(ctx) if lugar.id == frontera and lugar.rasgo("peligro") < 0.5), None)
        if paso is None or not ctx.azar.probabilidad(urgente[1]):
            return None
        recordado = any(e.carga.get("nombre") == "recordar_comida" and e.carga.get("impulso") == impulso
                        for e in ctx.onda.estrategias.values())
        anotar_cara(ctx, "ii_b", impulso, recordado=recordado)
        return paso

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        impulso = str(estrategia.carga.get("impulso", "")) if estrategia is not None else ""
        if mod_exp.MODOS_EXPLORACION and ctx.con_experiencia and peligro_presente(ctx) < CALMA_PELIGRO:
            imp = ctx.onda.ef("Impulso").get(impulso) if impulso else None
            rasgo = imp.carga.get("rasgo") if imp is not None else None
            u = float(imp.carga.get("intensidad", 0.0)) if (imp is not None and rasgo) else 0.0
            if rasgo is None or not algo_con_valor_a_la_vista(ctx, impulso, str(rasgo)):
                paso_modo, modo = mod_exp.elegir_paso_modo(ctx, lugares(ctx), u)
                if paso_modo is not None:
                    return Propuesta(Verbo.MOVER, paso_modo.id, 0.3, 0.5, f"exploración ({modo})", clase=paso_modo.clase)
        frontera = self._frontera_por_necesidad(ctx, impulso) if impulso else None
        if frontera is not None:
            return Propuesta(Verbo.MOVER, frontera.id, 0.3, 0.5, "buscar por necesidad: hacia lo no visto",
                             clase=frontera.clase)
        mejores = self._mejores(ctx)
        if not mejores:
            return None
        destino = mejores[0] if len(mejores) == 1 else ctx.azar.eleccion(mejores)
        return Propuesta(Verbo.MOVER, destino.id, 0.3, 0.5, "sin opción mejor: seguir en movimiento", clase=destino.clase)
