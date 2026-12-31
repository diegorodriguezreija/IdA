"""Entorno del prado solar (encargo 98): mapa de 96 × 96 con suelo abierto, rocas y árboles que proyectan sombras
móviles a lo largo del día (300 pasos, con noche), y cuerpo con batería de 0 a 100.

Sin dependencias externas, determinista por semilla y < 0,2 ms por paso.
"""

from __future__ import annotations

import collections
import math
import random
from typing import Any, Dict, List, Optional, Set, Tuple

Pos = Tuple[int, int]

# Geometría del mapa y ciclo diario
LADO_MAPA = 96
DURACION_DIA = 300
PASOS_LUZ = 180
LONGITUD_DEFECTO = 6000

RADIO_DIA = 4
RADIO_NOCHE = 2

# Clases de casillas y obstáculos
SOL = "sol"
SOMBRA = "sombra"
ROCA = "roca"
ARBOL = "arbol"
ABIERTO = "abierto"

# Batería y calibrado de descarga sin sol (punto 3: ~0,7 d moviéndose, ~1,5 d parada, ~3,0 d suspendida)
BATERIA_MAX = 100.0
PASOS_SIN_SOL_MOV = 210          # 0,7 * 300
PASOS_SIN_SOL_PARADA = 450       # 1,5 * 300
PASOS_SIN_SOL_SUSPENDIDA = 900   # 3,0 * 300

GASTO_MOV_DEFECTO = BATERIA_MAX / PASOS_SIN_SOL_MOV
GASTO_PARADA_DEFECTO = BATERIA_MAX / PASOS_SIN_SOL_PARADA
GASTO_SUSPENDIDA_DEFECTO = BATERIA_MAX / PASOS_SIN_SOL_SUSPENDIDA

# Carga fotovoltaica en casilla al sol (mayor a mediodía que al amanecer/atardecer)
CARGA_SOL_MEDIODIA_DEFECTO = 0.30
CARGA_SOL_BASE_FRAC = 0.15

# Cobertura de rocas y árboles y altura de proyección de sombra
ROCAS_FRAC_MIN = 0.030
ROCAS_FRAC_MAX = 0.045
ARBOLES_FRAC_MIN_DEFECTO = 0.180
ARBOLES_FRAC_MAX_DEFECTO = 0.330

ALTURA_SOMBRA_ROCA = 1.8
ALTURA_SOMBRA_ARBOL_DEFECTO = 5.5

# Acciones primitivas compatibles con Cuadricula(locomocion="directa")
ACCIONES: Tuple[str, ...] = (
    "move_left",
    "move_right",
    "move_up",
    "move_down",
    "do",
    "sleep",
    "noop",
)
MOVIMIENTOS: Dict[str, Pos] = {
    "move_left": (-1, 0),
    "move_right": (1, 0),
    "move_up": (0, -1),
    "move_down": (0, 1),
}
DIRECCIONES: Tuple[Pos, ...] = ((-1, 0), (1, 0), (0, -1), (0, 1))


def elevacion_solar_en(paso_dia: int) -> float:
    """Elevación normalizada en ``[0, 1]`` para ``paso_dia`` en ``0..DURACION_DIA-1`` (0 de noche, 1 a mediodía)."""
    if paso_dia < 0 or paso_dia >= PASOS_LUZ:
        return 0.0
    u = (paso_dia + 0.5) / PASOS_LUZ
    return math.sin(math.pi * u)


def vector_sombra_en(paso_dia: int) -> Tuple[float, float, float]:
    """Devuelve ``(sx, sy, alargamiento)``: dirección unitaria hacia donde cae la sombra y factor de longitud.
    Por la mañana el sol está al Este y la sombra apunta al Oeste-Noroeste (larga); a mediodía apunta al Norte (corta);
    por la tarde el sol está al Oeste y la sombra apunta al Este-Noreste (larga)."""
    if paso_dia < 0 or paso_dia >= PASOS_LUZ:
        return (0.0, 0.0, 0.0)
    u = (paso_dia + 0.5) / PASOS_LUZ
    elev = math.sin(math.pi * u)
    angulo = (u - 0.5) * (5.0 * math.pi / 6.0)   # de -75° (Oeste-Noroeste) a +75° (Este-Noreste)
    sx = math.sin(angulo)
    sy = -math.cos(angulo)
    alarg = 0.40 + 1.80 * (1.0 - elev)           # 0,40 a mediodía; 2,20 al amanecer y al atardecer
    return (sx, sy, alarg)


def _construir_tabla_rayos(
    altura_arbol: float,
    altura_roca: float = ALTURA_SOMBRA_ROCA,
) -> Tuple[Tuple[Tuple[int, int, bool], ...], ...]:
    """Para cada ``paso_dia`` diurno ``0..PASOS_LUZ-1``, precalcula los desplazamientos ``(ox, oy, solo_arbol)`` desde
    una casilla hacia el sol. Si ``obstaculos[x + ox][y + oy]`` contiene un árbol (o una roca cuando ``not solo_arbol``),
    ese obstáculo proyecta sombra sobre ``(x, y)``."""
    tabla: List[Tuple[Tuple[int, int, bool], ...]] = []
    for pd in range(PASOS_LUZ):
        sx, sy, alarg = vector_sombra_en(pd)
        # Hacia la fuente solar es la dirección opuesta a la caída de la sombra
        rx, ry = -sx, -sy
        alcance_arbol = altura_arbol * alarg
        alcance_roca = altura_roca * alarg

        # Muestreo fino a lo largo del rayo para no dejar rendijas diagonales
        mejor_por_celda: Dict[Pos, float] = {}
        dist = 0.65
        while dist <= alcance_arbol + 1e-6:
            ox = int(round(rx * dist))
            oy = int(round(ry * dist))
            if (ox, oy) != (0, 0):
                prev = mejor_por_celda.get((ox, oy))
                if prev is None or dist < prev:
                    mejor_por_celda[(ox, oy)] = dist
            dist += 0.35

        entradas: List[Tuple[float, int, int, bool]] = []
        for (ox, oy), d_min in mejor_por_celda.items():
            solo_arbol = d_min > alcance_roca + 0.15
            entradas.append((d_min, ox, oy, solo_arbol))
        entradas.sort()
        tabla.append(tuple((ox, oy, solo_arb) for _, ox, oy, solo_arb in entradas))
    return tuple(tabla)


_CACHE_RAYOS: Dict[Tuple[float, float], Tuple[Tuple[Tuple[int, int, bool], ...], ...]] = {}


def obtener_tabla_rayos(
    altura_arbol: float = ALTURA_SOMBRA_ARBOL_DEFECTO,
    altura_roca: float = ALTURA_SOMBRA_ROCA,
) -> Tuple[Tuple[Tuple[int, int, bool], ...], ...]:
    clave = (round(float(altura_arbol), 3), round(float(altura_roca), 3))
    res = _CACHE_RAYOS.get(clave)
    if res is None:
        res = _construir_tabla_rayos(clave[0], clave[1])
        _CACHE_RAYOS[clave] = res
    return res


class EntornoPradoSolar:
    """Entorno determinista de 96 × 96 del prado solar."""

    def __init__(
        self,
        longitud: int = LONGITUD_DEFECTO,
        *,
        carga_mediodia: float = CARGA_SOL_MEDIODIA_DEFECTO,
        arboles_frac_rango: Tuple[float, float] = (ARBOLES_FRAC_MIN_DEFECTO, ARBOLES_FRAC_MAX_DEFECTO),
        rocas_frac_rango: Tuple[float, float] = (ROCAS_FRAC_MIN, ROCAS_FRAC_MAX),
        altura_sombra_arbol: float = ALTURA_SOMBRA_ARBOL_DEFECTO,
        gasto_mov: float = GASTO_MOV_DEFECTO,
        gasto_parada: float = GASTO_PARADA_DEFECTO,
        gasto_suspendida: float = GASTO_SUSPENDIDA_DEFECTO,
    ) -> None:
        if int(longitud) <= 0:
            raise ValueError(f"longitud debe ser positiva, recibido {longitud}")
        if float(carga_mediodia) < 0.0:
            raise ValueError(f"carga_mediodia debe ser >= 0, recibido {carga_mediodia}")
        f_min, f_max = float(arboles_frac_rango[0]), float(arboles_frac_rango[1])
        if not (0.0 <= f_min <= f_max <= 0.60):
            raise ValueError(f"arboles_frac_rango inválido: {arboles_frac_rango}")
        r_min, r_max = float(rocas_frac_rango[0]), float(rocas_frac_rango[1])
        if not (0.0 <= r_min <= r_max <= 0.40):
            raise ValueError(f"rocas_frac_rango inválido: {rocas_frac_rango}")

        self.longitud = int(longitud)
        self.lado = LADO_MAPA
        self.carga_mediodia = float(carga_mediodia)
        self.arboles_frac_rango = (f_min, f_max)
        self.rocas_frac_rango = (r_min, r_max)
        self.altura_sombra_arbol = float(altura_sombra_arbol)
        self.gasto_mov = float(gasto_mov)
        self.gasto_parada = float(gasto_parada)
        self.gasto_suspendida = float(gasto_suspendida)

        self._rayos = obtener_tabla_rayos(self.altura_sombra_arbol, ALTURA_SOMBRA_ROCA)

        self.rng = random.Random(0)
        self.obstaculos: List[List[str]] = []
        self.rocas_pos: Set[Pos] = set()
        self.arboles_pos: Set[Pos] = set()

        self.pos: Pos = (0, 0)
        self.orientacion: Pos = (0, 1)
        self.bateria: float = BATERIA_MAX
        self.suspendido: bool = False
        self.paso: int = 0
        self.terminado: bool = False
        self.causa_muerte: Optional[str] = None

        self.registro: Dict[str, Any] = {}

    # --- ciclo solar y consultas de luz / sombra -----------------------------
    def paso_del_dia(self) -> int:
        return self.paso % DURACION_DIA

    def es_dia(self) -> bool:
        return self.paso_del_dia() < PASOS_LUZ

    def radio_vista(self) -> int:
        return RADIO_DIA if self.es_dia() else RADIO_NOCHE

    def esta_al_sol_en(self, x: int, y: int, paso_consulta: Optional[int] = None) -> bool:
        """True si ``(x, y)`` es suelo abierto y recibe sol directo en ``paso_consulta`` (por defecto, ``self.paso``)."""
        if not (0 <= x < self.lado and 0 <= y < self.lado):
            return False
        if self.obstaculos[x][y] != ABIERTO:
            return False
        inst = self.paso if paso_consulta is None else int(paso_consulta)
        pd = inst % DURACION_DIA
        if pd >= PASOS_LUZ:
            return False
        lado = self.lado
        obs_grid = self.obstaculos
        for ox, oy, solo_arb in self._rayos[pd]:
            nx, ny = x + ox, y + oy
            if 0 <= nx < lado and 0 <= ny < lado:
                celda = obs_grid[nx][ny]
                if celda == ARBOL or (not solo_arb and celda == ROCA):
                    return False
        return True

    def clase_casilla(self, x: int, y: int, paso_consulta: Optional[int] = None) -> str:
        """Clase visible de la casilla ``(x, y)``: ``sol``, ``sombra``, ``roca`` o ``arbol``."""
        celda = self.obstaculos[x][y]
        if celda == ROCA:
            return ROCA
        if celda == ARBOL:
            return ARBOL
        return SOL if self.esta_al_sol_en(x, y, paso_consulta) else SOMBRA

    def tasa_carga_en(self, paso_consulta: Optional[int] = None) -> float:
        """Carga solar bruta por paso en una casilla al sol (mayor a mediodía que al amanecer o al atardecer)."""
        inst = self.paso if paso_consulta is None else int(paso_consulta)
        pd = inst % DURACION_DIA
        if pd >= PASOS_LUZ:
            return 0.0
        elev = elevacion_solar_en(pd)
        return self.carga_mediodia * (CARGA_SOL_BASE_FRAC + (1.0 - CARGA_SOL_BASE_FRAC) * elev)

    def luz_en_casilla(self, pos: Optional[Pos] = None, paso_consulta: Optional[int] = None) -> float:
        """Luz percibida en ``pos`` (por defecto, la propia casilla): codifica la claridad del día sin revelar el paso.
        - De noche: ``0.0``.
        - En sombra diurna: luz difusa ``0.03 .. 0.15`` según la altura solar.
        - Al sol directo: ``0.20 .. 1.00`` según la altura solar (máxima a mediodía)."""
        p = self.pos if pos is None else pos
        inst = self.paso if paso_consulta is None else int(paso_consulta)
        pd = inst % DURACION_DIA
        if pd >= PASOS_LUZ:
            return 0.0
        elev = elevacion_solar_en(pd)
        if self.esta_al_sol_en(p[0], p[1], inst):
            return round(0.20 + 0.80 * elev, 4)
        return round(0.03 + 0.12 * elev, 4)

    def es_transitable(self, pos: Pos) -> bool:
        x, y = pos
        return 0 <= x < self.lado and 0 <= y < self.lado and self.obstaculos[x][y] == ABIERTO

    def casilla_delante(self) -> Optional[Pos]:
        nx = self.pos[0] + self.orientacion[0]
        ny = self.pos[1] + self.orientacion[1]
        if 0 <= nx < self.lado and 0 <= ny < self.lado:
            return (nx, ny)
        return None

    # --- generación determinista del mapa y comprobación de conectividad -----
    def reiniciar(self, semilla: Optional[int]) -> None:
        self.rng = random.Random(0 if semilla is None else int(semilla))
        self.paso = 0
        self.terminado = False
        self.causa_muerte = None
        self.bateria = BATERIA_MAX
        self.suspendido = False
        self.orientacion = (0, 1)

        self._generar_mapa()
        self._colocar_robot()

        self.registro = {
            "pasos": 0,
            "pasos_al_sol": 0,
            "pasos_en_sombra": 0,
            "pasos_mov": 0,
            "pasos_parada": 0,
            "pasos_suspendida": 0,
            "carga_solar_total": 0.0,
            "gasto_total": 0.0,
            "n_rocas": len(self.rocas_pos),
            "n_arboles": len(self.arboles_pos),
            "causa_muerte": None,
        }

    def _grupo_aisla_zona(self, grupo: Set[Pos]) -> bool:
        """True si volver intransitable ``grupo`` desconectaría entre sí a sus casillas abiertas vecinas."""
        frontera: List[Pos] = []
        vistos_f: Set[Pos] = set()
        for gx, gy in grupo:
            for dx, dy in DIRECCIONES:
                nx, ny = gx + dx, gy + dy
                np = (nx, ny)
                if np not in grupo and np not in vistos_f and self.es_transitable(np):
                    vistos_f.add(np)
                    frontera.append(np)
        if not frontera:
            return True
        if len(frontera) == 1:
            return False

        pendientes = set(frontera[1:])
        visitados: Set[Pos] = {frontera[0]}
        cola: collections.deque[Pos] = collections.deque([frontera[0]])
        while cola and pendientes:
            cx, cy = cola.popleft()
            for dx, dy in DIRECCIONES:
                nx, ny = cx + dx, cy + dy
                np = (nx, ny)
                if np not in visitados and np not in grupo and self.es_transitable(np):
                    visitados.add(np)
                    pendientes.discard(np)
                    cola.append(np)
        return bool(pendientes)

    def comprobar_conectividad_transitable(self) -> bool:
        """Comprueba por BFS completo que todas las casillas abiertas del mapa forman una única componente conexa."""
        abiertas = [
            (x, y)
            for x in range(self.lado)
            for y in range(self.lado)
            if self.obstaculos[x][y] == ABIERTO
        ]
        if not abiertas:
            return False
        vis: Set[Pos] = {abiertas[0]}
        cola: collections.deque[Pos] = collections.deque([abiertas[0]])
        while cola:
            px, py = cola.popleft()
            for dx, dy in DIRECCIONES:
                nx, ny = px + dx, py + dy
                np = (nx, ny)
                if np not in vis and self.es_transitable(np):
                    vis.add(np)
                    cola.append(np)
        return len(vis) == len(abiertas)

    def _colocar_grupos(
        self,
        clase_obs: str,
        objetivo_celdas: int,
        tam_min: int,
        tam_max: int,
        destino_set: Set[Pos],
    ) -> None:
        lado = self.lado
        rng = self.rng
        total_mapa = lado * lado
        intentos = 0
        max_intentos = max(1500, objetivo_celdas * 8)
        while len(destino_set) < objetivo_celdas and intentos < max_intentos:
            intentos += 1
            sx = rng.randrange(lado)
            sy = rng.randrange(lado)
            if self.obstaculos[sx][sy] != ABIERTO:
                continue
            faltan = objetivo_celdas - len(destino_set)
            tam = min(faltan, rng.randint(tam_min, tam_max))
            grupo: List[Pos] = [(sx, sy)]
            en_grupo: Set[Pos] = {(sx, sy)}
            while len(grupo) < tam:
                frontera: List[Pos] = []
                for gx, gy in grupo:
                    for dx, dy in DIRECCIONES:
                        nx, ny = gx + dx, gy + dy
                        np = (nx, ny)
                        if 0 <= nx < lado and 0 <= ny < lado and np not in en_grupo and self.obstaculos[nx][ny] == ABIERTO:
                            frontera.append(np)
                if not frontera:
                    break
                elegida = rng.choice(frontera)
                grupo.append(elegida)
                en_grupo.add(elegida)

            # Impedir que todo el mapa quede sin suelo abierto
            if len(self.rocas_pos) + len(self.arboles_pos) + len(en_grupo) >= total_mapa - 100:
                break
            if self._grupo_aisla_zona(en_grupo):
                continue
            for gx, gy in en_grupo:
                self.obstaculos[gx][gy] = clase_obs
                destino_set.add((gx, gy))

    def _generar_mapa(self) -> None:
        lado = self.lado
        rng = self.rng
        self.obstaculos = [[ABIERTO for _ in range(lado)] for _ in range(lado)]
        self.rocas_pos = set()
        self.arboles_pos = set()
        total = lado * lado

        obj_rocas = int(round(total * rng.uniform(self.rocas_frac_rango[0], self.rocas_frac_rango[1])))
        obj_arboles = int(round(total * rng.uniform(self.arboles_frac_rango[0], self.arboles_frac_rango[1])))

        # 1) Grupos compactos de rocas (3 a 7 casillas)
        self._colocar_grupos(ROCA, obj_rocas, 3, 7, self.rocas_pos)
        # 2) Bosquecillos de árboles (3 a 8 casillas, 70 %) + árboles sueltos o parejas (1 a 2 casillas, 30 %)
        obj_bosque = int(round(obj_arboles * 0.70))
        self._colocar_grupos(ARBOL, obj_bosque, 3, 8, self.arboles_pos)
        self._colocar_grupos(ARBOL, obj_arboles, 1, 2, self.arboles_pos)

    def _colocar_robot(self) -> None:
        candidatas = [
            (x, y)
            for x in range(8, self.lado - 8)
            for y in range(8, self.lado - 8)
            if self.obstaculos[x][y] == ABIERTO
        ]
        if not candidatas:
            candidatas = [
                (x, y)
                for x in range(self.lado)
                for y in range(self.lado)
                if self.obstaculos[x][y] == ABIERTO
            ]
        self.pos = self.rng.choice(candidatas)

    # --- paso del entorno ----------------------------------------------------
    def step(self, accion: str) -> Dict[str, Any]:
        if accion not in ACCIONES:
            raise ValueError(f"Acción desconocida: {accion!r}")
        if self.terminado:
            return {"avance": False, "al_sol": False, "carga": 0.0, "gasto": 0.0}

        avance = False
        suspendido_paso = False

        if accion == "sleep":
            suspendido_paso = True
            self.suspendido = True
        else:
            self.suspendido = False
            if accion in MOVIMIENTOS:
                dx, dy = MOVIMIENTOS[accion]
                self.orientacion = (dx, dy)
                destino = (self.pos[0] + dx, self.pos[1] + dy)
                if self.es_transitable(destino):
                    self.pos = destino
                    avance = True

        # Balance energético en la casilla ocupada durante este paso
        al_sol = self.esta_al_sol_en(self.pos[0], self.pos[1], self.paso)
        carga = self.tasa_carga_en(self.paso) if al_sol else 0.0

        if suspendido_paso:
            gasto = self.gasto_suspendida
            self.registro["pasos_suspendida"] += 1
        elif avance:
            gasto = self.gasto_mov
            self.registro["pasos_mov"] += 1
        else:
            gasto = self.gasto_parada
            self.registro["pasos_parada"] += 1

        if al_sol:
            self.registro["pasos_al_sol"] += 1
        else:
            self.registro["pasos_en_sombra"] += 1

        self.registro["carga_solar_total"] = round(float(self.registro["carga_solar_total"]) + carga, 4)
        self.registro["gasto_total"] = round(float(self.registro["gasto_total"]) + gasto, 4)

        self.bateria = min(BATERIA_MAX, max(0.0, self.bateria + carga - gasto))

        self.paso += 1
        self.registro["pasos"] = self.paso

        if self.bateria <= 1e-9:
            self.bateria = 0.0
            self.terminado = True
            self.causa_muerte = "bateria"
            self.registro["causa_muerte"] = "bateria"
        elif self.paso >= self.longitud:
            self.terminado = True

        return {"avance": avance, "al_sol": al_sol, "carga": round(carga, 4), "gasto": round(gasto, 4)}
