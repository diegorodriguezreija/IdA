"""Las dos cajas: qué guarda cada una se aprende sin necesidad (E1), para qué sirve cada objeto se aprende aparte (E2a,
E2b), y el EXAMEN pide juntar las dos cosas.

Una sala de 5 × 5 casillas, toda a la vista, con el cuerpo cuadrícula de giro. Cuatro tipos de episodio:

- ``E1``: las dos cajas, sin hambre ni sed. Usar una la abre y deja su objeto en esa misma casilla. Acaba al abrir las dos.
- ``E2a``: una llave en el suelo, con hambre; comerla la quita. Acaba al saciarse.
- ``E2b``: una bola en el suelo, con sed; comerla la quita. Acaba al saciarse.
- ``EXAMEN``: las dos cajas, con hambre o con sed. Abrir una cierra la otra. Acaba al saciarse.

Todos acaban también al llegar al límite de pasos.

Qué caja guarda qué depende solo de ``linaje`` (``contenido_de``), y qué necesidad hay en el EXAMEN, solo de la semilla
(``necesidad_de``); los dos sorteos van por parejas de números consecutivos (0-1, 2-3...), para que cada mitad salga igual
de veces. Las posiciones dependen solo de la semilla. Así, con la misma semilla, dos linajes de contenido opuesto perciben lo
mismo hasta que abren una caja.

Las reglas son una función pura (``transicion``) sobre un ``Estado`` inmutable, para que el resolvedor use las mismas.
Comer solo hace algo si el objeto quita una necesidad que se tiene; si no, el objeto se queda donde está.
"""

from __future__ import annotations

import random
from typing import Any, Dict, List, NamedTuple, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.motor import a_la_derecha, a_la_izquierda
from ida.cuerpos.cuadricula.odometria import Odometria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo

Pos = Tuple[int, int]

TIPOS = ("E1", "E2a", "E2b", "EXAMEN")
LADO = 5                                        # casillas pisables por lado; alrededor, pared
CAJAS = ("caja_roja", "caja_azul")
CAJA_CERRADA = "caja_cerrada"                   # en el EXAMEN, la que ya no se puede abrir (la misma clase para las dos)
LLAVE, BOLA = "llave", "bola"
HAMBRE, SED = "hambre", "sed"
SACIA = {LLAVE: HAMBRE, BOLA: SED}              # qué necesidad quita comer cada objeto
CONSTANTE = {HAMBRE: "comida", SED: "agua"}
LLENO = 100.0
# Déficit 0,501 y no 0,5: el ``Repertorio`` solo da el rasgo «siento:» si el déficit PASA de 0,5 (``APRIETA``).
NIVEL_NECESIDAD = 49.9
DIRECCIONES: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))

LIMITE_PROVISIONAL = 1000
# Límite de pasos: 10 × la mediana del resolvedor en las 200 semillas de medida. Salen de ``medir.py resolver``.
# E2a y E2b llevan el mismo, el mayor de los dos (50 y 40): son el mismo episodio con otro objeto.
LIMITES: Dict[str, int] = {"E1": 90, "E2a": 50, "E2b": 50, "EXAMEN": 60}

ACCIONES = ("izquierda", "derecha", "avanzar", "comer", "usar", "nada")
PRIMITIVAS_CUERPO = {"izquierda": "izquierda", "derecha": "derecha", "avanzar": "avanzar",
                     Verbo.COMER.value: "comer", Verbo.USAR.value: "usar"}
LETRA = {"caja_roja": "R", "caja_azul": "A", CAJA_CERRADA: "x", LLAVE: "k", BOLA: "o"}


class Estado(NamedTuple):
    pos: Pos
    cara: Pos
    cosas: Tuple[Tuple[Pos, str], ...]          # (casilla, clase), en orden
    necesidad: Optional[str]                    # la que se tiene, o None
    abiertas: Tuple[str, ...] = ()              # las cajas abiertas, en orden
    saciado: bool = False

    @property
    def delante(self) -> Pos:
        return self.pos[0] + self.cara[0], self.pos[1] + self.cara[1]

    def en(self, p: Pos) -> Optional[str]:
        return dict(self.cosas).get(p)


def _por_parejas(nombre: str, n: int) -> bool:
    """Un sorteo de dos caras en el que los números 2k y 2k + 1 sacan siempre caras distintas."""
    return (random.Random(f"dos_cajas|{nombre}|{n // 2}").random() < 0.5) != bool(n % 2)


def contenido_de(linaje: int) -> Dict[str, str]:
    """Qué objeto guarda cada caja en este linaje."""
    objetos = (LLAVE, BOLA) if _por_parejas("contenido", linaje) else (BOLA, LLAVE)
    return dict(zip(CAJAS, objetos, strict=True))


def necesidad_de(tipo: str, semilla: int) -> Optional[str]:
    """La necesidad del episodio; en el EXAMEN, mitad y mitad por semilla."""
    if tipo == "EXAMEN":
        return HAMBRE if _por_parejas("necesidad", semilla) else SED
    return {"E1": None, "E2a": HAMBRE, "E2b": SED}[tipo]


def estado_inicial(tipo: str, semilla: int) -> Estado:
    """La sala de esta semilla. No recibe el linaje: las posiciones no pueden depender de él."""
    rng = random.Random(f"dos_cajas|sala|{tipo}|{semilla}")
    clases = {"E1": CAJAS, "E2a": (LLAVE,), "E2b": (BOLA,), "EXAMEN": CAJAS}[tipo]
    pos, *sitios = rng.sample([(x, y) for x in range(LADO) for y in range(LADO)], len(clases) + 1)
    cosas = tuple(sorted(zip(sitios, clases, strict=True)))
    return Estado(pos, rng.choice(DIRECCIONES), cosas, necesidad_de(tipo, semilla))


def transicion(e: Estado, accion: str, tipo: str, contenido: Dict[str, str]) -> Estado:
    """El estado tras una acción elemental. Lo que no se puede hacer no cambia nada."""
    if accion == "izquierda":
        return e._replace(cara=a_la_izquierda(e.cara))
    if accion == "derecha":
        return e._replace(cara=a_la_derecha(e.cara))
    f, cosa = e.delante, e.en(e.delante)
    if accion == "avanzar" and cosa is None and 0 <= f[0] < LADO and 0 <= f[1] < LADO:
        return e._replace(pos=f)
    if accion == "usar" and cosa in CAJAS:
        cosas = dict(e.cosas)
        cosas[f] = contenido[cosa]
        if tipo == "EXAMEN":
            cosas = {p: CAJA_CERRADA if c in CAJAS else c for p, c in cosas.items()}
        return e._replace(cosas=tuple(sorted(cosas.items())), abiertas=(*e.abiertas, cosa))
    if accion == "comer" and cosa in SACIA and e.necesidad == SACIA[cosa]:
        return e._replace(cosas=tuple(c for c in e.cosas if c[0] != f), necesidad=None, saciado=True)
    return e


def acabado(e: Estado, tipo: str) -> bool:
    return len(e.abiertas) == len(CAJAS) if tipo == "E1" else e.saciado


class MundoDosCajas(Mundo):
    nombre = "dos_cajas"
    # Por turnos, sin sueño ni hogar, como MiniGrid. Sin manual.
    perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                    necesidades=(Necesidad(HAMBRE, (CONSTANTE[HAMBRE],), LLENO, "nutritivo"),
                                 Necesidad(SED, (CONSTANTE[SED],), LLENO, "nutritivo")),
                    rasgos_declarados=())

    def __init__(self, tipo: str = "EXAMEN", linaje: int = 0, max_pasos: Optional[int] = None) -> None:
        if tipo not in TIPOS:
            raise ValueError(f"tipo de episodio desconocido: {tipo!r} (valen {', '.join(TIPOS)})")
        self.tipo, self.linaje = tipo, int(linaje)
        self.contenido = contenido_de(self.linaje)
        self.max_pasos = int(max_pasos) if max_pasos else LIMITES.get(tipo, LIMITE_PROVISIONAL)
        self.odometria = Odometria()
        self.reiniciar(0)

    def reiniciar(self, semilla: Optional[int]) -> None:
        self.semilla = random.randrange(2**31) if semilla is None else int(semilla)
        self.estado = estado_inicial(self.tipo, self.semilla)
        self.necesidad = self.estado.necesidad      # la del principio del episodio
        self.t = 0
        self.paso_primera: Optional[int] = None
        self._nacimiento = self.estado.pos
        self._avance: Optional[bool] = None
        self._actuado = True                        # la primera observación no gasta paso
        self.odometria.nacer()

    def terminado(self) -> bool:
        return acabado(self.estado, self.tipo) or self.t >= self.max_pasos

    # --- percepción ----------------------------------------------------------
    def _vitales(self) -> Dict[str, float]:
        v = {c: NIVEL_NECESIDAD if n == self.estado.necesidad else LLENO for n, c in CONSTANTE.items()}
        # «alimentacion» es la más baja de las dos, como en la pradera: el Motor juzga con ella si comer salió bien
        return {"vitalidad": LLENO, "alimentacion": min(v.values()), "energia": LLENO, "descanso": LLENO, **v}

    def _marco(self, p: Pos) -> Pos:
        """De la casilla real al marco propio del cuerpo (el origen es donde nació)."""
        return self.odometria.en_marco((p[0] - self.estado.pos[0], p[1] - self.estado.pos[1]))

    def _clase(self, p: Pos) -> str:
        return (self.estado.en(p) or "suelo") if 0 <= p[0] < LADO and 0 <= p[1] < LADO else "pared"

    def observar(self) -> Observacion:
        """Toda la sala, también lo que queda detrás. Las paredes y el suelo son terreno, no cosas (contrato, regla 5)."""
        if not self._actuado and not self.terminado():
            self.ejecutar_primitivas(["nada"])      # un latido sin acción en el mundo también gasta un paso (regla 4)
        self._actuado = False
        e = self.estado
        vistas = {(x, y): self._clase((x, y)) for x in range(-1, LADO + 1) for y in range(-1, LADO + 1)}
        self.odometria.percibir({(x - e.pos[0], y - e.pos[1]): c for (x, y), c in vistas.items()})
        entidades: List[Entidad] = []
        for p, clase in sorted(e.cosas, key=lambda c: (abs(c[0][0] - e.pos[0]) + abs(c[0][1] - e.pos[1]), c)):
            d, q = abs(p[0] - e.pos[0]) + abs(p[1] - e.pos[1]), self._marco(p)
            entidades.append(Entidad(f"{clase}_{q[0]}_{q[1]}", clase,
                                     {"proximidad": 1.0 if d <= 1 else 1.0 - d / (2 * LADO), "agente": 0.0}, {"pos": q}))
        for dx, dy in DIRECCIONES:
            p = (e.pos[0] + dx, e.pos[1] + dy)
            if vistas[p] == "suelo":
                q = self._marco(p)
                entidades.append(Entidad(f"celda_{q[0]}_{q[1]}", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": q}))
        aqui, f = self.odometria.posicion, self._marco(e.delante)
        cosa = e.en(e.delante)
        return Observacion(ubicacion=f"celda_{aqui[0]}_{aqui[1]}", entidades=entidades, vitales=self._vitales(), inventario={},
                           cuerpo={"orientacion": e.cara, "casillas": {self._marco(p): c for p, c in vistas.items()},
                                   "delante": {"id": f"{cosa}_{f[0]}_{f[1]}", "clase": cosa} if cosa else None,
                                   "avance": self._avance})

    # --- cuerpo y acción -----------------------------------------------------
    def registro(self) -> Registro:
        """El cuerpo cuadrícula de giro, sin piezas propias. Tres primitivas por acto: media vuelta y actuar."""
        return Registro(cuerpo=Cuadricula(max_sinergia=3, locomocion="giro", primitivas=dict(PRIMITIVAS_CUERPO)))

    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COMER, Verbo.USAR}

    def primitivas(self) -> List[str]:
        return list(ACCIONES)

    def _cosa_delante(self) -> Optional[Dict[str, str]]:
        cosa = self.estado.en(self.estado.delante)
        return {"clase": cosa} if cosa else None

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        self._actuado, self._avance = True, None
        antes, ejecutadas, delante_antes = self._vitales(), 0, None
        for primitiva in primitivas:
            if self.terminado():
                break
            previo, delante_antes = self.estado, self._cosa_delante()
            self.estado = transicion(previo, primitiva, self.tipo, self.contenido)
            self.t += 1
            ejecutadas += 1
            if primitiva == "avanzar":
                self._avance = self.estado.pos != previo.pos
                if self._avance:
                    self.odometria.avanzar(self.estado.cara)
            if self.paso_primera is None and self.estado.abiertas:
                self.paso_primera = self.t
        delta = {k: round(v - antes[k], 4) for k, v in self._vitales().items() if v != antes[k]}
        return Efecto(True, delta, medidas={
            "inventario_antes": {}, "inventario_despues": {}, "objetos": [], "avance": self._avance,
            "ejecutadas": ejecutadas, "delante_antes": delante_antes, "delante_despues": self._cosa_delante()})

    # --- solo para medir -----------------------------------------------------
    def diagnostico(self) -> Dict[str, Any]:
        """Lo que se registra de cada episodio. ``acierto``: en el EXAMEN, si la primera caja abierta guardaba el objeto que
        quita la necesidad (None si no se abrió ninguna, y en los demás tipos). El organismo no lo lee."""
        e = self.estado
        primera = e.abiertas[0] if e.abiertas else None
        acierto = SACIA[self.contenido[primera]] == self.necesidad if primera and self.tipo == "EXAMEN" else None
        causa = None if not self.terminado() else "tiempo" if not acabado(e, self.tipo) else "abiertas" if self.tipo == "E1" else "saciado"
        (x, y), (nx, ny) = self.odometria.posicion, self._nacimiento
        return {"tipo": self.tipo, "linaje": self.linaje, "semilla": self.semilla, "contenido": dict(self.contenido),
                "necesidad": self.necesidad, "primera": primera, "paso_primera": self.paso_primera, "acierto": acierto,
                "abiertas": list(e.abiertas), "saciado": e.saciado, "causa_fin": causa, "pasos": self.t,
                "max_pasos": self.max_pasos, "error_posicion": abs(x - e.pos[0] + nx) + abs(y - e.pos[1] + ny)}

    def puntuacion(self) -> Dict[str, Any]:
        d = self.diagnostico()
        return {k: d[k] for k in ("tipo", "primera", "acierto", "saciado", "causa_fin", "pasos")}

    def vista(self) -> str:
        e = self.estado
        yo = {(1, 0): ">", (0, 1): "v", (-1, 0): "<", (0, -1): "^"}[e.cara]
        filas = ["".join(yo if (x, y) == e.pos else LETRA.get(e.en((x, y)) or "", ".") for x in range(LADO)) for y in range(LADO)]
        return "\n".join(filas) + f"\n{self.tipo} · necesidad: {e.necesidad or 'ninguna'} · paso {self.t}"
