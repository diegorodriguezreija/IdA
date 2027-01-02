"""Cuerpo cuadrícula (D10): mundos de rejilla 2D con orientación (posición ``<nombre>_x_y``, ``cuerpo["casillas"]`` y
``cuerpo["orientacion"]``).

Componentes, en orden de montaje (y de ``aprender``):
- ``ModeloDirecto`` (CORE.Actuar): qué hace cada acción con el propio cuerpo;
- ``MapaLocal`` (S1.Interpretar): mapa métrico de las casillas vistas, transformaciones y cierres.
Con el núcleo v2 (D23), además ``Repertorio`` (CORE.Sentir, ``repertorio()``): los actos posibles en cada latido.

Y su capa motora (D9), ``MotorCuadricula`` (una biblioteca, no un Componente): traduce la intención a primitivas del
mundo, con como mucho ``max_sinergia`` primitivas por Actuación, y juzga su éxito. Cómo se mueve el cuerpo es un
parámetro (``locomocion``, G1): ``directa`` (Crafter) o ``giro`` (girar y avanzar, MiniGrid).

El espacio (D10, C1): ``Cuadricula`` implementa la interfaz espacial de ``Cuerpo`` con la geometría de ``geometria.py``
(posición ``<nombre>_x_y``, distancia Manhattan, desplazamiento ``(|dx|, |dy|)`` ordenado, cuatro vecinos y casillas a la
vista). ``radio_prueba``: hasta qué desplazamiento se prueba una acción con requisito de cercanía antes de caminar.
"""

from typing import Any, Collection, Dict, Hashable, List, Optional, Set, Tuple

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.mundo import Cuerpo, Motor, Perfil
from ida.nucleo.vocabulario import Verbo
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
from ida.cuerpos.cuadricula.mapa import (
    entorno_visto,
    ir_a_la_frontera,
    ir_a_lo_visto,
    ir_por_el_mapa,
    lo_visto_mas_cerca,
    seguir_rumbo,
)
from ida.cuerpos.cuadricula.core.actuar.modelo_directo import ModeloDirecto
from ida.cuerpos.cuadricula.core.sentir.repertorio import Repertorio
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.cuerpos.cuadricula.s1.interpretar.mapa_local import MapaLocal
from ida.cuerpos.cuadricula.motor import MotorCuadricula
from ida.cuerpos.cuadricula.terreno import TerrenoCuadricula

__all__ = [
    "Cuadricula",
    "MapaCuadricula",
    "MapaLocal",
    "ModeloDirecto",
    "MotorCuadricula",
    "Repertorio",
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
    PERSISTIR_PASO = True   # fase 2, paso 0c: el paso elegido persiste en los empates del modo cambiante (False: ablación)

    def __init__(self, max_sinergia: int = 2, radio_prueba: int = RADIO_PRUEBA, locomocion: str = "directa",
                 primitivas: Optional[Dict[str, str]] = None) -> None:
        """``locomocion`` (G1): ``directa`` (moverse en las cuatro direcciones, Crafter) o ``giro`` (girar y avanzar
        hacia donde se mira, MiniGrid); con giro, ``primitivas`` da los nombres de las primitivas del mundo (ver
        ``motor.py``). Con giro, el cuerpo observa al girar en un entorno dinámico (G4a: ejecuta solo el giro y observa
        antes de avanzar, control sensoriomotor de lazo cerrado); lo deduce de la locomoción (``MotorCuadricula``)."""
        self._motor = MotorCuadricula(max_sinergia, locomocion, primitivas)
        self.radio_prueba = int(radio_prueba)
        self.locomocion = locomocion
        self._repertorio: Optional[Repertorio] = None   # el de esta vida: el cuerpo nace con ella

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

    def repertorio(self) -> Optional[Componente]:
        """D23 (núcleo v2): los actos posibles en cada latido (``Repertorio``, CORE.Sentir), con los de su Motor."""
        self._repertorio = Repertorio(self._motor)
        return self._repertorio

    def terreno(self, ctx: Contexto) -> Optional[TerrenoCuadricula]:
        """D29: lo que recuerda el ``Repertorio`` de esta vida, para planear; None si no está montado o no hay posición."""
        aqui = pos_de(ctx.ubicacion())
        return TerrenoCuadricula(self._repertorio, aqui) if self._repertorio is not None and aqui is not None else None

    def ir_por_el_mapa(
        self, ctx: Contexto, clase: str, confianza: float = 0.5, excluir: frozenset = frozenset()
    ) -> Optional[Tuple[Tuple[int, int], int, str]]:
        """(casilla siguiente, pasos, destino ``<clase>@x_y``) hacia la casilla recordada de ``clase``, o None."""
        ruta = ir_por_el_mapa(ctx, clase, confianza, excluir)
        if ruta is None:
            return None
        primero, d, (x, y) = ruta
        return primero, d, f"{clase}@{x}_{y}"

    def paso_que_persiste(self, ctx: Contexto) -> Optional[str]:
        """Fase 2, paso 0c: en el modo en que el motor solo gira (locomoción por giro y mapa cambiante, ``motor.py``,
        G4a), el lugar contiguo elegido para MOVER en el latido anterior, para que se mantenga mientras siga siendo un
        mejor paso (``lugares``) y el empate no cambie de lado al girar. Fuera de ese modo, o con ``PERSISTIR_PASO``
        apagado (ablación), None: el desempate es el de siempre."""
        if not self.PERSISTIR_PASO or not self._motor.observar_al_girar:
            return None
        memoria = getattr(ctx, "memoria", None)
        if memoria is None or not memoria.tiene_seccion("cuadricula") or not getattr(memoria.seccion("cuadricula"), "dinamico", False):
            return None
        previa = ctx.onda.ei("Accion").get("Accion")
        if previa is None or previa.carga.get("verbo") != Verbo.MOVER:
            return None
        objetivo = str(previa.carga.get("objetivo") or "")
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = pos_de(yo.carga.get("ubicacion")) if yo is not None else None
        destino = pos_de(objetivo)
        if aqui is None or destino is None or _manhattan(aqui, destino) != 1:
            return None
        return objetivo

    def ir_a_la_frontera(self, ctx: Contexto) -> Optional[str]:
        """Paso 4 (B2): el id del lugar a la vista (pieza ``Exterocepcion`` con rasgo ``lugar``) que inicia la ruta hacia la
        frontera de lo visto (``mapa.ir_a_la_frontera``), o None."""
        sigue = self.paso_que_persiste(ctx)   # paso 0c, iteración 2: solo en el modo cambiante
        ruta = ir_a_la_frontera(ctx, pos_de(sigue) if sigue is not None else None)
        return self._lugar_en(ctx, ruta[0]) if ruta is not None else None

    # --- D24 (encargo 88): volver a lo visto y formas de buscar ---
    lo_visto_mas_cerca = staticmethod(lo_visto_mas_cerca)
    seguir_rumbo = staticmethod(seguir_rumbo)
    entorno_visto = staticmethod(entorno_visto)

    def ir_a_lo_visto(self, ctx: Contexto, clases: Collection[str], borde: bool = False, pasos: Optional[int] = None,
                      entrar: bool = False) -> Optional[Tuple[str, str]]:
        ruta = ir_a_lo_visto(ctx, clases, borde, pasos, entrar)
        lugar = self._lugar_en(ctx, ruta[0]) if ruta is not None else None
        return (lugar, ruta[2]) if ruta is not None and lugar is not None else None

    @staticmethod
    def _lugar_en(ctx: Contexto, primero: Tuple[int, int]) -> Optional[str]:
        """El id del lugar a la vista en la casilla ``primero``, o None."""
        for p in ctx.onda.ev("Exterocepcion").values():
            pos = p.carga.get("datos", {}).get("pos")
            if p.rasgo("lugar") >= 0.5 and isinstance(pos, (list, tuple)) and len(pos) == 2 and (int(pos[0]), int(pos[1])) == primero:
                return p.id
        return None
