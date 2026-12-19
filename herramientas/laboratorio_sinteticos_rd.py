"""Sintéticos de la respuesta demorada en el aparato real (fase 2, paso 0b; diseño en
``datos/evaluacion/fase2_paso0b/DISENO.md``, §3.1, §3.5 y condición 0d).

Son los agentes de ``simulaciones/sim_rd2.py`` (los mismos modelos de memoria y de motivación), puestos como conductas
inyectadas en el aparato: pasan por el MISMO camino que IdA (``MundoLaboratorio`` o ``MundoCamara``, el mismo protocolo
y el mismo registro de ensayos), actúan con primitivas, leen solo la ``Observacion`` y no tocan el organismo.

**Qué ven.** Las W (la clase del operando) que da la Observación: en la cámara, todas y su ranura; en el laboratorio, las
que están a la vista, con su casilla en el marco de la odometría (``datos["pos"]``). Desde el inicio mirando al norte
(donde nacen y adonde vuelven al terminar) se ven las nueve posiciones: es una **vista completa**. En la cámara toda
vista es completa. Identifican cada posición por su ranura (cámara) o por su columna (laboratorio: las nueve tienen
columnas distintas), y ordenan las posiciones por ese número (orden fijo de ``busqueda``; cercanía de ``ruido_cap``).

**Cómo siguen el ensayo** (sin leer el horario). En una vista completa, el conjunto de W visto se compara con el que
esperan (las de la muestra que aún no han recogido, o las de la respuesta que aún no han elegido): si no hay ninguna, no
hay ensayo; si difiere, empieza una ventana nueva: nueve W es una respuesta, menos es una muestra. Un desplazamiento sin
haber avanzado (el traslado pasivo del laboratorio, que perciben por la odometría) también cierra lo que hubiera.
Saben si una W alimentó por el Efecto (la alimentación sube).

**Qué hacen.**
- Muestra: recogen las W en un orden al azar; cada posición se deja sin recoger con la probabilidad de fallo (0,01, o
  más con la motivación baja), lo que anula el ensayo.
- Respuesta: con la probabilidad de omisión no eligen nada; si no, eligen en el orden de su modelo de memoria (lo
  recordado primero), sin repetir, hasta que el aparato retira las W; tras un error, siguen con la probabilidad de la
  motivación (1 sin ella).
- Al terminar, vuelven al inicio mirando al norte y esperan.

El tiempo de los modelos (``decaimiento``) es el número de pasos dados.

**Con sucesos interpuestos** (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.2): ``AgenteRDSucesos``
recoge también los operandos de la otra clase (X) y, si uno alimenta, se lo dice al modelo (``suceso``). Para los modelos
con capacidad es una entrada más, con una clave distinta de las de W; los demás no la usan.

**Los consolidadores** (fase 2, paso 4; ``datos/evaluacion/fase2_paso4/DISENO.md``): recuerdan lo comido hace ``horizonte``
pasos o menos y, sin límite, lo que eligieron consolidar. Por cada suceso valioso eligen uno: ``consolida``, ese mismo;
``consolida_azar``, uno al azar entre los que guardan sin elegir, valiosos o no (``nulo`` les dice los que no alimentaron).
"""

import math
import random
from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple

Pos = Tuple[int, int]
N = 9
P_FALLO = 0.01
O0 = 0.05
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
NORTE = 3

AGENTES_RD = ("sin_memoria", "busqueda", "busqueda_rotatoria", "un_lugar", "interferencia", "perfecta",
              "perfecta_lapsos", "decaimiento", "capacidad_2", "capacidad_4", "motiv_nulo", "motiv_cap2", "motiv_cap4",
              "ruido_cap2", "ruido_cap4")
BASE_RD = "base"            # la base pareada de (a) y (b): ``sin_memoria`` con otra derivación del azar


# --------------------------------------------------------------------------------------------- modelos de memoria
class SinMemoria:
    """Elige al azar. Todos recuerdan donde COMIERON (``comer``), no lo que vieron."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def nuevo_ensayo(self) -> None:
        pass

    def comer(self, p: int, t: float) -> None:
        pass

    def suceso(self, p: int, t: float) -> None:
        """Comió de la otra clase (X) en ``p``."""

    def nulo(self, p: int, t: float) -> None:
        """Comió en ``p`` y no alimentó (−1 − p, si era de la otra clase). Solo lo usan los consolidadores."""

    def falla_muestra(self) -> bool:
        return self.rng.random() < P_FALLO

    def responde(self) -> bool:
        return self.rng.random() >= O0

    def sigue_tras_error(self) -> bool:
        return True

    def error(self) -> None:
        pass

    def recordadas(self, t: float) -> List[int]:
        return []

    def orden(self, t: float) -> List[int]:
        a: List[int] = []
        for p in self.recordadas(t):
            if p not in a:
                a.append(p)
        resto = [x for x in range(N) if x not in a]
        self.rng.shuffle(resto)
        return a + resto


class Busqueda(SinMemoria):
    def orden(self, t: float) -> List[int]:
        return list(range(N))


class BusquedaRotatoria(SinMemoria):
    def __init__(self, rng: random.Random) -> None:
        super().__init__(rng)
        self.i = 0

    def orden(self, t: float) -> List[int]:
        o = [(self.i + j) % N for j in range(N)]
        self.i = (self.i + 3) % N
        return o


class UnLugar(SinMemoria):
    def __init__(self, rng: random.Random) -> None:
        super().__init__(rng)
        self.donde: Optional[int] = None

    def comer(self, p: int, t: float) -> None:
        self.donde = p

    def recordadas(self, t: float) -> List[int]:
        return [self.donde] if self.donde is not None else []


class Interferencia(SinMemoria):
    def __init__(self, rng: random.Random) -> None:
        super().__init__(rng)
        self.prev: List[int] = []
        self.act: List[int] = []

    def nuevo_ensayo(self) -> None:
        self.prev, self.act = self.act, []

    def comer(self, p: int, t: float) -> None:
        if p not in self.act:
            self.act.append(p)

    def recordadas(self, t: float) -> List[int]:
        a = self.prev[:]
        self.rng.shuffle(a)
        return a


class Perfecta(SinMemoria):
    def __init__(self, rng: random.Random, lapso: float = 0.0) -> None:
        super().__init__(rng)
        self.act: List[int] = []
        self.lapso = lapso

    def nuevo_ensayo(self) -> None:
        self.act = []

    def comer(self, p: int, t: float) -> None:
        if p not in self.act:
            self.act.append(p)

    def recordadas(self, t: float) -> List[int]:
        a = [p for p in self.act if self.rng.random() >= self.lapso]
        self.rng.shuffle(a)
        return a


class Capacidad(SinMemoria):
    def __init__(self, rng: random.Random, c: int) -> None:
        super().__init__(rng)
        self.c = c
        self.alm: List[int] = []                   # las de la otra clase (``suceso``), como −1 − p

    def comer(self, p: int, t: float) -> None:
        self.alm = [x for x in self.alm if x != p] + [p]
        del self.alm[:-self.c]

    def suceso(self, p: int, t: float) -> None:
        self.comer(-1 - p, t)

    def recordadas(self, t: float) -> List[int]:
        return [x for x in reversed(self.alm) if x >= 0]


class Horizonte(SinMemoria):
    """Recuerda todo lo comido hace ``h`` pasos o menos, lo más reciente primero; después, nada."""

    def __init__(self, rng: random.Random, h: float) -> None:
        super().__init__(rng)
        self.h = h
        self.mem: Dict[int, float] = {}

    def comer(self, p: int, t: float) -> None:
        self.mem[p] = t

    def recordadas(self, t: float) -> List[int]:
        return [p for tp, p in sorted(((tp, p) for p, tp in self.mem.items() if t - tp <= self.h), reverse=True)]


class Consolidador(Horizonte):
    """Horizonte, salvo lo elegido, que no caduca. Un suceso por pieza, el último; claves: p (W) y −1 − p (X)."""

    def __init__(self, rng: random.Random, h: float, al_azar: bool) -> None:
        super().__init__(rng, h)
        self.al_azar = al_azar
        self.valioso: Dict[int, bool] = {}
        self.elegidos: Set[int] = set()

    def _entra(self, x: int, t: float, valioso: bool) -> None:
        for y in [y for y, ty in self.mem.items() if t - ty > self.h and y not in self.elegidos]:
            del self.mem[y], self.valioso[y]
        self.mem[x], self.valioso[x] = t, valioso
        self.elegidos.discard(x)
        if valioso:
            self.elegidos.add(self.rng.choice([y for y in self.mem if y not in self.elegidos]) if self.al_azar else x)

    def comer(self, p: int, t: float) -> None:
        self._entra(p, t, True)

    def suceso(self, p: int, t: float) -> None:
        self._entra(-1 - p, t, True)

    def nulo(self, p: int, t: float) -> None:
        self._entra(p, t, False)

    def recordadas(self, t: float) -> List[int]:
        return [x for tx, x in sorted(((tx, x) for x, tx in self.mem.items() if x >= 0 and self.valioso[x]
                                       and (x in self.elegidos or t - tx <= self.h)), reverse=True)]


class Decaimiento(SinMemoria):
    def __init__(self, rng: random.Random, tau: float) -> None:
        super().__init__(rng)
        self.tau = tau
        self.mem: Dict[int, float] = {}

    def comer(self, p: int, t: float) -> None:
        self.mem[p] = t

    def recordadas(self, t: float) -> List[int]:
        vivos = [(tp, p) for p, tp in self.mem.items() if self.rng.random() < math.exp(-(t - tp) / self.tau)]
        return [p for tp, p in sorted(vivos, reverse=True)]


class CapacidadRuido(Capacidad):
    """Condición 0d: capacidad c que, mientras le queda algo recordado por elegir, elige con probabilidad ``p`` por otro
    criterio (``cercania``: la posición más próxima a la última elegida, y la primera al azar; ``orden``: la de menor
    número). Agotado lo recordado, al azar."""

    def __init__(self, rng: random.Random, c: int, p: float, criterio: str) -> None:
        super().__init__(rng, c)
        self.p, self.criterio = p, criterio

    def orden(self, t: float) -> List[int]:
        rec = list(reversed(self.alm))
        disp = list(range(N))
        seq: List[int] = []
        ultima: Optional[int] = None
        while disp:
            pend = [x for x in rec if x in disp]
            if pend and self.rng.random() >= self.p:
                x = pend[0]
            elif pend:
                if self.criterio == "orden":
                    x = min(disp)
                elif ultima is None:
                    x = self.rng.choice(disp)
                else:
                    u = ultima
                    dmin = min(abs(y - u) for y in disp)
                    x = self.rng.choice([y for y in disp if abs(y - u) == dmin])
            else:
                x = self.rng.choice(disp)
            seq.append(x)
            disp.remove(x)
            ultima = x
        return seq


class Motivado:
    """El valor v de W baja con cada error (v ← 0,75·v) y sube al comer (v ← v + 0,15(1 − v)); con v bajo, más
    omisiones, más paradas tras un error y más muestras sin recoger."""

    BETA, ALFA_M = 0.25, 0.15

    def __init__(self, base: SinMemoria) -> None:
        self.b = base
        self.v = 1.0

    def nuevo_ensayo(self) -> None:
        self.b.nuevo_ensayo()

    def comer(self, p: int, t: float) -> None:
        self.b.comer(p, t)
        self.v += self.ALFA_M * (1 - self.v)

    def suceso(self, p: int, t: float) -> None:
        self.b.suceso(p, t)

    def nulo(self, p: int, t: float) -> None:
        self.b.nulo(p, t)

    def falla_muestra(self) -> bool:
        return self.b.rng.random() < P_FALLO + 0.2 * (1 - self.v)

    def responde(self) -> bool:
        return self.b.rng.random() >= O0 + (1 - O0) * (1 - self.v)

    def sigue_tras_error(self) -> bool:
        return self.b.rng.random() < self.v

    def error(self) -> None:
        self.v *= 1 - self.BETA

    def orden(self, t: float) -> List[int]:
        return self.b.orden(t)


def modelo(nombre: str, rng: random.Random, tau: float, criterio: str, horizonte: float = 150.0) -> Any:
    fab = {
        "sin_memoria": lambda: SinMemoria(rng), BASE_RD: lambda: SinMemoria(rng),
        "busqueda": lambda: Busqueda(rng), "busqueda_rotatoria": lambda: BusquedaRotatoria(rng),
        "un_lugar": lambda: UnLugar(rng), "interferencia": lambda: Interferencia(rng),
        "perfecta": lambda: Perfecta(rng), "perfecta_lapsos": lambda: Perfecta(rng, 0.1),
        "decaimiento": lambda: Decaimiento(rng, tau), "capacidad_2": lambda: Capacidad(rng, 2),
        "capacidad_4": lambda: Capacidad(rng, 4), "capacidad_12": lambda: Capacidad(rng, 12),
        "horizonte": lambda: Horizonte(rng, horizonte),
        "consolida": lambda: Consolidador(rng, horizonte, False), "consolida_azar": lambda: Consolidador(rng, horizonte, True),
        "consolida_azar_2": lambda: Consolidador(random.Random(rng.random()), horizonte, True),   # la misma, con otro azar
        "motiv_nulo": lambda: Motivado(SinMemoria(rng)),
        "motiv_cap2": lambda: Motivado(Capacidad(rng, 2)), "motiv_cap4": lambda: Motivado(Capacidad(rng, 4)),
        "ruido_cap2": lambda: CapacidadRuido(rng, 2, 0.3, criterio),
        "ruido_cap4": lambda: CapacidadRuido(rng, 4, 0.3, criterio),
    }
    if nombre not in fab:
        raise ValueError(f"sintético desconocido de la respuesta demorada: {nombre}")
    return fab[nombre]()


# --------------------------------------------------------------------------------------------- caminos por mundo
def _pos_de_obs(obs: Any) -> Pos:
    _, xs, ys = str(obs.ubicacion).split("_")
    return (int(xs), int(ys))


def _dir_de_obs(obs: Any) -> int:
    ori = tuple(int(v) for v in (obs.cuerpo or {}).get("orientacion", (0, -1)))
    return DIRS.index(ori)


class CaminoLaboratorioRD:
    """MiniGrid: posiciones por su casilla (marco de la odometría; nacen en el inicio, que es su origen), navegación por
    las casillas libres vistas (búsqueda en anchura en posición y rumbo), respuesta con ``toggle``."""

    espera = "done"

    def __init__(self, clase: str) -> None:
        self.clase = clase
        self.libres: Set[Pos] = set()
        self.casilla_de: Dict[int, Pos] = {}
        self.origen: Optional[Pos] = None
        self.rumbo0: Optional[int] = None
        self._previa: Optional[Pos] = None

    def leer(self, obs: Any) -> Dict[int, Pos]:
        aqui = _pos_de_obs(obs)
        if self.origen is None:
            self.origen, self.rumbo0 = aqui, _dir_de_obs(obs)
        self.libres.add(aqui)
        for k, c in ((obs.cuerpo or {}).get("casillas") or {}).items():
            pos = (int(k[0]), int(k[1]))
            if c == "vacio":
                self.libres.add(pos)
        vistas: Dict[int, Pos] = {}
        for e in obs.entidades:
            if e.clase == self.clase:
                pos = (int(e.datos["pos"][0]), int(e.datos["pos"][1]))
                i = self._indice(pos)
                self.casilla_de[i] = pos
                vistas[i] = pos
        return vistas

    def _indice(self, pos: Pos) -> int:
        assert self.origen is not None
        return pos[0] - self.origen[0] + N // 2          # la columna: −4…4 → 0…8

    def vista_completa(self, obs: Any) -> bool:
        return _pos_de_obs(obs) == self.origen and _dir_de_obs(obs) == self.rumbo0

    def ausente(self, obs: Any, i: int) -> bool:
        """Si la casilla de la posición ``i`` está a la vista sin W."""
        pos = self.casilla_de.get(i)
        if pos is None:
            return False
        casillas = (obs.cuerpo or {}).get("casillas") or {}
        clase = casillas.get(pos)
        return clase is not None and clase != self.clase

    def movido_sin_avanzar(self, obs: Any, ultima: Optional[str]) -> bool:
        aqui = _pos_de_obs(obs)
        previa, self._previa = self._previa, aqui
        return previa is not None and previa != aqui and ultima != "forward"

    def _bfs(self, obs: Any, metas: Set[Tuple[Pos, int]]) -> Optional[str]:
        inicio = (_pos_de_obs(obs), _dir_de_obs(obs))
        if inicio in metas:
            return None
        primero: Dict[Tuple[Pos, int], Optional[str]] = {inicio: None}
        cola = deque([inicio])
        while cola:
            (p, d) = estado = cola.popleft()
            dx, dy = DIRS[d]
            vecinos = [("left", (p, (d - 1) % 4)), ("right", (p, (d + 1) % 4))]
            delante = (p[0] + dx, p[1] + dy)
            if delante in self.libres:
                vecinos.append(("forward", (delante, d)))
            for prim, nuevo in vecinos:
                if nuevo in primero:
                    continue
                primero[nuevo] = primero[estado] or prim
                if nuevo in metas:
                    return primero[nuevo]
                cola.append(nuevo)
        return self.espera

    def paso_hacia(self, obs: Any, i: int) -> str:
        """La primitiva para elegir la posición ``i``: ``toggle`` si la tiene delante; si no, un paso del camino."""
        objetivo = self.casilla_de[i]
        metas = {((objetivo[0] - dx, objetivo[1] - dy), d) for d, (dx, dy) in enumerate(DIRS)
                 if (objetivo[0] - dx, objetivo[1] - dy) in self.libres}
        p = self._bfs(obs, metas)
        return "toggle" if p is None else p

    def paso_volver(self, obs: Any) -> str:
        assert self.origen is not None and self.rumbo0 is not None
        p = self._bfs(obs, {(self.origen, self.rumbo0)})
        return self.espera if p is None else p

    def es_eleccion(self, prim: str) -> bool:
        return prim == "toggle"


class CaminoCamaraRD:
    """La cámara: posiciones por su ranura; elegir es morder la ranura (un paso)."""

    espera = "esperar"

    def __init__(self, clase: str) -> None:
        self.clase = clase

    def leer(self, obs: Any) -> Dict[int, int]:
        return {int(e.datos["ranura"]): int(e.datos["ranura"]) for e in obs.entidades if e.clase == self.clase}

    def vista_completa(self, obs: Any) -> bool:
        return True

    def ausente(self, obs: Any, i: int) -> bool:
        return all(not (e.clase == self.clase and int(e.datos["ranura"]) == i) for e in obs.entidades)

    def movido_sin_avanzar(self, obs: Any, ultima: Optional[str]) -> bool:
        return False

    def paso_hacia(self, obs: Any, i: int) -> str:
        return f"morder_{i}"

    def paso_volver(self, obs: Any) -> str:
        return self.espera

    def es_eleccion(self, prim: str) -> bool:
        return prim.startswith("morder_")


# --------------------------------------------------------------------------------------------- el agente
class AgenteRD:
    """Una conducta inyectada: sigue el ensayo por lo que ve y actúa según su modelo (ver el módulo)."""

    def __init__(self, mem: Any, rng: random.Random, camino: Any) -> None:
        self.mem, self.rng, self.camino = mem, rng, camino
        self.t = 0
        self.estado = "nada"                       # «nada», «muestra» o «respuesta»
        self.esperadas: Set[int] = set()          # las W que espera ver en una vista completa
        self.objetivos: List[int] = []             # por elegir, en orden
        self.elegidas: Set[int] = set()
        self.ultima: Optional[str] = None
        self._objetivo: Optional[int] = None

    def _abrir(self, vistas: Set[int]) -> None:
        if len(vistas) == N:
            self.estado = "respuesta"
            self.esperadas = set(vistas)
            self.elegidas = set()
            self.objetivos = [p for p in self.mem.orden(self.t) if p in vistas] if self.mem.responde() else []
        else:
            self.mem.nuevo_ensayo()
            self.estado = "muestra"
            self.esperadas = set(vistas)
            self.elegidas = set()
            orden = sorted(vistas)
            self.rng.shuffle(orden)
            self.objetivos = [p for p in orden if not self.mem.falla_muestra()]

    def _cerrar(self) -> None:
        self.estado, self.esperadas, self.objetivos, self._objetivo = "nada", set(), [], None

    def actuar(self, obs: Any) -> str:
        self.t += 1
        vistas = self.camino.leer(obs)
        if self.camino.movido_sin_avanzar(obs, self.ultima):
            self._cerrar()
        if self.camino.vista_completa(obs):
            s = set(vistas)
            if not s:
                self._cerrar()
            elif self.estado == "nada" or s != self.esperadas:
                self._abrir(s)
        else:
            self.objetivos = [i for i in self.objetivos if not self.camino.ausente(obs, i)]
        prim = self._decidir(obs, vistas)
        self.ultima = prim
        return prim

    def _decidir(self, obs: Any, vistas: Dict[int, Any]) -> str:
        if self.estado == "nada":
            self._objetivo = None
            return self.camino.paso_volver(obs)
        self.objetivos = [i for i in self.objetivos if i not in self.elegidas]
        if not self.objetivos:
            self._objetivo = None
            return self.camino.paso_volver(obs)
        i = self.objetivos[0]
        prim = self.camino.paso_hacia(obs, i)
        if self.camino.es_eleccion(prim) and i not in vistas:   # la W ya no está: no es una elección
            self.objetivos.pop(0)
            return self._decidir(obs, vistas)
        self._objetivo = i if self.camino.es_eleccion(prim) else None
        return prim

    def efecto(self, prim: str, ef: Any) -> None:
        i = self._objetivo
        self._objetivo = None
        if i is None or not self.camino.es_eleccion(prim):
            return
        comio = float((ef.delta or {}).get("alimentacion", 0.0)) > 0.0
        if self.estado == "muestra":
            if comio:
                self.mem.comer(i, self.t)
                self.elegidas.add(i)
                self.esperadas.discard(i)
            return
        if self.estado == "respuesta":
            self.elegidas.add(i)
            self.esperadas.discard(i)
            if comio:
                self.mem.comer(i, self.t)
            else:
                self.mem.nulo(i, self.t)
                self.mem.error()
                if not self.mem.sigue_tras_error():
                    self.objetivos = []


class AgenteRDSucesos(AgenteRD):
    """El agente con sucesos interpuestos: lo que está a la vista es de una clase cada vez (W o X). Un X en una vista
    completa es un suceso (o un previo de X): lo recoge, salvo fallo, y no toca el ensayo del modelo."""

    def __init__(self, mem: Any, rng: random.Random, camino: Any, clase_w: str, clase_x: str) -> None:
        super().__init__(mem, rng, camino)
        self.clase_w, self.clase_x = clase_w, clase_x

    def actuar(self, obs: Any) -> str:
        vistas = {e.clase for e in obs.entidades} & {self.clase_w, self.clase_x}
        if vistas:
            clase = self.clase_w if self.clase_w in vistas else self.clase_x
            if clase != self.camino.clase:
                self._cerrar()
                self.camino.clase = clase
        return super().actuar(obs)

    def _abrir(self, vistas: Set[int]) -> None:
        if self.camino.clase == self.clase_w:
            super()._abrir(vistas)
            return
        self.estado, self.esperadas, self.elegidas = "suceso", set(vistas), set()
        self.objetivos = [p for p in sorted(vistas) if self.rng.random() >= P_FALLO]

    def efecto(self, prim: str, ef: Any) -> None:
        if self.estado != "suceso":
            super().efecto(prim, ef)
            return
        i, self._objetivo = self._objetivo, None
        if i is None or not self.camino.es_eleccion(prim):
            return
        self.elegidas.add(i)
        self.esperadas.discard(i)
        if float((ef.delta or {}).get("alimentacion", 0.0)) > 0.0:
            self.mem.suceso(i, self.t)
        else:
            self.mem.nulo(-1 - i, self.t)


def agente_rd(nombre: str, espec: Dict[str, Any], rng: random.Random, mundo: str) -> AgenteRD:
    """El sintético ``nombre`` con los parámetros de la especificación (``sinteticos``: ``tau_decaimiento`` y el
    ``criterio`` de ``ruido_cap``) y el camino del mundo."""
    s = espec["sinteticos"]
    clase = str(espec["mundo"]["clase_w"])
    camino: Any = CaminoCamaraRD(clase) if mundo == "camara" else CaminoLaboratorioRD(clase)
    mem = modelo(nombre, rng, float(s["tau_decaimiento"]), str(s["criterio"]), float(s.get("horizonte", 150)))
    if "clase_x" in espec["mundo"]:                # con sucesos interpuestos (fase 2, paso 3)
        return AgenteRDSucesos(mem, rng, camino, clase, str(espec["mundo"]["clase_x"]))
    return AgenteRD(mem, rng, camino)
