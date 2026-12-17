"""Lo activo (memoria de trabajo; fase 2, paso 2): la sección «activo» de la Memoria (D7), cuyo dueño es
``MemoriaTrabajo`` (``CORE.Memoria``, ``ida/core/memoria/memoria_trabajo.py``).

Guarda, por el id de la pieza que lo evocó, la relación del efecto valioso reciente (VISION, §8, idea g): «esta pieza me
dio esto hace poco». No guarda dónde está una clase (eso es ``Memoria.donde``). Es de una sola vida: no da legado, no
hereda y no lee el manual.

- Capacidad limitada (``capacidad``): una entrada nueva, con el almacén lleno, desplaza a la de efecto más antiguo. Una
  entrada que vuelve a dar un efecto valioso pasa a ser la más reciente; verla no la refresca.
- Activación por recencia: ``a = (capacidad − rango) / capacidad``, con rango 0 la más reciente. Sin decaimiento en el
  tiempo: lo que se olvida, se olvida por desplazamiento, por un efecto nulo sobre la misma pieza o por el sueño (el dueño
  borra y vacía).
- Una entrada solo actúa sobre una pieza de la misma clase que la que la evocó (``activacion`` da None con otra clase;
  el dueño la borra).
- La marca reaferente (iteración de diseño 2, ``datos/evaluacion/fase2_paso2/DISENO.md``, H.5 y H.11): una entrada queda
  marcada, con la posición de su pieza, cuando la pieza se ve después de su último efecto (``ver``); registrarla o
  refrescarla quita la marca, porque la pieza puede haberse consumido con la propia acción. Solo una entrada marcada se
  borra por ausencia (``ausentes``): su posición está en el campo visual y su pieza no (la ausencia que causa la propia
  acción no es evidencia en contra; von Holst y Mittelstaedt, 1950).
- El lector (H.13, ``recordadas``): las entradas marcadas cuya pieza no se ve ahora, con la posición en que se vio.

Leer es libre (``Valoracion``); escribir, solo el dueño (``Memoria.seccion_propia``)."""

from collections import OrderedDict
from typing import Any, Collection, Dict, List, Optional, Tuple

from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.vocabulario import Relacion


class Activo(Seccion):
    """Sección «activo» de la Memoria (D7): las entradas, de la menos a la más reciente."""

    def __init__(self, capacidad: int) -> None:
        if capacidad < 1:
            raise ValueError(f"La capacidad de lo activo debe ser al menos 1 (es {capacidad})")
        self.capacidad = capacidad
        # id de la pieza evocadora -> (clase, relación, latido del efecto); el orden es la recencia (la última, la más reciente)
        self.entradas: "OrderedDict[str, Tuple[str, Relacion, int]]" = OrderedDict()
        # id -> posición de la pieza al verla tras su último efecto (la marca reaferente); sin marca, no está
        self.vistas: Dict[str, Any] = {}

    def __len__(self) -> int:
        return len(self.entradas)

    def registrar(self, id: str, clase: str, relacion: Relacion, latido: int) -> Optional[str]:
        """Entrada nueva o refresco de la de ``id`` (pasa a ser la más reciente). Con el almacén lleno, desplaza a la menos
        reciente y devuelve su id; si no, None."""
        if not self.activa or not id:
            return None
        if id in self.entradas:
            del self.entradas[id]
        self.vistas.pop(id, None)
        self.entradas[id] = (clase, relacion, latido)
        if len(self.entradas) > self.capacidad:
            sale = self.entradas.popitem(last=False)[0]
            self.vistas.pop(sale, None)
            return sale
        return None

    def borrar(self, id: str) -> bool:
        """Borra la entrada de ``id``, si la hay."""
        self.vistas.pop(id, None)
        return self.entradas.pop(id, None) is not None

    def vaciar(self) -> int:
        """Vacía el almacén (el sueño) y devuelve cuántas entradas había."""
        n = len(self.entradas)
        self.entradas.clear()
        self.vistas.clear()
        return n

    def activacion(self, id: str, clase: str, relacion: Relacion) -> Optional[float]:
        """La activación de la entrada de ``id`` para ``relacion``, en (0, 1], o None si no la hay, si su relación es otra
        o si la pieza es de otra clase que la que la evocó."""
        e = self.entradas.get(id)
        if e is None or e[1] != relacion or e[0] != clase:
            return None
        rango = len(self.entradas) - 1 - list(self.entradas).index(id)
        return (self.capacidad - rango) / self.capacidad

    def activaciones(self, relacion: Relacion) -> Dict[str, Tuple[str, float]]:
        """Índice por relación: id -> (clase, activación) de las entradas de ``relacion``, para leerlas de una vez."""
        n = len(self.entradas)
        return {id: (e[0], (self.capacidad - (n - 1 - i)) / self.capacidad)
                for i, (id, e) in enumerate(self.entradas.items()) if e[1] == relacion}

    def ver(self, id: str, pos: Any) -> None:
        """La pieza de la entrada ``id`` se ve ahora, en ``pos`` (None si el mundo no da posiciones): queda marcada."""
        if id in self.entradas:
            self.vistas[id] = pos

    def ausentes(self, campo: Collection[Any], vistas: Collection[str]) -> List[str]:
        """Las entradas marcadas cuya posición está en ``campo`` (lo que el cuerpo ve ahora) y cuya pieza no está entre
        ``vistas`` (los ids percibidos): ausencias que no causó la propia acción."""
        return [id for id, pos in self.vistas.items() if pos is not None and pos in campo and id not in vistas]

    def recordadas(self, relacion: Relacion, vistas: Collection[str]) -> Dict[str, Tuple[str, float, Any]]:
        """El lector del índice por relación (DISENO, H.13): id -> (clase, activación, posición recordada) de las entradas
        de ``relacion`` marcadas con posición (su pieza se ha vuelto a ver desde su último efecto) cuya pieza no está entre
        ``vistas`` (los ids percibidos ahora)."""
        n = len(self.entradas)
        return {id: (e[0], (self.capacidad - (n - 1 - i)) / self.capacidad, self.vistas[id])
                for i, (id, e) in enumerate(self.entradas.items())
                if e[1] == relacion and self.vistas.get(id) is not None and id not in vistas}

    def de_otra_clase(self, vistas: Dict[str, str]) -> List[str]:
        """Los ids de las entradas cuya pieza se ve ahora (``vistas``: id -> clase) con otra clase."""
        return [id for id, e in self.entradas.items() if id in vistas and vistas[id] != e[0]]
