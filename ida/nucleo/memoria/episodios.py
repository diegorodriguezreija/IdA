"""Los episodios (memoria episódica; fase 2, paso 3): la sección «episodios» de la Memoria (D7), cuyo dueño es
``MemoriaEpisodica`` (``CORE.Memoria``, ``ida/core/memoria/memoria_episodica.py``).

Guarda cada suceso, uno a uno: qué (la pieza y su clase, con el verbo y la relación que juzgó el Core), dónde (la posición
en que se veía la pieza al actuar), cuándo (el latido) y cómo salió (``valioso``, ``nulo`` o ``dañino``). No elige lo que
merece recordarse: eso es de la consolidación (``datos/evaluacion/fase2_paso3/DISENO.md``, «Decisiones tras la parada del
punto 1»). Es de una sola vida: no da legado, no hereda y no lee el manual.

- **Para ordenar cuenta el suceso más reciente de cada pieza** (``ultimo``). Si no fue valioso, la pieza no se promueve.
- **La marca de «vuelto a ver»** (la reaferente del paso 2): un suceso nuevo la quita, porque la pieza puede haberse
  consumido con la propia acción; ver la pieza la pone, con su posición; ver vacía su posición la quita, sin borrar el
  episodio.
- **La competición en la recuperación** (DISENO, B.3): entre las piezas de una clase que aún pueden ser respuesta (a la
  vista, o fuera de ella y vueltas a ver), ``a = (1/edad) / Σ(1/edad)``, con la edad en latidos. En la suma entran también
  las de último suceso no valioso, que no reciben activación. Es una regla de razón, fuerza entre suma de fuerzas
  (Raaijmakers y Shiffrin, 1981); usar 1/edad como fuerza es nuestro.
- **Caducidad:** τ = ``Proposicion.TAU_OLVIDO`` (150 latidos), el horizonte de una huella sin confirmar. **Cota:**
  ``CAPACIDAD_DIURNO`` (256), la del búfer diurno; con el almacén lleno sale el más antiguo.

Leer es libre (``Valoracion``); escribir, solo el dueño (``Memoria.seccion_propia``)."""

from collections import deque
from typing import Any, Callable, Collection, Deque, Dict, NamedTuple, Optional, Tuple

from ida.nucleo.memoria.mecanismos import Mecanismos
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.vocabulario import Relacion, Verbo

VALIOSO, NULO, DANINO = "valioso", "nulo", "dañino"


class Episodio(NamedTuple):
    """Un suceso: la acción ``verbo`` sobre la pieza ``id`` en el latido ``latido`` y su ``resultado``.

    ``necesidades``: las necesidades concretas que subieron con este suceso (fase 3, memoria por necesidad)."""

    id: str
    clase: str
    verbo: Optional[Verbo]
    relacion: Relacion
    pos: Any
    latido: int
    resultado: str
    necesidades: Tuple[str, ...] = ()


class Episodios(Seccion):
    """Sección «episodios» de la Memoria (D7): los sucesos, del más antiguo al más reciente."""

    def __init__(self, capacidad: int = Mecanismos.CAPACIDAD_DIURNO) -> None:
        if capacidad < 1:
            raise ValueError(f"La cota de los episodios debe ser al menos 1 (es {capacidad})")
        self.capacidad = capacidad
        self.sucesos: Deque[Episodio] = deque()
        self.ultimo: Dict[str, Episodio] = {}     # id de la pieza -> su suceso más reciente
        self.vistas: Dict[str, Any] = {}          # id -> posición de la pieza al verla tras su último suceso (la marca)

    def __len__(self) -> int:
        return len(self.sucesos)

    def _sale(self) -> None:
        e = self.sucesos.popleft()
        if self.ultimo.get(e.id) is e:
            del self.ultimo[e.id]
            self.vistas.pop(e.id, None)

    def registrar(self, e: Episodio) -> None:
        """Un suceso nuevo: pasa a ser el último de su pieza y le quita la marca."""
        if not self.activa or not e.id:
            return
        self.sucesos.append(e)
        self.ultimo[e.id] = e
        self.vistas.pop(e.id, None)
        if len(self.sucesos) > self.capacidad:
            self._sale()

    def caducar(self, ahora: int) -> None:
        """Salen los sucesos con más de ``TAU_OLVIDO`` latidos."""
        while self.sucesos and ahora - self.sucesos[0].latido > Proposicion.TAU_OLVIDO:
            self._sale()

    def ver(self, vistas: Dict[str, Tuple[str, Any]], campo: Collection[Any]) -> None:
        """Lo que se ve ahora (id -> (clase, posición)) y el campo visual: marca las piezas con episodio que se ven con su
        misma clase y quita la marca a las que se ven con otra o cuya posición se ve vacía."""
        for id, e in self.ultimo.items():
            if id in vistas:
                clase, pos = vistas[id]
                if clase == e.clase:
                    self.vistas[id] = pos
                else:
                    self.vistas.pop(id, None)
            elif id in self.vistas and self.vistas[id] in campo:
                del self.vistas[id]

    def activaciones(self, relacion: Relacion, vistas: Dict[str, str], ahora: int,
                     deseada: Callable[[str], bool],
                     necesidad: Optional[str] = None) -> Dict[str, Tuple[str, float, Any]]:
        """id -> (clase, activación, posición recordada) de las piezas cuyo último suceso fue valioso para ``relacion`` y
        que aún pueden ser respuesta: las que están entre ``vistas`` (id -> clase) con su misma clase y, si la clase es
        ``deseada``, las que no se ven y están marcadas con posición. Si se indica ``necesidad``, excluye los episodios
        que guardaron necesidades concretas distintas."""
        compiten = [
            (e, 1.0 / max(1, ahora - e.latido))
            for id, e in self.ultimo.items()
            if e.relacion == relacion
            and (necesidad is None or not e.necesidades or necesidad in e.necesidades)
            and (vistas[id] == e.clase if id in vistas else self.vistas.get(id) is not None and deseada(e.clase))
        ]
        suma: Dict[str, float] = {}
        for e, fuerza in compiten:
            suma[e.clase] = suma.get(e.clase, 0.0) + fuerza
        return {e.id: (e.clase, fuerza / suma[e.clase], self.vistas.get(e.id))
                for e, fuerza in compiten if e.resultado == VALIOSO}
