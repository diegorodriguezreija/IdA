"""Contrato entre el framework y un mundo.

Un mundo traduce su realidad al vocabulario común (``ida.nucleo.vocabulario``):
- en cada latido entrega una ``Observacion`` con entidades que llevan ``rasgos`` con significado;
- ejecuta los verbos que declara y devuelve un ``Efecto``; o, si declara primitivas (``primitivas()``), ejecuta las que
  le pide el Core (traducidas por el Motor de su cuerpo) y devuelve el ``Efecto`` en bruto.

El framework no sabe nada más del mundo. Si un mundo necesita razonamiento propio, lo aporta
a través de su registro (``registro()``), declarado como tal.
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Any, Collection, Dict, Hashable, List, Optional, Set, Tuple

from ida.nucleo.vocabulario import RASGOS, Verbo

if TYPE_CHECKING:
    from ida.nucleo.arquitectura import Componente, Contexto
    from ida.nucleo.pieza import Pieza


@dataclass
class Alta:
    añade: List[Any] = field(default_factory=list)        # en el orden declarado
    sustituye: Dict[str, Any] = field(default_factory=dict) # nombre de CLASE del general -> sustituto


class Terreno:
    """Lo que el cuerpo sabe del sitio en este latido para quien planea (D29). Las posiciones son del cuerpo: quien las recibe
    solo las compara y las devuelve. ``cosas``, ``cerrada``, ``pisable`` y ``datos`` son una foto y siguen valiendo en el latido
    siguiente; lo demás solo vale en el suyo."""

    aqui: Any = None
    cosas: Dict[Any, Tuple[str, bool]] = {}          # posición -> (clase, si es agente) de lo percibido o recordado en esta vida
    actos: List[Tuple[str, Verbo]] = []              # lo que el cuerpo sabe hacer sobre una cosa contigua

    def cerrada(self, p: Any) -> bool:
        """Si el cuerpo no puede pasar por ``p``."""
        return True

    def pisable(self, p: Any) -> bool:
        """Si un camino puede pasar por ``p``: no está cerrada, no es peligrosa y no hay un agente."""
        return False

    def peligrosa(self, p: Any) -> bool:
        """Si en ``p`` hay algo inmóvil que los caminos evitan por el daño que hace."""
        return False

    def datos(self, p: Any) -> Dict[str, Any]:
        """Los datos con los que se comparan dos cosas (p. ej. una marca a la vista), de lo último visto en ``p``."""
        return {}

    def sitio(self, objetivo: str) -> Any:
        """La posición a la que iba una acción con ese ``objetivo``, o None."""
        return None

    def pasos(self, p: Any) -> Optional[int]:
        """Pasos hasta ponerse junto a ``p``, o None si no hay camino conocido."""
        return None

    def hacia(self, p: Any) -> str:
        """El objetivo para dar el primer paso hacia ``p``."""
        return ""

    def sobre(self, p: Any) -> str:
        """El objetivo para actuar sobre la cosa que hay en ``p``."""
        return ""

    def queda_por_ver(self) -> bool:
        """Si se puede llegar a un sitio desde el que ver algo nunca visto."""
        return False

    def esconde(self, p: Any) -> bool:
        """Si junto a ``p`` hay sitio al que no se llega."""
        return False

    def estorbo(self, metas: Collection[Any], abribles: Collection[str]) -> Optional[Tuple[str, Any]]:
        """Lo primero que corta el mejor camino hacia una de ``metas``: («cosa», posición) de una clase de ``abribles``,
        («sin ver», posición), o None si nada lo corta o no hay camino."""
        return None


class Cuerpo:
    """Familia de cuerpos (D10): lo que comparten los mundos con el mismo tipo de cuerpo (p. ej. una cuadrícula 2D con
    orientación). La implementa ``ida/cuerpos/<familia>`` y la registra el mundo (``Registro.cuerpo``): el Core recibe
    el objeto y nunca importa ``ida/cuerpos`` (D2).

    ``componentes()``: destino -> Componentes, en orden. Destinos válidos: los del registro y ``CORE.Actuar``. El Core
    los monta antes que los del mundo, con las reglas de ``añade``, y les pone ``de_cuerpo = nombre`` y la fase de
    plasticidad «cuerpo» (D6).

    **Espacio (D10, C1).** El cuerpo dice cómo es el espacio; el código general se lo pregunta (``Contexto.espacio``)
    y nunca interpreta identificadores ni calcula distancias por su cuenta:
    - ``posicion(ubicacion)``: la posición del individuo para el identificador de ubicación que da el mundo, o None;
    - ``distancia(a, b)``: entre dos posiciones (las del cuerpo o las ``datos["pos"]`` del mundo), o None;
    - ``relacion(a, b)``: posición relativa de ``b`` vista desde ``a``, un valor opaco que solo el cuerpo interpreta;
    - ``junto``: la relación de lo que está al alcance sin posiciones;
    - ``magnitud(relacion)``: cuán lejos está una relación (``junto`` tiene magnitud 1);
    - ``orden(relacion)``: clave para elegir entre relaciones (a igual magnitud, la que prefiera el cuerpo);
    - ``contiguos(p)``: las posiciones contiguas a ``p``;
    - ``percibidas(postura)``: las posiciones que el cuerpo percibe, de la ``cuerpo`` de la ``Propiocepcion``, o None;
    - ``radio_prueba``: hasta qué magnitud se prueba una acción con requisito de cercanía antes de acercarse.

    Por defecto, un cuerpo **sin espacio métrico**: sin posiciones ni distancias, lo que está al alcance es ``junto``
    y solo cuenta lo contiguo. Es la vía de los mundos que no dan posiciones."""

    nombre: str = ""
    junto: Hashable = "junto"
    radio_prueba: int = 1
    con_espacio: bool = False   # C7a: si da posiciones y distancias (lo exigen los Componentes con ``requiere_espacio``)

    def posicion(self, ubicacion: Any) -> Optional[Hashable]:
        return None

    def distancia(self, a: Any, b: Any) -> Optional[float]:
        return None

    def relacion(self, a: Any, b: Any) -> Optional[Hashable]:
        return None

    def magnitud(self, relacion: Hashable) -> int:
        return 1

    def orden(self, relacion: Hashable) -> Tuple[Any, ...]:
        return (self.magnitud(relacion),)

    def contiguos(self, p: Any) -> List[Any]:
        return []

    def percibidas(self, postura: Optional[Dict[str, Any]]) -> Optional[Set[Any]]:
        return None

    def ubicacion_de(self, entidad: Any, ubicacion: str) -> Optional[str]:
        """Paso 4 (B1, memoria de lo visto): la ubicación, en los identificadores de ubicación del mundo, donde está una
        entidad percibida (una pieza ``Exterocepcion``), sabiendo la propia (``ubicacion``); None si el cuerpo no lo sabe.
        Por defecto None: sin espacio, solo se anota dónde está lo que está al alcance."""
        return None

    def componentes(self) -> Dict[str, List["Componente"]]:
        return {}

    def repertorio(self) -> Optional["Componente"]:
        """D23: con el núcleo v2 (``Perfil.nucleo``), el Componente del cuerpo que ofrece en cada latido todos los actos
        posibles (una pieza ``Repertorio``, exenta, en ``CORE.Sentir``), o None si el cuerpo no lo tiene. Con el núcleo
        actual no se monta."""
        return None

    def seccion_memoria(self, perfil: "Perfil") -> Optional[Tuple[str, Any]]:
        """Memoria (D7): la sección de la que el cuerpo es dueño, como (nombre, sección), o None."""
        return None

    def motor(self) -> Optional["Motor"]:
        """Capa motora del cuerpo (D9), o None: sin ella, el Core ejecuta verbos. Expone la cuenta de primitivas
        ejecutadas (``Motor.ejecutadas``, copia eferente)."""
        return None

    def ir_por_el_mapa(
        self, ctx: "Contexto", clase: str, confianza: float = 0.5, excluir: frozenset = frozenset()
    ) -> Optional[Any]:
        """Búsqueda de material en el mapa de la memoria si el cuerpo ofrece esa navegación (D16): (posición del lugar
        siguiente, pasos, destino) o None. El destino es un identificador del cuerpo para lo recordado."""
        return None

    def ir_a_la_frontera(self, ctx: "Contexto") -> Optional[str]:
        """Paso 4 (B2, exploración hacia la frontera), si el cuerpo la ofrece: el id del lugar a la vista que inicia la ruta
        hacia el lugar conocido más cercano que linda con lo no visto, o None. Por defecto None: se explora como antes."""
        return None

    # --- D24 (encargo 88): volver a lo visto y formas de buscar, si el cuerpo tiene un mapa ---
    def ir_a_lo_visto(self, ctx: "Contexto", clases: Collection[str], borde: bool = False, pasos: Optional[int] = None, entrar: bool = False) -> Any:
        """(id del lugar a la vista que inicia la ruta, clase) al sitio visto más cercano de una de ``clases``, o None. Solo cuentan,
        con ``borde``, los que lindan con lo no visto; con ``pasos``, los que están a esos o menos; con ``entrar`` (D27), los que se pisan sin peligro."""
        return None

    def lo_visto_mas_cerca(self, ctx: "Contexto", clases: Collection[str]) -> Optional[Tuple[Any, str]]:
        """(posición, clase) del sitio visto de una de ``clases`` a menos distancia, haya o no camino conocido, o None."""
        return None

    def seguir_rumbo(self, ctx: "Contexto", estado: Optional[Dict[str, Any]], lugares: List[Any]) -> Optional[Dict[str, Any]]:
        """Avanzar manteniendo un rumbo y rodeando lo que estorba, solo por ``lugares`` (piezas). ``estado`` es el que
        devolvió en el latido anterior (None o ``{"usados": [...]}`` al empezar); el nuevo lleva en ``lugar`` el id del paso
        siguiente. None si no hay por dónde. El estado es del cuerpo: quien llama solo lo guarda y lee ``lugar`` y ``usados``."""
        return None

    def entorno_visto(self, ctx: "Contexto", radio: int) -> Dict[Any, str]:
        """Posición -> clase de lo visto a ``radio`` o menos del cuerpo (en cada eje), o vacío si el cuerpo no tiene mapa."""
        return {}

    def terreno(self, ctx: "Contexto") -> Optional[Terreno]:
        """D29: la foto del sitio para planear, o None si el cuerpo no la da. Solo la pide ``Prevision``."""
        return None

    def paso_que_persiste(self, ctx: "Contexto") -> Optional[str]:
        """Fase 2, paso 0c (persistencia de la elección): el id del lugar elegido en el latido anterior que el cuerpo pide
        mantener mientras siga siendo un mejor paso, o None. ``lugares`` lo pone el primero, así que gana los empates y
        pierde en cuanto otro lugar lo supera. Por defecto None: el desempate es el orden de la percepción."""
        return None


SIN_ESPACIO = Cuerpo()   # el espacio de un mundo sin cuerpo registrado (``Contexto.espacio``)


class Motor:
    """Capa motora de un cuerpo (D9): una biblioteca, no un Componente. Traduce la intención decidida (la pieza
    ``decision`` del Tribunal) a las primitivas del mundo leyendo piezas, y juzga su éxito comparando lo pretendido con
    lo medido en bruto (``Efecto.medidas``). Lleva la cuenta de las primitivas ejecutadas (copia eferente)."""

    def __init__(self) -> None:
        self.ejecutadas: Dict[str, int] = {}
        # D23: las primitivas que el mundo declara (``Mundo.primitivas()``), copia que deja el montaje al nacer. Con ellas
        # el cuerpo sabe qué actos tiene (``Repertorio``, núcleo v2). None hasta montarse.
        self.disponibles: Optional[List[str]] = None

    def primitivas(self, intencion: "Pieza", ctx: "Contexto", disponibles: List[str]) -> List[str]:
        """Las primitivas para la intención, o [] si no se cumple su precondición (no se toca el mundo)."""
        return []

    def juzgar(self, intencion: "Pieza", primitivas: List[str], efecto: "Efecto") -> bool:
        """Si la intención tuvo éxito, con lo medido en bruto."""
        return bool(primitivas)

    def juicio(self, intencion: "Pieza", primitivas: List[str], efecto: "Efecto") -> Optional[str]:
        """Fase 1, paso 1: el juicio del efecto de un acto sobre una cosa (uno de ``JUICIOS``), con lo medido en bruto.
        Por defecto, None: el cuerpo no lo juzga y se aprende con ``exito``, como siempre."""
        return None

    def actua_sobre_cosa(self, verbo: "Verbo") -> bool:
        """G3-b: si el cuerpo tiene un acto propio para hacer ``verbo`` sobre una cosa vecina. Es el repertorio con el que
        se explora manipulando (lo que una cosa permite hacer depende del cuerpo; Gibson, 1979). Por defecto, sí."""
        return True

    def contar(self, primitivas: List[str]) -> None:
        for p in primitivas:
            self.ejecutadas[p] = self.ejecutadas.get(p, 0) + 1


@dataclass
class Registro:
    componentes: Dict[str, Alta] = field(default_factory=dict)  # destino -> Alta
    estrategias: Dict[str, Alta] = field(default_factory=dict)  # "S1" | "S2" | "S3" -> Alta
    cuerpo: Optional[Cuerpo] = None                              # familia de cuerpos (D10), o ninguna
    opcionales: List[str] = field(default_factory=list)         # nombres de CLASE de los generales opcionales que monta (D3)


@dataclass
class Entidad:
    """Algo que el individuo percibe. ``id`` estable entre latidos; ``clase`` es la etiqueta del mundo."""

    id: str
    clase: str
    rasgos: Dict[str, float]
    datos: Dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        desconocidos = set(self.rasgos) - set(RASGOS)
        if desconocidos:
            raise ValueError(f"Rasgos desconocidos en {self.id}: {sorted(desconocidos)}")
        self.rasgos = {k: float(max(0.0, min(1.0, v))) for k, v in self.rasgos.items()}


@dataclass
class Observacion:
    """Lo que el mundo entrega en un latido."""

    ubicacion: str                                   # dónde está el individuo
    entidades: List[Entidad]                         # incluye los lugares (rasgo ``lugar``)
    vitales: Optional[Dict[str, float]] = None       # constantes propias del mundo (0-100), si las tiene
    inventario: Optional[Dict[str, float]] = None    # lo que lleva encima, si el mundo lo tiene (propiocepción)
    cuerpo: Optional[Dict[str, Any]] = None           # postura u orientación, si el mundo la tiene (propiocepción)
    ambiente: Optional[Dict[str, float]] = None       # condiciones del entorno, p. ej. la luz (sensor Ambiente)
    dormido: Optional[bool] = None                   # si el mundo decide cuándo se duerme y se despierta
    mensaje: str = ""                                # texto libre para la consola


@dataclass
class Efecto:
    """Consecuencia de ejecutar un verbo."""

    exito: bool = True
    delta: Dict[str, float] = field(default_factory=dict)  # cambios en el soma: alimentacion, vitalidad, energia...
    causa: Optional[str] = None      # clase de la entidad que causó un daño, si el mundo lo sabe
    obtenido: Optional[str] = None   # clase de lo obtenido (comido, recogido, fabricado)
    muerte: bool = False
    mensaje: str = ""
    medidas: Dict[str, Any] = field(default_factory=dict)  # lo medido en bruto para juzgar el éxito (p. ej. inventario antes y después)
    # Fase 1, paso 1 (el juicio del efecto). ``juicio``: lo que el cuerpo juzga de un acto sobre una cosa, uno de
    # ``JUICIOS``. ``sin_evidencia``: por qué el efecto que predice la relación no se podía observar aunque el acto se
    # ejecutara (p. ej. «saciado»). None en los dos (el valor por defecto): el cuerpo no lo juzga (los mundos sin Motor)
    # y se aprende con ``exito``, como siempre.
    juicio: Optional[str] = None
    sin_evidencia: Optional[str] = None


# El juicio del efecto (fase 1, paso 1): los tres resultados de un acto sobre una cosa.
NO_EJECUTADA = "no_ejecutada"   # sin primitivas, o no llegó a actuar sobre la cosa: no es evidencia sobre ella
SIN_EFECTO = "sin_efecto"       # la primitiva del verbo actuó sobre la cosa y no cambió nada observable
CON_EFECTO = "con_efecto"       # hubo un cambio observable (necesidades, inventario o la cosa)
JUICIOS = (NO_EJECUTADA, SIN_EFECTO, CON_EFECTO)


@dataclass(frozen=True)
class Necesidad:
    """Una necesidad del cuerpo que el mundo declara a partir de sus constantes vitales (0-100).

    De cada necesidad sale un impulso de S1 (decisión 1 del autor sobre C0). Su déficit, en [0, 1],
    es la intensidad cruda del impulso: 0 desde el nivel de ``confort``, 1 con la constante a 0.
    Con varias constantes, cuenta la más baja. ``rasgo`` es el rasgo del vocabulario común que la
    satisface (p. ej. ``nutritivo``), si lo hay: así las estrategias genéricas saben a qué sirven.
    """

    nombre: str
    constantes: Tuple[str, ...]
    confort: float = 100.0
    rasgo: Optional[str] = None

    def deficit(self, valores: Dict[str, float]) -> Optional[float]:
        presentes = [valores[c] for c in self.constantes if c in valores]
        if not presentes or self.confort <= 0:
            return None
        return float(max(0.0, min(1.0, (self.confort - min(presentes)) / self.confort)))


# Las del metabolismo interno de ``Soma`` (mundos que no marcan sus constantes).
NECESIDADES_BASE: Tuple[Necesidad, ...] = (
    Necesidad("hambre", ("alimentacion",), 95.0, "nutritivo"),
    Necesidad("cansancio", ("energia", "descanso"), 60.0),
    Necesidad("salud", ("vitalidad",), 100.0),
)


@dataclass(frozen=True)
class MecanismosMemoria:
    """Interruptores de los mecanismos de memoria del bloque E (decisiones 19 a 22) y de los del bloque F. Todos apagados:
    IdA se comporta como ``base-v2.0``. Cada uno se activa por separado. (El paso 3, «proteger X», está siempre activo.)"""

    buffer: bool = False          # E1: búfer diurno de tamaño fijo y episodio del día
    consolidacion: bool = False   # E2: al dormir (o al final de la vida), del búfer al grafo semántico
    conceptos: bool = False       # E3: prototipo de cada clase a partir de sus instancias
    reduccion: bool = False       # E4: reducción nocturna proporcional y poda (sustituye al olvido de hipótesis)
    evocacion: bool = False       # E5: recuperación evocada y reconsolidación
    repaso: bool = False          # E6: repaso en calma de lo reciente
    tasa_herencia: float = 1.0    # E7: fracción de lo aprendido que se hereda (1 = como base-v2.0)
    expectativa: bool = False     # F1: expectativas de S1 y S2 sobre el latido siguiente, contrastadas por el Core
    plan: bool = False            # F2: estrategias como cadena de pasos (Plan)


# Mecanismos de los bloques E y F (docs/MEDICIONES_E.md, docs/MEDICIONES_F.md, docs/VEREDICTO_E_F.md).
# Ningún mundo los declara: no mejoraron ninguno. Se activarán por mundo solo donde se demuestre su valor.
MEMORIA_E = MecanismosMemoria(buffer=True, consolidacion=True, conceptos=True, reduccion=True, evocacion=True, repaso=True)
# E + Expectativa (F1) y Plan (F2).
MEMORIA_EF = MecanismosMemoria(buffer=True, consolidacion=True, conceptos=True, reduccion=True, evocacion=True, repaso=True,
                               expectativa=True, plan=True)


@dataclass(frozen=True)
class Escala:
    """La escala declarada del mundo (D15): las constantes de escala que usan los Componentes y estrategias generales,
    en las unidades del mundo y de su cuerpo. Por defecto, los valores de antes de A6a; el mundo que los usa los fija en
    su ``Perfil``. Lo que no depende de la escala (proporciones internas, pesos de previos, ventanas) se queda en su
    Componente."""

    dano_previo: float = 100.0 * 2.0 / 9.0   # Amenaza: daño de un golpe de lo peligroso sin datos, en vitalidad (0-100)
    golpes_previo: float = 10.0              # Amenaza: golpes para derribar algo sin datos (pesimista)
    margen_lugar: int = 3                    # Amenaza: margen, en distancia del cuerpo, más allá del alcance a la que se anula el peligro de un lugar
    reserva: float = 100.0 * 3.0 / 9.0       # Afrontar: vitalidad que una lucha debe dejar intacta
    coste_sin_sitio: float = 45.0            # Impulso (alostasis): horizonte del cobijo sin ningún sitio, en pasos
    coste_recordado: float = 15.0            # S3: coste estimado de ir a una casilla recordada (en pasos)
    coste_por_proximidad: float = 10.0       # S3: escala del coste por proximidad (en pasos)
    coste_sin_productor: float = 30.0        # S3: coste de reponer algo sin acción conocida (2 * coste_recordado)
    alcance_gradiente: float = 16.0          # Valoracion (B12): distancia del cuerpo a la que se apaga el gradiente hacia lo nutritivo a la vista
    # Repertorio general (encargo 80, núcleo v2): proximidad desde la que un agente puede dañar al cuerpo al acabar el
    # paso, contando un paso del cuerpo y otro del agente. Es un dato físico del mundo; sin declararlo, 1 (contiguo)
    proximidad_agente: float = 1.0


@dataclass
class Perfil:
    """Las pocas perillas de un mundo. Cada una tiene un efecto visible al ejecutar."""

    tiempo_real: bool = False         # True: el mundo avanza aunque IdA no haya terminado (marcapasos)
    frecuencia_ms: float = 100.0      # plazo base del latido (guillotina)
    amplitud: int = 100               # presupuesto base de atención por latido
    memoria: str = "completa"         # "apagada" | "ligera" | "completa"
    duerme: bool = True               # hay sueño (y consolidación) dentro de la vida
    hogar: bool = False               # usa el componente de hogar seguro
    peso_experiencia: float = 0.15    # cuánto sesga la experiencia las puntuaciones del Tribunal
    vitales_propios: bool = False     # el mundo marca las constantes del cuerpo (no el metabolismo interno)
    umbral_apertura_episodio: float = 0.65
    latidos_por_episodio: int = 6
    corto_plazo: int = 8              # N ondas en la memoria a corto plazo (D13)
    necesidades: Tuple[Necesidad, ...] = NECESIDADES_BASE   # de cada una sale un impulso de S1
    intenciones: Tuple[str, ...] = ()         # intenciones deliberadas propias del mundo (S3), además de «saber»
    mecanismos: MecanismosMemoria = MecanismosMemoria()   # memoria del bloque E (interruptores)
    # Estrategias y reflejo (bloque C, decisiones 4, 6 y 16)
    umbral_reflejo: float = 0.4               # salto del peligro entre latidos que dispara el reflejo
    duracion_reflejo: int = 3                 # latidos fijos que dura el reflejo
    gracia_estrategia: int = 10               # latidos antes de que una estrategia pueda agotarse
    ritmo_esperado_estrategia: float = 0.02   # progreso por latido esperado al nacer; después lo aprende la dopamina tónica
    enfriamiento_estrategia: int = 10         # latidos sin volver a elegir una estrategia agotada
    # Rasgos valorados ("peligro", "nutritivo", "recurso", "novedad") entregados hechos por el mundo (D4)
    rasgos_declarados: Tuple[str, ...] = ()
    escala: Escala = Escala()   # la escala declarada del mundo (D15)
    # La aliestesia (paso 0b) ya no es una perilla: la tiene el mundo que registra ``Apetencia`` (D3, D15).
    # D23: el núcleo, «actual» (por defecto) o «v2», y las piezas del v2 que se apagan para medir qué aporta cada una
    # (``ABLACIONES_V2``). Ningún mundo cambia de núcleo hasta que el nuevo iguale ahí al actual.
    nucleo: str = "actual"
    nucleo_sin: Tuple[str, ...] = ()
    # D24 (encargo 88): cuatro mejoras del núcleo actual, cada una con su interruptor. Apagadas, la conducta de siempre.
    volver_a_lo_visto: bool = False           # RecordarComida: a lo visto más cercano que satisface la necesidad, por el mapa local
    buscar_siempre: bool = False              # la búsqueda por necesidad propone en cada latido, sin sorteo
    no_acostarse_con_necesidad: bool = False  # Refugiarse: no se acuesta con otra necesidad de más déficit que el cansancio
    formas_de_buscar: bool = False            # S2: BuscarFrontera, BuscarRecto y BuscarPista en vez de Explorar por necesidad
    # D25 (encargo 90): S3 prueba cadenas de actos cuando no hay nada sabido que hacer (``Hipotesis``), y monta el
    # ``Repertorio`` del cuerpo y ``ValorActos`` en el núcleo actual. Apagado, la conducta de siempre.
    probar_hipotesis: bool = False
    # D26 (encargo 93). ``dormir_a_salvo``: ``Supervivencia`` recuerda el último susto y ``Refugiarse`` se acuesta antes si
    # está a salvo, se aparta de aquel sitio antes de dormir y, tras un susto reciente, no duerme (tampoco por el sueño
    # ineludible del Core). ``cansancio_de_descanso``: el cansancio y el sueño ineludible del soma salen solo del descanso, no
    # del mínimo entre energía y descanso. Apagados, la conducta de siempre.
    dormir_a_salvo: bool = False
    cansancio_de_descanso: bool = False
    # D27 (encargo 99): ``Supervivencia`` cuenta en qué clases de suelo está lo peligroso (sección «riesgo») y ``Huir`` y
    # ``Refugiarse`` van hacia el suelo con mucho menos riesgo que conozcan cerca. Apagado, la conducta de siempre.
    riesgo_del_sitio: bool = False
    # D28 (encargo 101): hay clases que sacian por estar encima, no por actuar sobre ellas. La memoria lo sabe por el manual
    # (``"modo": "estando"``) o lo aprende quieta, y ``Alimentarse`` va a ponerse encima y espera. Apagado, la conducta de siempre.
    saciarse_estando: bool = False
    # D29 (encargo 103): S3 aprende qué provoca cada acto, encadena hacia atrás desde lo que necesita y, sin plan, prueba lo que
    # no sabe (``Prevision``). Exige ``probar_hipotesis``. Apagado, la conducta de siempre.
    proactiva_s3: bool = False


NUCLEOS = ("actual", "v2")   # D23
# D23: lo que apaga ``Perfil.nucleo_sin``: «aprender» (los pesos no cambian), «valores» (no se heredan los pesos), «s1»,
# «s2» y «s3» (su valoración vale 0), «plan» (sin efecto por ahora) y «peligro» (encargo 70: S1 no aprende ni hereda el
# daño por clase, que entonces no cambia ni el valor ni el camino). Encargo 76: «familiaridad» (F, no se heredan las veces
# de la novedad), «trazas» (W, no se cortan las trazas) y «defensa» (B, sin la defensa innata de S1). «aprender» apaga
# también F y W, que son experiencia, y no apaga B, que es innata, ni el aprendizaje del peligro, que tiene «peligro».
# Encargo 80, solo en el repertorio general: «relaciones» (MOVER sin relación, con destino al azar) y «rastro» (sin
# sube/baja). Son innatas: «aprender» no las apaga. Encargo 84: «ineludible» (el Tribunal v2 no obedece al sueño
# ineludible del Core); es innata, «aprender» no la apaga.
ABLACIONES_V2 = ("aprender", "valores", "s1", "s2", "s3", "plan", "peligro", "familiaridad", "trazas", "defensa",
                 "relaciones", "rastro", "ineludible")


class Mundo(ABC):
    nombre: str = "mundo"
    perfil: Perfil = Perfil()

    @abstractmethod
    def reiniciar(self, semilla: Optional[int]) -> None:
        """Prepara un episodio nuevo (una vida)."""

    @abstractmethod
    def observar(self) -> Observacion:
        """Lo que se percibe ahora."""

    def ejecutar(self, verbo: Verbo, objetivo: str, datos: Dict[str, Any]) -> Efecto:
        """Materializa una Ejecución en el mundo (mundos sin primitivas: sus verbos son sus primitivas)."""
        raise NotImplementedError(f"El mundo {self.nombre!r} no ejecuta verbos: ejecuta primitivas")

    def primitivas(self) -> Optional[List[str]]:
        """Acciones elementales del mundo (D9), o None si el mundo ejecuta verbos. Con primitivas, el Motor del cuerpo
        traduce cada intención y el Core llama a ``ejecutar_primitivas``."""
        return None

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        """Ejecuta la secuencia y devuelve el efecto en bruto (``exito`` True: el éxito lo juzga el Motor del cuerpo, con
        ``Efecto.medidas``). El mundo solo recibe primitivas: la intención es del organismo."""
        raise NotImplementedError(f"El mundo {self.nombre!r} no ejecuta primitivas")

    @abstractmethod
    def verbos(self) -> Set[Verbo]:
        """Verbos que este mundo sabe ejecutar."""

    def terminado(self) -> bool:
        """El mundo ha terminado la vida (fin de partida, límite propio...)."""
        return False

    def registro(self) -> Registro:
        """Registro declarado de Componentes, estrategias y cuerpo del mundo (decisión D3)."""
        return Registro()

    def manual(self) -> Dict[str, Any]:
        """Hechos declarados del mundo (instrucciones), con su fuente. Por defecto, ninguno.

        Formato: ``{"hechos": [...], "inventario": [...]}``. Cada hecho es una ``proposicion`` (sujeto,
        relación, veredicto), un ``requisito`` (verbo, objetivo, requiere_inventario, requiere_cerca y,
        si se sabe, efecto) o una ``nota`` (no se carga). ``inventario``, opcional, son las claves del
        inventario percibido que cuentan como objetos. Entra en la memoria al nacer, antes de heredar.
        Una proposición NUTRITIVO con ``necesidad`` puede llevar ``"modo": "estando"`` (D28): sacia por estar encima."""
        return {}

    def puntuacion(self) -> Dict[str, Any]:
        """Resultado del mundo para el resumen de la vida (puntos, logros, resultado...)."""
        return {}

    def vista(self) -> str:
        """Representación de texto del mundo para la consola y la telemetría."""
        return ""

    def escena(self) -> Optional[Dict[str, Any]]:
        """Descripción estructurada de lo que se ve, para que la interfaz la dibuje (O6), o None: entonces la interfaz
        enseña ``vista()``. El esquema v1 (tipos, campos y coordenadas) está en ``docs/DISENO_OBSERVABILIDAD.md``,
        sección 6, y su validador en la telemetría. Solo lee: no cambia el estado del mundo ni el del azar (O3)."""
        return None

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        """Opciones que el mundo declara (O8): una declaración por opción, con ``nombre``, ``tipo`` y su ``defecto``,
        su rango o sus valores y ``etiqueta`` y ``ayuda`` en es y en. El formato y su validación están fuera del núcleo
        (``ida/mundos/opciones.py``). Es de clase: se lee sin crear el mundo ni cargar sus dependencias. Por defecto,
        ninguna."""
        return []

    def cerrar(self) -> None:
        """Libera recursos (navegador, conexiones...)."""
