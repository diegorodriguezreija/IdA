"""MiniGrid (Farama Foundation; minigrid 3.3.0 con gymnasium 1.4.0): mundos de cuadrícula con un cuerpo orientado.

Diseño: ``docs/DISENO_MINIGRID.md`` (aprobado por el autor el 1/12/2026), secciones 4 a 6. Esto es G1: adaptador,
manual y navegación.

Traducción al vocabulario común:

- **Exterocepción (B5, B12).** Cada casilla visible de ``obs["image"]`` (la vista frontal de 7×7, sin lo que tapan las
  paredes: lo que MiniGrid marca como ``unseen`` no se ve) con un objeto es una entidad con su clase («pared», «puerta»,
  «llave», «bola», «caja», «meta», «lava»...), su posición (``datos["pos"]``), su posición relativa al cuerpo
  (``datos["rel"]`` = casillas hacia delante y hacia la derecha), su color (``datos["color"]``) y, en las puertas, su
  estado (``datos["estado"]``: abierta, cerrada o con llave). El color y el estado van en ``datos`` porque los rasgos
  son un vocabulario cerrado de valores en [0, 1] (``ida/nucleo/vocabulario.py``). Rasgos en bruto: ``proximidad``
  y ``agente``. Una casilla vacía (``empty`` en MiniGrid) no es una cosa: va en ``cuerpo["casillas"]`` (como la hierba
  de Crafter) y, si es contigua, como lugar. El mundo no ordena por valor, no recorta y no valora: el orden es neutro
  (por distancia y posición) y la valoración es del organismo (``Valoracion``, con lo que cree la memoria).
- **Lugares.** Las casillas contiguas a la vista (delante, izquierda y derecha; la de detrás no se ve) en las que el
  cuerpo puede entrar según las reglas de MiniGrid (``can_overlap``: vacía, baldosa, meta, lava o puerta abierta), con
  ``lugar`` y ``proximidad``.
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

**Andamio G1, se quita en G2.** MiniGrid no da la posición absoluta. En G1, para separar problemas, la ubicación propia y
la posición de cada pieza se calculan con la posición real del agente (``env.agent_pos``): ``_posicion_real`` y
``ANDAMIO_G1``. En G2 el cuerpo integrará su trayectoria con ``datos["rel"]`` y ``cuerpo["avance"]``.
``tests/test_minigrid.py::test_andamio_g1_presente`` falla cuando G2 lo quite.
"""

import copy
import json
import os
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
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
# Dónde puede entrar el cuerpo (``WorldObj.can_overlap`` de minigrid/core/world_object.py): vacío, baldosa, meta,
# lava y puerta abierta.
TRANSITABLES = {"empty", "floor", "goal", "lava"}
DIRECCIONES: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))   # ``DIR_TO_VEC``: 0 este, 1 sur, 2 oeste, 3 norte
INVENTARIO = ("llave", "bola", "caja")   # lo que se puede llevar en la mano (``can_pickup``)
# Primitivas del mundo (``MiniGridEnv.Actions``) y su traducción desde el cuerpo (locomoción por giro, G1).
ACCIONES = {"left": 0, "right": 1, "forward": 2, "pickup": 3, "drop": 4, "toggle": 5, "done": 6}
PRIMITIVAS_CUERPO = {"izquierda": "left", "derecha": "right", "avanzar": "forward",
                     Verbo.COMER.value: "forward",      # llegar a la meta es avanzar sobre ella
                     Verbo.COGER.value: "pickup", Verbo.SOLTAR.value: "drop", Verbo.USAR.value: "toggle"}
MAX_SINERGIA = 3          # dar media vuelta y avanzar: dos giros y un avance en una Actuación
ENTORNOS = ("MiniGrid-Empty-5x5-v0", "MiniGrid-Empty-8x8-v0", "MiniGrid-Empty-16x16-v0", "MiniGrid-FourRooms-v0")
LETRA = {"pared": "#", "baldosa": ",", "puerta": "D", "llave": "k", "bola": "o", "caja": "b", "meta": "G", "lava": "~",
         "agente": "A", VACIO: "."}

# Andamio G1, se quita en G2: la posición propia y la de las piezas salen de la posición real del agente.
ANDAMIO_G1 = True


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion("entorno", "opcion", ENTORNOS[0],
           _t("Entorno", "Environment"),
           _t("Entorno de MiniGrid (G1: navegación).", "MiniGrid environment (G1: navigation)."),
           valores=list(ENTORNOS),
           etiquetas_valores={"MiniGrid-Empty-5x5-v0": _t("Sala vacía 5×5", "Empty room 5×5"),
                              "MiniGrid-Empty-8x8-v0": _t("Sala vacía 8×8", "Empty room 8×8"),
                              "MiniGrid-Empty-16x16-v0": _t("Sala vacía 16×16", "Empty room 16×16"),
                              "MiniGrid-FourRooms-v0": _t("Cuatro habitaciones", "Four rooms")}),
]


def cargar_manual() -> Dict[str, Any]:
    """Manual estricto de MiniGrid: hechos de su documentación, cada uno con su cita literal."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minigrid_manual.json"), encoding="utf-8") as f:
        datos = dict(json.load(f))
    return {"nombre": datos["nombre"], "fuentes": datos.get("fuentes", {}), "hechos": list(datos["hechos"]),
            "inventario": list(datos.get("inventario", INVENTARIO))}


def _dist(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MundoMiniGrid(Mundo):
    nombre = "minigrid"
    # Por turnos, como Crafter (deuda 14.0): plazo base generoso. Sin sueño ni hogar. Las constantes las marca el mundo:
    # la alimentación baja con los pasos (decisión 3); la vitalidad solo cae con la lava; no hay cansancio.
    perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                    necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
                    rasgos_declarados=())

    def __init__(self, entorno: str = ENTORNOS[0], **_: Any) -> None:
        import gymnasium                     # dependencias solo de este mundo
        import minigrid                      # noqa: F401  (registra los entornos en gymnasium)
        from minigrid.core.constants import IDX_TO_COLOR, IDX_TO_OBJECT
        self._gym = gymnasium
        self._idx_objeto = dict(IDX_TO_OBJECT)
        self._idx_color = dict(IDX_TO_COLOR)
        self.entorno = str(entorno)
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

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int]) -> None:
        if self.env is None:
            self.env = self._gym.make(self.entorno, disable_env_checker=True)
        self._obs, _ = self.env.reset(seed=semilla)
        self.t, self.fin, self.saciado, self.muerto = 0, False, False, False
        self.recompensa, self.causa_fin, self._avance = 0.0, None, None

    def cerrar(self) -> None:
        if self.env is not None:
            self.env.close()

    @property
    def _base(self) -> Any:
        return self.env.unwrapped

    # --- andamio G1 (se quita en G2) -----------------------------------------
    def _posicion_real(self) -> Pos:
        """Andamio G1, se quita en G2: la posición real del agente (``env.agent_pos``). El organismo no la lee como
        tal; da la ubicación propia y el marco de las posiciones de lo visto."""
        p = self._base.agent_pos
        return int(p[0]), int(p[1])

    def _absoluta(self, rel: Pos) -> Pos:
        """Andamio G1, se quita en G2: de (delante, derecha) relativa al cuerpo a la posición en el marco real."""
        (ax, ay), (dx, dy) = self._posicion_real(), DIRECCIONES[int(self._obs["direction"])]
        adelante, derecha = rel
        rx, ry = -dy, dx
        return ax + adelante * dx + derecha * rx, ay + adelante * dy + derecha * ry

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
        return max(0.0, 100.0 * (1.0 - self._base.step_count / self._base.max_steps))

    def _vitales(self) -> Dict[str, float]:
        return {"vitalidad": 0.0 if self.muerto else 100.0, "alimentacion": self._alimentacion(), "energia": 100.0,
                "descanso": 100.0}

    def observar(self) -> Observacion:
        aqui = self._posicion_real()
        alcance = float(self._obs["image"].shape[0] + 3)       # la casilla visible más lejana está a 9 (6 + 3)
        entidades: List[Entidad] = []
        lugares: List[Entidad] = []
        casillas: Dict[Pos, str] = {}
        delante: Optional[Dict[str, str]] = None
        vistas = sorted(self._vistas(), key=lambda v: (abs(v[0][0]) + abs(v[0][1]), v[0]))
        for rel, tipo, color, estado in vistas:
            pos = self._absoluta(rel)
            clase = CLASES.get(tipo, VACIO)
            casillas[pos] = clase
            d = abs(rel[0]) + abs(rel[1])
            if tipo != "empty":
                datos: Dict[str, Any] = {"pos": pos, "rel": rel, "color": color}
                if estado is not None:
                    datos["estado"] = estado
                entidades.append(Entidad(f"{clase}_{pos[0]}_{pos[1]}", clase,
                                         {"proximidad": 1.0 if d <= 1 else max(0.0, 1.0 - d / alcance),
                                          "agente": 1.0 if tipo == "agent" else 0.0}, datos))
            if d == 1 and self._transitable(tipo, estado):
                lugares.append(Entidad(f"celda_{pos[0]}_{pos[1]}", LUGAR, {"lugar": 1.0, "proximidad": 1.0},
                                       {"pos": pos, "rel": rel}))
            if rel == (1, 0):
                delante = {"id": f"{clase}_{pos[0]}_{pos[1]}", "clase": clase}
        orientacion = DIRECCIONES[int(self._obs["direction"])]
        return Observacion(ubicacion=f"celda_{aqui[0]}_{aqui[1]}", entidades=entidades + lugares, vitales=self._vitales(),
                           inventario=self._inventario(),
                           cuerpo={"orientacion": orientacion, "delante": delante, "casillas": casillas,
                                   "avance": self._avance},
                           mensaje=str(self._obs.get("mission", "")))

    def manual(self) -> Dict[str, Any]:
        return copy.deepcopy(self._manual)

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
        base = self._base
        inventario_antes = self._inventario()
        vitales_antes = self._vitales()
        self._avance = None
        for primitiva in primitivas:
            if self.fin:
                break
            antes = self._posicion_real()
            delante = base.grid.get(*base.front_pos)
            self._obs, recompensa, terminado, truncado, _ = self.env.step(ACCIONES[primitiva])
            self.t += 1
            self.recompensa += float(recompensa)
            if primitiva == "forward":
                self._avance = self._posicion_real() != antes
            if terminado:
                tipo = delante.type if delante is not None else None
                self.causa_fin = {"goal": "meta", "lava": "lava"}.get(str(tipo), "otra")
                self.saciado = self.causa_fin == "meta"
                self.muerto = self.causa_fin == "lava"
                self.fin = True
            elif truncado:
                self.causa_fin, self.fin = "tiempo", True
        vitales = self._vitales()
        delta = {k: round(vitales[k] - vitales_antes[k], 4) for k in ("vitalidad", "alimentacion")
                 if vitales[k] != vitales_antes[k]}
        return Efecto(True, delta, obtenido="meta" if self.saciado and delta.get("alimentacion", 0.0) > 0 else None,
                      muerte=self.muerto,
                      medidas={"inventario_antes": inventario_antes, "inventario_despues": self._inventario(),
                               "objetos": list(INVENTARIO), "avance": self._avance})

    def terminado(self) -> bool:
        return self.fin

    # --- diagnóstico, solo para medir ----------------------------------------
    def diagnostico(self) -> Dict[str, Any]:
        """Solo para medir (como el canal de diagnóstico de Crafter (B7)): la posición real, la recompensa de MiniGrid, la causa
        del fin («meta», «lava», «tiempo», «otra» o None si no ha terminado) y los pasos. El organismo no lo lee."""
        return {"pos": list(self._posicion_real()), "recompensa": round(self.recompensa, 4), "causa_fin": self.causa_fin,
                "pasos": self.t, "max_pasos": int(self._base.max_steps)}

    # --- resultados y vista --------------------------------------------------
    def puntuacion(self) -> Dict[str, Any]:
        return {"exito": self.causa_fin == "meta", "recompensa": round(self.recompensa, 4), "pasos": self.t,
                "causa_fin": self.causa_fin}

    def vista(self) -> str:
        """La vista frontal de 7×7 en texto, con el individuo abajo en el centro mirando hacia arriba (``^``)."""
        img = self._obs["image"]
        lado = int(img.shape[0])
        rejilla = [[" "] * lado for _ in range(lado)]
        for (adelante, derecha), tipo, _, _ in self._vistas():
            rejilla[lado - 1 - adelante][derecha + lado // 2] = LETRA.get(CLASES.get(tipo, VACIO), "?")
        rejilla[lado - 1][lado // 2] = "^"
        return "\n".join("".join(f) for f in rejilla) + f"\n{self._obs.get('mission', '')} · paso {self.t}"
