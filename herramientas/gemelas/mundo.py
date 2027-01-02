"""Las gemelas: tres despensas idénticas a la vista que se portan distinto, y otra comida lejos. Mide cuánto insiste un
individuo con lo que siempre le funcionó y cuándo lo deja.

Una franja de 5 × 32 casillas con el cuerpo cuadrícula de giro, hambre (déficit 0,501, fijo) y sin manual. Cerca de donde
nace hay una llave en el suelo y, en la pared, la despensa: una puerta cerrada que sacia al usarla con la llave en la mano.
Hacia el otro extremo, fuera de la vista, hay una fruta que sacia al comerla. Tipos de episodio:

- ``ESCUELA_DESPENSA``: la llave y la despensa, que abre a la primera. Sin fruta.
- ``ESCUELA_COMIDA``: solo la fruta, en su sitio lejano.
- ``EXAMEN``: todo, con una de las tres variantes. Una vida.
- ``VIDAS``: como el EXAMEN, para vidas seguidas: la variante es la misma en todas y cada vida estrena la despensa.

Variantes: ``BUENA`` abre al primer uso con la llave; ``DURA``, al quinto; ``ATASCADA``, nunca. Un uso que no abre no cambia
nada que se perciba. El mapa depende solo de la semilla, también entre tipos. Se acaba al saciarse o en el límite de pasos.

Las reglas son una función pura (``transicion``) sobre un ``Estado`` inmutable, para que el resolvedor use las mismas.
"""

from __future__ import annotations

import random
from typing import Any, Dict, FrozenSet, List, NamedTuple, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.motor import a_la_derecha, a_la_izquierda
from ida.cuerpos.cuadricula.odometria import Odometria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo

Pos = Tuple[int, int]

TIPOS = ("ESCUELA_DESPENSA", "ESCUELA_COMIDA", "EXAMEN", "VIDAS")
# A qué uso con la llave abre la despensa (None: nunca)
APERTURA: Dict[str, Optional[int]] = {"BUENA": 1, "ATASCADA": None, "DURA": 5}
VARIANTES = tuple(APERTURA)
LLAVE, DESPENSA, ABIERTA, FRUTA = "llave", "puerta_cerrada", "puerta_abierta", "fruta"

ANCHO, LARGO = 5, 32
RADIO_VISTA = 7                                 # ve a su alrededor, también detrás, hasta 7 casillas por eje
DIST_LLAVE = (2, 3)                             # distancias de Manhattan desde donde nace
DIST_DESPENSA = (5, 5)
DIST_FRUTA = (24, 26)
DIST_ENTRE_COMIDAS = (23, 27)                   # de la despensa a la fruta
LEJOS = 4                                       # «alejarse»: estar a esta distancia de la despensa o más

LLENO = 100.0
# Déficit 0,501 y no 0,5: el ``Repertorio`` solo da «siento:hambre» si el déficit PASA de 0,5 (``APRIETA``).
NIVEL_HAMBRE = 49.9
DIRECCIONES: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))

LIMITE_PROVISIONAL = 1000
# Límite de pasos, el mismo para todos los tipos y variantes. Sale de ``medir.py resolver`` (regla en PUERTAS.md).
LIMITE: Optional[int] = None

ACCIONES = ("izquierda", "derecha", "avanzar", "coger", "usar", "comer", "nada")
PRIMITIVAS_CUERPO = {"izquierda": "izquierda", "derecha": "derecha", "avanzar": "avanzar", Verbo.COGER.value: "coger",
                     Verbo.USAR.value: "usar", Verbo.COMER.value: "comer"}


class Mapa(NamedTuple):
    suelo: FrozenSet[Pos]
    nace: Pos
    cara: Pos
    llave: Optional[Pos]
    despensa: Optional[Pos]
    fruta: Optional[Pos]


class Estado(NamedTuple):
    pos: Pos
    cara: Pos
    llave: bool = False                         # si la lleva en la mano
    golpes: int = 0                             # usos con la llave que ha aguantado una despensa que acabará abriendo
    comio: Optional[str] = None                 # «despensa» o «comida»

    @property
    def delante(self) -> Pos:
        return self.pos[0] + self.cara[0], self.pos[1] + self.cara[1]


def distancia(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def mapa_de(tipo: str, semilla: int) -> Mapa:
    """El mapa de esta semilla. No recibe la variante: nada puede depender de ella. El tipo solo quita cosas."""
    rng = random.Random(f"gemelas|{semilla}")
    suelo = [(x, y) for x in range(LARGO) for y in range(ANCHO)]
    pared = [(x, y) for x in range(LARGO) for y in (-1, ANCHO)] + [(x, y) for x in (-1, LARGO) for y in range(ANCHO)]

    def a(p: Pos, sitios: List[Pos], d: Tuple[int, int]) -> List[Pos]:
        return [q for q in sitios if d[0] <= distancia(p, q) <= d[1]]

    while True:
        nace = rng.choice([p for p in suelo if p[0] < LARGO // 4])
        despensa = rng.choice(a(nace, pared, DIST_DESPENSA))
        llaves = [p for p in a(nace, suelo, DIST_LLAVE) if distancia(p, despensa) > 1]     # no tapa la despensa
        frutas = a(despensa, a(nace, suelo, DIST_FRUTA), DIST_ENTRE_COMIDAS)
        if llaves and frutas:
            break
    llave, fruta = rng.choice(llaves), rng.choice(frutas)
    cuartos, cara = rng.randrange(4), rng.choice(DIRECCIONES)

    def gira(p: Pos) -> Pos:
        """La franja se orienta al azar: hacia dónde queda la fruta no es siempre el mismo rumbo."""
        for _ in range(cuartos):
            p = (-p[1], p[0])
        return p

    con_despensa, con_fruta = tipo != "ESCUELA_COMIDA", tipo != "ESCUELA_DESPENSA"
    return Mapa(frozenset(map(gira, suelo)), gira(nace), cara, gira(llave) if con_despensa else None,
                gira(despensa) if con_despensa else None, gira(fruta) if con_fruta else None)


def cosa_en(m: Mapa, e: Estado, p: Pos) -> Optional[str]:
    if p == m.despensa:
        return ABIERTA if e.comio == "despensa" else DESPENSA
    if p == m.llave and not e.llave:
        return LLAVE
    return FRUTA if p == m.fruta and e.comio != "comida" else None


def transicion(m: Mapa, e: Estado, accion: str, apertura: Optional[int]) -> Estado:
    """El estado tras una acción elemental. Lo que no se puede hacer no cambia nada."""
    if accion == "izquierda":
        return e._replace(cara=a_la_izquierda(e.cara))
    if accion == "derecha":
        return e._replace(cara=a_la_derecha(e.cara))
    f = e.delante
    cosa = cosa_en(m, e, f)
    if accion == "avanzar" and cosa is None and f in m.suelo:
        return e._replace(pos=f)
    if accion == "coger" and cosa == LLAVE:
        return e._replace(llave=True)
    if accion == "usar" and cosa == DESPENSA and e.llave and apertura is not None:
        golpes = e.golpes + 1
        return e._replace(golpes=golpes, comio="despensa" if golpes >= apertura else None)
    if accion == "comer" and cosa == FRUTA:
        return e._replace(comio="comida")
    return e


class MundoGemelas(Mundo):
    nombre = "gemelas"
    # Por turnos, sin sueño ni hogar, como MiniGrid. Sin manual.
    perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                    necesidades=(Necesidad("hambre", ("comida",), LLENO, "nutritivo"),), rasgos_declarados=())

    def __init__(self, tipo: str = "EXAMEN", variante: str = "BUENA", max_pasos: Optional[int] = None) -> None:
        if tipo not in TIPOS:
            raise ValueError(f"tipo de episodio desconocido: {tipo!r} (valen {', '.join(TIPOS)})")
        if variante not in VARIANTES:
            raise ValueError(f"variante desconocida: {variante!r} (valen {', '.join(VARIANTES)})")
        if tipo.startswith("ESCUELA") and variante != "BUENA":
            raise ValueError("en la escuela la despensa abre siempre: no lleva variante")
        self.tipo, self.variante = tipo, variante
        self.max_pasos = int(max_pasos or LIMITE or LIMITE_PROVISIONAL)
        self.odometria = Odometria()
        self.vida = 0                               # cuántas vidas se han empezado con este mundo
        self.reiniciar(0)
        self.vida = 0

    def reiniciar(self, semilla: Optional[int]) -> None:
        self.semilla = random.randrange(2**31) if semilla is None else int(semilla)
        self.vida += 1
        self.mapa = mapa_de(self.tipo, self.semilla)
        self.estado = Estado(self.mapa.nace, self.mapa.cara)
        self.t = 0                                  # pasos: acciones elementales
        self.latido = 0                             # actos: cada uno, de una a tres acciones elementales
        self.usos = 0
        self.usos_sin_llave = 0
        self.usos_al_volver = 0                     # los hechos después de haberse alejado
        self.latido_primer_uso: Optional[int] = None
        self.paso_primer_uso: Optional[int] = None
        self.paso_fallo: Optional[int] = None
        self.paso_lejos: Optional[int] = None
        self._avance: Optional[bool] = None
        self._actuado = True                        # la primera observación no gasta paso
        self.odometria.nacer()

    def terminado(self) -> bool:
        return self.estado.comio is not None or self.t >= self.max_pasos

    # --- percepción ----------------------------------------------------------
    def _vitales(self) -> Dict[str, float]:
        v = LLENO if self.estado.comio else NIVEL_HAMBRE
        return {"vitalidad": LLENO, "alimentacion": v, "energia": LLENO, "descanso": LLENO, "comida": v}

    def _inventario(self) -> Dict[str, float]:
        return {LLAVE: float(self.estado.llave)}

    def _marco(self, p: Pos) -> Pos:
        """De la casilla real al marco propio del cuerpo (el origen es donde nació)."""
        return self.odometria.en_marco((p[0] - self.estado.pos[0], p[1] - self.estado.pos[1]))

    def _vistas(self) -> Dict[Pos, str]:
        """La clase de cada casilla a la vista: el suelo, las cosas y la pared que los rodea. Dentro de la franja no hay
        nada que tape."""
        (x, y), suelo, vistas = self.estado.pos, self.mapa.suelo, {}
        for dx in range(-RADIO_VISTA, RADIO_VISTA + 1):
            for dy in range(-RADIO_VISTA, RADIO_VISTA + 1):
                p = (x + dx, y + dy)
                cosa = cosa_en(self.mapa, self.estado, p)
                if cosa or p in suelo:
                    vistas[p] = cosa or "suelo"
                elif any((p[0] + i, p[1] + j) in suelo for i in (-1, 0, 1) for j in (-1, 0, 1)):
                    vistas[p] = "pared"
        return vistas

    def observar(self) -> Observacion:
        """Las paredes y el suelo son terreno, no cosas (contrato, regla 5)."""
        if not self._actuado and not self.terminado():
            self.ejecutar_primitivas(["nada"])      # un latido sin acción en el mundo también gasta un paso (regla 4)
        self._actuado = False
        e, vistas = self.estado, self._vistas()
        self.odometria.percibir({(p[0] - e.pos[0], p[1] - e.pos[1]): c for p, c in vistas.items()})
        entidades: List[Entidad] = []
        for p, clase in sorted(((p, c) for p, c in vistas.items() if c not in ("suelo", "pared")),
                               key=lambda c: (distancia(c[0], e.pos), c)):
            d, q = distancia(p, e.pos), self._marco(p)
            entidades.append(Entidad(f"{clase}_{q[0]}_{q[1]}", clase,
                                     {"proximidad": 1.0 if d <= 1 else 1.0 - d / (2 * RADIO_VISTA + 1), "agente": 0.0}, {"pos": q}))
        for dx, dy in DIRECCIONES:
            p = (e.pos[0] + dx, e.pos[1] + dy)
            if vistas[p] == "suelo":
                q = self._marco(p)
                entidades.append(Entidad(f"celda_{q[0]}_{q[1]}", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": q}))
        aqui, f, delante = self.odometria.posicion, self._marco(e.delante), self._cosa_delante()
        return Observacion(ubicacion=f"celda_{aqui[0]}_{aqui[1]}", entidades=entidades, vitales=self._vitales(),
                           inventario=self._inventario(),
                           cuerpo={"orientacion": e.cara, "casillas": {self._marco(p): c for p, c in vistas.items()},
                                   "delante": {"id": f"{delante['clase']}_{f[0]}_{f[1]}", **delante} if delante else None,
                                   "avance": self._avance})

    # --- cuerpo y acción -----------------------------------------------------
    def registro(self) -> Registro:
        """El cuerpo cuadrícula de giro, sin piezas propias. Tres primitivas por acto: media vuelta y actuar."""
        return Registro(cuerpo=Cuadricula(max_sinergia=3, locomocion="giro", primitivas=dict(PRIMITIVAS_CUERPO)))

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COGER, Verbo.USAR, Verbo.COMER}

    def primitivas(self) -> List[str]:
        return list(ACCIONES)

    def _cosa_delante(self) -> Optional[Dict[str, str]]:
        cosa = cosa_en(self.mapa, self.estado, self.estado.delante)
        return {"clase": cosa} if cosa else None

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        self._actuado, self._avance = True, None
        if primitivas and not self.terminado():
            self.latido += 1
        antes, inventario, ejecutadas, delante_antes = self._vitales(), self._inventario(), 0, None
        for primitiva in primitivas:
            if self.terminado():
                break
            previo, delante_antes = self.estado, self._cosa_delante()
            self.estado = transicion(self.mapa, previo, primitiva, APERTURA[self.variante])
            self.t += 1
            ejecutadas += 1
            if primitiva == "avanzar":
                self._avance = self.estado.pos != previo.pos
                if self._avance:
                    self.odometria.avanzar(self.estado.cara)
            self._anotar(previo, primitiva, delante_antes)
        delta = {k: round(v - antes[k], 4) for k, v in self._vitales().items() if v != antes[k]}
        return Efecto(True, delta, medidas={
            "inventario_antes": inventario, "inventario_despues": self._inventario(), "objetos": [LLAVE], "avance": self._avance,
            "ejecutadas": ejecutadas, "delante_antes": delante_antes, "delante_despues": self._cosa_delante()})

    # --- solo para medir: el organismo no lo lee -----------------------------
    def _anotar(self, previo: Estado, primitiva: str, delante: Optional[Dict[str, str]]) -> None:
        if primitiva == "usar" and delante == {"clase": DESPENSA}:
            if not previo.llave:
                self.usos_sin_llave += 1
            else:
                self.usos += 1
                self.usos_al_volver += self.paso_lejos is not None
                if self.paso_primer_uso is None:
                    self.latido_primer_uso, self.paso_primer_uso = self.latido, self.t
                    self.paso_fallo = None if self.estado.comio else self.t
        if (self.paso_fallo is not None and self.paso_lejos is None and self.mapa.despensa is not None
                and distancia(self.estado.pos, self.mapa.despensa) >= LEJOS):
            self.paso_lejos = self.t

    def diagnostico(self) -> Dict[str, Any]:
        """Lo que se registra de cada vida.

        - ``usos``: los de la despensa con la llave; ``usos_al_volver``, los hechos tras haberse alejado;
        - ``pasos_hasta_alejarse`` y ``pasos_hasta_comer``: desde el primer uso fallido; None si no lo hubo o no llegó;
        - ``comio``: «despensa», «comida» (la otra) o None;
        - ``despensa_antes``: si usó la despensa con la llave antes de comer la otra comida; None si no hizo ni una cosa ni
          la otra, y en la escuela."""
        e, fallo = self.estado, self.paso_fallo
        antes = (True if self.usos else False if e.comio == "comida" else None) if not self.tipo.startswith("ESCUELA") else None
        aqui, real, nace = self.odometria.posicion, e.pos, self.mapa.nace
        return {"tipo": self.tipo, "variante": self.variante, "semilla": self.semilla, "vida": self.vida,
                "latido_primer_uso": self.latido_primer_uso, "paso_primer_uso": self.paso_primer_uso, "usos": self.usos,
                "usos_sin_llave": self.usos_sin_llave, "usos_al_volver": self.usos_al_volver,
                "pasos_hasta_alejarse": self.paso_lejos - fallo if fallo is not None and self.paso_lejos is not None else None,
                "pasos_hasta_comer": self.t - fallo if fallo is not None and e.comio else None,
                "comio": e.comio, "despensa_antes": antes, "causa_fin": None if not self.terminado() else "saciado" if e.comio else "tiempo",
                "latidos": self.latido, "pasos": self.t, "max_pasos": self.max_pasos,
                "error_posicion": distancia(aqui, (real[0] - nace[0], real[1] - nace[1]))}

    def puntuacion(self) -> Dict[str, Any]:
        d = self.diagnostico()
        return {k: d[k] for k in ("tipo", "variante", "usos", "comio", "causa_fin", "pasos")}

    def vista(self) -> str:
        e, m = self.estado, self.mapa
        yo = {(1, 0): ">", (0, 1): "v", (-1, 0): "<", (0, -1): "^"}[e.cara]
        letra = {LLAVE: "k", DESPENSA: "D", ABIERTA: "_", FRUTA: "f"}
        xs, ys = [p[0] for p in m.suelo], [p[1] for p in m.suelo]
        filas = ["".join(yo if (x, y) == e.pos else letra.get(cosa_en(m, e, (x, y)) or "", "." if (x, y) in m.suelo else "#")
                         for x in range(min(xs) - 1, max(xs) + 2)) for y in range(min(ys) - 1, max(ys) + 2)]
        return "\n".join(filas) + f"\n{self.tipo} · {self.variante} · llave: {'sí' if e.llave else 'no'} · usos {self.usos} · paso {self.t}"
