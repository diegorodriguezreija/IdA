"""Cuerpo cuadrícula (D10): mundos de rejilla 2D con orientación (posición ``<nombre>_x_y``, ``cuerpo["casillas"]`` y
``cuerpo["orientacion"]``).

Componentes, en orden de montaje (y de ``aprender``):
- ``ModeloDirecto`` (CORE.Actuar): qué hace cada acción con el propio cuerpo;
- ``MapaLocal`` (S1.Interpretar): mapa métrico de las casillas vistas, transformaciones y cierres.

Y su capa motora (D9), ``MotorCuadricula`` (una biblioteca, no un Componente): traduce la intención a primitivas del
mundo, con como mucho ``max_sinergia`` primitivas por Actuación, y juzga su éxito. Cómo se mueve el cuerpo es un
parámetro (``locomocion``, G1): ``directa`` (Crafter) o ``giro`` (girar y avanzar, MiniGrid).

El espacio (D10, C1): ``Cuadricula`` implementa la interfaz espacial de ``Cuerpo`` con la geometría de ``geometria.py``
(posición ``<nombre>_x_y``, distancia Manhattan, desplazamiento ``(|dx|, |dy|)`` ordenado, cuatro vecinos y casillas a la
vista). ``radio_prueba``: hasta qué desplazamiento se prueba una acción con requisito de cercanía antes de caminar.
"""

from typing import Any, Dict, Hashable, List, Optional, Set, Tuple, cast

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.mundo import Cuerpo, Motor, Perfil
from ida.cuerpos.cuadricula.buscador import buscar_postura, mover
from ida.cuerpos.cuadricula.geometria import (
    RADIO_PRUEBA,
    Desplazamiento,
    _bfs,
    _manhattan,
    _suma,
    _vecinas,
    desplazamiento,
    entorno,
    pos_de,
)
from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera, ir_por_el_mapa
from ida.cuerpos.cuadricula.core.actuar.modelo_directo import ModeloDirecto
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.cuerpos.cuadricula.s1.interpretar.mapa_local import MapaLocal
from ida.cuerpos.cuadricula.motor import MotorCuadricula

__all__ = [
    "Cuadricula",
    "MapaCuadricula",
    "MapaLocal",
    "ModeloDirecto",
    "MotorCuadricula",
    "RADIO_PRUEBA",
    "_bfs",
    "_manhattan",
    "_suma",
    "_vecinas",
    "buscar_postura",
    "desplazamiento",
    "entorno",
    "ir_por_el_mapa",
    "mover",
    "pos_de",
]


class Cuadricula(Cuerpo):
    nombre = "cuadricula"
    junto: Hashable = (0, 1)
    con_espacio = True

    def __init__(self, max_sinergia: int = 2, radio_prueba: int = RADIO_PRUEBA, locomocion: str = "directa",
                 primitivas: Optional[Dict[str, str]] = None, observar_al_girar: bool = False) -> None:
        """``locomocion`` (G1): ``directa`` (moverse en las cuatro direcciones, Crafter) o ``giro`` (girar y avanzar
        hacia donde se mira, MiniGrid); con giro, ``primitivas`` da los nombres de las primitivas del mundo (ver
        ``motor.py``). ``observar_al_girar`` (G4a): en ``MOVER`` con giro, ejecuta solo el giro y observa antes de
        avanzar (control sensoriomotor de lazo cerrado)."""
        self._motor = MotorCuadricula(max_sinergia, locomocion, primitivas, observar_al_girar=observar_al_girar)
        self.radio_prueba = int(radio_prueba)
        self.locomocion = locomocion

    # --- espacio (D10, C1) ----------------------------------------------------------
    posicion = staticmethod(pos_de)
    distancia = staticmethod(_manhattan)    # sin envoltorio: Amenaza la llama en bucles

    @staticmethod
    def relacion(a: Any, b: Any) -> Desplazamiento:
        return desplazamiento(b[0] - a[0], b[1] - a[1])

    @staticmethod
    def magnitud(relacion: Any) -> int:
        return int(relacion[0] + relacion[1])

    @staticmethod
    def orden(relacion: Any) -> Tuple[Any, ...]:
        """A igual distancia, el desplazamiento más diagonal."""
        return (relacion[0] + relacion[1], -relacion[0])

    contiguos = staticmethod(_vecinas)

    @staticmethod
    def percibidas(postura: Optional[Dict[str, Any]]) -> Optional[Set[Any]]:
        """Las casillas a la vista (``cuerpo["casillas"]``), o None si el mundo no las da."""
        crudas = (postura or {}).get("casillas")
        if isinstance(crudas, dict) and crudas:
            return {(int(k[0]), int(k[1])) for k in crudas}
        return None

    @staticmethod
    def ubicacion_de(entidad: Any, ubicacion: str) -> Optional[str]:
        """Paso 4 (B1): ``<nombre>_x_y`` de la casilla de la entidad (``datos["pos"]``, en el marco de la odometría), con el
        nombre de la ubicación propia; None si la ubicación propia o la entidad no llevan posición."""
        aqui = pos_de(ubicacion)
        pos = (getattr(entidad, "carga", None) or {}).get("datos", {}).get("pos")
        if aqui is None or not isinstance(pos, (list, tuple)) or len(pos) != 2:
            return None
        return f"{str(ubicacion).rsplit('_', 2)[0]}_{int(pos[0])}_{int(pos[1])}"

    def motor(self) -> Optional[Motor]:
        return self._motor

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7: el cuerpo es dueño de la sección «cuadricula» (mapa local, transformaciones y modelo del cuerpo)."""
        return "cuadricula", MapaCuadricula()

    def componentes(self) -> Dict[str, List[Componente]]:
        return {"CORE.Actuar": [ModeloDirecto()], "S1.Interpretar": [MapaLocal()]}

    def ir_por_el_mapa(
        self, ctx: Contexto, clase: str, confianza: float = 0.5, excluir: frozenset = frozenset(),
        evitar: frozenset = frozenset(),
    ) -> Optional[Tuple[Tuple[int, int], int, str]]:
        """(casilla siguiente, pasos, destino ``<clase>@x_y``) hacia la casilla recordada de ``clase``, o None."""
        ruta = ir_por_el_mapa(ctx, clase, confianza, excluir, evitar=evitar)
        if ruta is None:
            return None
        primero, d, (x, y) = ruta
        return primero, d, f"{clase}@{x}_{y}"

    def ir_a_la_frontera(self, ctx: Contexto, evitar: frozenset = frozenset()) -> Optional[str]:
        """Paso 4 (B2): el id del lugar a la vista (pieza ``Exterocepcion`` con rasgo ``lugar``) que inicia la ruta hacia la
        frontera de lo visto (``mapa.ir_a_la_frontera``), o None."""
        ruta = ir_a_la_frontera(ctx, evitar=evitar)
        if ruta is None:
            return None
        primero = ruta[0]
        for p in ctx.onda.ev("Exterocepcion").values():
            pos = p.carga.get("datos", {}).get("pos")
            if p.rasgo("lugar") >= 0.5 and isinstance(pos, (list, tuple)) and len(pos) == 2 and (int(pos[0]), int(pos[1])) == primero:
                return p.id
        return None

    def recordados(self, ctx: Contexto, clases: Set[str]) -> List[Tuple[Any, str]]:
        """G4b: posiciones y clases recordadas en la sección «cuadricula» cuya clase está en ``clases``."""
        if not clases or not ctx.memoria.tiene_seccion("cuadricula"):
            return []
        mem = cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))
        return [(p, c) for p, c in sorted(mem.casillas.items()) if c in clases]
