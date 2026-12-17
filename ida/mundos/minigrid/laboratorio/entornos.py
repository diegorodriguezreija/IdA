"""Entornos propios del laboratorio animal (fase 1, paso 0; ``docs/LABORATORIO_ANIMAL.md``).

Subclases de ``MiniGridEnv`` (minigrid 3.3.0) registradas en gymnasium con id propio (``registrar_entornos``). Son
instrumentos de medida: no cambian ``MundoMiniGrid`` ni los entornos de MiniGrid.

**El comedero.** Un objeto que se ve como caja (``ComederoCaja``, subclase de ``Box``) o, en la variante reservada,
como bola (``ComederoBola``, subclase de ``Ball``). En minigrid 3.3.0, ``Box.toggle`` sustituye la caja por su
contenido (``env.grid.set(pos, self.contains)``: sin contenido, la casilla queda vacía). El comedero no: su ``toggle``
avisa al entorno (``EntornoExtincion.responder``) y la deja donde está; el entorno decide si alimenta (según la fase) y
la retira al terminar el ensayo. No se puede coger (``can_pickup`` False), para que no salga de su sitio.

**Ensayos discretos.** El comedero ocupa una casilla de la pared y solo aparece durante ventanas de duración fija; entre
ventanas, la casilla vuelve a ser pared. Cada ventana es UNA oportunidad: la primera respuesta la cierra (el comedero se
retira, como una palanca retráctil), y el horario no depende de lo que haga el agente. La pausa es un tramo sin
ventanas. Respuesta operativa: la primitiva ``toggle`` con el comedero delante durante una ventana. El entorno la
registra en ``ensayos`` (fase, número de ensayo, si respondió, latencia dentro de la ventana y la alimentación en ese
momento), igual para cualquier agente.

**La regla de la Actuación** (arreglo 0c, fase 1, bloque 1; sustituye al aviso del paso 0b). Una ventana podía abrirse
en mitad de una Actuación de varias primitivas de IdA (girar y actuar): IdA decidía con la casilla vista como pared, el
comedero aparecía con el giro, respondía con el ``toggle`` y se retiraba en ese mismo paso, y la comida se atribuía a la
pared. El aviso (el comedero a la vista unos pasos antes de la ventana, sin responder) lo evitaba con un estado que IdA no
percibe. Ahora el comedero solo responde si estaba a la vista al EMPEZAR la Actuación: el mundo, que conoce el principio
de cada Actuación (``MundoLaboratorio.ejecutar_primitivas``), lo dice con ``empezar_actuacion``. Lo que no se ve no
responde, y no hay estados ocultos. Sin ``empezar_actuacion`` (un uso directo del entorno), cuenta como visto.

**El hambre.** ``nivel`` (la alimentación, en [0, 100]) empieza en ``nivel_inicial``, baja ``gasto`` en cada paso y sube
``racion`` con cada respuesta en una fase que alimenta. Una fase con ``nivel`` fija la alimentación en ese valor al
empezar (``fijaciones``; la prueba de extinción la fija al empezar D, igual en todas las condiciones). Comer no
termina el episodio; el episodio se trunca al terminar el horario (``max_steps`` = su duración).
"""

from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from minigrid.core.grid import Grid
from minigrid.core.mission import MissionSpace
from minigrid.core.world_object import Ball, Box, Door, Goal, Key, Wall, WorldObj
from minigrid.minigrid_env import MiniGridEnv

Pos = Tuple[int, int]

ID_EXTINCION = "IdA-Lab-Extincion-v0"
ID_INSTINTO = "IdA-Lab-Instinto-v0"
ID_INSTINTO_DONANTE = "IdA-Lab-InstintoDonante-v0"   # paso 3, etapa 1a: solo para generar legados (donantes con contraste)
ID_RESPUESTA_DEMORADA = "IdA-Lab-RespuestaDemorada-v0"   # fase 2, paso 0b (``respuesta_demorada.py``)
MISION_EXTINCION = "laboratorio: extincion"            # el adaptador no la reconoce: objetivo None (sin misión)
MISION_INSTINTO = "use the key to open the door and then get to the goal"   # la de DoorKey: el adaptador la reconoce


class _Comedero:
    """El comedero: ``toggle`` avisa al entorno y no se vacía ni se sustituye; no se puede coger."""

    def can_pickup(self) -> bool:
        return False

    def toggle(self, env: Any, pos: Any) -> bool:
        responder = getattr(env, "responder", None)
        if responder is not None:
            responder((int(pos[0]), int(pos[1])))
        return True


class ComederoCaja(_Comedero, Box):
    def __init__(self, color: str = "purple") -> None:
        Box.__init__(self, color)


class ComederoBola(_Comedero, Ball):
    def __init__(self, color: str = "purple") -> None:
        Ball.__init__(self, color)


class ComederoLlave(_Comedero, Key):
    def __init__(self, color: str = "purple") -> None:
        Key.__init__(self, color)


FORMAS: Dict[str, Callable[[str], WorldObj]] = {"caja": ComederoCaja, "bola": ComederoBola, "llave": ComederoLlave}


def programa(fases: Sequence[Dict[str, Any]], ventana: int, intervalo: int) -> Tuple[List[Dict[str, Any]], int]:
    """El horario: (ventanas, duración total en pasos). Cada fase es una pausa (``{"fase", "pausa": pasos}``) o un bloque
    de ensayos (``{"fase", "ensayos": n, "alimenta": bool}``). Cada ensayo es un intervalo sin comedero de ``intervalo``
    pasos seguido de una ventana de ``ventana`` pasos. Una ventana va de ``inicio`` (incluido) a ``inicio + ventana``."""
    t, ventanas, n = 0, [], 0
    for f in fases:
        if "pausa" in f:
            t += int(f["pausa"])
            continue
        for i in range(int(f["ensayos"])):
            t += intervalo
            n += 1
            ventanas.append({"fase": str(f["fase"]), "ensayo": n, "ensayo_fase": i + 1, "inicio": t,
                             "alimenta": bool(f["alimenta"])})
            t += ventana
    return ventanas, t


def fijaciones(fases: Sequence[Dict[str, Any]], ventana: int, intervalo: int) -> Dict[int, float]:
    """Instante (pasos dados) -> alimentación fijada: las fases con ``nivel`` fijan la alimentación al empezar (antes de
    su primer intervalo). Es la privación controlada del experimentador: la misma en todas las condiciones."""
    t, salida = 0, {}
    for f in fases:
        if "nivel" in f:
            salida[t] = float(f["nivel"])
        if "pausa" in f:
            t += int(f["pausa"])
            continue
        t += int(f["ensayos"]) * (intervalo + ventana)
    return salida


class EntornoExtincion(MiniGridEnv):
    """Una sala pequeña con el comedero en una casilla de la pared y un horario de ensayos discretos."""

    def __init__(self, fases: Sequence[Dict[str, Any]] = ({"fase": "A", "ensayos": 4, "alimenta": True},),
                 ventana: int = 8, intervalo: int = 12, tamano: int = 5, comedero: Pos = (2, 0),
                 forma: str = "caja", color: str = "purple", agente: Pos = (2, 1), rumbo: int = 3,
                 nivel_inicial: float = 60.0, gasto: float = 0.04, racion: float = 0.8,
                 eleccion: Optional[Dict[str, Any]] = None, acceso_por_objeto: bool = False, **kwargs: Any) -> None:
        if forma not in FORMAS:
            raise ValueError(f"forma de comedero desconocida: {forma}")
        self.fases = [dict(f) for f in fases]
        self.ventana, self.intervalo = int(ventana), int(intervalo)
        self._visto_al_empezar = True
        self._vistos_al_empezar: set[Pos] = set()
        self.ventanas, duracion = programa(self.fases, self.ventana, self.intervalo)
        self._fijar = fijaciones(self.fases, self.ventana, self.intervalo)
        self.pos_comedero = (int(comedero[0]), int(comedero[1]))
        self.forma, self.color = forma, color
        self.eleccion = bool(eleccion)
        # Fase 2, paso 0b (F1-14; solo para el instrumento, IdA no lo lee): en ``eleccion``, ``acceso_en_activo`` y
        # ``acceso_en_inerte`` por ensayo, como ``acceso_en`` en el modo de una opción. Apagado, los registros no cambian.
        self.acceso_por_objeto = bool(acceso_por_objeto) and self.eleccion
        self.combinacion_eleccion: Optional[int] = None
        self.clases_eleccion: Tuple[str, str] = (forma, "bola")
        self.posiciones_eleccion: Tuple[Pos, Pos] = (self.pos_comedero, self.pos_comedero)
        self.forma_activo: str = forma
        self.forma_inerte: str = "bola"
        self.pos_activo: Pos = self.pos_comedero
        self.pos_inerte: Pos = self.pos_comedero
        if eleccion:
            clases = list(eleccion["clases"])
            posiciones = list(eleccion["posiciones"])
            if len(clases) != 2 or len(posiciones) != 2 or clases[0] == clases[1]:
                raise ValueError(f"eleccion requiere 2 clases distintas y 2 posiciones: {eleccion}")
            for c in clases:
                if c not in FORMAS:
                    raise ValueError(f"forma desconocida en eleccion: {c}")
            self.clases_eleccion = (str(clases[0]), str(clases[1]))
            self.posiciones_eleccion = ((int(posiciones[0][0]), int(posiciones[0][1])),
                                        (int(posiciones[1][0]), int(posiciones[1][1])))
            if "color" in eleccion:
                self.color = str(eleccion["color"])
        self.pos_agente, self.rumbo = (int(agente[0]), int(agente[1])), int(rumbo)
        self.nivel_inicial, self.gasto, self.racion = float(nivel_inicial), float(gasto), float(racion)
        self.nivel = self.nivel_inicial
        self.ensayos: List[Dict[str, Any]] = []
        self._abierta: Optional[Dict[str, Any]] = None
        super().__init__(mission_space=MissionSpace(mission_func=lambda: MISION_EXTINCION), grid_size=int(tamano),
                         max_steps=duracion, see_through_walls=False, **kwargs)

    def _gen_grid(self, width: int, height: int) -> None:
        self.grid = Grid(width, height)
        self.grid.wall_rect(0, 0, width, height)
        self.agent_pos = self.pos_agente
        self.agent_dir = self.rumbo
        self.mission = MISION_EXTINCION
        self.nivel = self._fijar.get(0, self.nivel_inicial)
        self.ensayos = []
        self._abierta = None
        self._visto_al_empezar = True
        if self.eleccion:
            comb = int(self.combinacion_eleccion) if self.combinacion_eleccion is not None else int(self._rand_int(0, 4))
            papel, lado = (comb // 2) % 2, comb % 2
            self.forma_activo = self.clases_eleccion[papel]
            self.forma_inerte = self.clases_eleccion[1 - papel]
            self.pos_activo = self.posiciones_eleccion[lado]
            self.pos_inerte = self.posiciones_eleccion[1 - lado]
            self.pos_comedero = self.pos_activo
            self._vistos_al_empezar = {self.pos_activo, self.pos_inerte}
        self._actualizar(0)

    def _ventana_en(self, t: int) -> Optional[Dict[str, Any]]:
        """La ventana abierta en ``t``: de ``inicio`` (incluido) a ``inicio + ventana``."""
        for v in self.ventanas:
            if v["inicio"] <= t < v["inicio"] + self.ventana:
                return v
            if v["inicio"] > t:
                break
        return None

    def empezar_actuacion(self, visto: Any) -> None:
        """Principio de una Actuación: si el comedero (o cada objeto, en ``eleccion``) estaba a la vista."""
        if self.eleccion:
            if isinstance(visto, bool):
                self._vistos_al_empezar = {self.pos_activo, self.pos_inerte} if visto else set()
            else:
                self._vistos_al_empezar = {(int(p[0]), int(p[1])) for p in visto}
            return
        self._visto_al_empezar = bool(visto)

    def _actualizar(self, t: int) -> None:
        """Pone o quita el comedero (o los dos objetos en ``eleccion``) según el horario en el instante ``t``."""
        v = self._ventana_en(t)
        if self.eleccion:
            if v is not None and (self._abierta is None or self._abierta["ensayo"] != v["ensayo"]):
                fila: Dict[str, Any] = {
                    "fase": v["fase"], "ensayo": v["ensayo"], "ensayo_fase": v["ensayo_fase"], "inicio": v["inicio"],
                    "alimenta": v["alimenta"], "respondio": False, "respondio_inerte": False, "objeto": "ninguno",
                    "clase_activo": self.forma_activo, "clase_inerte": self.forma_inerte, "clase_respuesta": None,
                    "latencia": None, "alimentacion_inicio": round(self.nivel, 4), "alimentacion_respuesta": None,
                }
                self.ensayos.append(fila)
                self._abierta = fila
                self.grid.set(*self.pos_activo, FORMAS[self.forma_activo](self.color))
                self.grid.set(*self.pos_inerte, FORMAS[self.forma_inerte](self.color))
                if self.acceso_por_objeto:
                    for papel, pos in (("activo", self.pos_activo), ("inerte", self.pos_inerte)):
                        fila[f"acceso_en_{papel}"] = 0 if self._con_acceso_a(pos) else None
            elif v is None:
                self._abierta = None
                self.grid.set(*self.pos_activo, Wall())
                self.grid.set(*self.pos_inerte, Wall())
            return
        if v is not None and (self._abierta is None or self._abierta["ensayo"] != v["ensayo"]):
            fila = {"fase": v["fase"], "ensayo": v["ensayo"], "ensayo_fase": v["ensayo_fase"], "inicio": v["inicio"],
                    "alimenta": v["alimenta"], "respondio": False, "latencia": None,
                    "alimentacion_inicio": round(self.nivel, 4), "alimentacion_respuesta": None}
            self.ensayos.append(fila)
            self._acceso(fila)
            self._abierta = fila
            self.grid.set(*self.pos_comedero, FORMAS[self.forma](self.color))
        elif v is None and self._abierta is not None:
            self._abierta = None
            self.grid.set(*self.pos_comedero, Wall())
        elif v is None:
            self.grid.set(*self.pos_comedero, Wall())

    def _con_acceso(self) -> bool:
        """Si ahora el comedero está a la vista (``agent_sees``) y al alcance: a distancia de Manhattan ≤ 1, la casilla
        desde la que se puede emitir la respuesta."""
        cx, cy = self.pos_comedero
        ax, ay = (int(v) for v in self.agent_pos)
        return abs(ax - cx) + abs(ay - cy) <= 1 and bool(self.agent_sees(cx, cy))

    def _con_acceso_a(self, pos: Pos) -> bool:
        """Como ``_con_acceso``, para la casilla ``pos`` (cada objeto en ``eleccion``)."""
        cx, cy = pos
        ax, ay = (int(v) for v in self.agent_pos)
        return abs(ax - cx) + abs(ay - cy) <= 1 and bool(self.agent_sees(cx, cy))

    def _acceso(self, fila: Dict[str, Any]) -> None:
        """Paso 4 (el olvido; solo para el instrumento, IdA no lo lee). Al abrirse la ventana: si el agente ve la casilla
        del comedero y su distancia (iteración de diseño 3, información). Iteración de diseño 4: ``acceso_en``, los pasos
        desde que se abrió la ventana hasta el primer instante en que el comedero está a la vista y al alcance (None
        mientras no lo esté); lo actualiza ``step`` hasta la respuesta."""
        cx, cy = self.pos_comedero
        ax, ay = (int(v) for v in self.agent_pos)
        fila["comedero_a_la_vista"] = bool(self.agent_sees(cx, cy))
        fila["distancia_comedero"] = abs(ax - cx) + abs(ay - cy)
        fila["acceso_en"] = 0 if self._con_acceso() else None

    def responder(self, pos: Pos) -> None:
        """``toggle`` sobre el comedero (o sobre cualquiera de los dos objetos en ``eleccion``): la respuesta del ensayo
        abierto (una por ventana), si ese objeto estaba a la vista al empezar la Actuación."""
        fila = self._abierta
        if self.eleccion:
            if (fila is None or fila["objeto"] != "ninguno" or pos not in (self.pos_activo, self.pos_inerte)
                    or pos not in self._vistos_al_empezar):
                return
            es_activo = pos == self.pos_activo
            fila["objeto"] = "activo" if es_activo else "inerte"
            fila["respondio"] = es_activo
            fila["respondio_inerte"] = not es_activo
            fila["clase_respuesta"] = self.forma_activo if es_activo else self.forma_inerte
            fila["latencia"] = int(self.step_count - 1 - fila["inicio"])
            fila["alimentacion_respuesta"] = round(self.nivel, 4)
            clave = f"acceso_en_{fila['objeto']}"
            if self.acceso_por_objeto and fila.get(clave) is None:   # responder exige estar delante: hubo acceso
                fila[clave] = fila["latencia"]
            if es_activo and fila["alimenta"]:
                self.nivel = min(100.0, self.nivel + self.racion)
            self.grid.set(*self.pos_activo, Wall())
            self.grid.set(*self.pos_inerte, Wall())
            return
        if fila is None or pos != self.pos_comedero or fila["respondio"] or not self._visto_al_empezar:
            return
        fila["respondio"] = True
        fila["latencia"] = int(self.step_count - 1 - fila["inicio"])
        if fila.get("acceso_en") is None:              # responder exige estar delante del comedero: hubo acceso
            fila["acceso_en"] = fila["latencia"]
        fila["alimentacion_respuesta"] = round(self.nivel, 4)
        if fila["alimenta"]:
            self.nivel = min(100.0, self.nivel + self.racion)
        self.grid.set(*self.pos_comedero, Wall())     # retirado hasta la ventana siguiente

    def step(self, action: Any) -> Tuple[Any, Any, bool, bool, Dict[str, Any]]:
        _, recompensa, terminado, truncado, info = super().step(action)
        self.nivel = max(0.0, self.nivel - self.gasto)
        self.nivel = self._fijar.get(self.step_count, self.nivel)
        abierta = self._abierta
        if not self.eleccion and abierta is not None and not abierta["respondio"] and abierta.get("acceso_en") is None and self._con_acceso():
            abierta["acceso_en"] = int(self.step_count - abierta["inicio"])
        if self.acceso_por_objeto and abierta is not None and abierta["objeto"] == "ninguno":
            for papel, pos in (("activo", self.pos_activo), ("inerte", self.pos_inerte)):
                if abierta.get(f"acceso_en_{papel}") is None and self._con_acceso_a(pos):
                    abierta[f"acceso_en_{papel}"] = int(self.step_count - abierta["inicio"])
        self._actualizar(self.step_count)
        if self.eleccion:
            if abierta is not None and abierta["objeto"] != "ninguno" and self._abierta is abierta:
                self.grid.set(*self.pos_activo, Wall())
                self.grid.set(*self.pos_inerte, Wall())
        elif abierta is not None and abierta["respondio"] and self._abierta is abierta:
            self.grid.set(*self.pos_comedero, Wall())  # ya respondido: sigue retirado hasta que cierre la ventana
        return self.gen_obs(), recompensa, terminado, truncado, info


class PuertaBola(Door):
    """Variante reservada del instinto: una puerta cerrada con llave que se abre llevando una bola."""

    is_locked: bool   # declarados para mypy sin minigrid instalado (CI, trabajo «ruff + mypy»): Door es Any
    is_open: bool

    def toggle(self, env: Any, pos: Any) -> bool:
        if self.is_locked:
            if isinstance(env.carrying, Ball):
                self.is_locked = False
                self.is_open = True
                return True
            return False
        self.is_open = not self.is_open
        return True


OBJETOS = {"llave": lambda: Key("yellow"), "bola": lambda: Ball("blue"), "caja": lambda: Box("red")}


class EntornoInstinto(MiniGridEnv):
    """Como DoorKey (minigrid 3.3.0, ``envs/doorkey.py``): una pared vertical con una puerta cerrada con llave, la meta
    al otro lado, y en el lado del agente el medio verdadero y un objeto más. ``medio`` «llave» (puerta de MiniGrid) o
    «bola» (``PuertaBola``, variante reservada); ``otro``, el objeto que no abre."""

    def __init__(self, tamano: int = 6, medio: str = "llave", otro: str = "bola", max_pasos: Optional[int] = None,
                 **kwargs: Any) -> None:
        if medio not in ("llave", "bola") or otro not in OBJETOS or otro == medio:
            raise ValueError(f"medio u objeto falso no válidos: {medio}, {otro}")
        self.medio, self.otro = medio, otro
        tamano = int(tamano)
        super().__init__(mission_space=MissionSpace(mission_func=lambda: MISION_INSTINTO), grid_size=tamano,
                         max_steps=int(max_pasos) if max_pasos else 10 * tamano ** 2, **kwargs)

    INTENTOS_COLOCAR = 200

    def _gen_grid(self, width: int, height: int) -> None:
        """Como DoorKey, con dos diferencias para que ningún objeto tape el camino (iteración 2 del diseño): la sala del
        agente tiene al menos 2 columnas, y la colocación se repite (con el mismo generador) hasta que la casilla de
        delante de la puerta queda libre y todo el lado del agente queda conectado."""
        for _ in range(self.INTENTOS_COLOCAR):
            self.grid = Grid(width, height)
            self.grid.wall_rect(0, 0, width, height)
            self.put_obj(Goal(), width - 2, height - 2)
            division = self._rand_int(3, width - 2)
            self.grid.vert_wall(division, 0)
            self.place_agent(size=(division, height))
            fila = self._rand_int(1, height - 2)
            puerta = Door("yellow", is_locked=True) if self.medio == "llave" else PuertaBola("yellow", is_locked=True)
            self.put_obj(puerta, division, fila)
            self.place_obj(obj=OBJETOS[self.medio](), top=(0, 0), size=(division, height))
            self.place_obj(obj=OBJETOS[self.otro](), top=(0, 0), size=(division, height))
            if self._despejado(division, fila):
                self.division, self.fila_puerta = division, fila
                break
        else:
            raise RuntimeError("no se encontró una colocación despejada")
        self.mission = MISION_INSTINTO

    def _despejado(self, division: int, fila: int) -> bool:
        """La casilla de delante de la puerta está libre y las casillas libres del lado del agente están conectadas."""
        if self.grid.get(division - 1, fila) is not None or tuple(self.agent_pos) == (division - 1, fila):
            return False
        libres = {(x, y) for x in range(1, division) for y in range(1, self.height - 1) if self.grid.get(x, y) is None}
        inicio = tuple(int(v) for v in self.agent_pos)
        vistos, pila = {inicio}, [inicio]
        while pila:
            x, y = pila.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v = (x + dx, y + dy)
                if v in libres and v not in vistos:
                    vistos.add(v)
                    pila.append(v)
        return libres <= vistos


class EntornoInstintoDonante(EntornoInstinto):
    """**Entorno de donantes con contraste** (fase 1, paso 3, etapa 1a). Solo genera legados; las vidas de prueba siguen en
    ``EntornoInstinto``. Igual que él, salvo que el medio NO está al empezar: aparece en el lado del agente la primera vez
    que el agente actúa (``toggle``) sobre la puerta cerrada. Así toda vida que abre la puerta ha fallado antes sin el medio,
    y lo que aprende de la puerta tiene el contraste entre el fallo sin el medio y el éxito con él (la inducción por
    diferencia de ``Requisitos.aprender_requisito``). El medio se coloca con el generador del episodio, en una casilla libre
    que deja libre la de delante de la puerta y el lado del agente conectado (la regla de ``_despejado``)."""

    def _gen_grid(self, width: int, height: int) -> None:
        super()._gen_grid(width, height)
        tipo = OBJETOS[self.medio]().type
        self.pos_medio = next((x, y) for x in range(1, self.division) for y in range(1, height - 1)
                              if getattr(self.grid.get(x, y), "type", None) == tipo)
        self.grid.set(*self.pos_medio, None)      # el medio no está hasta el primer intento sobre la puerta
        self.medio_aparecido: Optional[int] = None

    def _colocar_medio(self) -> None:
        """Una casilla libre del lado del agente (``place_obj`` ya evita la del agente) que deja libre de objetos la casilla
        de delante de la puerta y el lado conectado. El agente suele estar en esa casilla al intentarlo: no cuenta."""
        delante_puerta = (self.division - 1, self.fila_puerta)
        for _ in range(self.INTENTOS_COLOCAR):
            pos = self.place_obj(obj=OBJETOS[self.medio](), top=(1, 1), size=(self.division - 1, self.height - 2))
            if tuple(pos) != delante_puerta and self._conectado():
                return
            self.grid.set(int(pos[0]), int(pos[1]), None)
        raise RuntimeError("no se encontró una casilla despejada para el medio")

    def _conectado(self) -> bool:
        """Las casillas libres del lado del agente y la suya están conectadas (como en ``_despejado``)."""
        libres = {(x, y) for x in range(1, self.division) for y in range(1, self.height - 1) if self.grid.get(x, y) is None}
        inicio = tuple(int(v) for v in self.agent_pos)
        vistos, pila = {inicio}, [inicio]
        while pila:
            x, y = pila.pop()
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                v = (x + dx, y + dy)
                if v in libres and v not in vistos:
                    vistos.add(v)
                    pila.append(v)
        return libres <= vistos

    def step(self, action: Any) -> Tuple[Any, Any, bool, bool, Dict[str, Any]]:
        delante = self.grid.get(*self.front_pos)
        intento = (self.medio_aparecido is None and action == self.actions.toggle and isinstance(delante, Door)
                   and delante.is_locked)
        salida = super().step(action)
        if intento:
            self._colocar_medio()
            self.medio_aparecido = self.step_count
        return salida


def registrar_entornos() -> None:
    """Registra los entornos del laboratorio en gymnasium (una vez)."""
    import gymnasium

    for ident, clase in ((ID_EXTINCION, "EntornoExtincion"), (ID_INSTINTO, "EntornoInstinto"),
                         (ID_INSTINTO_DONANTE, "EntornoInstintoDonante")):
        if ident not in gymnasium.registry:
            gymnasium.register(id=ident, entry_point=f"ida.mundos.minigrid.laboratorio.entornos:{clase}")
    if ID_RESPUESTA_DEMORADA not in gymnasium.registry:   # fase 2, paso 0b: el aparato de la respuesta demorada
        gymnasium.register(id=ID_RESPUESTA_DEMORADA,
                           entry_point="ida.mundos.minigrid.laboratorio.respuesta_demorada:EntornoRespuestaDemorada")
