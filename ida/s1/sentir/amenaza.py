"""Amenaza (D5, D7): peligro aprendido, como Componente preatentivo general de S1 · Sentir.

Antes era ``ida/core/peligro.py`` y ``Organismo._peligro_aprendido`` (paso 6 de la fase de generalización,
``docs/ENCARGO_PASO6_DEFENSA.md``). ``Amenaza`` corre en la preatención, antes de ``Saliencia``: aprende del latido
y después estima, y escribe el ``peligro`` en los rasgos de cada pieza ``Exterocepcion`` (no en la Observación).

Solo en un mundo que da posiciones (ubicación ``<nombre>_x_y`` y
``datos["pos"]``) y no da su propio rasgo ``peligro``, la base aprende de la experiencia:

- **atribución del daño** (B7, D4): si el mundo no da la causa (``Efecto.causa``; los que aún la dan, B8), la atribuye
  el organismo. Candidatos: lo percibido junto a uno en el latido del daño y lo que estaba junto a uno en el anterior y
  ya no está (un proyectil). El crédito se reparte por instancia en proporción al daño por golpe que ya se espera de su
  clase en la condición del daño (``Peligros.reparto``: el previo de la memoria y lo aprendido); lo que no se espera que
  dañe no recibe nada, y sin candidatos con peso el daño no se atribuye. Cada clase aprende el daño con su fracción de
  crédito (``Media.anotar`` con peso), de modo que lo aprendido refleja la incertidumbre. Sin parámetros nuevos. El
  reparto queda en ``onda.notas["atribucion"]`` y, sobre la acción que se va a hacer, en ``onda.notas["sospecha"]``: el
  Core los usa como causa para la memoria y como causa de muerte;
- **daño por contacto** de cada clase: media móvil de la vitalidad perdida en cada **encuentro** con una instancia suya
  (desde que esa instancia está junto a uno, o le daña, hasta que deja de verse), con el daño atribuido a esa instancia
  (o, si el mundo da la causa, a la instancia de esa clase más cercana). Un encuentro sin daño cuenta 0. Mientras dura
  un encuentro, lo ya perdido en él es el mínimo del daño esperado.
  Previo: ``DANO_PREVIO`` con peso ``PESO_PREVIO`` para lo que la memoria tiene por peligroso (el manual o la
  experiencia: ``Relacion.PELIGROSO`` no refutada); 0 para lo demás;
- **daño por golpe** (cada daño atribuido) y **tasa** de daño de cada clase (daños por latido de exposición: latidos con
  una instancia a su alcance). Son los que usa la valoración de una lucha (``Afrontar``);
- **emisor**, por contingencia (como la de ``Satisface``): la clase X emite la clase Y si las Y que aparecen (un id
  nuevo) lo hacen junto a una X más de lo que tocaría por azar. ΔP = (junto − esperado) / n, con ``esperado`` la suma,
  en cada aparición, de la fracción de posiciones a la vista que están junto a alguna X. Hace falta ΔP ≥ ``EMISION_MINIMA``
  y al menos ``JUNTO_MINIMO`` apariciones junto a una X. Un emisor hereda el daño de lo que emite;
- **alcance**: 1 (contacto) para el daño propio; para un emisor, la mediana de la distancia recorrida desde él por lo que
  emite (más el contacto), de las últimas ``MAX_RECORRIDOS`` (el máximo lo marca lo que sale de la vista);
- **eficacia de ataque**: golpes (ATACAR o COMER sobre una instancia adyacente) hasta que la instancia desaparece
  estando junto a uno (derribo), con los objetos que se llevaban. Un objeto **reduce** los golpes si, por contingencia
  entre llevarlo y los golpes por derribo, los derribos con él piden menos golpes que sin él (razón media entre clases).
  Mientras dos objetos aparezcan siempre juntos en los derribos, no se distinguen (``distinguibles``).

La **estimación** del rasgo ``peligro`` (revisión del 21/11/2026):

- **Pérdida de un encuentro no evitado**, L: el daño por golpe aprendido de la clase (o de lo que emite) **en la
  condición actual**. Dormido es una condición aparte, aprendida igual (``dano_dormido``); su previo es el daño
  despierto. Si un encuentro en curso ya ha quitado más, cuenta eso.
- **Escala** ``g(x) = x / (x + C)``, con x = L / salud: monótona, 0 sin pérdida y tiende a 1 cuando la pérdida se acerca
  a la salud que queda o la supera. ``C`` sale de una sola condición declarada: el previo del manual (``DANO_PREVIO``, a
  salud completa) vale ``PELIGRO_PREVIO`` = 0,8, el peligro fijo que daban antes los mundos y para el que están
  calibrados los umbrales de la base (miedo del arquetipo, 0,5 de ``Proteger`` y del mapa, 0,6 para despertar).
- **Una cosa**: ``g(L / salud)``, sin distancia: la proximidad la aplica quien percibe (``Supervivencia``), como con el
  rasgo que dan los mundos. (Con la distancia dentro de g, a 3-4 casillas daba 0,57-0,67 en vez de 0,8, y la proximidad
  se descontaba dos veces.)
- **Un lugar** a distancia d de lo peligroso: ``g(L / salud) · max(0, 1 − d / (alcance + MARGEN_LUGAR))``: un gradiente
  que se anula a ``alcance + MARGEN_LUGAR`` casillas, para que huir tenga adónde ir y lo lejano no pese. Para lo que daña
  por contacto (alcance 1) es la forma 0,8 · (1 − d/4) que daban los mundos con rejilla.

``f = 1`` hasta el alcance y ``1 / (1 + d − alcance)`` más allá (lo usa la exposición de ``Afrontar``).

Ninguna cifra es de un mundo: los previos están declarados aquí y valen para cualquiera.
"""

from dataclasses import InitVar, dataclass, field
from typing import Any, Callable, Dict, FrozenSet, Iterable, List, Optional, Set, Tuple, cast

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria import Seccion
from ida.nucleo.mundo import Escala, Perfil
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s3.interpretar.requisito import Requisitos


Pos = Tuple[int, int]
Distancia = Callable[[Any, Any], int]     # la del cuerpo (``Cuerpo.distancia``)
Contiguos = Callable[[Any], List[Any]]   # la del cuerpo (``Cuerpo.contiguos``)

VITALIDAD_MAXIMA = 100.0
# De escala (D15): valen los de ``Perfil.escala``, con la que se construye ``Peligros``; estos son los valores por defecto.
DANO_PREVIO = Escala().dano_previo           # daño desconocido de lo peligroso, en vitalidad
PESO_PREVIO = 2.0                            # peso (en daños) del previo
VENTANA = 20                                 # media móvil: los últimos ~20 daños de cada clase
TASA_PREVIA = 0.5                            # daños por latido de exposición, sin datos (pesimista)
PESO_TASA = 2.0                              # peso (en latidos) del previo de la tasa
GOLPES_PREVIO = Escala().golpes_previo       # golpes para derribar algo sin datos (pesimista: así no se lucha)
EMISION_MINIMA = 0.6                         # ΔP a partir del cual X emite Y
JUNTO_MINIMO = 3                             # apariciones de Y junto a una X mínimas para decidirlo
MAX_RECORRIDOS = 10
MAX_DERRIBOS = 30
MARGEN_REDUCTOR = 0.15                       # razón de golpes con / sin el objeto por debajo de 1 − margen: reduce
MINIMO_LEGADO = 2                            # observaciones mínimas para pasar al legado
PELIGRO_PREVIO = 0.8                         # peligro del previo del manual a salud completa (fija la escala)
MARGEN_LUGAR = Escala().margen_lugar         # el peligro de un lugar se anula a alcance + margen (en distancia del cuerpo)


def constante_escala(dano_previo: float) -> float:
    """C de g(x) = x / (x + C), de una sola condición: el previo del manual a salud completa da ``PELIGRO_PREVIO``."""
    return (dano_previo / VITALIDAD_MAXIMA) * (1.0 / PELIGRO_PREVIO - 1.0)


ESCALA = constante_escala(DANO_PREVIO)       # C por defecto


def escala(x: float, c: float = ESCALA) -> float:
    """g(x) = x / (x + C): de la pérdida relativa a la salud a un peligro en [0, 1)."""
    return x / (x + c) if x > 0.0 else 0.0


def f_alcance(d: int, alcance: int) -> float:
    """Proximidad respecto al alcance: 1 dentro del alcance; fuera, 1 / (1 + pasos que faltan para entrar en él)."""
    return 1.0 if d <= alcance else 1.0 / (1.0 + d - alcance)


@dataclass
class Media:
    """Media móvil de una magnitud (los últimos ``VENTANA`` valores pesan por igual al principio)."""

    n: float = 0     # observaciones (B7: un crédito repartido cuenta su fracción)
    media: float = 0.0

    def anotar(self, x: float, peso: float = 1) -> None:
        """Un valor; con ``peso`` < 1 (B7: crédito repartido de un daño) cuenta como esa fracción de una observación."""
        self.n += peso
        self.media += peso * (x - self.media) / min(self.n, VENTANA)

    def estimar(self, previo: float, peso: float) -> float:
        w = min(self.n, VENTANA)
        return (peso * previo + w * self.media) / (peso + w) if peso + w > 0 else previo


@dataclass
class Emision:
    """Contingencia «Y aparece junto a X»: ``n`` apariciones de Y con X a la vista, ``junto`` de ellas junto a una X y
    ``esperado`` las que tocarían por azar."""

    n: int = 0
    junto: int = 0
    esperado: float = 0.0

    def contingencia(self) -> float:
        return max(0.0, min(1.0, (self.junto - self.esperado) / self.n)) if self.n else 0.0


@dataclass
class Peligros(Seccion):
    """Lo que la base aprende del peligro (paso 6): la sección «peligros» de la Memoria (D7), cuyo dueño es ``Amenaza``.
    Se construye con la escala del mundo (``Perfil.escala``, D15)."""

    dano: Dict[str, Media] = field(default_factory=dict)          # por encuentro
    dano_golpe: Dict[str, Media] = field(default_factory=dict)    # por daño atribuido, despierto
    dano_dormido: Dict[str, Media] = field(default_factory=dict)  # por daño atribuido, dormido (vulnerabilidad)
    expuestos: Dict[str, int] = field(default_factory=dict)       # latidos con una instancia de la clase a su alcance
    eventos: Dict[str, float] = field(default_factory=dict)         # daños de la clase (o de lo que emite) en esos latidos
    emision: Dict[Tuple[str, str], Emision] = field(default_factory=dict)
    recorridos: Dict[str, List[int]] = field(default_factory=dict)   # emisor -> distancias alcanzadas por lo que emite
    derribos: Dict[str, List[Tuple[FrozenSet[str], int]]] = field(default_factory=dict)   # clase -> (objetos llevados, golpes)
    # Estado de esta vida (no se hereda)
    vistos: Dict[str, Tuple[str, Pos]] = field(default_factory=dict)          # id -> (clase, posición) del latido anterior
    emitidos: Dict[str, Tuple[str, Pos]] = field(default_factory=dict)        # id -> (clase del emisor, su posición al aparecer)
    golpeando: Dict[str, Tuple[str, int, FrozenSet[str]]] = field(default_factory=dict)   # id -> (clase, golpes, objetos)
    encuentros: Dict[str, Tuple[str, float]] = field(default_factory=dict)   # id -> (clase, daño acumulado en el encuentro)
    cercanos: Dict[str, Tuple[str, Pos]] = field(default_factory=dict)       # B7: id -> (clase, posición) junto a uno, latido anterior
    atribucion: Dict[str, Any] = field(default_factory=dict)                 # B7: clase -> crédito del daño de este latido
    aqui_previo: Optional[Pos] = None
    dormido_previo: bool = False
    objetos_previos: FrozenSet[str] = frozenset()
    # Escala del mundo (D15): la da ``Perfil.escala`` al construirla; no se hereda
    dano_previo: float = DANO_PREVIO
    golpes_previo: float = GOLPES_PREVIO
    margen_lugar: int = MARGEN_LUGAR
    c_escala: float = ESCALA
    escala: InitVar[Optional[Escala]] = None

    orden_legado = 3     # D7: su parte va la última en ``Memoria.legado`` (la forma de antes)

    def __post_init__(self, escala: Optional[Escala]) -> None:
        if escala is not None:
            if escala.dano_previo != self.dano_previo:
                self.c_escala = constante_escala(escala.dano_previo)
            self.dano_previo, self.golpes_previo, self.margen_lugar = escala.dano_previo, escala.golpes_previo, escala.margen_lugar

    # --- estimaciones ---------------------------------------------------------
    def emitidas(self, x: str) -> List[str]:
        """Las clases que emite ``x``."""
        return sorted(y for (a, y), e in self.emision.items() if a == x and e.junto >= JUNTO_MINIMO and e.contingencia() >= EMISION_MINIMA)

    def alcance_emision(self, x: str) -> int:
        r = sorted(self.recorridos.get(x, []))
        return r[len(r) // 2] if r else 1

    def dano_propio(self, clase: str, peligrosa: bool) -> float:
        """Daño esperado de un contacto con ``clase``: la media aprendida con su previo, y como mínimo lo perdido en el
        contacto en curso."""
        m = self.dano.get(clase)
        previo = self.dano_previo if peligrosa else 0.0
        estimado = m.estimar(previo, PESO_PREVIO) if m is not None else previo
        en_curso = [d for c, d in self.encuentros.values() if c == clase]
        return max([estimado] + en_curso)

    def dano_por_golpe(self, clase: str, peligrosa) -> float:
        """Daño de cada golpe de ``clase`` o de lo que emite (el mayor), despierto."""
        return max([self.golpe(clase, peligrosa(clase))] + [self.golpe(y, peligrosa(y)) for y in self.emitidas(clase)])

    def golpe(self, clase: str, peligrosa: bool, dormido: bool = False) -> float:
        """Daño de un golpe de ``clase`` en la condición dada. Dormido, el previo es el daño despierto."""
        m = self.dano_golpe.get(clase)
        previo = self.dano_previo if peligrosa else 0.0
        despierto = m.estimar(previo, PESO_PREVIO) if m is not None else previo
        if not dormido:
            return despierto
        md = self.dano_dormido.get(clase)
        return md.estimar(despierto, PESO_PREVIO) if md is not None else despierto

    def perdida(self, clase: str, peligrosa: bool, dormido: bool = False) -> float:
        """Lo que un encuentro con ``clase`` puede quitar si no se evita: un golpe en la condición actual, o lo que ya ha
        quitado el encuentro en curso si es más."""
        en_curso = [d for c, d in self.encuentros.values() if c == clase]
        return max([self.golpe(clase, peligrosa, dormido)] + en_curso)

    def componentes(self, clase: str, peligrosa, dormido: bool = False) -> List[Tuple[float, int]]:
        """(pérdida, alcance) de cada forma en que ``clase`` puede hacer daño: la propia, por contacto, y la de lo que
        emite. ``peligrosa(c)`` dice si la memoria tiene la clase ``c`` por peligrosa (para el previo)."""
        comps = [(self.perdida(clase, peligrosa(clase), dormido), 1)]
        alcance = self.alcance_emision(clase)
        for y in self.emitidas(clase):
            comps.append((self.perdida(y, peligrosa(y), dormido), alcance))
        return [c for c in comps if c[0] > 0.0]

    def dano_esperado(self, clase: str, peligrosa) -> float:
        return max((d for d, _ in self.componentes(clase, peligrosa)), default=0.0)

    def alcance(self, clase: str, peligrosa) -> int:
        return max((a for _, a in self.componentes(clase, peligrosa)), default=1)

    def peligro_a(self, comps: List[Tuple[float, int]], d: int, salud: float) -> float:
        """Peligro de una cosa: g(L / salud). La distancia no entra: la proximidad la aplica quien percibe (``Supervivencia``),
        como con el rasgo que dan los mundos."""
        return max((escala(perdida / max(salud, 1.0), self.c_escala) for perdida, _ in comps), default=0.0)

    def peligro_lugar(self, comps: List[Tuple[float, int]], d: int, salud: float) -> float:
        """Peligro de un lugar a distancia ``d`` de una cosa peligrosa: g(L / salud) · max(0, 1 − d / (alcance + margen_lugar))."""
        return max((escala(perdida / max(salud, 1.0), self.c_escala) * max(0.0, 1.0 - d / (a + self.margen_lugar)) for perdida, a in comps),
                   default=0.0)

    def tasa(self, clase: str) -> Tuple[float, int]:
        """Daños por latido de exposición a ``clase`` y latidos de exposición contados."""
        n = self.expuestos.get(clase, 0)
        return (self.eventos.get(clase, 0) + PESO_TASA * TASA_PREVIA) / (n + PESO_TASA), n

    def reductores(self) -> Dict[str, float]:
        """Objetos que reducen los golpes por derribo, con su razón media (golpes con él / sin él) entre las clases en que
        hay derribos con y sin el objeto."""
        razones: Dict[str, List[float]] = {}
        objetos: Set[str] = set()
        for lista in self.derribos.values():
            for kit, _ in lista:
                objetos |= kit
        for x in sorted(objetos):
            for lista in self.derribos.values():
                con = [g for kit, g in lista if x in kit]
                sin = [g for kit, g in lista if x not in kit]
                if con and sin and sum(sin) > 0:
                    razones.setdefault(x, []).append((sum(con) / len(con)) / (sum(sin) / len(sin)))
        medias = {x: sum(r) / len(r) for x, r in razones.items()}
        return {x: r for x, r in medias.items() if r < 1.0 - MARGEN_REDUCTOR}

    def distinguibles(self) -> Set[str]:
        """Objetos que se distinguen en los derribos: ningún otro aparece exactamente en los mismos (si dos objetos siempre se
        llevan juntos, la experiencia no dice cuál de ellos reduce los golpes)."""
        derribos = [kit for c in sorted(self.derribos) for kit, _ in self.derribos[c]]
        objetos = sorted(set().union(*derribos)) if derribos else []
        patrones: Dict[Tuple[bool, ...], List[str]] = {}
        for x in objetos:
            patrones.setdefault(tuple(x in kit for kit in derribos), []).append(x)
        return {xs[0] for xs in patrones.values() if len(xs) == 1}

    def golpes(self, clase: str, objetos: Iterable[str], reductores: Optional[Dict[str, float]] = None) -> Tuple[float, int]:
        """Golpes estimados para derribar una ``clase`` llevando ``objetos``, y derribos de la clase en que se basa.
        Con derribos con los mismos reductores, su media; si no, los de la clase llevados a «sin reductores» y escalados
        por el mejor reductor llevado; sin derribos de la clase, el previo pesimista."""
        lista = self.derribos.get(clase, [])
        if not lista:
            return self.golpes_previo, 0
        red = self.reductores() if reductores is None else reductores
        clave = frozenset(objetos) & frozenset(red)
        iguales = [g for kit, g in lista if kit & frozenset(red) == clave]
        if iguales:
            return sum(iguales) / len(iguales), len(iguales)

        def factor(kit: FrozenSet[str]) -> float:
            return min((red[x] for x in kit if x in red), default=1.0)
        base = sum(g / factor(kit) for kit, g in lista) / len(lista)
        return base * factor(clave), len(lista)

    # --- aprendizaje (cada latido, desde lo percibido) ----------------------------
    def reparto(self, candidatos: Dict[str, Tuple[str, Pos]], peligrosa, dormido: bool) -> Dict[str, float]:
        """B7: el crédito de un daño entre ``candidatos`` (id -> (clase, posición)), en proporción al daño por golpe que ya
        se espera de cada clase en la condición dada (el previo de la memoria y lo aprendido). Lo que no se espera que dañe
        no recibe nada; sin nada que se espere que dañe, el reparto queda vacío (el daño no se atribuye). Por instancia."""
        pesos = {i: self.golpe(c, peligrosa(c), dormido) for i, (c, _) in sorted(candidatos.items())}
        total = sum(pesos.values())
        return {i: w / total for i, w in pesos.items() if w > 0.0} if total > 0.0 else {}

    @staticmethod
    def por_clase(reparto: Dict[str, float], candidatos: Dict[str, Tuple[str, Pos]]) -> Dict[str, Any]:
        """El reparto por instancia sumado por clase. Con una sola clase, crédito entero (1)."""
        clases: Dict[str, float] = {}
        for i, r in reparto.items():
            clases[candidatos[i][0]] = clases.get(candidatos[i][0], 0.0) + r
        return dict.fromkeys(clases, 1) if len(clases) == 1 else clases

    def aprender(self, aqui: Pos, agentes: Dict[str, Tuple[str, Pos]], visibles: Set[Pos], objetos: FrozenSet[str],
                 verbo: Optional[str], objetivo: str, causa: Optional[str], perdida: float, peligrosa, dormido: bool = False,
                 *, distancia: Distancia, contiguos: Contiguos, percibidos: Optional[Dict[str, Tuple[str, Pos]]] = None) -> None:
        """Un latido. ``agentes``: id -> (clase, posición) de lo que se mueve a la vista (no lugares); ``visibles``: las
        posiciones a la vista; ``objetos``: lo que se lleva ahora; ``verbo`` y ``objetivo``: la acción anterior; ``causa`` y
        ``perdida``: el daño que dejó (clase, si el mundo la da, y vitalidad perdida); ``dormido``: si se duerme ahora (el
        daño de la acción anterior se recibió en la condición del latido anterior). ``distancia`` y ``contiguos``: el espacio
        del cuerpo. ``percibidos``: id -> (clase, posición) de todo lo percibido con posición que no es un lugar (si no se da,
        lo que se mueve); de ahí salen los candidatos de la atribución (B7)."""
        previos = self.vistos
        todos = agentes if percibidos is None else percibidos
        cercanos = {i: v for i, v in todos.items() if distancia(aqui, v[1]) <= 1}
        self.atribucion = {}
        por_clase: Dict[str, int] = {}     # distancia mínima a cada clase en el latido anterior (cuando se actuó)
        if self.aqui_previo is not None:
            for _, (c, p) in previos.items():
                d = distancia(self.aqui_previo, p)
                por_clase[c] = min(d, por_clase.get(c, d))
        # Encuentros (contacto con una instancia) y daño atribuido por el mundo
        if self.aqui_previo is not None:
            for i, (c, p) in previos.items():
                if i not in self.encuentros and distancia(self.aqui_previo, p) <= 1 and (peligrosa(c) or c in self.dano or c in self.dano_golpe):
                    self.encuentros[i] = (c, 0.0)
        if causa:                        # el mundo da la causa (los mundos que aún la dan: B8)
            self.atribucion = {str(causa): 1}
            if perdida > 0.0:
                (self.dano_dormido if self.dormido_previo else self.dano_golpe).setdefault(str(causa), Media()).anotar(perdida)
                ref = self.aqui_previo or aqui
                candidatas = sorted((distancia(ref, p), i) for i, (c, p) in previos.items() if c == causa)
                i = candidatas[0][1] if candidatas else f"?{causa}"
                self.encuentros[i] = (str(causa), self.encuentros.get(i, (str(causa), 0.0))[1] + perdida)
        elif perdida > 0.0:              # B7: la atribuye el organismo, con lo que percibía junto a sí
            candidatos = dict(cercanos)
            candidatos.update({i: v for i, v in self.cercanos.items() if i not in todos})   # junto a uno antes y ya no está
            reparto = self.reparto(candidatos, peligrosa, self.dormido_previo)
            self.atribucion = self.por_clase(reparto, candidatos)
            golpes = self.dano_dormido if self.dormido_previo else self.dano_golpe
            for c, r in self.atribucion.items():
                golpes.setdefault(c, Media()).anotar(perdida, r)
            for i, r in reparto.items():
                c = candidatos[i][0]
                self.encuentros[i] = (c, self.encuentros.get(i, (c, 0.0))[1] + r * perdida)
        for i in [i for i in self.encuentros if i not in agentes]:
            c, total = self.encuentros.pop(i)
            self.dano.setdefault(c, Media()).anotar(total)
        # Exposición y tasa: latidos con la clase a su alcance (los del latido anterior, cuando se recibió el daño)
        if self.aqui_previo is not None:
            for c, d in por_clase.items():
                if d <= self.alcance(c, peligrosa) and self.dano_esperado(c, peligrosa) > 0.0:
                    self.expuestos[c] = self.expuestos.get(c, 0) + 1
                    emitidas = self.emitidas(c)
                    parte = min(1.0, sum(r for k, r in self.atribucion.items() if k == c or k in emitidas))
                    if parte > 0.0:
                        self.eventos[c] = self.eventos.get(c, 0) + (1 if parte >= 1.0 else parte)
        # Golpes dados a una instancia adyacente
        if verbo is not None and objetivo in previos and self.aqui_previo is not None and distancia(self.aqui_previo, previos[objetivo][1]) <= 1:
            clase, n, _ = self.golpeando.get(objetivo, (previos[objetivo][0], 0, frozenset()))
            self.golpeando[objetivo] = (clase, n + 1, self.objetos_previos)
        # Lo que desaparece: derribos y recorridos de lo emitido
        for i, (_c, p) in previos.items():
            if i in agentes:
                continue
            junto = distancia(p, aqui) <= 1 or (self.aqui_previo is not None and distancia(p, self.aqui_previo) <= 1)
            if i in self.golpeando:
                clase, n, kit = self.golpeando.pop(i)
                if junto:
                    lista = self.derribos.setdefault(clase, [])
                    lista.append((kit, n))
                    del lista[:-MAX_DERRIBOS]
            if i in self.emitidos:
                x, origen = self.emitidos.pop(i)
                r = self.recorridos.setdefault(x, [])
                r.append(distancia(origen, p) + 1)
                del r[:-MAX_RECORRIDOS]
        for i in [i for i in self.golpeando if i not in agentes]:
            del self.golpeando[i]
        # Apariciones: contingencia de emisión
        if previos:
            nuevos = [(i, c, p) for i, (c, p) in agentes.items() if i not in previos]
            antiguos: Dict[str, List[Pos]] = {}
            for i, (c, p) in agentes.items():
                if i in previos:
                    antiguos.setdefault(c, []).append(p)
            total = max(1, len(visibles))
            for i, y, p in nuevos:
                for x, posiciones in sorted(antiguos.items()):
                    if x == y:
                        continue
                    e = self.emision.setdefault((x, y), Emision())
                    e.n += 1
                    vecinas = {v for q in posiciones for v in (q, *contiguos(q))}
                    e.esperado += len(vecinas & visibles) / total
                    cerca = [q for q in posiciones if distancia(p, q) <= 1]
                    if cerca:
                        e.junto += 1
                        if i not in self.emitidos:
                            self.emitidos[i] = (x, cerca[0])
        for i in [i for i in self.emitidos if i not in agentes]:
            del self.emitidos[i]
        self.vistos = dict(agentes)
        self.cercanos = cercanos
        self.aqui_previo = aqui
        self.objetos_previos = objetos
        self.dormido_previo = dormido

    # --- volcado y herencia ---------------------------------------------------------
    def volcado(self, peligrosa) -> Dict[str, Any]:
        clases = sorted(set(self.dano) | set(self.expuestos) | set(self.derribos) | {x for x, _ in self.emision})
        red = self.reductores()
        return {
            "dano_contacto": {c: {"n": m.n, "media": round(m.media, 2), "estimado": round(self.dano_propio(c, peligrosa(c)), 2)}
                              for c, m in sorted(self.dano.items())},
            "dano_golpe": {c: {"n": m.n, "media": round(m.media, 2)} for c, m in sorted(self.dano_golpe.items())},
            "dano_dormido": {c: {"n": m.n, "media": round(m.media, 2)} for c, m in sorted(self.dano_dormido.items())},
            "alcance": {c: self.alcance(c, peligrosa) for c in clases if self.dano_esperado(c, peligrosa) > 0.0},
            "emisores": {f"{x}->{y}": {"n": e.n, "junto": e.junto, "esperado": round(e.esperado, 2), "dP": round(e.contingencia(), 3)}
                         for (x, y), e in sorted(self.emision.items()) if e.junto},
            "recorridos": {x: list(r) for x, r in sorted(self.recorridos.items())},
            "tasa": {c: round(self.tasa(c)[0], 3) for c in sorted(self.expuestos)},
            "expuestos": dict(sorted(self.expuestos.items())),
            "derribos": {c: [(sorted(k), g) for k, g in lista] for c, lista in sorted(self.derribos.items())},
            "reductores": {x: round(r, 3) for x, r in sorted(red.items())},
            "golpes_sin_objetos": {c: round(self.golpes(c, (), red)[0], 2) for c in sorted(self.derribos)},
        }

    # --- sección de la Memoria (D7) ---------------------------------------------
    def legado(self, ahora: int) -> Dict[str, Any]:
        """Su parte del legado: ``peligros``, solo si hay algo aprendido (mundos sin peligro propio)."""
        peligros = self.legado_peligros()
        return {"peligros": peligros} if peligros else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        """Toma ``peligros`` del legado (sin ``tasa``: como antes)."""
        return self.heredar_peligros(legado["peligros"]) if legado.get("peligros") else 0

    def legado_peligros(self) -> Dict[str, Any]:
        """Lo aprendido con al menos ``MINIMO_LEGADO`` observaciones."""
        out: Dict[str, Any] = {}
        dano = {c: {"n": m.n, "media": round(m.media, 4)} for c, m in self.dano.items() if m.n >= MINIMO_LEGADO}
        if dano:
            out["dano"] = dano
        golpe = {c: {"n": m.n, "media": round(m.media, 4)} for c, m in self.dano_golpe.items() if m.n >= MINIMO_LEGADO}
        if golpe:
            out["dano_golpe"] = golpe
        dormido = {c: {"n": m.n, "media": round(m.media, 4)} for c, m in self.dano_dormido.items() if m.n >= MINIMO_LEGADO}
        if dormido:
            out["dano_dormido"] = dormido
        tasa = {c: {"expuestos": n, "eventos": self.eventos.get(c, 0)} for c, n in self.expuestos.items() if n >= MINIMO_LEGADO}
        if tasa:
            out["tasa"] = tasa
        emision = [{"x": x, "y": y, "n": e.n, "junto": e.junto, "esperado": round(e.esperado, 4)}
                   for (x, y), e in self.emision.items() if e.n >= MINIMO_LEGADO]
        if emision:
            out["emision"] = emision
        recorridos = {x: list(r) for x, r in self.recorridos.items() if len(r) >= MINIMO_LEGADO}
        if recorridos:
            out["recorridos"] = recorridos
        derribos = {c: [[sorted(k), g] for k, g in lista] for c, lista in self.derribos.items() if len(lista) >= MINIMO_LEGADO}
        if derribos:
            out["derribos"] = derribos
        return out

    def heredar_peligros(self, legado: Dict[str, Any]) -> int:
        """Con la mitad de la evidencia, como el resto de lo heredado."""
        n = 0
        for c, d in legado.get("dano", {}).items():
            self.dano[str(c)] = Media(max(1, int(d["n"]) // 2), float(d["media"]))
            n += 1
        for c, d in legado.get("dano_golpe", {}).items():
            self.dano_golpe[str(c)] = Media(max(1, int(d["n"]) // 2), float(d["media"]))
            n += 1
        for c, d in legado.get("dano_dormido", {}).items():
            self.dano_dormido[str(c)] = Media(max(1, int(d["n"]) // 2), float(d["media"]))
            n += 1
        for c, d in legado.get("tasa", {}).items():
            self.expuestos[str(c)] = max(1, int(d["expuestos"]) // 2)
            self.eventos[str(c)] = int(d["eventos"]) // 2
            n += 1
        for d in legado.get("emision", []):
            self.emision[(str(d["x"]), str(d["y"]))] = Emision(max(1, int(d["n"]) // 2), int(d["junto"]) // 2, float(d["esperado"]) / 2)
            n += 1
        for x, r in legado.get("recorridos", {}).items():
            self.recorridos[str(x)] = [int(v) for v in r][-MAX_RECORRIDOS:]
            n += 1
        for c, lista in legado.get("derribos", {}).items():
            self.derribos[str(c)] = [(frozenset(str(o) for o in k), int(g)) for k, g in lista][-MAX_DERRIBOS:]
            n += 1
        return n


def estimaciones(entidades: List[Tuple[str, Dict[str, Any], Dict[str, Any]]], aqui: Pos, peligros: Peligros, salud: float,
                 peligrosa, dormido: bool = False, *, distancia: Distancia) -> List[Tuple[int, float]]:
    """El ``peligro`` de cada entidad ``(clase, rasgos, datos)`` con posición (paso 6a), como ``(índice, valor)``: las
    cosas, por su daño y alcance aprendidos a su distancia; los lugares, por lo peligroso percibido a la distancia de cada
    lugar. ``distancia``: la del cuerpo. No escribe nada."""
    fuentes: List[Tuple[Pos, List[Tuple[float, int]]]] = []
    lugares = []
    salida: List[Tuple[int, float]] = []
    cache: Dict[str, List[Tuple[float, int]]] = {}
    for i, (clase, rasgos, datos) in enumerate(entidades):
        pos = datos.get("pos")
        if not isinstance(pos, (list, tuple)) or len(pos) != 2:
            continue
        p = (int(pos[0]), int(pos[1]))
        if rasgos.get("lugar", 0.0) >= 0.5:
            lugares.append((i, p))
            continue
        comps = cache.get(clase)
        if comps is None:
            comps = cache[clase] = peligros.componentes(clase, peligrosa, dormido)
        salida.append((i, peligros.peligro_a(comps, distancia(aqui, p), salud)))
        if comps:
            fuentes.append((p, comps))
    for i, p in lugares:
        salida.append((i, max((peligros.peligro_lugar(comps, distancia(p, q), salud) for q, comps in fuentes), default=0.0)))
    return salida


def estimar(entidades: List[Any], aqui: Pos, peligros: Peligros, salud: float, peligrosa, dormido: bool = False, *,
            distancia: Distancia) -> None:
    """Escribe el rasgo ``peligro`` de cada entidad con posición (``clase``, ``rasgos``, ``datos``) con ``estimaciones``."""
    for i, v in estimaciones([(e.clase, e.rasgos, e.datos) for e in entidades], aqui, peligros, salud, peligrosa, dormido,
                             distancia=distancia):
        entidades[i].rasgos["peligro"] = v


def _pos(pieza: Pieza) -> Optional[Pos]:
    pos = pieza.carga.get("datos", {}).get("pos")
    return (int(pos[0]), int(pos[1])) if isinstance(pos, (list, tuple)) and len(pos) == 2 else None


class Amenaza(Componente):
    """Preatención (D5): aprende del latido (daño, exposición, golpes, derribos y apariciones) y después estima el
    ``peligro`` de cada entidad, que escribe al final de los rasgos de su pieza ``Exterocepcion``.

    Opcional (D3, D15): solo la monta el mundo que la registra (un mundo que da su propio ``peligro`` no la registra).
    Actúa si hay posiciones (la propia, que el cuerpo da de la ubicación, ``Contexto.espacio``, y ``datos["pos"]``) y deja
    ``ctx.extra["peligro_aprendido"]`` para las estrategias que usan lo aprendido (``Afrontar``). Distancias, contigüidad y
    posiciones a la vista, del espacio del cuerpo. Lee de las piezas: la ubicación, el cuerpo y el inventario, de la
    ``Propiocepcion``; clase, rasgos y posición de cada entidad, de su ``Exterocepcion``. Es el dueño de la sección
    «peligros» de la Memoria (D7): el único que escribe en ella. Coste lineal en lo percibido (más lo que cueste
    ``Peligros.aprender``, igual que antes)."""

    tipo = "Exterocepcion"
    preatentivo = True
    opcional = True     # D3, D15: solo la monta el mundo que la registra
    requiere_espacio = True   # C7a: estima por distancias del cuerpo

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        """D7: es el dueño de la sección «peligros», que se construye con la escala del mundo."""
        return "peligros", Peligros(escala=perfil.escala)

    def reactiva(self, ctx: Contexto) -> None:
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        espacio = ctx.espacio
        aqui = cast(Optional[Pos], espacio.posicion(yo.carga.get("ubicacion"))) if yo is not None else None
        piezas = list(ctx.onda.ev("Exterocepcion").values())
        if yo is None or aqui is None:
            return
        con_pos = [(p, q) for p in piezas if (q := _pos(p)) is not None]
        if not con_pos:
            return
        mem = ctx.memoria
        peligros = cast(Peligros, mem.seccion_propia("peligros", type(self).__name__))
        dormido = bool(ctx.soma.dormido)
        distancia = cast(Distancia, espacio.distancia)
        percibidos = {p.id: (str(p.carga.get("clase", "")), q) for p, q in con_pos if p.rasgo("lugar") < 0.5}
        if ctx.con_experiencia and mem.activa:
            agentes = {p.id: percibidos[p.id] for p, _ in con_pos if p.id in percibidos and p.rasgo("agente") >= 0.5}
            percibidas = espacio.percibidas(yo.carga.get("cuerpo"))
            visibles = percibidas if percibidas else {q for _, q in con_pos}
            inv = dict(yo.carga.get("inventario") or {})
            req = cast(Requisitos, mem.seccion("requisitos")) if mem.tiene_seccion("requisitos") else None
            objetos = frozenset(k for k, v in (req.objetos(inv) if req else inv).items() if v >= 1.0)
            previa = ctx.onda.ei("Accion").get("Accion")
            c = previa.carga if previa is not None else {}
            verbo = c.get("verbo")
            golpe = verbo.value if verbo in (Verbo.ATACAR, Verbo.COMER) and verbo is not None else None
            peligros.aprender(aqui, agentes, visibles, objetos, golpe, str(c.get("objetivo", "")),
                                  c.get("causa"), max(0.0, -float(c.get("delta", {}).get("vitalidad", 0.0))), mem.peligrosa,
                                  dormido=dormido, distancia=distancia, contiguos=espacio.contiguos, percibidos=percibidos)
            if peligros.atribucion:   # B7: a quién cree que se debe el daño que dejó la acción anterior (lo lee el Core)
                ctx.onda.notas["atribucion"] = dict(peligros.atribucion)
        # B7: a quién culparía de un daño de la acción que va a hacer (lo junto a sí ahora). Es la causa de muerte del Core
        # si esa acción acaba con la vida: el latido siguiente, que la atribuiría, no llega.
        junto = {i: v for i, v in percibidos.items() if distancia(aqui, v[1]) <= 1}
        sospecha = Peligros.por_clase(peligros.reparto(junto, mem.peligrosa, dormido), junto)
        if sospecha:
            ctx.onda.notas["sospecha"] = sospecha
        entidades =[(str(p.carga.get("clase", "")), p.carga.get("rasgos", {}), p.carga.get("datos", {})) for p in piezas]
        for i, v in estimaciones(entidades, aqui, peligros, ctx.soma.vitalidad, mem.peligrosa, dormido=dormido, distancia=distancia):
            p = piezas[i]
            self.modificar(ctx, p, carga={"rasgos": {**p.carga["rasgos"], "peligro": v}})
        ctx.extra["peligro_aprendido"] = True
