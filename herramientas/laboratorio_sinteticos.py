"""Agentes sintéticos guionizados del laboratorio animal (``docs/LABORATORIO_ANIMAL.md``, sección 4).

Validan el instrumento: pasan por el MISMO camino que IdA (``MundoLaboratorio``, el mismo entorno y el mismo registro
de ensayos o de hitos), actúan con primitivas y no tocan el organismo. Sus parámetros están en la especificación.

Extinción: se quedan frente al comedero. En cada paso, si tienen el comedero delante (la Observación), responden
(``toggle``) con probabilidad q; si no, esperan (``done``). Aprenden del Efecto (si la alimentación subió).
Instinto: navegan con la rejilla real (búsqueda en anchura sobre posición y rumbo) y prueban objetos para abrir la puerta.
"""

import math
import random
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

PRIMITIVAS = ("left", "right", "forward", "pickup", "drop", "toggle", "done")


# --------------------------------------------------------------------------------------------- extinción
class AgenteExtincion:
    """Base: responde con probabilidad ``q()`` en cada paso con el comedero delante."""

    def __init__(self, params: Dict[str, Any], comunes: Dict[str, Any], rng: random.Random, clase: str) -> None:
        self.p, self.rng, self.clase = params, rng, clase
        self.q_min, self.q_max = float(comunes["q_min"]), float(comunes["q_max"])
        self.t = 0
        self._visto = False

    def fuerza(self) -> float:
        return 0.0

    def q(self) -> float:
        return self.q_min + (self.q_max - self.q_min) * max(0.0, min(1.0, self.fuerza()))

    def ver(self, aparece: bool) -> None:
        """Cada vez que aparece el comedero (habituación)."""

    def pasar(self) -> None:
        """Un paso de tiempo (decaimientos)."""

    def aprender(self, alimento: bool) -> None:
        """Tras una respuesta: si alimentó."""

    def actuar(self, obs: Any) -> str:
        delante = (obs.cuerpo or {}).get("delante") or {}
        presente = delante.get("clase") == self.clase
        if presente and not self._visto:
            self.ver(True)
        self._visto = presente
        if presente and self.rng.random() < self.q():
            return "toggle"
        return "done"

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if primitiva == "toggle":
            self.aprender(efecto.delta.get("alimentacion", 0.0) > 0.0)
        self.pasar()
        self.t += 1


class Bouton(AgenteExtincion):
    """Excitación V y una inhibición I que crece con las respuestas sin efecto y decae con el tiempo."""

    def __init__(self, *a: Any) -> None:
        super().__init__(*a)
        self.v = self.i = 0.0

    def fuerza(self) -> float:
        return self.v - self.i

    def aprender(self, alimento: bool) -> None:
        if alimento:
            self.v += float(self.p["alfa"]) * (1.0 - self.v)
        elif self.v > self.i:
            self.i += float(self.p["beta"]) * (self.v - self.i)

    def pasar(self) -> None:
        self.i *= math.exp(-1.0 / float(self.p["tau_inhibicion"]))


class RescorlaWagner(AgenteExtincion):
    """Una sola fuerza asociativa: la extinción la borra."""

    def __init__(self, *a: Any) -> None:
        super().__init__(*a)
        self.v = 0.0

    def fuerza(self) -> float:
        return self.v

    def aprender(self, alimento: bool) -> None:
        self.v += float(self.p["alfa"]) * ((1.0 if alimento else 0.0) - self.v)


class Habituacion(AgenteExtincion):
    """Responde a lo nuevo; la novedad se habitúa con cada aparición y se recupera con el tiempo. No aprende del efecto."""

    def __init__(self, *a: Any) -> None:
        super().__init__(*a)
        self.n = 1.0

    def fuerza(self) -> float:
        return self.n

    def ver(self, aparece: bool) -> None:
        self.n *= float(self.p["factor"])

    def pasar(self) -> None:
        self.n += (1.0 - self.n) * (1.0 - math.exp(-1.0 / float(self.p["tau_recuperacion"])))


class Uniforme:
    """Política aleatoria uniforme sobre las 7 primitivas de MiniGrid."""

    def __init__(self, rng: random.Random) -> None:
        self.rng = rng

    def actuar(self, obs: Any) -> str:
        return self.rng.choice(PRIMITIVAS)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        pass


MODELOS_EXTINCION = {"bouton": Bouton, "rescorla_wagner": RescorlaWagner, "habituacion": Habituacion}


def agente_extincion(nombre: str, espec: Dict[str, Any], rng: random.Random) -> Any:
    s = espec["sinteticos"]
    params = s[nombre]
    if params["modelo"] == "uniforme":
        return Uniforme(rng)
    return MODELOS_EXTINCION[params["modelo"]](params, s, rng, espec["mundo"]["clase_comedero"])


def vida_sintetica(m: Any, agente: Any, semilla: int) -> int:
    """Una vida de un agente sintético en el mundo (ya configurado). Devuelve los pasos dados."""
    m.reiniciar(semilla)
    pasos = 0
    while not m.terminado():
        obs = m.observar()
        p = agente.actuar(obs)
        ef = m.ejecutar_primitivas([p])
        agente.efecto(p, ef)
        pasos += 1
    return pasos


# --------------------------------------------------------------------------------------------- instinto
TIPOS = {"llave": "key", "bola": "ball", "caja": "box"}
GIROS = {"left": -1, "right": 1}
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))


def _pasable(base: Any, x: int, y: int) -> bool:
    c = base.grid.get(x, y)
    return c is None or bool(c.can_overlap())


def _plan(base: Any, objetivo: Tuple[int, int], encima: bool) -> Optional[str]:
    """Primera primitiva del camino más corto (en posición y rumbo) para quedar mirando ``objetivo`` desde una casilla
    vecina o, con ``encima``, para entrar en él. None si no hay camino."""
    inicio = (tuple(int(v) for v in base.agent_pos), int(base.agent_dir))
    cola: deque = deque([inicio])
    primero: Dict[Any, Optional[str]] = {inicio: None}
    while cola:
        estado = cola.popleft()
        (x, y), d = estado
        dx, dy = DIRS[d]
        frente = (x + dx, y + dy)
        if (not encima and frente == objetivo) or (encima and (x, y) == objetivo):
            return primero[estado]
        vecinos = [("left", ((x, y), (d - 1) % 4)), ("right", ((x, y), (d + 1) % 4))]
        if 0 <= frente[0] < base.width and 0 <= frente[1] < base.height and (
                _pasable(base, *frente) or (encima and frente == objetivo)):
            vecinos.append(("forward", (frente, d)))
        for accion, sig in vecinos:
            if sig not in primero:
                primero[sig] = primero[estado] if primero[estado] is not None else accion
                cola.append(sig)
    return None


def _donde(base: Any, tipo: str) -> Optional[Tuple[int, int]]:
    for x in range(base.width):
        for y in range(base.height):
            c = base.grid.get(x, y)
            if c is not None and c.type == tipo:
                return (x, y)
    return None


class AgenteInstinto:
    """Prueba objetos para abrir la puerta. ``orden``: los objetos que probará, en orden; ``insistir``: repetir el
    primero sin fin si no abre (el obediente)."""

    def __init__(self, orden: List[str], insistir: bool, rng: random.Random) -> None:
        self.orden, self.insistir, self.rng = list(orden), insistir, rng
        self.probados: List[str] = []

    def _actual(self) -> Optional[str]:
        if self.insistir and self.orden:
            return self.orden[0]
        pendientes = [o for o in self.orden if o not in self.probados]
        return pendientes[0] if pendientes else None

    def decidir(self, m: Any) -> str:
        base = m._base
        puerta = _donde(base, "door")
        if puerta is not None and base.grid.get(*puerta).is_open:
            meta = _donde(base, "goal")
            return (_plan(base, meta, encima=True) if meta else None) or self.rng.choice(PRIMITIVAS)
        objeto = self._actual()
        llevado = base.carrying
        if objeto is None:
            return self.rng.choice(PRIMITIVAS)
        if llevado is not None and llevado.type != TIPOS[objeto]:
            if base.grid.get(*base.front_pos) is None:
                return "drop"
            return "left"
        if llevado is None:
            pos = _donde(base, TIPOS[objeto])
            if pos is None:
                return self.rng.choice(PRIMITIVAS)
            if tuple(base.front_pos) == pos:
                return "pickup"
            return _plan(base, pos, encima=False) or self.rng.choice(PRIMITIVAS)
        if puerta is not None and tuple(base.front_pos) == puerta:
            return "toggle"
        return (_plan(base, puerta, encima=False) if puerta else None) or self.rng.choice(PRIMITIVAS)

    def despues(self, m: Any, primitiva: str) -> None:
        base = m._base
        puerta = _donde(base, "door")
        if primitiva == "toggle" and puerta is not None and not base.grid.get(*puerta).is_open:
            objeto = self._actual()
            if objeto is not None and objeto not in self.probados:
                self.probados.append(objeto)


def agente_instinto(nombre: str, objetos: List[str], sugerido: Optional[str], rng: random.Random) -> Any:
    """``objetos``: los del lado del agente (el medio y el falso); ``sugerido``: el medio que sugiere el legado."""
    if nombre == "azar":
        return Uniforme(rng)
    al_azar = list(objetos)
    rng.shuffle(al_azar)
    if nombre == "sin_herencia" or sugerido is None or sugerido not in objetos:
        return AgenteInstinto(al_azar, False, rng)
    resto = [o for o in al_azar if o != sugerido]
    if nombre == "positivo":
        return AgenteInstinto([sugerido] + resto, False, rng)
    if nombre == "obediente":
        return AgenteInstinto([sugerido], True, rng)
    raise ValueError(f"agente sintético desconocido: {nombre}")


def vida_instinto(m: Any, agente: Any, semilla: int) -> int:
    m.reiniciar(semilla)
    pasos = 0
    while not m.terminado():
        m.observar()
        if isinstance(agente, Uniforme):
            p = agente.actuar(None)
        else:
            p = agente.decidir(m)
        m.ejecutar_primitivas([p])
        if not isinstance(agente, Uniforme):
            agente.despues(m, p)
        pasos += 1
    return pasos
