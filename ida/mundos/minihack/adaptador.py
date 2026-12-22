"""MiniHack (minihack 1.0.2 sobre NLE 1.3.0): la prueba de generalidad del cierre de la fase 2 (encargo 63).

Mundo no visto durante el diseño de IdA. Solo se escriben el adaptador y el Perfil (``perfil.py``, congelado antes de la
primera ejecución); sin Componentes de nicho y sin tocar la base (D20). NetHack corre solo en Linux: este mundo se ejecuta
en WSL.

Traducción al vocabulario común (observación simbólica, sin píxeles: ``glyphs``, ``chars`` y ``blstats``):

- **Exterocepción.** Cada casilla de la pantalla de NetHack (``glyphs``, 21×79) con algo que no es suelo, pared ni roca es
  una entidad con su clase, según el tipo de glifo de NLE: «monstruo» (cualquier criatura, con su especie en
  ``datos["especie"]``), «mascota», «llave» (la *skeleton key*), los demás objetos por su clase de objeto de NetHack
  («arma», «armadura», «comestible», «cadaver», «herramienta»...), «puerta» (cerrada; NetHack no distingue a la vista la
  cerrada con llave), «puerta_abierta», «escalera» (la de bajada), «escalera_arriba», «trampa» y los demás elementos del
  terreno. Posición alocéntrica: (columna, fila) de la rejilla de NetHack (``datos["pos"]``). Rasgos en bruto:
  ``proximidad`` y ``agente`` (1 en los monstruos y la mascota: la criatura se ve como criatura). El suelo, el pasillo y
  las paredes no son cosas: van en ``cuerpo["casillas"]`` (como la hierba de Crafter y el terreno de la pradera). Lo que se
  entrega es lo que muestra la pantalla de NetHack, incluido lo que el juego recuerda de lo ya visto (el mapa dibujado).
  El mundo no ordena por valor, no recorta y no valora.
- **Lugares.** Las cuatro casillas vecinas (no las diagonales: el cuerpo cuadrícula es de cuatro vecinos) en las que se
  puede entrar: suelo, pasillo, vano, puerta abierta, escaleras, objetos y trampas vistas; no las ocupadas por una
  criatura, la pared, la roca ni la puerta cerrada.
- **Propiocepción.** Posición (``blstats``), orientación (la del último movimiento, como en Crafter: NetHack no tiene),
  lo de delante, las casillas a la vista y el inventario (``{"llave": n}``, de ``inv_strs``).
- **Constantes vitales** (desde blstats, encargo): ``vitalidad`` = 100 · HP / HPmax; ``comida`` y ``alimentacion``, del
  estado de hambre de NetHack en la escala de 9 de Crafter (sin hambre o saciado 9, *Hungry* 3, *Weak* 1, desmayo o
  inanición 0). ``energia`` y ``descanso``, 100 (no se marcan).
- **Acción.** Locomoción directa del cuerpo cuadrícula (los cuatro movimientos cardinales de los ocho de NetHack) y
  ``do``, el acto sobre la casilla de delante, resuelto aquí (coste declarado de la prueba): si hay un objeto bajo los pies
  y la tarea permite coger, coger (``,``); si no, moverse hacia delante, que en NetHack es atacar si hay una criatura,
  entrar si está libre o empujar la puerta (si había un objeto en esa casilla y se entró, cogerlo también). USAR sobre una
  cosa vecina es ``apply`` (``cuerpo.py``); el propio MiniHack elige la llave y la dirección y confirma. ``noop`` no toca
  el juego: NetHack va por turnos y estas tareas no tienen la acción de esperar, así que un latido sin acción no gasta
  tiempo (un atasco se ve en los latidos agotados).
- **Diagnóstico, solo para medir** (``diagnostico()``): recompensa de MiniHack, causa del fin («meta», «muerte», «trampa»,
  «tiempo», «abortado») y pasos. El organismo no lo lee.
- **Sin piezas propias** (trinquete en 0).

**Contrato de adaptadores (encargo 65).** La opción ``contrato`` elige las reglas: 1 (por defecto) es lo descrito arriba,
idéntico a la medición del encargo 63; 2, las reglas comunes que usará el núcleo nuevo:

1. Proximidad 0,9 o más solo a distancia 1 o menos: ``1.0`` si ``d <= 1``; si no, ``0.89 · max(0, 1 − d / ALCANCE)``.
2. La meta sacia (D19): ``comida`` y ``alimentacion`` = ``50 · (1 − pasos / max_pasos)`` (la menor si el hambre de
   NetHack da menos); al llegar a la meta, 100. Llegar a cero no quita vitalidad (la vitalidad sigue siendo la de HP).
3. Lo que hay bajo el cuerpo se percibe: una entidad con su clase, ``proximidad`` 1.0, su posición (la propia) en
   ``datos["pos"]`` y ``datos["bajo"] = True``. Es lo último que se vio en esa casilla antes de pisarla.
4. Un latido sin acción gasta un paso: ``noop`` ejecuta buscar (``s``) o esperar (``.``) si la tarea tiene esa acción; si
   no la tiene (Room-Monster y KeyRoom no la tienen), no hace nada.
5. Paredes y suelo son terreno: ``cuerpo["delante"]`` es None ante pared o suelo (siguen en ``cuerpo["casillas"]``).
6. Sin recompensa de la tarea: ni la Observación ni el Efecto la llevan (tampoco con el contrato 1).
7. Los actos que el contrato pide si el mundo los tiene (encargo 68, pieza 0), cada uno solo si la tarea trae su acción:
   abrir (``OPEN``) y golpear (``KICK``) hacia una de las cuatro direcciones, como primitivas ``open_<dir>`` y
   ``kick_<dir>`` (``<dir>``: ``up``, ``down``, ``left``, ``right``; si el juego pregunta la dirección, el adaptador la
   contesta con la de la primitiva), que el cuerpo da con USAR y el acto en ``datos``; y esperar (``SEARCH`` o
   ``WAIT``), que se declara como el verbo ESPERAR y el cuerpo da con ``noop`` (regla 4). Ningún verbo nuevo.
"""

from __future__ import annotations

import copy
import json
import os
import re
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.minihack.cuerpo import APLICAR, CuerpoMiniHack
from ida.mundos.minihack.perfil import PERFIL_MINIHACK
from ida.mundos.opciones import opcion
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Registro
from ida.nucleo.vocabulario import Verbo

Pos = Tuple[int, int]

TAREAS = ("MiniHack-Room-Monster-15x15-v0", "MiniHack-KeyRoom-S5-v0", "MiniHack-Memento-Short-F2-v0")
CLAVES_OBS = ("glyphs", "chars", "blstats", "message", "inv_strs", "inv_letters")

# Primitivas del cuerpo -> letra de NetHack (``nle.nethack.CompassDirection``: k norte, j sur, h oeste, l este).
MOVIMIENTOS: Dict[str, Tuple[Pos, int]] = {"move_up": ((0, -1), ord("k")), "move_down": ((0, 1), ord("j")),
                                           "move_left": ((-1, 0), ord("h")), "move_right": ((1, 0), ord("l"))}
COGER_NH = ord(",")      # Command.PICKUP
APLICAR_NH = ord("a")    # Command.APPLY
HACER, NADA = "do", "noop"
BUSCAR_NH = ord("s")     # Command.SEARCH: con el contrato 2, lo que hace ``noop`` si la tarea lo tiene
ESPERAR_NH = ord(".")    # MiscDirection.WAIT: si no tiene buscar
ABRIR_NH = ord("o")      # Command.OPEN: contrato 2, regla 7
GOLPEAR_NH = 4           # Command.KICK (M-d / ^D): contrato 2, regla 7
ACTOS_DIRIGIDOS = {"open": ABRIR_NH, "kick": GOLPEAR_NH}   # regla 7: primitiva ``<acto>_<dir>`` -> letra del acto
CONTRATOS = (1, 2)

# Índices de la tabla de símbolos del mapa de NetHack 3.6 (``defsym.h``, ``glyph_to_cmap``) -> clase.
PARED = "pared"
SUELO = "suelo"
CMAP: Dict[int, str] = {**dict.fromkeys(range(1, 12), PARED), 12: SUELO, 13: "puerta_abierta", 14: "puerta_abierta",
                        15: "puerta", 16: "puerta", 17: "barrotes", 18: "arbol", 19: SUELO, 20: SUELO, 21: SUELO,
                        22: SUELO, 23: "escalera_arriba", 24: "escalera", 25: "escalera_arriba", 26: "escalera",
                        27: "altar", 28: "tumba", 29: "trono", 30: "fregadero", 31: "fuente", 32: "agua", 33: "hielo",
                        34: "lava", 35: "puente", 36: "puente", 37: "puente_levadizo", 38: "puente_levadizo",
                        39: "aire", 40: "nube", 41: "agua"}
NO_COSAS = {PARED, SUELO}                                  # van en las casillas, no como entidades
TRANSITABLES = {SUELO, "puerta_abierta", "escalera", "escalera_arriba", "altar", "tumba", "trono", "fregadero",
                "fuente", "hielo", "puente", "aire", "nube", "trampa"}
# Clases de objeto de NetHack 3.6 (``objclass.h``: WEAPON_CLASS = 2 ... CHAIN_CLASS = 16) -> clase.
CLASES_OBJETO = {2: "arma", 3: "armadura", 4: "anillo", 5: "amuleto", 6: "herramienta", 7: "comestible", 8: "pocion",
                 9: "pergamino", 10: "libro", 11: "varita", 12: "oro", 13: "gema", 14: "roca", 15: "bola", 16: "cadena",
                 17: "veneno"}
OBJETOS = {"llave", "arma", "armadura", "anillo", "amuleto", "herramienta", "comestible", "cadaver", "estatua", "pocion",
           "pergamino", "libro", "varita", "oro", "gema", "roca", "bola", "cadena", "veneno", "objeto"}
CRIATURAS = {"monstruo", "mascota"}
INVENTARIO = ("llave",)
# Hambre de NetHack (``NLE_BL_HUNGER``: 0 saciado, 1 sin hambre, 2 Hungry, 3 Weak, 4 Fainting, 5 Fainted, 6 Starved) ->
# comida en la escala de 9 de Crafter.
HAMBRE_A_NUEVE = {0: 9, 1: 9, 2: 3, 3: 1, 4: 0, 5: 0, 6: 0}
LLAVE_EN_INVENTARIO = re.compile(r"\bkey\b")
ALCANCE = 30.0           # dos lados de la sala mayor de las tareas (15): escala de la proximidad
LEJOS = 0.89             # contrato 2, regla 1: la proximidad máxima a más de una casilla
SACIEDAD_INICIAL = 50.0  # contrato 2, regla 2: comida al empezar el episodio
MAX_SINERGIA = 2
LETRA = {PARED: "#", SUELO: ".", "puerta": "+", "puerta_abierta": "|", "escalera": ">", "escalera_arriba": "<",
         "monstruo": "M", "mascota": "m", "llave": "k", "trampa": "^"}


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion("entorno", "opcion", TAREAS[0], _t("Tarea", "Task"),
           _t("Tarea de MiniHack (prueba de generalidad del cierre de la fase 2).",
              "MiniHack task (generality test of the phase 2 closure)."),
           valores=list(TAREAS),
           etiquetas_valores={TAREAS[0]: _t("Sala 15×15 con monstruos", "Room 15×15 with monsters"),
                              TAREAS[1]: _t("Sala con llave S5", "Key room S5"),
                              TAREAS[2]: _t("Memento corto (informativa)", "Short Memento (informative)")}),
    opcion("manual", "booleano", True, _t("Manual", "Manual"),
           _t("Carga al nacer el manual estricto de MiniHack (citas literales de la documentación).",
              "Loads at birth the strict MiniHack manual (literal quotes from the documentation).")),
    opcion("contrato", "entero", 1, _t("Contrato", "Contract"),
           _t("Reglas del adaptador: 1, las del encargo 63; 2, las comunes del núcleo nuevo (encargo 65).",
              "Adapter rules: 1, those of task 63; 2, the common ones of the new core (task 65)."),
           min=1, max=2),
]


def cargar_manual() -> Dict[str, Any]:
    """Manual estricto de MiniHack: hechos de su documentación, cada uno con su cita literal."""
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "minihack_manual.json"), encoding="utf-8") as f:
        datos = dict(json.load(f))
    return {"nombre": datos["nombre"], "fuentes": datos.get("fuentes", {}), "hechos": list(datos["hechos"]),
            "inventario": list(datos.get("inventario", INVENTARIO))}


def _dist(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def leer_contrato(contrato: Any) -> int:
    """El contrato pedido (1 o 2); ValueError si es otro."""
    c = int(contrato)
    if c not in CONTRATOS:
        raise ValueError(f"contrato desconocido: {contrato!r} (valen {CONTRATOS})")
    return c


class MundoMiniHack(Mundo):
    nombre = "minihack"
    perfil = PERFIL_MINIHACK

    def __init__(self, entorno: str = TAREAS[0], manual: Any = True, contrato: Any = 1, des_file: Optional[str] = None,
                 acciones: Optional[Tuple[int, ...]] = None, **_: Any) -> None:
        """``des_file`` y ``acciones``, solo para los tests: una sala propia (``MiniHack-Navigation-Custom-v0``) con las
        acciones de NetHack que se le den. No son opciones del mundo."""
        import gymnasium                     # dependencias solo de este mundo
        import minihack                      # noqa: F401  (registra las tareas en gymnasium)
        from nle import nethack
        self._gym = gymnasium
        self._nh = nethack
        self.entorno = str(entorno)
        self.usar_manual = manual is True or str(manual).lower() in ("1", "si", "sí", "true", "estricto")
        self.contrato = leer_contrato(contrato)
        self._des_file = des_file
        self._acciones_propias = tuple(acciones) if acciones is not None else None
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env: Any = None
        self._obs: Dict[str, Any] = {}
        self._acciones: Dict[int, int] = {}     # letra de NetHack -> índice de la acción en la tarea
        self.t = 0
        self.fin = False
        self.causa_fin: Optional[str] = None
        self.recompensa = 0.0
        self.orientacion: Pos = (0, 1)
        self._avance: Optional[bool] = None
        self._bajo_los_pies: Dict[Pos, str] = {}   # lo último visto en cada casilla (la propia la tapa el «@»)
        self._datos_vistos: Dict[Pos, Dict[str, Any]] = {}   # contrato 2, regla 3: los datos de eso último visto
        self._ultimos_vitales: Optional[Dict[str, float]] = None
        self._ultimo_inventario: Dict[str, float] = {"llave": 0.0}
        self._ultima_pos: Pos = (0, 0)
        self._cache: Optional[Tuple[Any, Dict[Pos, Tuple[str, Dict[str, Any]]]]] = None
        self.hitos: Dict[str, Any] = {}

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    def manual(self) -> Dict[str, Any]:
        return copy.deepcopy(self._manual)

    # --- ciclo de vida -------------------------------------------------------
    def _crear(self) -> None:
        extra: Dict[str, Any] = {}
        if self._des_file is not None:
            extra["des_file"] = self._des_file
        if self._acciones_propias is not None:
            extra["actions"] = self._acciones_propias
        self.env = self._gym.make(self.entorno, observation_keys=CLAVES_OBS, **extra)
        self._acciones = {int(a): i for i, a in enumerate(self.env.unwrapped.actions)}

    def reiniciar(self, semilla: Optional[int]) -> None:
        """Siembra NetHack (``seed(core, disp, reseed=False)``: misma semilla, mismo nivel y misma vida) y empieza."""
        if self.env is None:
            self._crear()
        if semilla is not None:
            s = int(semilla) % (2 ** 63)
            self.env.unwrapped.seed(s, s, reseed=False)
        self._obs, _ = self.env.reset()
        self.t, self.fin, self.causa_fin, self.recompensa = 0, False, None, 0.0
        self.orientacion, self._avance = (0, 1), None
        self._bajo_los_pies = {}
        self._datos_vistos = {}
        self._ultimos_vitales = None
        self._recordar()
        self.hitos = {"coger": 0, "aplicar": 0, "ataques": 0, "primera_llave": None, "puerta_abierta": None,
                      "visitadas": {self._pos()}, "recientes": [self._pos()], "dano": 0.0, "noop": 0}

    def cerrar(self) -> None:
        if self.env is not None:
            self.env.close()
            self.env = None

    # --- lectura de la observación --------------------------------------------
    def _bl(self, nombre: str) -> int:
        return int(self._obs["blstats"][getattr(self._nh, nombre)])

    def _pos(self) -> Pos:
        if self.fin:
            return self._ultima_pos      # al terminar, blstats está a cero
        return self._bl("NLE_BL_X"), self._bl("NLE_BL_Y")

    def clase_de_glifo(self, g: int) -> Optional[Tuple[str, Dict[str, Any]]]:
        """(clase, datos) con que se ve un glifo de NetHack, o None si no es nada (roca sin explorar, efectos)."""
        nh = self._nh
        if nh.glyph_is_pet(g):
            return "mascota", {"especie": str(nh.permonst(nh.glyph_to_mon(g)).mname)}
        if nh.glyph_is_invisible(g):
            return "monstruo", {"especie": "invisible"}
        if nh.glyph_is_monster(g):
            return "monstruo", {"especie": str(nh.permonst(nh.glyph_to_mon(g)).mname)}
        if nh.glyph_is_body(g):
            return "cadaver", {}
        if nh.glyph_is_statue(g):
            return "estatua", {}
        if nh.glyph_is_object(g):
            clase = nh.objclass(nh.glyph_to_obj(g))
            nombre = str(nh.OBJ_NAME(clase) or "")
            if nombre == "skeleton key":
                return "llave", {"objeto": nombre}
            return CLASES_OBJETO.get(ord(clase.oc_class), "objeto"), {"objeto": nombre}
        if nh.glyph_is_trap(g):
            return "trampa", {}
        if nh.glyph_is_cmap(g):
            c = int(nh.glyph_to_cmap(g))
            return (CMAP[c], {}) if c in CMAP else None
        return None

    def _pantalla(self) -> Dict[Pos, Tuple[str, Dict[str, Any]]]:
        """Cada casilla dibujada (sin la propia): (clase, datos). Se calcula una vez por observación."""
        if self._cache is not None and self._cache[0] is self._obs:
            return self._cache[1]
        glifos = self._obs["glyphs"]
        chars = self._obs["chars"]
        yo = self._pos()
        vistas: Dict[Pos, Tuple[str, Dict[str, Any]]] = {}
        filas, columnas = (chars != 32).nonzero()
        for fila, col in zip(filas.tolist(), columnas.tolist(), strict=True):
            if (col, fila) == yo:
                continue
            c = self.clase_de_glifo(int(glifos[fila, col]))
            if c is not None:
                vistas[(col, fila)] = c
        self._cache = (self._obs, vistas)
        return vistas

    def _recordar(self) -> None:
        """Lo último visto en cada casilla, para saber qué hay bajo los pies (NetHack lo tapa con el «@»)."""
        for pos, (clase, datos) in self._pantalla().items():
            self._bajo_los_pies[pos] = clase
            if self.contrato == 2:
                self._datos_vistos[pos] = datos

    def _inventario(self) -> Dict[str, float]:
        if self.fin:
            return dict(self._ultimo_inventario)
        llaves = 0
        for linea in self._obs.get("inv_strs", []):
            texto = bytes(linea).split(b"\0", 1)[0].decode("utf-8", "replace")
            if not texto:
                break
            if LLAVE_EN_INVENTARIO.search(texto):    # sin identificar se lee «key» (identificada, «skeleton key»)
                llaves += 1
        return {"llave": float(llaves)}

    def _vitales(self) -> Dict[str, float]:
        """Al terminar, NLE pone blstats a cero: se conservan las últimas constantes (salvo la vitalidad, a 0 si murió)."""
        if self.fin and self._ultimos_vitales is not None:
            return {**self._ultimos_vitales, **({"vitalidad": 0.0} if self.causa_fin == "muerte" else {})}
        muerto = self.causa_fin == "muerte"
        hp, hpmax = self._bl("NLE_BL_HP"), max(1, self._bl("NLE_BL_HPMAX"))
        comida = 100.0 * HAMBRE_A_NUEVE.get(self._bl("NLE_BL_HUNGER"), 9) / 9.0
        if self.contrato == 2:
            comida = min(comida, self._saciedad())
        return {"vitalidad": 0.0 if muerto else round(100.0 * hp / hpmax, 2), "comida": round(comida, 2),
                "alimentacion": round(comida, 2), "energia": 100.0, "descanso": 100.0}

    def _saciedad(self) -> float:
        """Contrato 2, regla 2: la comida que da el tiempo del episodio, de 50 al empezar a 0 al agotarlo (D19)."""
        max_pasos = max(1, int(self.env.unwrapped._max_episode_steps))
        return SACIEDAD_INICIAL * max(0.0, 1.0 - self.t / max_pasos)

    def _vitales_al_terminar(self, vitales: Dict[str, float]) -> Dict[str, float]:
        """Contrato 2, regla 2: llegar a la meta sacia (comida y alimentación a 100)."""
        if self.contrato == 2 and self.causa_fin == "meta":
            return {**vitales, "comida": 100.0, "alimentacion": 100.0}
        return vitales

    def _proximidad(self, d: int) -> float:
        if d <= 1:
            return 1.0
        if self.contrato == 2:
            return LEJOS * max(0.0, 1.0 - d / ALCANCE)    # regla 1: menos de 0,9 a más de una casilla
        return max(0.0, 1.0 - d / ALCANCE)

    def _delante(self) -> Optional[Dict[str, Any]]:
        x, y = self._pos()
        p = (x + self.orientacion[0], y + self.orientacion[1])
        c = self._pantalla().get(p)
        if c is None or (self.contrato == 2 and c[0] in NO_COSAS):    # regla 5: pared y suelo son terreno
            return None
        return {"id": f"{c[0]}_{p[0]}_{p[1]}", "clase": c[0]}

    # --- percepción ----------------------------------------------------------
    def observar(self) -> Observacion:
        aqui = self._pos()
        vistas = self._pantalla()
        entidades: List[Entidad] = []
        orden = sorted(vistas.items(), key=lambda kv: (_dist(aqui, kv[0]), kv[0]))
        for pos, (clase, datos) in orden:
            if clase in NO_COSAS:
                continue
            d = _dist(aqui, pos)
            entidades.append(Entidad(f"{clase}_{pos[0]}_{pos[1]}", clase,
                                     {"proximidad": self._proximidad(d), "agente": 1.0 if clase in CRIATURAS else 0.0},
                                     {"pos": pos, **datos}))
        bajo = self._bajo_los_pies.get(aqui) if self.contrato == 2 and not self.fin else None
        if bajo is not None and bajo not in NO_COSAS:    # regla 3: lo que hay bajo el cuerpo se percibe
            entidades.append(Entidad(f"{bajo}_{aqui[0]}_{aqui[1]}", bajo, {"proximidad": 1.0, "agente": 0.0},
                                     {**self._datos_vistos.get(aqui, {}), "pos": aqui, "bajo": True}))
        for (dx, dy), _ in MOVIMIENTOS.values():
            p = (aqui[0] + dx, aqui[1] + dy)
            c = vistas.get(p)
            if c is not None and (c[0] in TRANSITABLES or c[0] in OBJETOS):
                entidades.append(Entidad(f"celda_{p[0]}_{p[1]}", SUELO, {"lugar": 1.0, "proximidad": 1.0}, {"pos": p}))
        mensaje = bytes(self._obs.get("message", b"")).split(b"\0", 1)[0].decode("utf-8", "replace")
        return Observacion(ubicacion=f"celda_{aqui[0]}_{aqui[1]}", entidades=entidades,
                           vitales=self._vitales_al_terminar(self._vitales()), inventario=self._inventario(),
                           cuerpo={"orientacion": self.orientacion, "delante": self._delante(),
                                   "casillas": {p: c[0] for p, c in vistas.items()}, "avance": self._avance},
                           mensaje=mensaje)

    # --- registro (D3) y cuerpo (D10) ----------------------------------------
    def registro(self) -> Registro:
        """El cuerpo cuadrícula de Crafter (con ``apply`` para USAR en las tareas que lo tienen) y los generales opcionales
        que monta Crafter. Sin Componentes ni estrategias propios."""
        prims = self.primitivas()
        sobre_cosa = APLICAR in prims or any(p.split("_", 1)[0] in ACTOS_DIRIGIDOS for p in prims)
        cuerpo = CuerpoMiniHack(MAX_SINERGIA) if sobre_cosa else Cuadricula(max_sinergia=MAX_SINERGIA)
        return Registro(cuerpo=cuerpo, opcionales=["Apetencia", "Amenaza", "Afrontar", "Proteger"])

    # --- acción --------------------------------------------------------------
    def verbos(self) -> Set[Verbo]:
        verbos = {Verbo.MOVER, Verbo.COMER, Verbo.ATACAR}
        if self._puede(COGER_NH):
            verbos.add(Verbo.COGER)
        if self._puede(APLICAR_NH) or self._actos_dirigidos():
            verbos.add(Verbo.USAR)
        if self.contrato == 2 and (self._puede(BUSCAR_NH) or self._puede(ESPERAR_NH)):
            verbos.add(Verbo.ESPERAR)   # regla 7: el mundo tiene esperar (``noop`` busca o espera, regla 4)
        return verbos

    def _actos_dirigidos(self) -> List[str]:
        """Regla 7: los actos dirigidos (abrir, golpear) que la tarea trae, solo con el contrato 2."""
        if self.contrato != 2:
            return []
        return [acto for acto, letra in ACTOS_DIRIGIDOS.items() if self._puede(letra)]

    def _puede(self, letra: int) -> bool:
        if self.env is None:
            self._crear()
        return letra in self._acciones

    def primitivas(self) -> List[str]:
        prims = list(MOVIMIENTOS) + [HACER, NADA]
        prims += [APLICAR] if self._puede(APLICAR_NH) else []
        return prims + [f"{acto}_{m.split('_', 1)[1]}" for acto in self._actos_dirigidos() for m in MOVIMIENTOS]

    def acciones_nativas(self) -> int:
        """Solo para el agente aleatorio de la medición: cuántas acciones tiene la tarea (las de MiniHack, con diagonales)."""
        if self.env is None:
            self._crear()
        return len(self._acciones)

    def paso_nativo(self, indice: int) -> None:
        """Solo para el agente aleatorio de la medición: una acción de la tarea por su índice."""
        self._paso_nh(indice)

    def _paso_nh(self, indice: int) -> None:
        if self.fin:
            return
        antes_hp = self._bl("NLE_BL_HP")
        self._ultimos_vitales = self._vitales()
        self._ultimo_inventario = self._inventario()
        self._ultima_pos = self._pos()
        self._obs, recompensa, terminado, truncado, info = self.env.step(indice)
        self.t += 1
        self.recompensa += float(recompensa)
        if not terminado:
            self.hitos["dano"] += max(0, antes_hp - self._bl("NLE_BL_HP"))
        estado = info.get("end_status")
        if terminado:
            self.fin = True
            muerte = estado == self.env.unwrapped.StepStatus.DEATH
            abortado = estado == self.env.unwrapped.StepStatus.ABORTED
            # NLE termina con ABORTED al agotar ``max_episode_steps`` (no lo da como truncado): es el tiempo.
            tiempo = abortado and self.t >= int(self.env.unwrapped._max_episode_steps)
            self.causa_fin = ("muerte" if muerte else "tiempo" if tiempo else "abortado" if abortado else "meta" if recompensa > 0
                              else "trampa" if recompensa < 0 else "otra")
        elif truncado:
            self.fin, self.causa_fin = True, "tiempo"
        if not self.fin:
            self._recordar()
            p = self._pos()
            self.hitos["visitadas"].add(p)
            self.hitos["recientes"] = (self.hitos["recientes"] + [p])[-60:]

    def _letra(self, letra: int) -> None:
        self._paso_nh(self._acciones[letra])

    def _primitiva(self, primitiva: str) -> None:
        """Una primitiva del cuerpo en el juego. ``do`` y ``apply`` se resuelven aquí (ver el docstring del módulo)."""
        if primitiva in MOVIMIENTOS:
            (dx, dy), letra = MOVIMIENTOS[primitiva]
            self.orientacion = (dx, dy)
            desde = self._pos()
            delante = self._pantalla().get((desde[0] + dx, desde[1] + dy))
            if delante is not None and delante[0] in CRIATURAS:
                self.hitos["ataques"] += 1
            self._letra(letra)
            self._avance = not self.fin and self._pos() != desde
        elif primitiva == HACER:
            aqui = self._pos()
            if self._puede(COGER_NH) and self._bajo_los_pies.get(aqui) in OBJETOS:
                self._coger()
                return
            frente = (aqui[0] + self.orientacion[0], aqui[1] + self.orientacion[1])
            cosa = self._pantalla().get(frente)
            nombre = next(k for k, v in MOVIMIENTOS.items() if v[0] == self.orientacion)
            self._primitiva(nombre)
            if not self.fin and self._puede(COGER_NH) and cosa is not None and cosa[0] in OBJETOS and self._pos() == frente:
                self._coger()
        elif primitiva == APLICAR and self._puede(APLICAR_NH):
            self.hitos["aplicar"] += 1
            self._letra(APLICAR_NH)
            if self.hitos["puerta_abierta"] is None and not self.fin and self._delante_es("puerta_abierta", "suelo"):
                self.hitos["puerta_abierta"] = self.t
        elif "_" in primitiva and primitiva.split("_", 1)[0] in self._actos_dirigidos() and f"move_{primitiva.split('_', 1)[1]}" in MOVIMIENTOS:
            self._acto_dirigido(primitiva)
        # ``noop``: con el contrato 1 no toca el juego (NetHack va por turnos; estas tareas no tienen la acción de
        # esperar). Con el 2 (regla 4), busca o espera si la tarea tiene esa acción.
        elif primitiva == NADA:
            self.hitos["noop"] += 1
            if self.contrato == 2:
                espera = next((x for x in (BUSCAR_NH, ESPERAR_NH) if self._puede(x)), None)
                if espera is not None:
                    self._letra(espera)

    def _acto_dirigido(self, primitiva: str) -> None:
        """Regla 7: abrir o golpear hacia una dirección. El cuerpo queda mirando hacia ella; si el juego pregunta la
        dirección (``In what direction?``), se contesta con la de la primitiva (un paso más de la tarea)."""
        acto, direccion = primitiva.split("_", 1)
        (dx, dy), letra_dir = MOVIMIENTOS[f"move_{direccion}"]
        self.orientacion = (dx, dy)
        self._letra(ACTOS_DIRIGIDOS[acto])
        if not self.fin and "direction" in self._mensaje().lower():
            self._letra(letra_dir)
        if acto == "open" and self.hitos["puerta_abierta"] is None and not self.fin and self._delante_es("puerta_abierta", "suelo"):
            self.hitos["puerta_abierta"] = self.t

    def _mensaje(self) -> str:
        return bytes(self._obs.get("message", b"")).split(b"\0", 1)[0].decode("utf-8", "replace")

    def _delante_es(self, *clases: str) -> bool:
        """Solo para el diagnóstico: la clase de la casilla de delante tal como se ve (también pared o suelo)."""
        x, y = self._pos()
        c = self._pantalla().get((x + self.orientacion[0], y + self.orientacion[1]))
        return c is not None and c[0] in clases

    def _coger(self) -> None:
        aqui = self._pos()
        self.hitos["coger"] += 1
        self._letra(COGER_NH)
        if not self.fin and self._inventario()["llave"] > 0:
            self._bajo_los_pies.pop(aqui, None)
            if self.hitos["primera_llave"] is None:
                self.hitos["primera_llave"] = self.t

    def _cosa_delante(self) -> Optional[Dict[str, Any]]:
        d = self._delante()
        return None if d is None else {"clase": d["clase"]}

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        """Ejecuta las primitivas en orden (hasta el fin del episodio) y mide antes y después. ``exito`` queda en True:
        juzga el Motor del cuerpo con ``medidas``."""
        vitales_antes = self._vitales_al_terminar(self._vitales())
        inventario_antes = self._inventario()
        self._avance = None
        ejecutadas, delante_antes = 0, None
        for primitiva in primitivas:
            if self.fin:
                break
            delante_antes = self._cosa_delante()
            self._primitiva(primitiva)
            ejecutadas += 1
        vitales = self._vitales_al_terminar(self._vitales())
        delta = {k: round(vitales[k] - vitales_antes[k], 2) for k in ("vitalidad", "comida", "alimentacion")
                 if vitales[k] != vitales_antes[k]}
        inventario = self._inventario()
        obtenido = "llave" if inventario["llave"] > inventario_antes["llave"] else None
        return Efecto(True, delta, obtenido=obtenido, muerte=self.causa_fin == "muerte",
                      medidas={"inventario_antes": inventario_antes, "inventario_despues": inventario,
                               "objetos": list(INVENTARIO), "avance": self._avance, "ejecutadas": ejecutadas,
                               "delante_antes": delante_antes, "delante_despues": self._cosa_delante()})

    def terminado(self) -> bool:
        return self.fin

    # --- diagnóstico, solo para medir ----------------------------------------
    def diagnostico(self) -> Dict[str, Any]:
        """Solo para medir: el organismo no lo lee."""
        h = self.hitos
        return {"pos": list(self._pos()), "recompensa": round(self.recompensa, 4), "causa_fin": self.causa_fin,
                "exito": self.causa_fin == "meta", "pasos": self.t,
                "max_pasos": int(self.env.unwrapped._max_episode_steps) if self.env is not None else None,
                "coger": h.get("coger", 0), "aplicar": h.get("aplicar", 0), "ataques": h.get("ataques", 0),
                "primera_llave": h.get("primera_llave"), "puerta_abierta": h.get("puerta_abierta"),
                "dano": h.get("dano", 0.0), "noop": h.get("noop", 0),
                "casillas_visitadas": len(h.get("visitadas", ())), "casillas_ultimas_60": len(set(h.get("recientes", ())))}

    def error_posicion(self) -> int:
        return 0     # la posición la da blstats: no hay integración de trayectoria

    def puntuacion(self) -> Dict[str, Any]:
        return {"exito": self.causa_fin == "meta", "recompensa": round(self.recompensa, 4), "pasos": self.t,
                "causa_fin": self.causa_fin}

    def vista(self) -> str:
        vistas = self._pantalla()
        if not vistas:
            return f"paso {self.t}"
        xs = [p[0] for p in vistas] + [self._pos()[0]]
        ys = [p[1] for p in vistas] + [self._pos()[1]]
        filas = []
        for y in range(min(ys), max(ys) + 1):
            fila = ""
            for x in range(min(xs), max(xs) + 1):
                if (x, y) == self._pos():
                    fila += "@"
                else:
                    c = vistas.get((x, y))
                    fila += " " if c is None else LETRA.get(c[0], "o" if c[0] in OBJETOS else "?")
            filas.append(fila)
        v = self._vitales()
        return "\n".join(filas) + f"\n{self.entorno} · paso {self.t} · vitalidad {v['vitalidad']}"
