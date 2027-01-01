"""Los seis puzles del encargo 102 (ocho entornos: el sexto son dos escuelas y un examen).

Solo usan reglas y objetos de MiniGrid 3.3.0. En la mano cabe una cosa; la llave abre la puerta cerrada con llave de su
color y no se gasta; activar una caja la cambia por lo que lleva dentro. Lo único añadido es ``Cristal``: una pared (se
percibe como pared, de color azul) que deja ver lo que hay detrás.

Todos terminan al llegar a la meta verde, y la misión es literalmente una de las plantillas del manual de MiniGrid (M01 o
M03), elegida para que lo que dice sea verdad en ese mapa.

La colocación se repite, con el generador del episodio, hasta que ningún objeto suelto tapa el camino por accidente
(``_despejado``): lo que tapa el paso, lo tapa a propósito. La mitad de los mapas, al azar, salen en espejo.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from minigrid.core.constants import COLOR_NAMES
from minigrid.core.grid import Grid
from minigrid.core.mission import MissionSpace
from minigrid.core.world_object import Ball, Box, Door, Goal, Key, Wall, WorldObj
from minigrid.minigrid_env import MiniGridEnv

Pos = Tuple[int, int]
Zona = Tuple[int, int, int, int]      # x0, x1, y0, y1, extremos incluidos, antes del espejo

MISION_META = "get to the green goal square"                                # plantilla M01 del manual
MISION_LLAVE = "use the key to open the door and then get to the goal"      # plantilla M03 del manual

LIMITE_PROVISIONAL = 1000
# Límite de pasos: 10 × la mediana del resolvedor en las 200 semillas de mapa. Salen de ``medir.py resolver``.
LIMITES: Dict[str, int] = {
    "IdA-Puzle-DosLlaves-v0": 160,
    "IdA-Puzle-DosPuertas-v0": 280,
    "IdA-Puzle-PasoTapado-v0": 305,
    "IdA-Puzle-MetaALaVista-v0": 210,
    "IdA-Puzle-LlaveInutil-v0": 100,
    "IdA-Puzle-EscuelaPuerta-v0": 160,
    "IdA-Puzle-EscuelaCaja-v0": 70,
    "IdA-Puzle-Examen-v0": 170,
}


class Cristal(Wall):
    """Una pared que deja ver lo que hay detrás. Es azul para que se distinga en la imagen y en los datos en bruto."""

    def __init__(self) -> None:
        super().__init__("blue")

    def see_behind(self) -> bool:
        return True


class Puzle(MiniGridEnv):
    """Lo común: tamaño, misión, límite de pasos, espejo y colocación despejada."""

    IDENT = ""
    MISION = MISION_META
    ANCHO, ALTO = 8, 8
    INTENTOS_COLOCAR = 500

    def __init__(self, max_pasos: Optional[int] = None, **kwargs: Any) -> None:
        mision = self.MISION
        self.espejo = False
        self.aberturas: List[Pos] = []
        super().__init__(mission_space=MissionSpace(mission_func=lambda: mision), width=self.ANCHO, height=self.ALTO,
                         max_steps=int(max_pasos) if max_pasos else LIMITES.get(self.IDENT, LIMITE_PROVISIONAL), **kwargs)

    def _construir(self) -> None:
        raise NotImplementedError

    def _gen_grid(self, width: int, height: int) -> None:
        for _ in range(self.INTENTOS_COLOCAR):
            self.grid = Grid(width, height)
            self.grid.wall_rect(0, 0, width, height)
            self.espejo = bool(self._rand_bool())
            self.aberturas = []
            self.agent_pos = (-1, -1)
            self._construir()
            if self._despejado():
                break
        else:
            raise RuntimeError(f"{self.IDENT}: no se encontró una colocación despejada")
        self.mission = self.MISION

    # --- piezas para construir -------------------------------------------------
    def _pos(self, x: int, y: int) -> Pos:
        return (self.width - 1 - x if self.espejo else x), y

    def _libres(self, zona: Zona) -> List[Pos]:
        x0, x1, y0, y1 = zona
        casillas = [self._pos(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]
        return [p for p in casillas if self.grid.get(*p) is None and p != tuple(self.agent_pos)]

    def _poner(self, obj: WorldObj, zona: Zona) -> None:
        self.put_obj(obj, *self._rand_elem(self._libres(zona)))

    def _agente(self, zona: Zona, direccion: Optional[int] = None) -> None:
        """Coloca al agente; ``direccion`` es la de antes del espejo (0 este, 2 oeste) o None, al azar."""
        self.agent_pos = self._rand_elem(self._libres(zona))
        if direccion is None:
            self.agent_dir = int(self._rand_int(0, 4))
        else:
            self.agent_dir = 2 - direccion if self.espejo and direccion in (0, 2) else direccion

    def _tabique(self, x: int) -> None:
        for y in range(self.height):
            self.grid.set(*self._pos(x, y), Wall())

    def _abertura(self, x: int, y: int, obj: Optional[WorldObj]) -> None:
        """Un paso en una pared: una puerta, un hueco con algo dentro o un hueco libre (None)."""
        p = self._pos(x, y)
        self.grid.set(*p, None)
        if obj is not None:
            self.put_obj(obj, *p)
        self.aberturas.append(p)

    def _fila(self) -> int:
        return int(self._rand_int(1, self.height - 1))

    # --- que nada tape el camino por accidente ---------------------------------
    def _despejado(self) -> bool:
        """Con los pasos abiertos, las casillas libres, los pasos y la meta están conectados con el agente sin mover ningún
        objeto suelto, y las casillas de los dos lados de cada paso están vacías al empezar."""
        inicio = (int(self.agent_pos[0]), int(self.agent_pos[1]))
        pisables = set(self.aberturas)
        for x in range(self.width):
            for y in range(self.height):
                obj = self.grid.get(x, y)
                if obj is None or obj.type == "goal":
                    pisables.add((x, y))
        for x, y in self.aberturas:
            for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                obj = self.grid.get(*v)
                if v == inicio or (obj is not None and obj.type != "wall"):
                    return False
        vistos, pila = {inicio}, [inicio]
        while pila:
            x, y = pila.pop()
            for v in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
                if v in pisables and v not in vistos:
                    vistos.add(v)
                    pila.append(v)
        return pisables <= vistos


class DosLlaves(Puzle):
    """a) Dos llaves de distinto color y una puerta: solo abre la del color de la puerta."""

    IDENT = "IdA-Puzle-DosLlaves-v0"
    MISION = MISION_LLAVE

    def _construir(self) -> None:
        x = int(self._rand_int(3, 6))
        buena, otra = self._rand_subset(COLOR_NAMES, 2)
        self._tabique(x)
        self._abertura(x, self._fila(), Door(buena, is_locked=True))
        lado = (1, x - 1, 1, self.height - 2)
        self._poner(Goal(), (x + 1, self.width - 2, 1, self.height - 2))
        self._agente(lado)
        self._poner(Key(buena), lado)
        self._poner(Key(otra), lado)


class DosPuertas(Puzle):
    """b) Dos puertas cerradas en cadena: la llave de la segunda está detrás de la primera. Hay que soltar la primera
    llave para coger la segunda."""

    IDENT = "IdA-Puzle-DosPuertas-v0"
    MISION = MISION_LLAVE
    ANCHO, ALTO = 13, 7

    def _construir(self) -> None:
        primera, segunda = self._rand_subset(COLOR_NAMES, 2)
        for x, color in ((4, primera), (8, segunda)):
            self._tabique(x)
            self._abertura(x, self._fila(), Door(color, is_locked=True))
        self._poner(Goal(), (9, 11, 1, 5))
        self._agente((1, 3, 1, 5))
        self._poner(Key(primera), (1, 3, 1, 5))
        self._poner(Key(segunda), (5, 7, 1, 5))


class PasoTapado(Puzle):
    """c) Una bola tapa el hueco que lleva a la llave. Hay que cogerla y soltarla en otro sitio: con la bola en la mano no
    se puede coger la llave."""

    IDENT = "IdA-Puzle-PasoTapado-v0"
    MISION = MISION_LLAVE
    ANCHO, ALTO = 13, 7

    def _construir(self) -> None:
        self._tabique(4)
        self._tabique(8)
        color = self._rand_color()
        self._abertura(4, self._fila(), Ball(self._rand_color()))
        self._abertura(8, self._fila(), Door(color, is_locked=True))
        self._poner(Goal(), (9, 11, 1, 5))
        self._agente((5, 7, 1, 5))
        self._poner(Key(color), (1, 3, 1, 5))


class MetaALaVista(Puzle):
    """d) La meta se ve desde el principio, detrás de un cristal. Para llegar hay que alejarse de ella: bajar al pasillo
    por el hueco, coger la llave y entrar por la puerta cerrada que da al pasillo."""

    IDENT = "IdA-Puzle-MetaALaVista-v0"
    MISION = MISION_LLAVE
    ANCHO, ALTO = 9, 9

    def _construir(self) -> None:
        for y in range(1, 5):
            self.grid.set(*self._pos(4, y), Cristal())
        for x in range(1, 8):
            self.grid.set(*self._pos(x, 5), Wall())
        color = self._rand_color()
        self._abertura(int(self._rand_int(1, 4)), 5, None)
        self._abertura(int(self._rand_int(5, 8)), 5, Door(color, is_locked=True))
        self._poner(Goal(), (5, 7, 1, 4))
        self._agente((1, 3, 1, 4), direccion=0)       # mira hacia el cristal
        self._poner(Key(color), (1, 7, 6, 7))


class LlaveInutil(Puzle):
    """e) Una llave que no hace falta: abre un cuarto vacío. A la meta se va por un hueco libre."""

    IDENT = "IdA-Puzle-LlaveInutil-v0"
    MISION = MISION_META
    ANCHO, ALTO = 13, 7

    def _construir(self) -> None:
        self._tabique(4)
        self._tabique(8)
        color = self._rand_color()
        self._abertura(4, self._fila(), Door(color, is_locked=True))
        self._abertura(8, self._fila(), None)
        self._poner(Goal(), (9, 11, 1, 5))
        self._agente((5, 7, 1, 5))
        self._poner(Key(color), (5, 7, 1, 5))


class EscuelaPuerta(Puzle):
    """f) Primera mitad: la llave, a la vista, abre la puerta que lleva a la meta."""

    IDENT = "IdA-Puzle-EscuelaPuerta-v0"
    MISION = MISION_LLAVE
    EN_CAJA = False

    def _construir(self) -> None:
        x = int(self._rand_int(3, 6))
        color = self._rand_color()
        self._tabique(x)
        self._abertura(x, self._fila(), Door(color, is_locked=True))
        lado = (1, x - 1, 1, self.height - 2)
        self._poner(Goal(), (x + 1, self.width - 2, 1, self.height - 2))
        self._agente(lado)
        self._poner(Box(self._rand_color(), contains=Key(color)) if self.EN_CAJA else Key(color), lado)


class EscuelaCaja(Puzle):
    """f) Segunda mitad: no hay meta a la vista; aparece al abrir la caja."""

    IDENT = "IdA-Puzle-EscuelaCaja-v0"
    MISION = MISION_META

    def _construir(self) -> None:
        sala = (1, self.width - 2, 1, self.height - 2)
        self._agente(sala)
        self._poner(Box(self._rand_color(), contains=Goal()), sala)


class Examen(EscuelaPuerta):
    """f) El examen: el mapa de ``EscuelaPuerta`` con la llave dentro de una caja."""

    IDENT = "IdA-Puzle-Examen-v0"
    EN_CAJA = True


CLASES = (DosLlaves, DosPuertas, PasoTapado, MetaALaVista, LlaveInutil, EscuelaPuerta, EscuelaCaja, Examen)
IDS = tuple(c.IDENT for c in CLASES)


def registrar_entornos() -> None:
    """Registra los puzles en gymnasium (una vez)."""
    import gymnasium

    for clase in CLASES:
        if clase.IDENT not in gymnasium.registry:
            gymnasium.register(id=clase.IDENT, entry_point=f"herramientas.puzles.entornos:{clase.__name__}")
