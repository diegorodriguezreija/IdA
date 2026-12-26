"""MiniGrid (Farama Foundation; minigrid 3.3.0 con gymnasium 1.4.0): mundos de cuadrícula con un cuerpo orientado.

Diseño: ``docs/DISENO_MINIGRID.md`` (aprobado por el autor el 1/12/2026), secciones 4 a 6. Esto es G1: adaptador,
manual y navegación.

Traducción al vocabulario común:

- **Exterocepción (B5, B12).** Cada casilla visible de ``obs["image"]`` (la vista frontal de 7×7, sin lo que tapan las
  paredes: lo que MiniGrid marca como ``unseen`` no se ve) con un objeto es una entidad con su clase («pared», «puerta»,
  «llave», «bola», «caja», «meta», «lava»...), su posición (``datos["pos"]``), su posición relativa al cuerpo
  (``datos["rel"]`` = casillas hacia delante y hacia la derecha), su color (``datos["color"]``) y, en las puertas, su
  estado (``datos["estado"]``: abierta, cerrada o con llave). El color y el estado van en ``datos`` porque los rasgos
  son un vocabulario cerrado de valores en [0, 1] (``ida/nucleo/vocabulario.py``). **G3-c:** la puerta cerrada con
  llave se ve distinta (MiniGrid la entrega con su propio estado, ``STATE`` 2) y es otra clase percibida,
  «puerta_con_llave», como «planta» y «planta_madura» en Crafter (B12); la abierta y la cerrada siguen siendo «puerta».
  Al abrirla con la llave pasa a verse como «puerta». Rasgos en bruto: ``proximidad``
  y ``agente``. **Agente (fase 1, bloque 1, iteración 2, 3c-a):** 1 para lo que MiniGrid da como agente y para lo que se
  ha visto cambiar de sitio entre dos observaciones sin que el cuerpo lo llevara (la misma cosa, seguida de una
  observación a la siguiente: lo que se mueve por sí mismo, como las bolas de Dynamic-Obstacles). Es percepción del
  movimiento, no una valoración: lo mismo para cualquier cosa que se mueva sola, se vea después donde se vea.
  Una casilla vacía (``empty`` en MiniGrid) no es una cosa: va en ``cuerpo["casillas"]`` (como la hierba de Crafter)
  y, si es contigua, como lugar. El mundo no ordena por valor, no recorta y no valora: el orden es neutro
  (por distancia y posición) y la valoración es del organismo (``Valoracion``, con lo que cree la memoria).
- **Lugares.** Las casillas contiguas a la vista (delante, izquierda y derecha; la de detrás no se ve) en las que el
  cuerpo puede entrar según las reglas de MiniGrid (``can_overlap``: vacía, baldosa, meta, lava o puerta abierta), con
  ``lugar`` y ``proximidad``. Y las contiguas que el cuerpo nunca ha visto (``Odometria.por_ver``, percepción activa,
  G3), o que ha dejado fuera de la vista y no recuerda como pared ni como obstáculo (G3-b: una casilla vista por última vez
  ocupada por algo que no se puede coger, como una puerta cerrada), con ``datos["por_ver"]``: ir a una es girarse a
  mirarla.
- **Propiocepción.** El rumbo (``cuerpo["orientacion"]``, de ``obs["direction"]``), lo que lleva en la mano
  (``inventario``), lo que tiene delante (``cuerpo["delante"]``), la clase de cada casilla a la vista
  (``cuerpo["casillas"]``) y si el último avance tuvo éxito (``cuerpo["avance"]``: True, False o None si no avanzó).
- **Motivación (decisión 3 del autor).** El mundo declara una necesidad, «hambre» (constante ``alimentacion``), que baja
  con cada paso y llega a cero cuando se agotaría el tiempo del episodio (``max_steps``); llegar a la meta la sacia. El
  manual declara la meta NUTRITIVO. La recompensa numérica de MiniGrid no entra en el organismo: es diagnóstico. La
  lava mata (``Efecto.muerte``).
- **Acción.** El mundo ejecuta primitivas (las acciones de MiniGrid, D9). La traducción de cada verbo la hace el Motor
  del cuerpo cuadrícula con locomoción por giro (``ida/cuerpos/cuadricula/motor.py``): este mundo solo declara los
  nombres de sus primitivas al registrar el cuerpo. Llegar a la meta es avanzar sobre ella: es la primitiva de COMER.
- **Diagnóstico, solo para medir** (``diagnostico()``): posición real, recompensa de MiniGrid y causa del fin. Ningún
  paquete de ``ida`` lo lee (``tests/test_minigrid.py``), como el canal de diagnóstico de Crafter (B7).
- **Sin piezas propias** (trinquete en 0, ``tests/test_trinquete_mundos.py``) y sin generales opcionales en G1.

**Integración de trayectoria (G2).** MiniGrid no da la posición absoluta y el organismo no la recibe. La ubicación propia
y la posición de cada pieza están en el marco propio del cuerpo (origen donde nació, ejes de la brújula de
``obs["direction"]``): las calcula la odometría del cuerpo cuadrícula (``ida/cuerpos/cuadricula/odometria.py``) con cada
avance que tuvo éxito (rumbo y ``cuerpo["avance"]``) y lo visto en coordenadas relativas. La posición real
(``env.agent_pos``) solo se usa para medir (``diagnostico()``, con el error de posición) y para saber si el avance
movió el cuerpo (propiocepción). El andamio de G1 ya no está (``tests/test_minigrid.py::test_sin_andamio_g1``).

**ESPERAR gasta un paso (G3).** Si en un latido el organismo no toca el mundo (ESPERAR o ACECHAR sin verbo propio,
o una intención que el Motor no traduce), antes de la observación siguiente el mundo da un paso con ``done``, la acción
que no hace nada (en estas tareas no termina el episodio: ``MiniGridEnv.step`` la ignora y cuenta el paso), como el
``noop`` de Crafter: el tiempo y el hambre corren aunque no se actúe. ESPERAR no se declara como verbo del mundo, para no
cambiar lo que depende de que el mundo deje esperar (``SeguirEnMovimiento``, ACECHAR).

**La misión como señal (G3).** El objetivo cambia por episodio y lo dice ``obs["mission"]``, que reciben todos los agentes
(y que va en ``Observacion.mensaje``, que el organismo no lee). Este adaptador reconoce las plantillas fijas de las
misiones (hechos de tipo «mision» del manual, cada uno con su cita literal de *Mission Space*) y declara el objetivo del
episodio, (verbo, clase, color): llegar a la meta verde (COMER meta), abrir la puerta (USAR puerta) o coger el objeto de
ese color y ese tipo (COGER). Es conocimiento de MiniGrid que vive aquí. Cumplirlo, juzgado con el estado del mundo y no
con la recompensa, sacia el hambre, como llegar a la meta en G1 (referente: en los experimentos con animales, una señal
indica qué respuesta da comida). Con manual, la plantilla reconocida entra como una meta del episodio (``manual()``);
sin manual, la señal no tiene significado para el organismo. No se interpreta lenguaje libre: una misión que no casa con
ninguna plantilla queda en el diagnóstico (``mision_reconocida``) y el episodio cuenta como fallo.

**Contrato de adaptadores (encargo 65).** La opción ``contrato`` elige las reglas: 1 (por defecto) es lo descrito arriba,
la conducta de siempre; 2, las reglas comunes que usará el núcleo nuevo. En MiniGrid cambian dos:

- Regla 2, la meta sacia (D19): la alimentación empieza en 50, no en 100: ``50 · (1 − pasos / max_steps)``; cumplir la
  misión la pone a 100.
- Regla 5, paredes y suelo son terreno: las paredes dejan de ser entidades y ``cuerpo["delante"]`` es None ante una
  pared o una casilla vacía, como en MiniHack; siguen en ``cuerpo["casillas"]``.

Las demás ya se cumplen con el contrato 1: proximidad 0,9 o más solo a distancia 1 o menos (regla 1; el alcance es 10);
un latido sin acción gasta un paso (regla 4, ``done``); sin recompensa de la tarea en la Observación ni en el Efecto
(regla 6). La regla 3 (lo que hay bajo el cuerpo) no aplica: el cuerpo no pisa lo que se puede coger.
"""

import copy
import json
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.odometria import Odometria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo
from ida.mundos.opciones import opcion

Pos = Tuple[int, int]

# Tipos de objeto de MiniGrid (minigrid/core/constants.py, OBJECT_TO_IDX) -> clase con la que se ve.
CLASES = {"wall": "pared", "floor": "baldosa", "door": "puerta", "key": "llave", "ball": "bola", "box": "caja",
          "goal": "meta", "lava": "lava", "agent": "agente"}
VACIO = "vacio"           # «empty»: casilla sin objeto (no es una cosa; va en las casillas y en los lugares)
LUGAR = "suelo"           # clase de los lugares, como en Crafter
COLORES = {"red": "rojo", "green": "verde", "blue": "azul", "purple": "morado", "yellow": "amarillo", "grey": "gris"}
ESTADOS_PUERTA = {0: "abierta", 1: "cerrada", 2: "con_llave"}   # «STATE refers to the door state» (documentación)
PUERTA_CON_LLAVE = "puerta_con_llave"   # G3-c: la cerrada con llave se ve distinta (estado 2): otra clase percibida
# Dónde puede entrar el cuerpo (``WorldObj.can_overlap`` de minigrid/core/world_object.py): vacío, baldosa, meta,
# lava y puerta abierta.
TRANSITABLES = {"empty", "floor", "goal", "lava"}
DIRECCIONES: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))   # ``DIR_TO_VEC``: 0 este, 1 sur, 2 oeste, 3 norte
INVENTARIO = ("llave", "bola", "caja")   # lo que se puede llevar en la mano (``can_pickup``)
# Primitivas del mundo (``MiniGridEnv.Actions``) y su traducción desde el cuerpo (locomoción por giro, G1).
ACCIONES = {"left": 0, "right": 1, "forward": 2, "pickup": 3, "drop": 4, "toggle": 5, "done": 6}
ESPERA = "done"           # la acción que no hace nada («Unused» en estas tareas; ``MiniGridEnv.step``: ``pass``)
PRIMITIVAS_CUERPO = {"izquierda": "left", "derecha": "right", "avanzar": "forward",
                     Verbo.COMER.value: "forward",      # llegar a la meta es avanzar sobre ella
                     Verbo.COGER.value: "pickup", Verbo.SOLTAR.value: "drop", Verbo.USAR.value: "toggle",
                     Verbo.ESPERAR.value: ESPERA}   # encargo 85: la espera del cuerpo de giro, no una receta; ESPERAR
                                                    # sigue sin ser verbo del mundo (G3, arriba)
NECESIDAD = "hambre"      # cumplir la misión sacia el hambre (decisión 3 del autor; G3)
MAX_SINERGIA = 3          # dar media vuelta y avanzar: dos giros y un avance en una Actuación
ENTORNOS_G1 = ("MiniGrid-Empty-5x5-v0", "MiniGrid-Empty-8x8-v0", "MiniGrid-Empty-16x16-v0", "MiniGrid-FourRooms-v0")
ENTORNOS_G3 = ("MiniGrid-DoorKey-5x5-v0", "MiniGrid-DoorKey-6x6-v0", "MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0",
               "MiniGrid-UnlockPickup-v0", "MiniGrid-KeyCorridorS3R1-v0", "MiniGrid-KeyCorridorS3R2-v0")
ENTORNOS = ENTORNOS_G1 + ENTORNOS_G3
CONTRATOS = (1, 2)
SACIEDAD_INICIAL = 50.0   # contrato 2, regla 2: alimentación al empezar el episodio
TERRENO = {"pared", VACIO}   # contrato 2, regla 5: ante ellas, ``cuerpo["delante"]`` es None
LETRA = {"pared": "#", "baldosa": ",", "puerta": "D", PUERTA_CON_LLAVE: "L", "llave": "k", "bola": "o", "caja": "b", "meta": "G", "lava": "~",
         "agente": "A", VACIO: "."}



def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion("entorno", "opcion", ENTORNOS[0],
           _t("Entorno", "Environment"),
           _t("Entorno de MiniGrid (G1: navegación; G3: objetos).", "MiniGrid environment (G1: navigation; G3: objects)."),
           valores=list(ENTORNOS),
           etiquetas_valores={"MiniGrid-Empty-5x5-v0": _t("Sala vacía 5×5", "Empty room 5×5"),
                              "MiniGrid-Empty-8x8-v0": _t("Sala vacía 8×8", "Empty room 8×8"),
                              "MiniGrid-Empty-16x16-v0": _t("Sala vacía 16×16", "Empty room 16×16"),
                              "MiniGrid-FourRooms-v0": _t("Cuatro habitaciones", "Four rooms"),
                              "MiniGrid-DoorKey-5x5-v0": _t("Llave y puerta 5×5", "Door and key 5×5"),
                              "MiniGrid-DoorKey-6x6-v0": _t("Llave y puerta 6×6", "Door and key 6×6"),
                              "MiniGrid-DoorKey-8x8-v0": _t("Llave y puerta 8×8", "Door and key 8×8"),
                              "MiniGrid-Unlock-v0": _t("Abrir la puerta", "Unlock"),
                              "MiniGrid-UnlockPickup-v0": _t("Abrir y coger", "Unlock and pick up"),
                              "MiniGrid-KeyCorridorS3R1-v0": _t("Pasillo con llave S3R1", "Key corridor S3R1"),
                              "MiniGrid-KeyCorridorS3R2-v0": _t("Pasillo con llave S3R2", "Key corridor S3R2")}),
    opcion("contrato", "entero", 1, _t("Contrato", "Contract"),
           _t("Reglas del adaptador: 1, las de siempre; 2, las comunes del núcleo nuevo (encargo 65).",
              "Adapter rules: 1, the usual ones; 2, the common ones of the new core (task 65)."),
           min=1, max=2),
]


def cargar_manual() -> Dict[str, Any]:
    """Manual estricto de MiniGrid: hechos de su documentación, cada uno con su cita literal."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minigrid_manual.json"), encoding="utf-8") as f:
        datos = dict(json.load(f))
    return {"nombre": datos["nombre"], "fuentes": datos.get("fuentes", {}), "hechos": list(datos["hechos"]),
            "inventario": list(datos.get("inventario", INVENTARIO))}


# Palabras de las plantillas de misión (las de la documentación) -> palabras de la percepción.
TIPOS_MISION = {"box": "caja", "ball": "bola", "key": "llave"}
Objetivo = Tuple[str, str, Optional[str]]     # (verbo, clase, color o None): lo que pide la misión del episodio
MARCADOR = re.compile(r"\{(\w+)\}")


def palabras_de_marcador(marcador: str) -> Dict[str, str]:
    """Las palabras que admite un marcador ``{...}`` de una plantilla de misión, las que la documentación dice que pueden
    ir ahí: ``{obj_type}``, los tipos de objeto; ``{color}`` y todo marcador de color (``{<algo>_color}``: G5, regla 4.3,
    ``{lockedroom_color}``, ``{keyroom_color}`` y ``{door_color}`` de LockedRoom, M09), los colores. Otro marcador no
    tiene palabras declaradas: ValueError (no se interpreta lenguaje libre)."""
    if marcador == "obj_type":
        return TIPOS_MISION
    if marcador == "color" or marcador.endswith("_color"):
        return COLORES
    raise ValueError(f"marcador de plantilla sin palabras declaradas: {{{marcador}}}")


def plantillas(manual: Dict[str, Any]) -> List[Tuple["re.Pattern[str]", Dict[str, Any]]]:
    """Las plantillas de misión del manual (hechos de tipo «mision»), como expresiones regulares exactas: cada marcador
    ``{...}`` solo admite las palabras que la documentación dice que pueden ir ahí (``palabras_de_marcador``); un
    marcador repetido en la misma plantilla pide la misma palabra."""
    salida = []
    for h in manual.get("hechos", []):
        if h.get("tipo") != "mision":
            continue
        partes = MARCADOR.split(str(h["plantilla"]))    # texto, marcador, texto, marcador, ..., texto
        patron, vistos = "", set()
        for i, parte in enumerate(partes):
            if i % 2 == 0:
                patron += re.escape(parte)
            elif parte in vistos:
                patron += f"(?P={parte})"
            else:
                patron += f"(?P<{parte}>" + "|".join(palabras_de_marcador(parte)) + ")"
                vistos.add(parte)
        salida.append((re.compile("^" + patron + "$"), h))
    return salida


def objetivo_de_mision(mision: str, manual: Dict[str, Any]) -> Optional[Tuple[Objetivo, str]]:
    """G3, la misión como señal: (objetivo del episodio, id de la plantilla) si la misión casa con una plantilla fija del
    manual; None si no (no se interpreta lenguaje libre)."""
    for patron, h in plantillas(manual):
        m = patron.match(mision.strip())
        if m is None:
            continue
        grupos = m.groupdict()
        # El objetivo lo da la plantilla, o la palabra de la misión que dice ``objetivo_de`` (``{obj_type}``).
        clase = TIPOS_MISION[grupos["obj_type"]] if h.get("objetivo_de") == "obj_type" else str(h["objetivo"])
        color = COLORES.get(grupos["color"]) if grupos.get("color") else None
        return (str(h["verbo"]), clase, color), str(h["id"])
    return None


def clase_vista(tipo: str, estado: Optional[str]) -> str:
    """La clase con la que se ve una casilla: la de su tipo, salvo la puerta cerrada con llave (G3-c)."""
    if tipo == "door" and estado == "con_llave":
        return PUERTA_CON_LLAVE
    return CLASES.get(tipo, VACIO)


def clase_de_objeto(obj: Any) -> Optional[str]:
    """La clase con la que se ve un objeto de la rejilla de MiniGrid (None si la casilla está vacía)."""
    if obj is None:
        return None
    estado = ("con_llave" if obj.is_locked else "abierta" if obj.is_open else "cerrada") if obj.type == "door" else None
    return clase_vista(str(obj.type), estado)


def cosa_en_bruto(obj: Any) -> Optional[Dict[str, Optional[str]]]:
    """Fase 1, paso 1: un objeto de la rejilla en bruto, para que el cuerpo juzgue el efecto (``Efecto.medidas``): la
    clase con que se ve, su color y, en las puertas, su estado (abierta, cerrada o con llave). None si la casilla está
    vacía. Es una copia: abrir una puerta cambia el objeto, no la copia. No valora nada."""
    if obj is None:
        return None
    estado = ("con_llave" if obj.is_locked else "abierta" if obj.is_open else "cerrada") if obj.type == "door" else None
    return {"clase": clase_de_objeto(obj), "color": str(obj.color), "estado": estado}


def leer_contrato(contrato: Any) -> int:
    """El contrato pedido (1 o 2); ValueError si es otro."""
    c = int(contrato)
    if c not in CONTRATOS:
        raise ValueError(f"contrato desconocido: {contrato!r} (valen {CONTRATOS})")
    return c


def _dist(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MundoMiniGrid(Mundo):
    nombre = "minigrid"
    # Por turnos, como Crafter (deuda 14.0): plazo base generoso. Sin sueño ni hogar. Las constantes las marca el mundo:
    # la alimentación baja con los pasos (decisión 3); la vitalidad solo cae con la lava; no hay cansancio.
    perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                    necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
                    rasgos_declarados=())

    def __init__(self, entorno: str = ENTORNOS[0], contrato: Any = 1, **_: Any) -> None:
        import gymnasium                     # dependencias solo de este mundo
        import minigrid                      # noqa: F401  (registra los entornos en gymnasium)
        from minigrid.core.constants import IDX_TO_COLOR, IDX_TO_OBJECT
        self._gym = gymnasium
        self._idx_objeto = dict(IDX_TO_OBJECT)
        self._idx_color = dict(IDX_TO_COLOR)
        self.entorno = str(entorno)
        self.contrato = leer_contrato(contrato)
        self._manual = cargar_manual()
        self.env: Any = None
        self._obs: Dict[str, Any] = {}
        self.t = 0
        self.fin = False
        self.saciado = False
        self.muerto = False
        self.recompensa = 0.0
        self.causa_fin: Optional[str] = None
        self._avance: Optional[bool] = None
        self._obstaculos: Set[Pos] = set()   # G3-b: casillas vistas por última vez ocupadas por algo que no se puede coger
        self.odometria = Odometria()      # integración de trayectoria del cuerpo (G2)
        self.correcciones: List[Pos] = []
        self.objetivo: Optional[Objetivo] = None    # G3: lo que pide la misión del episodio (None: no reconocida)
        self.plantilla: Optional[str] = None
        self.hitos: Dict[str, Any] = {}              # solo para medir (diagnóstico de los fallos)
        self._actuado = True       # si desde la última observación se tocó el mundo (ESPERAR gasta un paso, G3)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int]) -> None:
        if self.env is None:
            self.env = self._gym.make(self.entorno, disable_env_checker=True)
        self._obs, _ = self.env.reset(seed=semilla)
        self.t, self.fin, self.saciado, self.muerto = 0, False, False, False
        self._actuado = True       # la primera observación no gasta paso
        self.recompensa, self.causa_fin, self._avance = 0.0, None, None
        self.odometria.nacer()
        self._obstaculos = set()   # casillas vistas por última vez ocupadas por algo que no se puede coger
        self._seguidas: Dict[int, Tuple[Any, Pos]] = {}   # 3c-a: lo visto en la observación anterior y dónde estaba
        self._se_mueven: Dict[int, Any] = {}              # 3c-a: lo que se ha visto moverse solo (se guarda la cosa)
        self._llevadas: Dict[int, Any] = {}               # 3c-a: lo que el cuerpo ha llevado (su cambio de sitio es suyo)
        self._nacimiento = self._posicion_real()   # solo para medir el error de posición
        self.correcciones = []
        mision = str(self._obs.get("mission", ""))
        reconocida = objetivo_de_mision(mision, self._manual)
        self.objetivo, self.plantilla = reconocida if reconocida is not None else (None, None)
        self.hitos = {"mision": mision, "mision_reconocida": reconocida is not None, "coger": 0, "soltar": 0,
                      "activar": 0, "primera_llave": None, "puerta_abierta": None, "puertas_abiertas": 0,
                      "con_llave_abierta": None, "visitadas": {self._nacimiento},
                      "recientes": [self._nacimiento]}

    def cerrar(self) -> None:
        if self.env is not None:
            self.env.close()

    @property
    def _base(self) -> Any:
        return self.env.unwrapped

    # --- posición real: solo para medir y para la propiocepción del avance ----
    def _posicion_real(self) -> Pos:
        """La posición real del agente (``env.agent_pos``). No llega al organismo: solo para el diagnóstico y para saber si
        un avance movió el cuerpo."""
        p = self._base.agent_pos
        return int(p[0]), int(p[1])

    def _rumbo(self) -> Pos:
        return DIRECCIONES[int(self._obs["direction"])]

    def _en_brujula(self, rel: Pos) -> Pos:
        """De (delante, derecha) a la posición relativa en los ejes de la brújula (este = +x, sur = +y)."""
        (dx, dy), (adelante, derecha) = self._rumbo(), rel
        return adelante * dx - derecha * dy, adelante * dy + derecha * dx

    def _de_brujula(self, b: Pos) -> Pos:
        """De la posición relativa en los ejes de la brújula a (delante, derecha); inversa de ``_en_brujula``."""
        dx, dy = self._rumbo()
        return b[0] * dx + b[1] * dy, -b[0] * dy + b[1] * dx

    # --- percepción ----------------------------------------------------------
    def _vistas(self) -> List[Tuple[Pos, str, Optional[str], Optional[str]]]:
        """(posición relativa, tipo de MiniGrid, color, estado de la puerta) de cada casilla visible de ``obs["image"]``,
        sin la propia. Relativa: (casillas hacia delante, hacia la derecha)."""
        img = self._obs["image"]
        lado = int(img.shape[0])
        medio = lado // 2
        vistas = []
        for i in range(lado):
            for j in range(int(img.shape[1])):
                tipo = self._idx_objeto[int(img[i, j, 0])]
                if tipo == "unseen" or (i, j) == (medio, lado - 1):
                    continue
                color = COLORES.get(self._idx_color.get(int(img[i, j, 1]), ""), None) if tipo not in ("empty", "unseen") else None
                estado = ESTADOS_PUERTA.get(int(img[i, j, 2])) if tipo == "door" else None
                vistas.append(((lado - 1 - j, i - medio), tipo, color, estado))
        return vistas

    @staticmethod
    def _transitable(tipo: str, estado: Optional[str]) -> bool:
        return tipo in TRANSITABLES or (tipo == "door" and estado == "abierta")

    def _inventario(self) -> Dict[str, float]:
        llevado = self._base.carrying
        clase = CLASES.get(llevado.type) if llevado is not None else None
        return {k: 1.0 if k == clase else 0.0 for k in INVENTARIO}

    def _alimentacion(self) -> float:
        if self.saciado:
            return 100.0
        inicial = SACIEDAD_INICIAL if self.contrato == 2 else 100.0
        return max(0.0, inicial * (1.0 - self._base.step_count / self._base.max_steps))

    def _vitales(self) -> Dict[str, float]:
        return {"vitalidad": 0.0 if self.muerto else 100.0, "alimentacion": self._alimentacion(), "energia": 100.0,
                "descanso": 100.0}

    def observar(self) -> Observacion:
        if not self._actuado and not self.fin:
            self.ejecutar_primitivas([ESPERA])        # un latido sin acción en el mundo también gasta tiempo
        self._actuado = False
        vistas = sorted(self._vistas(), key=lambda v: (abs(v[0][0]) + abs(v[0][1]), v[0]))
        correccion = self.odometria.percibir({self._en_brujula(rel): clase_vista(tipo, estado) for rel, tipo, _, estado in vistas})
        if correccion is not None:
            self.correcciones.append(correccion)
        aqui = self.odometria.posicion
        alcance = float(self._obs["image"].shape[0] + 3)       # la casilla visible más lejana está a 9 (6 + 3)
        entidades: List[Entidad] = []
        lugares: List[Entidad] = []
        casillas: Dict[Pos, str] = {}
        delante: Optional[Dict[str, str]] = None
        moviles = self._moviles(vistas)
        for rel, tipo, color, estado in vistas:
            pos = self.odometria.en_marco(self._en_brujula(rel))
            clase = clase_vista(tipo, estado)
            casillas[pos] = clase
            d = abs(rel[0]) + abs(rel[1])
            if tipo != "empty" and not (self.contrato == 2 and tipo == "wall"):   # contrato 2: la pared es terreno
                datos: Dict[str, Any] = {"pos": pos, "rel": rel, "color": color}
                if estado is not None:
                    datos["estado"] = estado
                entidades.append(Entidad(f"{clase}_{pos[0]}_{pos[1]}", clase,
                                         {"proximidad": 1.0 if d <= 1 else max(0.0, 1.0 - d / alcance),
                                          "agente": 1.0 if tipo == "agent" or rel in moviles else 0.0}, datos))
            if self._transitable(tipo, estado) or CLASES.get(tipo) in INVENTARIO:
                self._obstaculos.discard(pos)
            else:
                self._obstaculos.add(pos)
            if d == 1 and self._transitable(tipo, estado):
                lugares.append(Entidad(f"celda_{pos[0]}_{pos[1]}", LUGAR, {"lugar": 1.0, "proximidad": 1.0},
                                       {"pos": pos, "rel": rel}))
            if rel == (1, 0) and not (self.contrato == 2 and clase in TERRENO):   # contrato 2: el terreno no es una cosa
                delante = {"id": f"{clase}_{pos[0]}_{pos[1]}", "clase": clase}
        for pos in self.odometria.por_ver(casillas):  # percepción activa (G3): vecinas fuera de la vista, para mirarlas
            if self.odometria.mapa.get(pos) == CLASES["wall"] or pos in self._obstaculos:
                continue                               # una pared o un obstáculo recordados (G3-b: una puerta cerrada) no tienen nada que ver
            brujula = (pos[0] - aqui[0], pos[1] - aqui[1])
            rel = self._de_brujula(brujula)
            lugares.append(Entidad(f"celda_{pos[0]}_{pos[1]}", LUGAR, {"lugar": 1.0, "proximidad": 1.0},
                                   {"pos": pos, "rel": rel, "por_ver": True}))
        orientacion = DIRECCIONES[int(self._obs["direction"])]
        return Observacion(ubicacion=f"celda_{aqui[0]}_{aqui[1]}", entidades=entidades + lugares, vitales=self._vitales(),
                           inventario=self._inventario(),
                           cuerpo={"orientacion": orientacion, "delante": delante, "casillas": casillas,
                                   "avance": self._avance},
                           mensaje=str(self._obs.get("mission", "")))

    def _moviles(self, vistas: List[Any]) -> Set[Pos]:
        """3c-a: las posiciones relativas de lo visto que se mueve por sí mismo. Cada cosa visible se sigue por su
        identidad en la vista del agente (``gen_obs_grid``, la rejilla de la que sale ``obs["image"]``: la misma cosa de
        una observación a la siguiente) y por su posición percibida (en el marco de la odometría, no la real). Si estaba
        a la vista en la anterior en otra casilla y el cuerpo no la ha llevado, se mueve sola, y lo sigue haciendo para
        siempre en esta vida. Solo cosas a la vista: no se lee nada que el cuerpo no vea."""
        base = self._base
        if base.carrying is not None:
            self._llevadas[id(base.carrying)] = base.carrying
        rejilla, _ = base.gen_obs_grid()
        lado = int(self._obs["image"].shape[0])
        medio = lado // 2
        ahora: Dict[int, Tuple[Any, Pos]] = {}
        moviles: Set[Pos] = set()
        for rel, tipo, _, _ in vistas:
            if tipo in ("empty", "wall", "agent"):
                continue
            cosa = rejilla.get(rel[1] + medio, lado - 1 - rel[0])
            if cosa is None:
                continue
            clave = id(cosa)
            pos = self.odometria.en_marco(self._en_brujula(rel))
            previa = self._seguidas.get(clave)
            if previa is not None and previa[0] is cosa and previa[1] != pos and clave not in self._llevadas:
                self._se_mueven[clave] = cosa
            ahora[clave] = (cosa, pos)
            if clave in self._se_mueven and self._se_mueven[clave] is cosa:
                moviles.add(rel)
        self._seguidas = ahora
        return moviles

    def manual(self) -> Dict[str, Any]:
        """El manual estricto y, si la misión del episodio casa con una de sus plantillas (G3), las metas del episodio:
        hechos «meta» con el verbo y el objetivo de la plantilla (sin color: la clase no lo lleva, N02), precedidos de
        los pasos que la misión nombra (``pasos``: «use the key to open the door and then get to the goal» nombra abrir
        la puerta), todos con la necesidad que sacia cumplir la misión (``NECESIDAD``). Se lee al nacer, después de
        ``reiniciar``."""
        manual = copy.deepcopy(self._manual)
        if self.objetivo is not None:
            hecho = next(h for h in manual["hechos"] if h.get("id") == self.plantilla)
            verbo, clase, _ = self.objetivo
            metas = [(str(v), str(o)) for v, o in hecho.get("pasos", [])] + [(verbo, clase)]
            for i, (v, o) in enumerate(metas):
                manual["hechos"].append({"id": f"{self.plantilla}@episodio.{i + 1}", "tipo": "meta", "verbo": v, "objetivo": o,
                                         "necesidad": NECESIDAD, "cita": self.hitos.get("mision", "")})
        return manual

    # --- registro (D3) y cuerpo (D10) ----------------------------------------
    def registro(self) -> Registro:
        """El cuerpo cuadrícula con locomoción por giro (G1) y los nombres de las primitivas de MiniGrid. Sin
        Componentes ni estrategias propios y sin generales opcionales."""
        return Registro(cuerpo=Cuadricula(max_sinergia=MAX_SINERGIA, locomocion="giro", primitivas=dict(PRIMITIVAS_CUERPO)))

    # --- acción --------------------------------------------------------------
    def verbos(self) -> Set[Verbo]:
        return {Verbo.MOVER, Verbo.COMER, Verbo.COGER, Verbo.SOLTAR, Verbo.USAR}

    def primitivas(self) -> List[str]:
        return list(ACCIONES)

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        """Ejecuta las primitivas en orden (hasta que termine el episodio) y mide antes y después. ``exito`` queda en
        True: juzga el Motor del cuerpo con ``medidas`` (inventario antes y después, qué claves son objetos y si avanzó)."""
        self._actuado = True
        base = self._base
        inventario_antes = self._inventario()
        vitales_antes = self._vitales()
        self._avance = None
        ejecutadas, delante_antes = 0, None
        for primitiva in primitivas:
            if self.fin:
                break
            antes = self._posicion_real()
            delante = base.grid.get(*base.front_pos)
            clase_delante = clase_de_objeto(delante)        # como se veía antes de actuar (abrir cambia la puerta)
            delante_antes = cosa_en_bruto(delante)          # paso 1: lo de delante antes de la última primitiva
            ejecutadas += 1
            self._obs, recompensa, terminado, truncado, _ = self.env.step(ACCIONES[primitiva])
            self.t += 1
            self.recompensa += float(recompensa)
            despues = self._posicion_real()
            self._anotar_hitos(primitiva, delante, clase_delante, despues)
            if primitiva == "forward":
                self._avance = despues != antes
                if self._avance:
                    self.odometria.avanzar(DIRECCIONES[int(self._obs["direction"])])
            if terminado:
                tipo = delante.type if delante is not None else None
                if tipo == "lava":
                    self.causa_fin = "lava"
                elif self._cumple_objetivo(primitiva, delante, clase_delante, despues):
                    self.causa_fin = "meta" if tipo == "goal" else "objetivo"
                else:
                    self.causa_fin = "otra"
                self.saciado = self.causa_fin in ("meta", "objetivo")
                self.muerto = self.causa_fin == "lava"
                self.fin = True
            elif truncado:
                self.causa_fin, self.fin = "tiempo", True
        vitales = self._vitales()
        delta = {k: round(vitales[k] - vitales_antes[k], 4) for k in ("vitalidad", "alimentacion")
                 if vitales[k] != vitales_antes[k]}
        obtenido = self.objetivo[1] if self.objetivo is not None else None
        return Efecto(True, delta, obtenido=obtenido if self.saciado and delta.get("alimentacion", 0.0) > 0 else None,
                      muerte=self.muerto,
                      medidas={"inventario_antes": inventario_antes, "inventario_despues": self._inventario(),
                               "objetos": list(INVENTARIO), "avance": self._avance, "ejecutadas": ejecutadas,
                               "delante_antes": delante_antes, "delante_despues": cosa_en_bruto(base.grid.get(*base.front_pos))})

    def terminado(self) -> bool:
        return self.fin

    # --- G3: el objetivo del episodio (la misión como señal) -------------------
    def _cumple_objetivo(self, primitiva: str, delante: Any, clase_delante: Optional[str],
                         pos: Optional[Pos] = None) -> bool:
        """Si lo que acaba de terminar el episodio cumple el objetivo de la misión, con el estado del mundo (no con la
        recompensa): llegar a la meta (avanzar sobre ella), abrir la puerta (activar la que se veía de esa clase y que
        quede abierta), coger el objeto de esa clase y ese color, o, en una misión MOVER, llegar avanzando a la casilla que
        el entorno da por buena (``success_pos``, MemoryS7). Sin misión reconocida, nada lo cumple."""
        if self.objetivo is None:
            return False
        verbo, clase, color = self.objetivo
        if verbo == Verbo.MOVER.name:
            return primitiva == "forward" and pos is not None and pos == getattr(self._base, "success_pos", None)
        if delante is None:
            return False
        if verbo == Verbo.COMER.name:
            return primitiva == "forward" and clase_delante == clase
        if verbo == Verbo.USAR.name:
            return primitiva == "toggle" and clase_delante == clase and bool(getattr(delante, "is_open", False))
        if verbo == Verbo.COGER.name:
            llevado = self._base.carrying
            return (primitiva == "pickup" and llevado is not None and CLASES.get(str(llevado.type)) == clase
                    and (color is None or COLORES.get(str(llevado.color)) == color))
        return False

    def _anotar_hitos(self, primitiva: str, delante: Any, clase_delante: Optional[str], pos: Pos) -> None:
        """Solo para medir: hitos del episodio para diagnosticar los fallos (coger, soltar, activar, primera llave en la
        mano, primera puerta abierta, puertas abiertas (G3-c: cuántas veces se abrió una puerta) y primera vez que se
        abrió la cerrada con llave, casillas visitadas y las de los últimos 60 pasos)."""
        h, paso = self.hitos, self.t
        if primitiva in ("pickup", "drop", "toggle"):
            h[{"pickup": "coger", "drop": "soltar", "toggle": "activar"}[primitiva]] += 1
        llevado = self._base.carrying
        if h["primera_llave"] is None and llevado is not None and llevado.type == "key":
            h["primera_llave"] = paso
        # Activar una puerta la abre o la cierra: si queda abierta, se acaba de abrir.
        abierta = primitiva == "toggle" and delante is not None and delante.type == "door" and bool(delante.is_open)
        if h["puerta_abierta"] is None and abierta:
            h["puerta_abierta"] = paso
        if abierta:
            h["puertas_abiertas"] += 1
            if h["con_llave_abierta"] is None and clase_delante == PUERTA_CON_LLAVE:
                h["con_llave_abierta"] = paso
        h["visitadas"].add(pos)
        h["recientes"] = (h["recientes"] + [pos])[-60:]

    # --- diagnóstico, solo para medir ----------------------------------------
    def diagnostico(self) -> Dict[str, Any]:
        """Solo para medir (como el canal de diagnóstico de Crafter (B7)): la posición real, la recompensa de MiniGrid, la causa
        del fin («meta», «lava», «tiempo», «otra» o None si no ha terminado), los pasos y el error de posición de la
        integración de trayectoria (G2): la distancia entre la posición integrada y la real contada desde el nacimiento,
        y las correcciones de deriva. El organismo no lo lee."""
        h = self.hitos
        llevado = self._base.carrying
        return {"pos": list(self._posicion_real()), "recompensa": round(self.recompensa, 4), "causa_fin": self.causa_fin,
                "exito": self.causa_fin in ("meta", "objetivo"),
                "pasos": self.t, "max_pasos": int(self._base.max_steps), "error_posicion": self.error_posicion(),
                "correcciones": len(self.correcciones),
                "mision": h.get("mision"), "mision_reconocida": h.get("mision_reconocida"),
                "objetivo": list(self.objetivo) if self.objetivo is not None else None,
                "llevado_al_final": f"{llevado.color} {llevado.type}" if llevado is not None else None,
                "coger": h.get("coger", 0), "soltar": h.get("soltar", 0), "activar": h.get("activar", 0),
                "primera_llave": h.get("primera_llave"), "puerta_abierta": h.get("puerta_abierta"),
                "puertas_abiertas": h.get("puertas_abiertas", 0), "con_llave_abierta": h.get("con_llave_abierta"),
                "casillas_visitadas": len(h.get("visitadas", ())), "casillas_ultimas_60": len(set(h.get("recientes", ())))}

    def error_posicion(self) -> int:
        """Solo para medir: |posición integrada − (posición real − nacimiento)|, en casillas (Manhattan)."""
        (x, y), (rx, ry), (nx, ny) = self.odometria.posicion, self._posicion_real(), self._nacimiento
        return abs(x - (rx - nx)) + abs(y - (ry - ny))

    # --- resultados y vista --------------------------------------------------
    def puntuacion(self) -> Dict[str, Any]:
        return {"exito": self.causa_fin in ("meta", "objetivo"), "recompensa": round(self.recompensa, 4), "pasos": self.t,
                "causa_fin": self.causa_fin}

    def vista(self) -> str:
        """La vista frontal de 7×7 en texto, con el individuo abajo en el centro mirando hacia arriba (``^``)."""
        img = self._obs["image"]
        lado = int(img.shape[0])
        rejilla = [[" "] * lado for _ in range(lado)]
        for (adelante, derecha), tipo, _, estado in self._vistas():
            rejilla[lado - 1 - adelante][derecha + lado // 2] = LETRA.get(clase_vista(tipo, estado), "?")
        rejilla[lado - 1][lado // 2] = "^"
        return "\n".join("".join(f) for f in rejilla) + f"\n{self._obs.get('mission', '')} · paso {self.t}"
