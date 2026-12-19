"""El aparato de la respuesta demorada en el laboratorio de MiniGrid (fase 2, paso 0b; diseño en
``datos/evaluacion/fase2_paso0b/DISENO.md``, §2.2 y condiciones 0a–0h). Un instrumento de medida: con la opción
``respuesta_demorada`` apagada (cualquier otro entorno) no existe.

**Geometría (semidiamante).** El inicio está en (0, 0), mirando al norte. Las N = 9 posiciones están a distancia de
Manhattan 4 del inicio: dx = −4…4 y 4 − |dx| casillas hacia el norte. El interior transitable son las 16 casillas a
distancia < 4 del inicio por el lado norte (incluida su fila); todo lo demás es pared. Una posición sin W es pared, como
el comedero retirado de la extinción. Con ``agent_view_size`` = 9, desde el inicio mirando al norte se ven las 9.
La variante reservada (``reflejado``) es el mismo semidiamante mirando al sur.

**W** es un comedero (``entornos._Comedero``: su ``toggle`` avisa al entorno con ``responder``), de clase «caja» (o
«bola» en la variante). La regla de la Actuación vale igual que en la extinción: una W solo responde si estaba a la
vista al EMPEZAR la Actuación (``empezar_actuacion``).

**La reubicación** (diseño §2.2 y nota del implementador en 0bis). Al empezar la muestra y al acabar la demora, el
aparato lleva al agente al inicio mirando al norte. Para que cada observación difiera de la anterior en una casilla como
mucho (sin aristas no contiguas en el mapa de lugares), lo hace como un **traslado pasivo**: una casilla por Actuación,
por el interior y por el camino más corto, y al llegar gira al agente hacia el norte. Mientras dura, las acciones del
agente no hacen nada (``done``). Cada casilla del traslado queda en ``ultimo_traslado`` para que el adaptador la sume a la
odometría como desplazamiento pasivo (D22). Sin ``empezar_actuacion`` (un uso directo del entorno), el traslado avanza
una casilla en cada paso.

**El protocolo** (ensayos, hambre fijada en ``nivel_fijado``, ventanas, registro) es el común a los dos mundos
(``ida.mundos.respuesta_demorada.Protocolo``). Aquí se añade, por ensayo, el primer instante en que cada W estuvo a la
vista y al alcance (``acceso_muestra`` y ``acceso_respuesta``: pasos desde que se abrió la ventana).

**Los sucesos interpuestos** (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.2): con ``celdas_sucesos`` en
la configuración, entre la muestra y la respuesta hay recogidas forzadas de otra clase (``forma_sucesos``), de una en una
y cada una tras el mismo traslado pasivo. Sin esa clave, el aparato es el del paso 0b.
"""

from collections import deque
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from minigrid.core.grid import Grid
from minigrid.core.mission import MissionSpace
from minigrid.core.world_object import Wall
from minigrid.minigrid_env import MiniGridEnv

from ida.mundos.minigrid.laboratorio.entornos import FORMAS, ID_RESPUESTA_DEMORADA, _Comedero
from ida.mundos.respuesta_demorada import CLASE_X, Protocolo

Pos = Tuple[int, int]

__all__ = ["EntornoRespuestaDemorada", "ID_RESPUESTA_DEMORADA", "geometria"]

MISION = "laboratorio: respuesta demorada"         # el adaptador no la reconoce: objetivo None (sin misión)
RADIO = 4                                           # distancia de Manhattan del inicio a las posiciones
NORTE, SUR = 3, 1
DELTAS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def geometria(reflejado: bool = False) -> Tuple[Pos, int, List[Pos], Set[Pos], Tuple[int, int]]:
    """(inicio, rumbo del inicio, posiciones en orden de dx, interior, (ancho, alto)) del semidiamante."""
    ancho, alto = 2 * RADIO + 3, RADIO + 3
    cx = RADIO + 1
    if reflejado:
        inicio, rumbo, s = (cx, 1), SUR, 1
    else:
        inicio, rumbo, s = (cx, alto - 2), NORTE, -1
    posiciones = [(cx + dx, inicio[1] + s * (RADIO - abs(dx))) for dx in range(-RADIO, RADIO + 1)]
    interior = {(cx + dx, inicio[1] + s * n) for dx in range(-RADIO + 1, RADIO) for n in range(RADIO - abs(dx))}
    return inicio, rumbo, posiciones, interior, (ancho, alto)


class EntornoRespuestaDemorada(MiniGridEnv):
    """El semidiamante con el protocolo de la respuesta demorada."""

    respuesta_demorada = True

    def __init__(self, forma: str = "caja", color: str = "purple", reflejado: bool = False, demora_larga: int = 48,
                 ventana: Sequence[int] = (12, 8), intervalo: Any = 4, previos: int = 8, bloques: int = 4,
                 racion: float = 0.32, gasto: float = 0.04, nivel_fijado: float = 50.0, cota_traslado: int = 12,
                 agent_view_size: int = 9, forma_sucesos: str = "bola",
                 celdas_sucesos: Optional[Sequence[Sequence[int]]] = None, sucesos: Sequence[int] = (5, 4),
                 min_valiosos: int = 4, demora_tras_sucesos: int = 4, mantenimiento: int = 0, previos_x: int = 0,
                 **kwargs: Any) -> None:
        if forma not in FORMAS or forma_sucesos not in FORMAS:
            raise ValueError(f"forma de W o de los sucesos desconocida: {forma}, {forma_sucesos}")
        if celdas_sucesos is not None and forma == forma_sucesos:
            raise ValueError("los sucesos interpuestos deben ser de otra clase que W")
        self.forma, self.forma_sucesos, self.color = forma, forma_sucesos, color
        self.comer_en_actuacion = False              # lo dice el adaptador: la Actuación en curso incluye un COMER
        self.inicio, self.rumbo_inicio, self.posiciones, self.interior, (ancho, alto) = geometria(bool(reflejado))
        self.protocolo = Protocolo(n=len(self.posiciones), demora_larga=demora_larga, ventana=ventana,
                                   intervalo=intervalo, previos=previos, bloques=bloques, racion=racion, gasto=gasto,
                                   nivel_fijado=nivel_fijado, traslado=True, cota_traslado=cota_traslado,
                                   celdas_sucesos=celdas_sucesos, sucesos=sucesos, min_valiosos=min_valiosos,
                                   demora_tras_sucesos=demora_tras_sucesos, mantenimiento=mantenimiento,
                                   previos_x=previos_x)
        self._semilla: Optional[int] = None
        self._por_actuacion = False
        self._permiso = True
        self._vistos_al_empezar: Set[Pos] = set()
        self.ultimo_traslado: List[Pos] = []
        super().__init__(mission_space=MissionSpace(mission_func=lambda: MISION), width=ancho, height=alto,
                         max_steps=self.protocolo.cota_pasos(), see_through_walls=False,
                         agent_view_size=int(agent_view_size), **kwargs)

    # --- lo que lee el adaptador ----------------------------------------------------------------------------------
    @property
    def nivel(self) -> float:
        return float(self.protocolo.nivel)

    @property
    def ensayos(self) -> List[Dict[str, Any]]:
        return self.protocolo.ensayos

    def en_traslado(self) -> bool:
        return self.protocolo.en_traslado()

    def w_presentes(self) -> List[Pos]:
        """Las casillas con W ahora."""
        return [self.posiciones[i] for i in sorted(self.protocolo.presentes())]

    # --- vida -----------------------------------------------------------------------------------------------------
    def reset(self, *, seed: Optional[int] = None, options: Optional[Dict[str, Any]] = None) -> Any:
        if seed is not None:
            self._semilla = int(seed)
        return super().reset(seed=seed, options=options)

    def _gen_grid(self, width: int, height: int) -> None:
        self.grid = Grid(width, height)
        for x in range(width):
            for y in range(height):
                if (x, y) not in self.interior:
                    self.grid.set(x, y, Wall())
        self.agent_pos = self.inicio
        self.agent_dir = self.rumbo_inicio
        self.mission = MISION
        semilla = self._semilla if self._semilla is not None else int(self._rand_int(0, 2 ** 30))
        self._semilla = None
        self.protocolo.reiniciar(semilla)
        self.protocolo.abierta = self._al_abrir_respuesta
        self._permiso = True
        self._vistos_al_empezar = set()
        self.ultimo_traslado = []
        self._sincronizar()

    def _al_abrir_respuesta(self, fila: Dict[str, Any]) -> None:
        fila["acceso_respuesta"] = {}

    # --- acción ---------------------------------------------------------------------------------------------------
    def empezar_actuacion(self, vistos: Any) -> None:
        """Principio de una Actuación: qué W estaban a la vista (posiciones del mundo) y permiso para una casilla de
        traslado."""
        self._por_actuacion = True
        self._permiso = True
        if isinstance(vistos, bool):
            self._vistos_al_empezar = set(self.w_presentes()) if vistos else set()
        else:
            self._vistos_al_empezar = {(int(p[0]), int(p[1])) for p in vistos}

    def responder(self, pos: Pos) -> None:
        """``toggle`` sobre una W: un COMER del protocolo, si estaba a la vista al empezar la Actuación."""
        if pos not in self.posiciones or (self._por_actuacion and pos not in self._vistos_al_empezar):
            return
        self.protocolo.elegir(self.posiciones.index(pos))
        self._sincronizar()

    def _camino(self) -> Optional[Pos]:
        """La primera casilla del camino más corto (por el interior) hasta el inicio; None si ya está."""
        aqui = (int(self.agent_pos[0]), int(self.agent_pos[1]))
        if aqui == self.inicio:
            return None
        previo: Dict[Pos, Optional[Pos]] = {self.inicio: None}
        cola = deque([self.inicio])
        while cola:
            c = cola.popleft()
            for dx, dy in DELTAS:
                v = (c[0] + dx, c[1] + dy)
                if v in self.interior and v not in previo:
                    previo[v] = c
                    cola.append(v)
        return previo.get(aqui)

    def _trasladar(self) -> None:
        """Una casilla de traslado (o el giro final hacia el norte)."""
        siguiente = self._camino()
        aqui = (int(self.agent_pos[0]), int(self.agent_pos[1]))
        if siguiente is not None:
            self.agent_pos = siguiente
            # lo recoge y lo vacía el adaptador (``MundoLaboratorio``)
            self.ultimo_traslado.append((siguiente[0] - aqui[0], siguiente[1] - aqui[1]))
        if siguiente is None or siguiente == self.inicio:
            self.agent_dir = self.rumbo_inicio

    def _en_inicio(self) -> bool:
        return (int(self.agent_pos[0]), int(self.agent_pos[1])) == self.inicio and int(self.agent_dir) == self.rumbo_inicio

    def step(self, action: Any) -> Tuple[Any, Any, bool, bool, Dict[str, Any]]:
        trasladando = self.protocolo.en_traslado()
        if trasladando:
            action = self.actions.done
        _, recompensa, terminado, truncado, info = super().step(action)
        if trasladando and (self._permiso or not self._por_actuacion):
            self._trasladar()
        self._permiso = False
        self.protocolo.avanzar(en_inicio=self._en_inicio(),
                               comer=self.comer_en_actuacion or action == self.actions.toggle)
        self._sincronizar()
        self._anotar_acceso()
        truncado = bool(truncado or self.protocolo.terminado())
        return self.gen_obs(), recompensa, terminado, truncado, info

    # --- el mundo según el protocolo ------------------------------------------------------------------------------
    def _sincronizar(self) -> None:
        presentes = set(self.w_presentes())
        forma = self.forma_sucesos if self.protocolo.clase_presente() == CLASE_X else self.forma
        for p in self.posiciones:
            actual = self.grid.get(*p)
            if p in presentes and not isinstance(actual, _Comedero):
                self.grid.set(*p, FORMAS[forma](self.color))
            elif p not in presentes and not isinstance(actual, Wall):
                self.grid.set(*p, Wall())

    def _anotar_acceso(self) -> None:
        """Solo para el instrumento (el organismo no lo lee): al abrirse cada ventana, cuántas W presentes están a la vista
        (``w_a_la_vista_muestra`` y ``w_a_la_vista_respuesta``), y el primer instante, en pasos desde que se abrió, en que
        cada W presente está a la vista y al alcance (a distancia 1)."""
        fila = self.protocolo.fila
        if fila is not None and self.protocolo.fase == "suceso" and self.step_count == fila["sucesos"][-1]["inicio"]:
            fila["sucesos"][-1]["a_la_vista"] = any(self.agent_sees(*p) for p in self.w_presentes())
        if fila is None or self.protocolo.fase not in ("muestra", "respuesta"):
            return
        clave = "acceso_muestra" if self.protocolo.fase == "muestra" else "acceso_respuesta"
        inicio = fila["inicio_muestra"] if clave == "acceso_muestra" else fila["inicio_respuesta"]
        if self.step_count == inicio:          # al abrirse la ventana: cuántas W presentes se ven (puerta R1)
            fila["w_a_la_vista_" + self.protocolo.fase] = sum(1 for p in self.w_presentes() if self.agent_sees(*p))
        acceso = fila.setdefault(clave, {})
        ax, ay = (int(v) for v in self.agent_pos)
        for p in self.w_presentes():
            i = str(self.posiciones.index(p))
            if i not in acceso and abs(ax - p[0]) + abs(ay - p[1]) <= 1 and bool(self.agent_sees(*p)):
                acceso[i] = int(self.step_count - inicio)
