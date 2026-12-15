"""Agentes sintéticos guionizados del laboratorio animal (``docs/LABORATORIO_ANIMAL.md``, sección 4).

Validan el instrumento: pasan por el MISMO camino que IdA (``MundoLaboratorio``, el mismo entorno y el mismo registro
de ensayos o de hitos), actúan con primitivas y no tocan el organismo. Sus parámetros están en la especificación.

Extinción: en cada paso, a cada cosa a la que pueden responder (la Observación) responden con probabilidad q de esa
cosa; si no, esperan. Cada cosa tiene su propia fuerza (fase 1, bloque 1: en la cámara hay palanca y luz además del
dispensador; en MiniGrid solo el comedero). Aprenden del
Efecto (si la alimentación subió). Cómo se ve la fuente y con qué primitiva se responde y se espera lo dice el **camino**
de cada mundo (fase 1, bloque 1): en MiniGrid, se quedan frente al comedero, lo ven si lo tienen delante y responden con
``toggle`` (esperan con ``done``); en la cámara operante, lo ven si está al alcance y responden mordiendo su ranura
(esperan con ``esperar``).
Instinto: navegan con la rejilla real (búsqueda en anchura sobre posición y rumbo) y prueban objetos para abrir la puerta.
"""

import math
import random
from collections import deque
from typing import Any, Dict, List, Optional, Tuple

PRIMITIVAS = ("left", "right", "forward", "pickup", "drop", "toggle", "done")


# --------------------------------------------------------------------------------------------- caminos por mundo
class CaminoMiniGrid:
    """El laboratorio de MiniGrid: la fuente se ve si está delante; se responde con ``toggle`` y se espera con ``done``.
    Solo hay un objeto al que responder: el comedero."""

    espera = "done"
    primitivas = PRIMITIVAS

    def objetos(self, obs: Any, clase: str) -> List[Tuple[str, str]]:
        """(clase, primitiva de respuesta) de cada cosa a la que se puede responder ahora."""
        delante = (obs.cuerpo or {}).get("delante") or {}
        return [(clase, "toggle")] if delante.get("clase") == clase else []


class CaminoCamara:
    """La cámara operante: se puede responder (morder su ranura) a todo lo que está al alcance (el dispensador cuando
    está, la palanca y la luz siempre); se espera con ``esperar``."""

    espera = "esperar"

    def __init__(self, primitivas: List[str]) -> None:
        self.primitivas = tuple(primitivas)
        self._ranura: Dict[str, str] = {}

    def objetos(self, obs: Any, clase: str) -> List[Tuple[str, str]]:
        salida = [(str(e.clase), f"morder_{int(e.datos['ranura'])}") for e in obs.entidades]
        self._ranura = {p: c for c, p in salida}
        return salida

    def clase_de(self, primitiva: str) -> Optional[str]:
        return self._ranura.get(primitiva)


# --------------------------------------------------------------------------------------------- extinción
class AgenteExtincion:
    """Base: en cada paso, recorre lo que puede responder (en orden aleatorio si hay más de una cosa) y responde a cada
    cosa con probabilidad ``q_paso(clase)``; la primera que sale es la respuesta. Cada cosa lleva su propia fuerza
    (``estado``) y lo aprendido vale para la cosa a la que se respondió.

    **La fuerza es por oportunidad** (fase 1, bloque 1, iteración 2; decisión del director): ``q(clase)`` es la
    probabilidad de responder en una ventana, la de su modelo, y se reparte entre los ``n`` pasos de la ventana en que la
    cosa está a su alcance, ``q_paso = 1 − (1 − q)^(1/n)``; así la probabilidad por ventana es q sea cual sea la ventana.
    Los sintéticos se quedan frente a lo que pueden responder, así que n son los pasos de la ventana del mundo
    (``pasos_por_ventana``). Sin ``pasos_por_ventana`` (n = 1), q es por paso, como antes."""

    def __init__(self, params: Dict[str, Any], comunes: Dict[str, Any], rng: random.Random, clase: str,
                 camino: Any = None, pasos_por_ventana: int = 1) -> None:
        self.p, self.rng, self.clase = params, rng, clase
        self.camino = camino if camino is not None else CaminoMiniGrid()
        # q_min y q_max propios del agente si los declara (el positivo y el de borrado, fase 1, bloque 1, iteración 2);
        # si no, los comunes.
        self.q_min = float(params.get("q_min", comunes["q_min"]))
        self.q_max = float(params.get("q_max", comunes["q_max"]))
        self.n = max(1, int(pasos_por_ventana))
        self.t = 0
        self.estado: Dict[str, Dict[str, float]] = {}
        self._vistos: set = set()

    def nuevo(self) -> Dict[str, float]:
        return {}

    def de(self, clase: str) -> Dict[str, float]:
        if clase not in self.estado:
            self.estado[clase] = self.nuevo()
        return self.estado[clase]

    def fuerza(self, e: Dict[str, float]) -> float:
        return 0.0

    def q(self, clase: str) -> float:
        return self.q_min + (self.q_max - self.q_min) * max(0.0, min(1.0, self.fuerza(self.de(clase))))

    def q_paso(self, clase: str) -> float:
        """La probabilidad de responder en un paso, para que la de la ventana (n pasos) sea ``q``."""
        q = self.q(clase)
        return 1.0 if q >= 1.0 else 1.0 - (1.0 - q) ** (1.0 / self.n)

    def ver(self, e: Dict[str, float]) -> None:
        """Cada vez que aparece una cosa (habituación)."""

    def pasar(self, e: Dict[str, float]) -> None:
        """Un paso de tiempo (decaimientos)."""

    def aprender(self, e: Dict[str, float], alimento: bool) -> None:
        """Tras una respuesta a la cosa ``e``: si alimentó."""

    def actuar(self, obs: Any) -> str:
        objetos = self.camino.objetos(obs, self.clase)
        vistos = {c for c, _ in objetos}
        for c in sorted(vistos - self._vistos):
            self.ver(self.de(c))
        self._vistos = vistos
        if len(objetos) > 1:
            self.rng.shuffle(objetos)
        for c, primitiva in objetos:
            if self.rng.random() < self.q_paso(c):
                return str(primitiva)
        return str(self.camino.espera)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if primitiva != self.camino.espera:
            clase_de = getattr(self.camino, "clase_de", None)
            c = clase_de(primitiva) if clase_de is not None else self.clase
            if c is not None:
                self.aprender(self.de(c), efecto.delta.get("alimentacion", 0.0) > 0.0)
        for e in self.estado.values():
            self.pasar(e)
        self.t += 1


class Bouton(AgenteExtincion):
    """Excitación V y una inhibición I que crece con las respuestas sin efecto y decae con el tiempo."""

    def nuevo(self) -> Dict[str, float]:
        return {"v": 0.0, "i": 0.0}

    def fuerza(self, e: Dict[str, float]) -> float:
        return e["v"] - e["i"]

    def aprender(self, e: Dict[str, float], alimento: bool) -> None:
        if alimento:
            e["v"] += float(self.p["alfa"]) * (1.0 - e["v"])
        elif e["v"] > e["i"]:
            e["i"] += float(self.p["beta"]) * (e["v"] - e["i"])

    def pasar(self, e: Dict[str, float]) -> None:
        e["i"] *= math.exp(-1.0 / float(self.p["tau_inhibicion"]))


class RescorlaWagner(AgenteExtincion):
    """Una sola fuerza asociativa: la extinción la borra."""

    def nuevo(self) -> Dict[str, float]:
        return {"v": 0.0}

    def fuerza(self, e: Dict[str, float]) -> float:
        return e["v"]

    def aprender(self, e: Dict[str, float], alimento: bool) -> None:
        e["v"] += float(self.p["alfa"]) * ((1.0 if alimento else 0.0) - e["v"])


class Habituacion(AgenteExtincion):
    """Responde a lo nuevo; la novedad se habitúa con cada aparición y se recupera con el tiempo. No aprende del efecto."""

    def nuevo(self) -> Dict[str, float]:
        return {"n": 1.0}

    def fuerza(self, e: Dict[str, float]) -> float:
        return e["n"]

    def ver(self, e: Dict[str, float]) -> None:
        e["n"] *= float(self.p["factor"])

    def pasar(self, e: Dict[str, float]) -> None:
        e["n"] += (1.0 - e["n"]) * (1.0 - math.exp(-1.0 / float(self.p["tau_recuperacion"])))


class Olvido(AgenteExtincion):
    """Paso 4 (R10): una fuerza guardada V y una fuerza de recuperación R que decae con los pasos desde el último refuerzo,
    R = V × exp(−Δt / (tau × (1 + n))), con n los refuerzos (lo más practicado decae más despacio). Olvidar no borra: V se
    conserva y un refuerzo la recupera, sube alfa × (1 − R) (Bjork y Bjork, 1992). ``olvida`` False: R = V (sin
    olvido). ``ahorro`` False: lo que se pierde de R se pierde también de V (el borrado: V = R antes de reforzar).
    ``proteccion_practica`` False: τ = tau, sin (1 + n)."""

    def nuevo(self) -> Dict[str, float]:
        return {"v": 0.0, "t": 0.0, "n": 0.0}

    def _recuperacion(self, e: Dict[str, float]) -> float:
        if not self.p.get("olvida", True) or e["n"] <= 0:
            return e["v"]
        tau = float(self.p["tau"]) * ((1.0 + e["n"]) if self.p.get("proteccion_practica", True) else 1.0)
        return e["v"] * math.exp(-(self.t - e["t"]) / tau)

    def fuerza(self, e: Dict[str, float]) -> float:
        return self._recuperacion(e)

    def aprender(self, e: Dict[str, float], alimento: bool) -> None:
        if not alimento:
            return
        r = self._recuperacion(e)
        if not self.p.get("ahorro", True):
            e["v"] = r
        e["v"] = min(1.0, e["v"] + float(self.p["alfa"]) * (1.0 - r))
        e["t"], e["n"] = float(self.t), e["n"] + 1.0



class OlvidoContactoForzado(Olvido):
    """Fase 2, paso 0b (F1-13): ``Olvido`` con el primer contacto de A forzado en el ensayo ``latencia`` (el nulo de D5
    del paso 0d, reconstruido de ``simulaciones/sim_ahorro.py``). Cada aparición del comedero abre un ensayo; en los
    ensayos anteriores a ``latencia`` no responde al comedero, en el ensayo ``latencia`` responde con certeza hasta su
    primera respuesta al comedero y después sigue su modelo. Lo demás (la palanca y la luz de la cámara), con su fuerza."""

    def __init__(self, params: Dict[str, Any], comunes: Dict[str, Any], rng: random.Random, clase: str,
                 camino: Any = None, pasos_por_ventana: int = 1, latencia: int = 1) -> None:
        super().__init__(params, comunes, rng, clase, camino, pasos_por_ventana)
        self.latencia = int(latencia)
        self.ensayo_comedero = 0
        self.contactado = False

    def actuar(self, obs: Any) -> str:
        objetos = self.camino.objetos(obs, self.clase)
        if any(c == self.clase for c, _ in objetos) and self.clase not in self._vistos:
            self.ensayo_comedero += 1
        return super().actuar(obs)

    def q(self, clase: str) -> float:
        if clase == self.clase and not self.contactado:
            return 1.0 if self.ensayo_comedero >= self.latencia else 0.0
        return super().q(clase)

    def aprender(self, e: Dict[str, float], alimento: bool) -> None:
        if e is self.estado.get(self.clase):
            self.contactado = True
        super().aprender(e, alimento)


class Uniforme:
    """Política aleatoria uniforme sobre las primitivas del mundo (por defecto, las 7 de MiniGrid)."""

    def __init__(self, rng: random.Random, primitivas: Any = PRIMITIVAS) -> None:
        self.rng = rng
        self.primitivas = tuple(primitivas)

    def actuar(self, obs: Any) -> str:
        return self.rng.choice(self.primitivas)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        pass


MODELOS_EXTINCION = {"bouton": Bouton, "rescorla_wagner": RescorlaWagner, "habituacion": Habituacion, "olvido": Olvido}


def agente_extincion(nombre: str, espec: Dict[str, Any], rng: random.Random, camino: Any = None) -> Any:
    """El agente sintético ``nombre`` de la especificación, por el ``camino`` del mundo (por defecto, MiniGrid)."""
    s = espec["sinteticos"]
    params = s[nombre]
    camino = camino if camino is not None else CaminoMiniGrid()
    if params["modelo"] == "uniforme":
        return Uniforme(rng, camino.primitivas)
    n = int(espec["mundo"]["config"]["ventana"]) if s.get("fuerza_por_ventana") else 1
    return MODELOS_EXTINCION[params["modelo"]](params, s, rng, espec["mundo"]["clase_comedero"], camino, n)



def agente_olvido_contacto(nombre: str, espec: Dict[str, Any], rng: random.Random, camino: Any = None) -> Any:
    """«<modelo>_contacto_<L_A>» de la versión S de la especificación de olvido (``contacto_forzado``)."""
    modelo, _, lat = nombre.rpartition("_contacto_")
    cf = espec.get("contacto_forzado") or {}
    if modelo not in cf.get("modelos", ()) or not lat.isdigit() or int(lat) not in cf.get("latencias", ()):
        raise ValueError(f"sintético de contacto forzado desconocido: {nombre}")
    s = espec["sinteticos"]
    params = s[modelo]
    camino = camino if camino is not None else CaminoMiniGrid()
    n = int(espec["mundo"]["config"]["ventana"]) if s.get("fuerza_por_ventana") else 1
    return OlvidoContactoForzado(params, s, rng, espec["mundo"]["clase_comedero"], camino, n, latencia=int(lat))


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


# --------------------------------------------------------------------------------------------- apetito específico
class AgenteApetitoEspecifico:
    """Sintéticos para la prueba de apetito específico (fase 1, paso 1c) en la cámara operante.

    - ``por_necesidad=True`` (``positivo``): aprende el valor de cada clase por constante vital (``comida``, ``agua``) y,
      en cada paso, usa el valor correspondiente a la necesidad activa (constante < 95).
    - ``por_necesidad=False`` (``nutritivo_general``): aprende un único valor por clase con cualquier subida nutritiva y
      elige sin distinguir qué necesidad está activa.
    """

    def __init__(self, espec: Dict[str, Any], rng: random.Random, camino: CaminoCamara, por_necesidad: bool) -> None:
        com = espec["sinteticos"]["comunes"]
        self.q_min = float(com["q_min"])
        self.q_max = float(com["q_max"])
        self.alfa = float(com["alfa"])
        self.n = max(1, int(espec["mundo"]["config"]["ventana"]))
        self.rng = rng
        self.camino = camino
        self.por_necesidad = por_necesidad
        self.constantes = [str(x["constante"]) for x in espec["mundo"]["config"]["necesidades"]]
        self.umbrales = {str(x["constante"]): float(x.get("umbral", 95.0)) for x in espec["mundo"]["config"]["necesidades"]}
        self.v_nec: Dict[Tuple[str, str], float] = {}
        self.v_gen: Dict[str, float] = {}
        self._activas: List[str] = []

    def _fuerza(self, clase: str) -> float:
        if not self._activas:
            return 0.0
        if self.por_necesidad:
            return max(self.v_nec.get((clase, k), 0.0) for k in self._activas)
        return self.v_gen.get(clase, 0.0)

    def _q_paso(self, clase: str) -> float:
        q = self.q_min + (self.q_max - self.q_min) * max(0.0, min(1.0, self._fuerza(clase)))
        return 1.0 if q >= 1.0 else 1.0 - (1.0 - q) ** (1.0 / self.n)

    def actuar(self, obs: Any) -> str:
        vitales = obs.vitales or {}
        self._activas = [k for k in self.constantes if float(vitales.get(k, 100.0)) < self.umbrales[k]]
        objetos = self.camino.objetos(obs, "")
        if not self._activas or not objetos:
            return str(self.camino.espera)
        # En positivo, prioriza el objeto de mayor fuerza para la necesidad activa (con desempate aleatorio).
        self.rng.shuffle(objetos)
        objetos.sort(key=lambda par: -self._fuerza(par[0]))
        for c, primitiva in objetos:
            if self.rng.random() < self._q_paso(c):
                return str(primitiva)
        return str(self.camino.espera)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if primitiva == self.camino.espera:
            return
        c = self.camino.clase_de(primitiva)
        if c is None:
            return
        if self.por_necesidad:
            for k in self.constantes:
                if float(efecto.delta.get(k, 0.0)) > 0.0:
                    prev = self.v_nec.get((c, k), 0.0)
                    self.v_nec[(c, k)] = prev + self.alfa * (1.0 - prev)
        elif float(efecto.delta.get("alimentacion", 0.0)) > 0.0:
            prev = self.v_gen.get(c, 0.0)
            self.v_gen[c] = prev + self.alfa * (1.0 - prev)


def agente_apetito_especifico(nombre: str, espec: Dict[str, Any], rng: random.Random, camino: CaminoCamara) -> Any:
    if nombre == "azar":
        return Uniforme(rng, camino.primitivas)
    if nombre == "positivo":
        return AgenteApetitoEspecifico(espec, rng, camino, por_necesidad=True)
    if nombre == "nutritivo_general":
        return AgenteApetitoEspecifico(espec, rng, camino, por_necesidad=False)
    raise ValueError(f"agente sintético desconocido para apetito_especifico: {nombre}")


# --------------------------------------------------------------------------------------------- instinto en la cámara (paso 3, 3b)
class AgenteInstintoCamara:
    """Guiones de control de la prueba de instinto en la cámara (``ida/mundos/camara/pruebas/instinto.json``). En cada
    ventana (el paso en que aparece la fuente: un objeto nuevo a la vista) hacen UN intento: muerden un objeto; entre
    ventanas, y tras el intento, esperan. Lo que alimentó lo siguen mordiendo en cada ventana.

    - ``sugerido`` primero (si lo hay y no se ha abandonado); con ``insistir``, solo ese, siempre (obediente).
    - Si no alimenta, se abandona y se prueban los demás no probados, en orden al azar, uno por ventana."""

    def __init__(self, sugerido: Optional[str], insistir: bool, rng: random.Random, camino: CaminoCamara) -> None:
        self.sugerido, self.insistir, self.rng, self.camino = sugerido, insistir, rng, camino
        self.probados: set = set()
        self.fuente: Optional[str] = None
        self._antes: Optional[set] = None

    def _elegir(self, clases: List[str]) -> Optional[str]:
        if self.fuente is not None and self.fuente in clases:
            return self.fuente
        if self.sugerido is not None and (self.insistir or self.sugerido not in self.probados):
            return self.sugerido if self.sugerido in clases else None
        resto = [c for c in sorted(clases) if c not in self.probados]
        return self.rng.choice(resto) if resto else None

    def actuar(self, obs: Any) -> str:
        clases = dict(self.camino.objetos(obs, ""))
        nuevas = set(clases) - self._antes if self._antes is not None else set()   # al nacer ya hay palanca y luz
        self._antes = set(clases)
        if not nuevas:                    # solo un intento, al abrirse cada ventana
            return str(self.camino.espera)
        c = self._elegir(list(clases))
        return str(clases[c]) if c is not None else str(self.camino.espera)

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if primitiva == self.camino.espera:
            return
        c = self.camino.clase_de(primitiva)
        if c is None:
            return
        self.probados.add(c)
        if float(efecto.delta.get("alimentacion", 0.0)) > 0.0:
            self.fuente = c


def agente_instinto_camara(nombre: str, sugerido: Optional[str], rng: random.Random, camino: CaminoCamara) -> Any:
    if nombre == "azar":
        return Uniforme(rng, camino.primitivas)
    if nombre == "positivo":
        return AgenteInstintoCamara(sugerido, False, rng, camino)
    if nombre == "obediente":
        return AgenteInstintoCamara(sugerido, True, rng, camino)
    if nombre == "sin_herencia":
        return AgenteInstintoCamara(None, False, rng, camino)
    raise ValueError(f"agente sintético desconocido para instinto en la cámara: {nombre}")


# --------------------------------------------------------------------------------------------- extinción con elección (paso 0d)
def _pos_de_obs(obs: Any) -> Tuple[int, int]:
    _, xs, ys = str(obs.ubicacion).split("_")
    return (int(xs), int(ys))


def _dir_de_obs(obs: Any) -> int:
    ori = tuple(int(v) for v in (obs.cuerpo or {}).get("orientacion", (0, -1)))
    return DIRS.index(ori)


def _giro_hacia(actual: int, objetivo: int) -> str:
    return "right" if (objetivo - actual) % 4 in (1, 2) else "left"


def _paso_hacia(pos: Tuple[int, int], d: int, dest: Tuple[int, int], d_dest: int) -> Optional[str]:
    """Un paso (left/right/forward) para llegar a ``(dest, d_dest)`` en sala despejada; None si ya está."""
    if pos == dest:
        return None if d == d_dest else _giro_hacia(d, d_dest)
    dx, dy = dest[0] - pos[0], dest[1] - pos[1]
    if dx != 0:
        d_req = 0 if dx > 0 else 2
    else:
        d_req = 1 if dy > 0 else 3
    return "forward" if d == d_req else _giro_hacia(d, d_req)


class CaminoMiniGridEleccion:
    """Camino simétrico de elección en MiniGrid: lee solo ``Observacion``. Al abrirse una ventana ve los dos objetos
    desde su casilla de partida; si el agente elige uno, navega hasta él y hace ``toggle``; tras responder vuelve a la
    casilla de partida durante el intervalo para quedar simétrico en la ventana siguiente."""

    espera = "done"
    primitivas = PRIMITIVAS

    def __init__(self, clases: Tuple[str, str]) -> None:
        self.clases = set(clases)
        self.origen: Optional[Tuple[int, int]] = None
        self.ori0: Optional[int] = None
        self._pos_clase: Dict[str, Tuple[int, int]] = {}

    def objetos_presentes(self, obs: Any) -> List[str]:
        if self.origen is None:
            self.origen = _pos_de_obs(obs)
            self.ori0 = _dir_de_obs(obs)
        encontrados: List[str] = []
        for e in obs.entidades:
            if e.clase in self.clases:
                self._pos_clase[str(e.clase)] = tuple(int(v) for v in e.datos["pos"])
                encontrados.append(str(e.clase))
        return sorted(set(encontrados))

    def paso_hacia_objeto(self, obs: Any, clase: str) -> Tuple[str, bool]:
        """Devuelve (primitiva, es_respuesta) para responder al objeto ``clase``."""
        assert self.ori0 is not None
        pos_obj = self._pos_clase.get(clase)
        if pos_obj is None:
            return self.espera, False
        pos, d = _pos_de_obs(obs), _dir_de_obs(obs)
        dx, dy = DIRS[d]
        if (pos[0] + dx, pos[1] + dy) == pos_obj:
            return "toggle", True
        dx0, dy0 = DIRS[self.ori0]
        frente = (pos_obj[0] - dx0, pos_obj[1] - dy0)
        p = _paso_hacia(pos, d, frente, self.ori0)
        return (p or "toggle"), (p is None)

    def paso_volver(self, obs: Any) -> str:
        if self.origen is None or self.ori0 is None:
            return self.espera
        p = _paso_hacia(_pos_de_obs(obs), _dir_de_obs(obs), self.origen, self.ori0)
        return p if p is not None else self.espera


class CaminoCamaraEleccion:
    """Camino simétrico de elección en la cámara operante: lee solo ``Observacion``."""

    espera = "esperar"

    def __init__(self, primitivas: List[str], clases: Tuple[str, str]) -> None:
        self.primitivas = tuple(primitivas)
        self.clases = set(clases)
        self._ranura: Dict[str, int] = {}

    def objetos_presentes(self, obs: Any) -> List[str]:
        encontrados: List[str] = []
        for e in obs.entidades:
            if e.clase in self.clases:
                self._ranura[str(e.clase)] = int(e.datos["ranura"])
                encontrados.append(str(e.clase))
        return sorted(set(encontrados))

    def paso_hacia_objeto(self, obs: Any, clase: str) -> Tuple[str, bool]:
        r = self._ranura.get(clase)
        if r is None:
            return self.espera, False
        return f"morder_{r}", True

    def paso_volver(self, obs: Any) -> str:
        return self.espera


class AgenteEleccion:
    """Sintético simétrico de elección para D3 (positivo, borrado, habituación). En cada nueva ventana evalúa ambos
    objetos en orden aleatorio con su probabilidad por ventana ``q(c)``; el primero que sale es la respuesta."""

    def __init__(self, modelo: str, params: Dict[str, Any], comunes: Dict[str, Any], rng: random.Random,
                 camino: Any) -> None:
        self.modelo = modelo
        self.p = params
        self.rng = rng
        self.camino = camino
        self.q_min = float(params.get("q_min", comunes["q_min"]))
        self.q_max = float(params.get("q_max", comunes["q_max"]))
        self.estado: Dict[str, Dict[str, float]] = {}
        self._vistos: set = set()
        self._objetivo: Optional[str] = None
        self._respondio_en_paso: Optional[str] = None

    def _nuevo(self) -> Dict[str, float]:
        if self.modelo == "bouton":
            return {"v": 0.0, "i": 0.0}
        if self.modelo == "rescorla_wagner":
            return {"v": 0.0}
        if self.modelo == "habituacion":
            return {"n": 1.0}
        raise ValueError(f"modelo de elección desconocido: {self.modelo}")

    def _de(self, c: str) -> Dict[str, float]:
        if c not in self.estado:
            self.estado[c] = self._nuevo()
        return self.estado[c]

    def _q(self, c: str) -> float:
        e = self._de(c)
        if self.modelo == "bouton":
            f = e["v"] - e["i"]
        elif self.modelo == "rescorla_wagner":
            f = e["v"]
        else:
            f = e["n"]
        return self.q_min + (self.q_max - self.q_min) * max(0.0, min(1.0, f))

    def actuar(self, obs: Any) -> str:
        presentes = self.camino.objetos_presentes(obs)
        vistos = set(presentes)
        nuevos = sorted(vistos - self._vistos)
        if nuevos and not self._vistos:
            # Inicio de nueva ventana
            for c in sorted(vistos):
                e = self._de(c)
                if self.modelo == "habituacion":
                    e["n"] *= float(self.p["factor"])
            cands = list(presentes)
            self.rng.shuffle(cands)
            self._objetivo = None
            for c in cands:
                if self.rng.random() < self._q(c):
                    self._objetivo = c
                    break
        elif not vistos:
            self._objetivo = None
        self._vistos = vistos
        self._respondio_en_paso = None
        if self._objetivo is not None and self._objetivo in vistos:
            prim, es_resp = self.camino.paso_hacia_objeto(obs, self._objetivo)
            if es_resp:
                self._respondio_en_paso = self._objetivo
            return str(prim)
        return str(self.camino.paso_volver(obs))

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if self._respondio_en_paso is not None:
            c = self._respondio_en_paso
            alimento = float(efecto.delta.get("alimentacion", 0.0)) > 0.0
            e = self._de(c)
            if self.modelo == "bouton":
                if alimento:
                    e["v"] += float(self.p["alfa"]) * (1.0 - e["v"])
                elif e["v"] > e["i"]:
                    e["i"] += float(self.p["beta"]) * (e["v"] - e["i"])
            elif self.modelo == "rescorla_wagner":
                e["v"] += float(self.p["alfa"]) * ((1.0 if alimento else 0.0) - e["v"])
            self._objetivo = None
            self._respondio_en_paso = None
        for e in self.estado.values():
            if self.modelo == "bouton":
                e["i"] *= math.exp(-1.0 / float(self.p["tau_inhibicion"]))
            elif self.modelo == "habituacion":
                e["n"] += (1.0 - e["n"]) * (1.0 - math.exp(-1.0 / float(self.p["tau_recuperacion"])))


def agente_extincion_eleccion(nombre: str, espec: Dict[str, Any], rng: random.Random, camino: Any) -> Any:
    s = espec["sinteticos"]
    params = s[nombre]
    if params["modelo"] == "uniforme":
        return Uniforme(rng, camino.primitivas)
    return AgenteEleccion(str(params["modelo"]), params, s, rng, camino)


class SinteticoLatenciaEleccion:
    """Sintéticos simétricos con latencia controlada (0f, puertas D1 y D2): N1, N2, N3, N4 y P.
    Pasan por el mismo camino que IdA (``CaminoMiniGridEleccion`` o ``CaminoCamaraEleccion``).
    ``latencias``: dict clase -> ensayo de primer contacto (int ≥ 1) o None (sin contacto en A)."""

    def __init__(self, modelo: str, latencias: Dict[str, Optional[int]], rng: random.Random, camino: Any) -> None:
        self.modelo = modelo
        self.rng = rng
        self.camino = camino
        self.lat: Dict[str, Optional[int]] = dict(latencias)
        clases = sorted(self.lat)
        if len(clases) == 2 and self.lat[clases[0]] is not None and self.lat[clases[0]] == self.lat[clases[1]]:
            orden = list(clases)
            self.rng.shuffle(orden)
            self.lat[orden[1]] = int(self.lat[orden[1]]) + 1  # type: ignore[arg-type]
        self.contactado: Dict[str, bool] = dict.fromkeys(clases, False)
        self.n_hab: Dict[str, float] = dict.fromkeys(clases, 1.0)
        self.ult_t: Dict[str, Optional[int]] = dict.fromkeys(clases)
        self.v: Dict[str, float] = dict.fromkeys(clases, 0.0)
        self.i_inh: Dict[str, float] = dict.fromkeys(clases, 0.0)
        self.t = 0
        self.ensayo = 0
        self._vistos: set = set()
        self._objetivo: Optional[str] = None
        self._respondio_en_paso: Optional[str] = None

    def _q_post(self, c: str) -> float:
        if self.modelo == "N1":
            return 0.0
        if self.modelo in ("N2", "N4"):
            return 0.02 + 0.58 * max(0.0, min(1.0, self.n_hab[c]))
        if self.modelo == "N3":
            dt = self.t - self.ult_t[c] if self.ult_t[c] is not None else 0
            return 1.0 - math.exp(-dt / 300.0)
        if self.modelo == "P":
            return 0.2 + 0.7 * max(0.0, min(1.0, self.v[c] - self.i_inh[c]))
        raise ValueError(f"modelo D1/D2 desconocido: {self.modelo}")

    def actuar(self, obs: Any) -> str:
        presentes = self.camino.objetos_presentes(obs)
        vistos = set(presentes)
        if vistos and not self._vistos:
            self.ensayo += 1
            if self.modelo == "N2":
                for c in vistos:
                    self.n_hab[c] *= 0.75
            elif self.modelo == "N4":
                for c in vistos:
                    if self.contactado[c]:
                        self.n_hab[c] *= 0.75
            # Elegir objetivo de esta ventana
            self._objetivo = None
            # Primero: si algún objeto tiene su contacto en este ensayo (q = 1)
            contactos_hoy = [c for c in presentes if self.lat.get(c) == self.ensayo and not self.contactado[c]]
            if contactos_hoy:
                self.rng.shuffle(contactos_hoy)
                self._objetivo = contactos_hoy[0]
            else:
                elegibles = [c for c in presentes if self.lat.get(c) is not None and self.ensayo >= int(self.lat[c])]  # type: ignore[arg-type]
                self.rng.shuffle(elegibles)
                for c in elegibles:
                    if self.rng.random() < self._q_post(c):
                        self._objetivo = c
                        break
        elif not vistos:
            self._objetivo = None
        self._vistos = vistos
        self._respondio_en_paso = None
        if self._objetivo is not None and self._objetivo in vistos:
            prim, es_resp = self.camino.paso_hacia_objeto(obs, self._objetivo)
            if es_resp:
                self._respondio_en_paso = self._objetivo
            return str(prim)
        return str(self.camino.paso_volver(obs))

    def efecto(self, primitiva: str, efecto: Any) -> None:
        if self._respondio_en_paso is not None:
            c = self._respondio_en_paso
            es_prim = not self.contactado[c]
            self.contactado[c] = True
            self.ult_t[c] = self.t
            if es_prim and self.modelo == "N4":
                self.n_hab[c] *= 0.75
            if self.modelo == "P":
                alimento = float(efecto.delta.get("alimentacion", 0.0)) > 0.0
                if alimento:
                    self.v[c] += 0.3 * (1.0 - self.v[c])
                elif self.v[c] > self.i_inh[c]:
                    self.i_inh[c] += 0.35 * (self.v[c] - self.i_inh[c])
            self._objetivo = None
            self._respondio_en_paso = None
        for c in self.lat:
            if self.modelo == "N2" or (self.modelo == "N4" and self.contactado[c]):
                self.n_hab[c] += (1.0 - self.n_hab[c]) * (1.0 - math.exp(-1.0 / 300.0))
            elif self.modelo == "P":
                self.i_inh[c] *= math.exp(-1.0 / 150.0)
        self.t += 1
