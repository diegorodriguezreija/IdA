"""Estrategia SeguirEnMovimiento."""

from typing import Dict, List, Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s1.sentir.valoracion import Valoracion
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
    no hace falta ningún parámetro. Sin novedad en los lugares (un mundo sin espacio), la elección es la de antes."""

    nombre = "seguir_en_movimiento"
    cualquier_impulso = True
    ultimo_recurso = True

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

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        mejores = self._mejores(ctx)
        if not mejores:
            return None
        destino = mejores[0] if len(mejores) == 1 else ctx.azar.eleccion(mejores)
        return Propuesta(Verbo.MOVER, destino.id, 0.3, 0.5, "sin opción mejor: seguir en movimiento", clase=destino.clase)
