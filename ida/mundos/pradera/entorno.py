"""Entorno de la pradera (fase 2): paisaje, recursos, lobos, día/noche, sueño y necesidades.

Especificación congelada: ``docs/propuestas/pradera.md`` (19/12/2026).
Sin dependencias externas, sin dibujo, determinista por semilla y < 1 ms por paso.
"""

from __future__ import annotations

import collections
import dataclasses
import random
from typing import Any, Dict, List, Optional, Set, Tuple

Pos = Tuple[int, int]

# Constantes fijadas en la especificación (no se calibran)
LADO_MAPA = 96
DURACION_DIA = 300
PASOS_LUZ = 180
RADIO_DIA = 4
RADIO_NOCHE = 2
RADIO_LOBO_DIA = 5
RADIO_LOBO_NOCHE = 3

MAX_NECESIDAD = 9
MAX_BAYAS = 5

# Configuración congelada (20/12/2026, decisión del autor: valores de partida, sin calibrar)
LOBOS_DEFECTO = 3
REPOSICION_DEFECTO = 60
LONGITUD_DEFECTO = 3000
BLOQUE_SEMILLAS_RESERVADO: Tuple[int, int] = (6000, 6009)

# Clases de terreno y entidades
RIO = "rio"
VADO = "vado"
ORILLA = "orilla"
LLANURA = "llanura"
ARIDA = "arida"
ARBUSTO_CON_BAYAS = "arbusto_con_bayas"
ARBUSTO_SIN_BAYAS = "arbusto_sin_bayas"
LOBO = "lobo"

TERRENOS_TRANSITABLES = frozenset({VADO, ORILLA, LLANURA, ARIDA})

# Acciones primitivas (compatibles con Cuadricula(locomocion="directa"))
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

# Constantes de los lobos y las necesidades (especificación)
PROB_RECHAZO_ARIDA = 0.8
PROB_PERSEGUIR = 0.8
PASOS_ABANDONO_PERSECUCION = 10
ESPERA_MORDISCO = 5
DANO_MORDISCO = 3
PASOS_EN_ORILLA = 5

# Tasas de necesidades (en medios puntos para hambre/sed, para exactitud entera)
UMBRAL_HAMBRE = 60      # +2 despierta (30 pasos), +1 dormida (60 pasos)
UMBRAL_SED = 40         # +2 despierta (20 pasos), +1 dormida (40 pasos)
UMBRAL_ENERGIA_BAJA = 30
UMBRAL_ENERGIA_SUBE = 10
UMBRAL_SALUD = 10


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _chebyshev(a: Pos, b: Pos) -> int:
    return max(abs(a[0] - b[0]), abs(a[1] - b[1]))


@dataclasses.dataclass
class Arbusto:
    id: str
    pos: Pos
    mancha_id: int
    bayas_ref: int = MAX_BAYAS
    paso_ref: int = 0
    se_repone: bool = True

    def bayas(self, paso: int, periodo_reposicion: int) -> int:
        """Bayas disponibles en ``paso``, calculadas al mirar (O(1))."""
        if not self.se_repone or self.bayas_ref >= MAX_BAYAS:
            return self.bayas_ref
        ganadas = (paso - self.paso_ref) // periodo_reposicion
        if ganadas <= 0:
            return self.bayas_ref
        return min(MAX_BAYAS, self.bayas_ref + ganadas)

    def clase(self, paso: int, periodo_reposicion: int) -> str:
        return ARBUSTO_CON_BAYAS if self.bayas(paso, periodo_reposicion) > 0 else ARBUSTO_SIN_BAYAS

    def comer(self, paso: int, periodo_reposicion: int) -> bool:
        """Quita 1 baya si hay alguna disponible. Devuelve True si se comió."""
        actuales = self.bayas(paso, periodo_reposicion)
        if actuales <= 0:
            return False
        if not self.se_repone:
            self.bayas_ref = actuales - 1
            self.paso_ref = paso
            return True
        if actuales == MAX_BAYAS:
            self.bayas_ref = MAX_BAYAS - 1
            self.paso_ref = paso
        else:
            ganadas = (paso - self.paso_ref) // periodo_reposicion
            self.paso_ref = self.paso_ref + ganadas * periodo_reposicion
            self.bayas_ref = actuales - 1
        return True


@dataclasses.dataclass
class Lobo:
    id: str
    pos: Pos
    centro: Pos
    espera_mordisco: int = 0
    persiguiendo: bool = False
    pasos_sin_ver: int = 0
    ultima_pos_ida: Optional[Pos] = None
    en_orilla_restante: int = 0
    visito_orilla_tramo: bool = False


class EntornoPradera:
    """Entorno determinista de la pradera (96 × 96), sin dibujo."""

    def __init__(
        self,
        n_lobos: int = LOBOS_DEFECTO,
        reposicion: int = REPOSICION_DEFECTO,
        longitud: int = LONGITUD_DEFECTO,
        hogar: bool = True,
    ) -> None:
        if not (1 <= int(n_lobos) <= 5):
            raise ValueError(f"n_lobos debe estar entre 1 y 5, recibido {n_lobos}")
        if int(reposicion) <= 0:
            raise ValueError(f"reposicion debe ser positiva, recibido {reposicion}")
        if int(longitud) <= 0:
            raise ValueError(f"longitud debe ser positiva, recibido {longitud}")
        self.n_lobos = int(n_lobos)
        self.reposicion = int(reposicion)
        self.longitud = int(longitud)
        self.hogar = bool(hogar)
        self.mancha_hogar_id: Optional[int] = 0 if self.hogar else None
        self.pos_hogar: Optional[Pos] = None

        self.lado = LADO_MAPA
        self.rng = random.Random(0)
        self.terreno: List[List[str]] = []
        self.dist_agua: List[List[int]] = []
        self.arbustos: Dict[Pos, Arbusto] = {}
        self.manchas: Dict[int, List[Arbusto]] = {}
        self.lobos: List[Lobo] = []
        self._lobos_por_pos: Dict[Pos, Lobo] = {}

        # Estado del organismo en el entorno
        self.pos: Pos = (0, 0)
        self.orientacion: Pos = (0, 1)
        self.comida: int = MAX_NECESIDAD
        self.agua: int = MAX_NECESIDAD
        self.energia: int = MAX_NECESIDAD
        self.salud: int = MAX_NECESIDAD
        self.dormido: bool = False
        self.paso: int = 0
        self.terminado: bool = False
        self.causa_muerte: Optional[str] = None

        # Acumuladores de desgaste/recuperación de necesidades
        self._acc_hambre = 0
        self._acc_sed = 0
        self._acc_energia_baja = 0
        self._acc_energia_sube = 0
        self._acc_dano = 0
        self._acc_cura = 0
        self._en_crepusculo_previo = False

        # Registro crudo para medidas de la fase 2 (sin estadísticas)
        self.registro: Dict[str, Any] = {}
        self._ultimo_arbusto_comido: Optional[str] = None
        self._visibles_al_partir: Set[str] = set()
        self._vistos_antes_del_recorrido: Set[str] = set()
        self._arbustos_vistos_en_vida: Set[str] = set()
        self._paso_mancha_agotada: Optional[int] = None
        self._paso_ultimo_trago: Optional[int] = None
        self._paso_ultima_baya: Optional[int] = None
        self._agua_visible_previo: bool = False
        self._baya_visible_previo: bool = False
        self._agua_entradas_tras_trago: int = 0
        self._baya_entradas_tras_baya: int = 0
        # Seguimiento adicional de pradera 2 (vuelta al agua y excursiones)
        self._agua_vista_en_vida: bool = False
        self._agua_visible_al_partir: bool = False
        self._agua_vista_antes_recorrido: bool = False
        self._bebiendo_en_rio: bool = False
        self._casillas_visitadas: Set[Pos] = set()
        self._excursion_activa: Optional[Dict[str, Any]] = None

    # --- ciclo de día y noche ------------------------------------------------
    def paso_del_dia(self) -> int:
        return self.paso % DURACION_DIA

    def es_dia(self) -> bool:
        return self.paso_del_dia() < PASOS_LUZ

    def es_crepusculo(self) -> bool:
        pd = self.paso_del_dia()
        return pd >= 285 or pd <= 14 or (165 <= pd <= 194)

    def radio_vista(self) -> int:
        return RADIO_DIA if self.es_dia() else RADIO_NOCHE

    def radio_lobo(self) -> int:
        return RADIO_LOBO_DIA if self.es_dia() else RADIO_LOBO_NOCHE

    # --- generación determinista ---------------------------------------------
    def reiniciar(self, semilla: Optional[int]) -> None:
        self.rng = random.Random(0 if semilla is None else int(semilla))
        self.paso = 0
        self.terminado = False
        self.causa_muerte = None
        self.comida = MAX_NECESIDAD
        self.agua = MAX_NECESIDAD
        self.energia = MAX_NECESIDAD
        self.salud = MAX_NECESIDAD
        self.dormido = False
        self.orientacion = (0, 1)

        self._acc_hambre = 0
        self._acc_sed = 0
        self._acc_energia_baja = 0
        self._acc_energia_sube = 0
        self._acc_dano = 0
        self._acc_cura = 0
        self._en_crepusculo_previo = self.es_crepusculo()

        self._generar_paisaje()
        self._generar_manchas()
        self._colocar_ida()
        self._generar_lobos()

        self._ultimo_arbusto_comido = None
        visibles_inicio = self._arbustos_visibles_ids()
        self._visibles_al_partir = set(visibles_inicio)
        self._arbustos_vistos_en_vida = set(visibles_inicio)
        self._vistos_antes_del_recorrido = set(visibles_inicio)
        self._paso_mancha_agotada = None
        self._paso_ultimo_trago = None
        self._paso_ultima_baya = None
        self._agua_visible_previo = self._hay_agua_en_ventana()
        self._baya_visible_previo = self._hay_baya_en_ventana()
        self._agua_entradas_tras_trago = 0
        self._baya_entradas_tras_baya = 0
        self._agua_vista_en_vida = self._agua_visible_previo
        self._agua_visible_al_partir = self._agua_visible_previo
        self._agua_vista_antes_recorrido = self._agua_vista_en_vida
        self._bebiendo_en_rio = False
        self._casillas_visitadas = {self.pos}
        self._excursion_activa = None
        self.registro = {
            "pasos": 0,
            "pasos_despierta": 0,
            "pasos_dormida": 0,
            "bayas_comidas": 0,
            "tragos_bebidos": 0,
            "mordiscos_recibidos": 0,
            "llegadas_arbusto_con_bayas": [],
            "vueltas_a_lo_recordado": 0,
            "vueltas_al_agua": 0,
            "vueltas_a_casa": 0,
            "descubrimientos": 0,
            "llegadas_a_la_vista": 0,
            "interacciones_arbusto_vacio": 0,
            "tiempos_siguiente_comida": [],
            "gasto_alimentacion": 0,
            "gasto_alimentacion_despierta": 0,
            "gasto_alimentacion_dormida": 0,
            "suma_alimentacion_despierta": 0,
            "paso_ultimo_trago": None,
            "paso_ultima_baya": None,
            "paso_hogar_vacio": None,
            "paso_primer_bocado_otra_mancha": None,
            "excursiones": [],
            "muerte_necesidad": None,
            "causa_muerte": None,
        }

    def _generar_paisaje(self) -> None:
        lado = self.lado
        rng = self.rng
        self.terreno = [[LLANURA for _ in range(lado)] for _ in range(lado)]
        n_rios = 1 if rng.random() < 0.5 else 2
        vertical = rng.random() < 0.5

        if n_rios == 1:
            inicios = [rng.randint(18, lado - 19)]
        else:
            inicios = [rng.randint(14, lado // 2 - 8), rng.randint(lado // 2 + 8, lado - 15)]

        ancho_orilla_agua: Dict[Pos, int] = {}
        casillas_agua: List[Pos] = []

        for inicio in inicios:
            centro_f = float(inicio)
            vel = rng.uniform(-0.4, 0.4)
            ancho_rio = rng.choice((2, 3))
            ancho_orilla = rng.randint(3, 6)
            curso: List[List[Pos]] = []

            for i in range(lado):
                # Inercia con cambio suave y ligera atracción hacia el interior
                vel += rng.uniform(-0.3, 0.3)
                if centro_f < 10.0:
                    vel += 0.25
                elif centro_f > lado - 11.0:
                    vel -= 0.25
                vel = max(-0.9, min(0.9, vel))
                centro_f = max(3.0, min(float(lado - 4), centro_f + vel))

                if rng.random() < 0.08:
                    ancho_rio = 2 if ancho_rio == 3 else 3
                if rng.random() < 0.12:
                    ancho_orilla = max(3, min(6, ancho_orilla + rng.choice((-1, 1))))

                c_int = int(round(centro_f))
                mitad = ancho_rio // 2
                celdas_tramo: List[Pos] = []
                for d in range(-mitad, ancho_rio - mitad):
                    coord = max(0, min(lado - 1, c_int + d))
                    p = (coord, i) if vertical else (i, coord)
                    celdas_tramo.append(p)
                    if self.terreno[p[0]][p[1]] != RIO:
                        self.terreno[p[0]][p[1]] = RIO
                        casillas_agua.append(p)
                    ancho_orilla_agua[p] = ancho_orilla
                curso.append(celdas_tramo)

            # Entre 2 y 4 vados repartidos a lo largo del curso del río
            n_vados = rng.randint(2, 4)
            margen = 8
            tramo_util = max(1, (lado - 2 * margen) // n_vados)
            for k in range(n_vados):
                lo = margen + k * tramo_util
                hi = min(lado - margen - 1, lo + tramo_util - 1)
                idx = rng.randint(lo, max(lo, hi))
                for p in curso[idx]:
                    self.terreno[p[0]][p[1]] = VADO

        # BFS multi-fuente desde todas las casillas de agua (río y vados)
        dist = [[-1 for _ in range(lado)] for _ in range(lado)]
        origen_orilla = [[0 for _ in range(lado)] for _ in range(lado)]
        cola: collections.deque[Pos] = collections.deque()
        for p in casillas_agua:
            if dist[p[0]][p[1]] == -1:
                dist[p[0]][p[1]] = 0
                origen_orilla[p[0]][p[1]] = ancho_orilla_agua.get(p, 4)
                cola.append(p)

        while cola:
            x, y = cola.popleft()
            d_sig = dist[x][y] + 1
            ao = origen_orilla[x][y]
            for dx, dy in DIRECCIONES:
                nx, ny = x + dx, y + dy
                if 0 <= nx < lado and 0 <= ny < lado and dist[nx][ny] == -1:
                    dist[nx][ny] = d_sig
                    origen_orilla[nx][ny] = ao
                    cola.append((nx, ny))

        self.dist_agua = dist
        for x in range(lado):
            for y in range(lado):
                if self.terreno[x][y] in (RIO, VADO):
                    continue
                d = dist[x][y]
                if d <= origen_orilla[x][y]:
                    self.terreno[x][y] = ORILLA
                elif d > 25:
                    self.terreno[x][y] = ARIDA
                else:
                    self.terreno[x][y] = LLANURA

    def _generar_manchas(self) -> None:
        lado = self.lado
        rng = self.rng
        self.arbustos = {}
        self.manchas = {}

        orilla_celdas = [(x, y) for x in range(lado) for y in range(lado) if self.terreno[x][y] == ORILLA]
        llanura_celdas = [(x, y) for x in range(lado) for y in range(lado) if self.terreno[x][y] == LLANURA]

        n_manchas = rng.randint(16, 24)
        n_orilla = int(round(n_manchas * 0.75))
        n_llanura = n_manchas - n_orilla

        centros: List[Pos] = []
        arbusto_idx = 0
        hogar_posiciones: List[Pos] = []

        def _lejos_del_hogar(p: Pos) -> bool:
            return not hogar_posiciones or all(_chebyshev(p, h) >= 8 for h in hogar_posiciones)

        def _crear_mancha(
            candidatas: List[Pos],
            terreno_objetivo: str,
            mancha_id: int,
            *,
            tam_fijo: Optional[int] = None,
            se_repone: bool = True,
            evitar_hogar: bool = False,
        ) -> bool:
            nonlocal arbusto_idx
            if not candidatas:
                return False
            # Intentar elegir una semilla separada de otras manchas
            semilla_pos: Optional[Pos] = None
            for _ in range(80):
                p = rng.choice(candidatas)
                if p in self.arbustos or (evitar_hogar and not _lejos_del_hogar(p)):
                    continue
                if all(_manhattan(p, c) >= 6 for c in centros):
                    semilla_pos = p
                    break
            if semilla_pos is None:
                for _ in range(40):
                    p = rng.choice(candidatas)
                    if p not in self.arbustos and (not evitar_hogar or _lejos_del_hogar(p)):
                        semilla_pos = p
                        break
            if semilla_pos is None:
                return False

            tam = tam_fijo if tam_fijo is not None else rng.randint(3, 6)
            seleccion: List[Pos] = [semilla_pos]
            en_seleccion: Set[Pos] = {semilla_pos}

            while len(seleccion) < tam:
                frontera: List[Pos] = []
                for sx, sy in seleccion:
                    for dx, dy in DIRECCIONES:
                        nx, ny = sx + dx, sy + dy
                        if 0 <= nx < lado and 0 <= ny < lado:
                            np = (nx, ny)
                            if (
                                np not in en_seleccion
                                and np not in self.arbustos
                                and self.terreno[nx][ny] == terreno_objetivo
                                and (not evitar_hogar or _lejos_del_hogar(np))
                            ):
                                frontera.append(np)
                if not frontera:
                    # Fallback a cualquier terreno válido no árido ni agua
                    for sx, sy in seleccion:
                        for dx, dy in DIRECCIONES:
                            nx, ny = sx + dx, sy + dy
                            if 0 <= nx < lado and 0 <= ny < lado:
                                np = (nx, ny)
                                if (
                                    np not in en_seleccion
                                    and np not in self.arbustos
                                    and self.terreno[nx][ny] in (ORILLA, LLANURA)
                                    and (not evitar_hogar or _lejos_del_hogar(np))
                                ):
                                    frontera.append(np)
                if not frontera:
                    break
                elegida = rng.choice(frontera)
                seleccion.append(elegida)
                en_seleccion.add(elegida)

            centros.append(semilla_pos)
            lista_arbustos: List[Arbusto] = []
            for p in seleccion:
                arbusto_idx += 1
                a = Arbusto(
                    id=f"arbusto_{arbusto_idx}",
                    pos=p,
                    mancha_id=mancha_id,
                    bayas_ref=MAX_BAYAS,
                    paso_ref=0,
                    se_repone=se_repone,
                )
                self.arbustos[p] = a
                lista_arbustos.append(a)
            self.manchas[mancha_id] = lista_arbustos
            return True

        mid = 0
        if self.hogar:
            orilla_cerca = [p for p in orilla_celdas if self.dist_agua[p[0]][p[1]] <= RADIO_DIA]
            if _crear_mancha(orilla_cerca or orilla_celdas, ORILLA, mid, tam_fijo=5, se_repone=False):
                hogar_posiciones = [a.pos for a in self.manchas[mid]]
                self.mancha_hogar_id = mid
                mid += 1
            for _ in range(max(0, n_orilla - 1)):
                if _crear_mancha(orilla_celdas, ORILLA, mid, evitar_hogar=True):
                    mid += 1
            for _ in range(n_llanura):
                if _crear_mancha(llanura_celdas, LLANURA, mid, evitar_hogar=True):
                    mid += 1
        else:
            self.mancha_hogar_id = None
            for _ in range(n_orilla):
                if _crear_mancha(orilla_celdas, ORILLA, mid):
                    mid += 1
            for _ in range(n_llanura):
                if _crear_mancha(llanura_celdas, LLANURA, mid):
                    mid += 1

    def _hay_agua_desde(self, pos: Pos, radio: int) -> bool:
        px, py = pos
        for x in range(max(0, px - radio), min(self.lado, px + radio + 1)):
            col = self.terreno[x]
            for y in range(max(0, py - radio), min(self.lado, py + radio + 1)):
                if col[y] in (RIO, VADO):
                    return True
        return False

    def _colocar_ida(self) -> None:
        lado = self.lado
        if self.hogar and self.mancha_hogar_id is not None and self.mancha_hogar_id in self.manchas:
            hogar_pos = [a.pos for a in self.manchas[self.mancha_hogar_id]]
            candidatas = [
                (x, y)
                for x in range(lado)
                for y in range(lado)
                if self.terreno[x][y] == ORILLA
                and (x, y) not in self.arbustos
                and self._hay_agua_desde((x, y), RADIO_DIA)
                and any(_chebyshev((x, y), h) <= RADIO_DIA for h in hogar_pos)
            ]
            if not candidatas:
                candidatas = [
                    (x, y)
                    for x in range(lado)
                    for y in range(lado)
                    if self.terreno[x][y] in (ORILLA, LLANURA)
                    and (x, y) not in self.arbustos
                    and any(_chebyshev((x, y), h) <= RADIO_DIA for h in hogar_pos)
                ]
            self.pos = self.rng.choice(candidatas)
            self.pos_hogar = self.pos
            return
        candidatas = [
            (x, y)
            for x in range(lado)
            for y in range(lado)
            if self.terreno[x][y] == LLANURA
            and 10 <= self.dist_agua[x][y] <= 20
            and (x, y) not in self.arbustos
        ]
        if not candidatas:
            candidatas = [
                (x, y)
                for x in range(lado)
                for y in range(lado)
                if self.terreno[x][y] == LLANURA and (x, y) not in self.arbustos
            ]
        self.pos = self.rng.choice(candidatas)
        self.pos_hogar = None

    def _generar_lobos(self) -> None:
        lado = self.lado
        rng = self.rng
        self.lobos = []
        self._lobos_por_pos = {}
        candidatas = [
            (x, y)
            for x in range(lado)
            for y in range(lado)
            if self.terreno[x][y] in (LLANURA, ORILLA)
            and (x, y) not in self.arbustos
            and _chebyshev((x, y), self.pos) > RADIO_LOBO_DIA + 2
        ]
        for i in range(self.n_lobos):
            for _ in range(100):
                p = rng.choice(candidatas)
                if p not in self._lobos_por_pos:
                    lobo = Lobo(id=f"lobo_{i + 1}", pos=p, centro=p)
                    self.lobos.append(lobo)
                    self._lobos_por_pos[p] = lobo
                    break

    # --- consultas del entorno -----------------------------------------------
    def es_transitable(self, pos: Pos) -> bool:
        x, y = pos
        if not (0 <= x < self.lado and 0 <= y < self.lado):
            return False
        if self.terreno[x][y] not in TERRENOS_TRANSITABLES:
            return False
        if pos in self.arbustos or pos in self._lobos_por_pos or pos == self.pos:
            return False
        return True

    def casilla_delante(self) -> Optional[Pos]:
        nx = self.pos[0] + self.orientacion[0]
        ny = self.pos[1] + self.orientacion[1]
        if 0 <= nx < self.lado and 0 <= ny < self.lado:
            return (nx, ny)
        return None

    def _arbustos_visibles_ids(self) -> Set[str]:
        if self.dormido:
            return set()
        r = self.radio_vista()
        px, py = self.pos
        vis: Set[str] = set()
        for pos, a in self.arbustos.items():
            if abs(pos[0] - px) <= r and abs(pos[1] - py) <= r:
                vis.add(a.id)
        return vis

    def _hay_agua_en_ventana(self) -> bool:
        if self.dormido:
            return False
        r = self.radio_vista()
        px, py = self.pos
        for x in range(max(0, px - r), min(self.lado, px + r + 1)):
            col = self.terreno[x]
            for y in range(max(0, py - r), min(self.lado, py + r + 1)):
                if col[y] in (RIO, VADO):
                    return True
        return False

    def _hay_baya_en_ventana(self) -> bool:
        if self.dormido:
            return False
        r = self.radio_vista()
        px, py = self.pos
        for pos, a in self.arbustos.items():
            if abs(pos[0] - px) <= r and abs(pos[1] - py) <= r:
                if a.bayas(self.paso, self.reposicion) > 0:
                    return True
        return False

    def _mancha_agotada(self, mancha_id: int) -> bool:
        return all(a.bayas(self.paso, self.reposicion) == 0 for a in self.manchas[mancha_id])

    # --- paso del entorno ----------------------------------------------------
    def step(self, accion: str) -> Dict[str, Any]:
        """Ejecuta una acción primitiva y avanza el mundo 1 paso."""
        if accion not in ACCIONES:
            raise ValueError(f"Acción desconocida: {accion!r}")
        if self.terminado:
            return {"avance": False, "mordido": False, "comio": False, "bebio": False}

        avance = False
        comio = False
        bebio = False
        estaba_despierta = not self.dormido

        # 1. Acción de IdA (si está dormida no se mueve ni interactúa)
        if not self.dormido:
            if accion in MOVIMIENTOS:
                dx, dy = MOVIMIENTOS[accion]
                self.orientacion = (dx, dy)
                destino = (self.pos[0] + dx, self.pos[1] + dy)
                if self.es_transitable(destino):
                    self.pos = destino
                    avance = True
            elif accion == "do":
                delante = self.casilla_delante()
                if delante is not None:
                    if delante in self.arbustos:
                        arb = self.arbustos[delante]
                        if arb.comer(self.paso, self.reposicion):
                            comio = True
                            self.comida = min(MAX_NECESIDAD, self.comida + 1)
                            self.registro["bayas_comidas"] += 1
                            # Registro de llegada a arbusto con bayas (definición A.1)
                            if arb.id != self._ultimo_arbusto_comido:
                                fuera = arb.id not in self._visibles_al_partir
                                visto_antes = arb.id in self._vistos_antes_del_recorrido
                                if not fuera:
                                    tipo_llegada = "a_la_vista"
                                    self.registro["llegadas_a_la_vista"] += 1
                                elif visto_antes:
                                    tipo_llegada = "vuelta_a_lo_recordado"
                                    self.registro["vueltas_a_lo_recordado"] += 1
                                    self.registro["vueltas_a_casa"] += 1
                                else:
                                    tipo_llegada = "descubrimiento"
                                    self.registro["descubrimientos"] += 1
                                self.registro["llegadas_arbusto_con_bayas"].append(
                                    {
                                        "paso": self.paso + 1,
                                        "arbusto_id": arb.id,
                                        "mancha_id": arb.mancha_id,
                                        "fuera_de_vista": fuera,
                                        "visto_antes": visto_antes,
                                        "tipo": tipo_llegada,
                                    }
                                )
                                self._ultimo_arbusto_comido = arb.id
                            # Pradera 2: primer bocado en otra mancha y vaciado del hogar
                            if (
                                self.mancha_hogar_id is not None
                                and arb.mancha_id != self.mancha_hogar_id
                                and self.registro["paso_primer_bocado_otra_mancha"] is None
                            ):
                                self.registro["paso_primer_bocado_otra_mancha"] = self.paso + 1
                            # Tiempo hasta la siguiente comida tras agotar una mancha
                            if self._paso_mancha_agotada is not None:
                                self.registro["tiempos_siguiente_comida"].append(
                                    (self.paso + 1) - self._paso_mancha_agotada
                                )
                                self._paso_mancha_agotada = None
                            if self._mancha_agotada(arb.mancha_id):
                                self._paso_mancha_agotada = self.paso + 1
                                if (
                                    self.mancha_hogar_id is not None
                                    and arb.mancha_id == self.mancha_hogar_id
                                    and self.registro["paso_hogar_vacio"] is None
                                ):
                                    self.registro["paso_hogar_vacio"] = self.paso + 1
                            # Nuevo inicio de recorrido tras la última comida
                            visibles_ahora = self._arbustos_visibles_ids()
                            self._arbustos_vistos_en_vida.update(visibles_ahora)
                            self._visibles_al_partir = set(visibles_ahora)
                            self._vistos_antes_del_recorrido = set(self._arbustos_vistos_en_vida)
                            # Seguimiento post-última-baya
                            self._paso_ultima_baya = self.paso + 1
                            self._baya_entradas_tras_baya = 0
                            self._baya_visible_previo = self._hay_baya_en_ventana()
                        else:
                            self.registro["interacciones_arbusto_vacio"] += 1
                    elif self.terreno[delante[0]][delante[1]] == RIO:
                        bebio = True
                        self.agua = min(MAX_NECESIDAD, self.agua + 1)
                        self.registro["tragos_bebidos"] += 1
                        if not self._bebiendo_en_rio:
                            if not self._agua_visible_al_partir and self._agua_vista_antes_recorrido:
                                self.registro["vueltas_al_agua"] += 1
                                self.registro["vueltas_a_casa"] += 1
                            self._bebiendo_en_rio = True
                        self._agua_vista_en_vida = True
                        self._agua_visible_al_partir = True
                        self._agua_vista_antes_recorrido = True
                        self._paso_ultimo_trago = self.paso + 1
                        self._agua_entradas_tras_trago = 0
                        self._agua_visible_previo = True
            elif accion == "sleep":
                if self.energia < MAX_NECESIDAD:
                    self.dormido = True
            # "noop": no hace nada

        # 2. Avanzar el reloj
        self.paso += 1
        self.registro["pasos"] = self.paso
        if estaba_despierta:
            self.registro["pasos_despierta"] += 1
        else:
            self.registro["pasos_dormida"] += 1

        # Actualizar arbustos vistos en la vida y detectar si el último comido salió de la vista
        visibles_paso = self._arbustos_visibles_ids()
        self._arbustos_vistos_en_vida.update(visibles_paso)
        if self._ultimo_arbusto_comido is not None and self._ultimo_arbusto_comido not in visibles_paso:
            self._ultimo_arbusto_comido = None
            self._visibles_al_partir = set(visibles_paso)
            self._vistos_antes_del_recorrido = set(self._arbustos_vistos_en_vida)

        # Seguimiento de agua fuera de vista (vuelta a casa ampliada al agua)
        agua_ahora = self._hay_agua_en_ventana()
        if agua_ahora:
            self._agua_vista_en_vida = True
        elif self._bebiendo_en_rio or self._agua_visible_al_partir:
            self._bebiendo_en_rio = False
            self._agua_visible_al_partir = False
            self._agua_vista_antes_recorrido = self._agua_vista_en_vida

        # Seguimiento de excursiones desde el hogar (pradera 2)
        if self.pos_hogar is not None:
            dist_h = _chebyshev(self.pos, self.pos_hogar)
            es_nueva = self.pos not in self._casillas_visitadas
            self._casillas_visitadas.add(self.pos)
            if dist_h > RADIO_DIA:
                if self._excursion_activa is None:
                    self._excursion_activa = {
                        "inicio": self.paso,
                        "alcance_max": dist_h,
                        "casillas_nuevas": 1 if es_nueva else 0,
                        "pasos_repetidos": 0 if es_nueva else 1,
                    }
                else:
                    self._excursion_activa["alcance_max"] = max(int(self._excursion_activa["alcance_max"]), dist_h)
                    if es_nueva:
                        self._excursion_activa["casillas_nuevas"] = int(self._excursion_activa["casillas_nuevas"]) + 1
                    else:
                        self._excursion_activa["pasos_repetidos"] = int(self._excursion_activa["pasos_repetidos"]) + 1
            elif self._excursion_activa is not None:
                exc = self._excursion_activa
                exc["fin"] = self.paso
                exc["duracion"] = self.paso - int(exc["inicio"])
                self.registro["excursiones"].append(exc)
                self._excursion_activa = None

        # 3. Movimiento y ataque de los lobos
        mordido = self._actualizar_lobos()

        # 4. Necesidades, salud y sueño (si no murió por mordisco)
        if not self.terminado:
            self._actualizar_necesidades()

        if estaba_despierta:
            self.registro["suma_alimentacion_despierta"] += self.comida

        # 5. Límite de pasos y registro post-último-recurso
        if not self.terminado and self.paso >= self.longitud:
            self.terminado = True

        # Actualizar re-entradas en la ventana desde el último trago / última baya
        if not bebio and self._paso_ultimo_trago is not None:
            agua_vis = self._hay_agua_en_ventana()
            if agua_vis and not self._agua_visible_previo:
                self._agua_entradas_tras_trago += 1
            self._agua_visible_previo = agua_vis
        if not comio and self._paso_ultima_baya is not None:
            baya_vis = self._hay_baya_en_ventana()
            if baya_vis and not self._baya_visible_previo:
                self._baya_entradas_tras_baya += 1
            self._baya_visible_previo = baya_vis

        self.registro["paso_ultimo_trago"] = self._paso_ultimo_trago
        self.registro["paso_ultima_baya"] = self._paso_ultima_baya
        if self.causa_muerte == "sed":
            self.registro["muerte_necesidad"] = {
                "necesidad": "sed",
                "pasos_desde_ultimo": (
                    (self.paso - self._paso_ultimo_trago) if self._paso_ultimo_trago is not None else "nunca"
                ),
                "volvio_a_entrar": (
                    (self._agua_entradas_tras_trago > 0) if self._paso_ultimo_trago is not None else False
                ),
                "entradas_ventana": self._agua_entradas_tras_trago if self._paso_ultimo_trago is not None else 0,
            }
        elif self.causa_muerte == "hambre":
            self.registro["muerte_necesidad"] = {
                "necesidad": "hambre",
                "pasos_desde_ultimo": (
                    (self.paso - self._paso_ultima_baya) if self._paso_ultima_baya is not None else "nunca"
                ),
                "volvio_a_entrar": (
                    (self._baya_entradas_tras_baya > 0) if self._paso_ultima_baya is not None else False
                ),
                "entradas_ventana": self._baya_entradas_tras_baya if self._paso_ultima_baya is not None else 0,
            }
        self.registro["causa_muerte"] = self.causa_muerte
        return {"avance": avance, "mordido": mordido, "comio": comio, "bebio": bebio}

    def _actualizar_lobos(self) -> bool:
        rng = self.rng
        en_crepusculo = self.es_crepusculo()
        nuevo_tramo_crepusculo = en_crepusculo and not self._en_crepusculo_previo
        self._en_crepusculo_previo = en_crepusculo

        r_lobo = self.radio_lobo()
        ida_en_arida = self.terreno[self.pos[0]][self.pos[1]] == ARIDA
        mordido = False

        for lobo in self.lobos:
            if nuevo_tramo_crepusculo:
                lobo.visito_orilla_tramo = False
                lobo.en_orilla_restante = 0

            if lobo.espera_mordisco > 0:
                lobo.espera_mordisco -= 1

            # Ataque si está junto a IdA
            if _manhattan(lobo.pos, self.pos) == 1 and lobo.espera_mordisco == 0:
                dano = DANO_MORDISCO * 2 if self.dormido else DANO_MORDISCO
                self.salud = max(0, self.salud - dano)
                if self.dormido:
                    self.dormido = False
                lobo.espera_mordisco = ESPERA_MORDISCO
                mordido = True
                self.registro["mordiscos_recibidos"] += 1
                if self.salud <= 0:
                    self.terminado = True
                    self.causa_muerte = "lobo"
                    return True
                continue

            # Comprobar vista y persecución
            ve_ida = _chebyshev(lobo.pos, self.pos) <= r_lobo
            if ida_en_arida:
                lobo.persiguiendo = False
                lobo.pasos_sin_ver = 0
                lobo.ultima_pos_ida = None
            elif ve_ida:
                lobo.persiguiendo = True
                lobo.pasos_sin_ver = 0
                lobo.ultima_pos_ida = self.pos
            elif lobo.persiguiendo:
                lobo.pasos_sin_ver += 1
                if lobo.pasos_sin_ver >= PASOS_ABANDONO_PERSECUCION:
                    lobo.persiguiendo = False
                    lobo.pasos_sin_ver = 0
                    lobo.ultima_pos_ida = None

            # Decidir movimiento
            if lobo.persiguiendo:
                if rng.random() < PROB_PERSEGUIR and lobo.ultima_pos_ida is not None:
                    self._mover_lobo_hacia(lobo, lobo.ultima_pos_ida)
            elif en_crepusculo and not lobo.visito_orilla_tramo:
                if self.terreno[lobo.pos[0]][lobo.pos[1]] == ORILLA:
                    if lobo.en_orilla_restante == 0:
                        lobo.en_orilla_restante = PASOS_EN_ORILLA
                    lobo.en_orilla_restante -= 1
                    if lobo.en_orilla_restante <= 0:
                        lobo.visito_orilla_tramo = True
                else:
                    self._mover_lobo_a_orilla(lobo)
            elif en_crepusculo and lobo.visito_orilla_tramo and _manhattan(lobo.pos, lobo.centro) > 2:
                self._mover_lobo_hacia(lobo, lobo.centro)
            else:
                self._deambular_lobo(lobo)

        return mordido

    def _puede_pisar_lobo(self, pos: Pos) -> bool:
        x, y = pos
        if not (0 <= x < self.lado and 0 <= y < self.lado):
            return False
        if self.terreno[x][y] not in TERRENOS_TRANSITABLES:
            return False
        if pos in self.arbustos or pos in self._lobos_por_pos or pos == self.pos:
            return False
        return True

    def _aplicar_movimiento_lobo(self, lobo: Lobo, destino: Pos) -> bool:
        if not self._puede_pisar_lobo(destino):
            return False
        if self.terreno[destino[0]][destino[1]] == ARIDA and self.rng.random() < PROB_RECHAZO_ARIDA:
            return False
        del self._lobos_por_pos[lobo.pos]
        lobo.pos = destino
        self._lobos_por_pos[destino] = lobo
        return True

    def _mover_lobo_hacia(self, lobo: Lobo, objetivo: Pos) -> None:
        lx, ly = lobo.pos
        ox, oy = objetivo
        d_actual = _manhattan(lobo.pos, objetivo)
        candidatos: List[Pos] = []
        for dx, dy in DIRECCIONES:
            np = (lx + dx, ly + dy)
            if _manhattan(np, (ox, oy)) < d_actual and self._puede_pisar_lobo(np):
                candidatos.append(np)
        if not candidatos:
            return
        self.rng.shuffle(candidatos)
        for np in candidatos:
            if self._aplicar_movimiento_lobo(lobo, np):
                return

    def _mover_lobo_a_orilla(self, lobo: Lobo) -> None:
        """Avanza siguiendo el gradiente de ``dist_agua`` hacia la orilla más cercana (O(1))."""
        lx, ly = lobo.pos
        d_actual = self.dist_agua[lx][ly]
        mejores: List[Pos] = []
        mejor_d = d_actual
        for dx, dy in DIRECCIONES:
            np = (lx + dx, ly + dy)
            if not self._puede_pisar_lobo(np):
                continue
            d_np = self.dist_agua[np[0]][np[1]]
            if d_np < mejor_d:
                mejor_d = d_np
                mejores = [np]
            elif d_np == mejor_d and d_np < d_actual:
                mejores.append(np)
        if mejores:
            self._aplicar_movimiento_lobo(lobo, self.rng.choice(mejores))

    def _deambular_lobo(self, lobo: Lobo) -> None:
        # Si está lejos de su zona, ligera preferencia por acercarse
        if _manhattan(lobo.pos, lobo.centro) > 15 and self.rng.random() < 0.5:
            self._mover_lobo_hacia(lobo, lobo.centro)
            return
        dx, dy = self.rng.choice(DIRECCIONES)
        destino = (lobo.pos[0] + dx, lobo.pos[1] + dy)
        self._aplicar_movimiento_lobo(lobo, destino)

    def _actualizar_necesidades(self) -> None:
        # Alimentación: baja 1 cada 30 pasos despierta, la mitad dormida
        self._acc_hambre += 1 if self.dormido else 2
        if self._acc_hambre >= UMBRAL_HAMBRE:
            self._acc_hambre -= UMBRAL_HAMBRE
            self.registro["gasto_alimentacion"] += 1
            if self.dormido:
                self.registro["gasto_alimentacion_dormida"] += 1
            else:
                self.registro["gasto_alimentacion_despierta"] += 1
            if self.comida > 0:
                self.comida -= 1

        # Agua: baja 1 cada 20 pasos despierta, la mitad dormida
        self._acc_sed += 1 if self.dormido else 2
        if self._acc_sed >= UMBRAL_SED:
            self._acc_sed -= UMBRAL_SED
            if self.agua > 0:
                self.agua -= 1

        # Energía: baja 1 cada 30 pasos despierta; sube 1 cada 10 pasos dormida
        if self.dormido:
            self._acc_energia_sube += 1
            if self._acc_energia_sube >= UMBRAL_ENERGIA_SUBE:
                self._acc_energia_sube -= UMBRAL_ENERGIA_SUBE
                if self.energia < MAX_NECESIDAD:
                    self.energia += 1
                if self.energia >= MAX_NECESIDAD:
                    self.dormido = False
        else:
            self._acc_energia_baja += 1
            if self._acc_energia_baja >= UMBRAL_ENERGIA_BAJA:
                self._acc_energia_baja -= UMBRAL_ENERGIA_BAJA
                if self.energia > 0:
                    self.energia -= 1

        # Salud: -1 cada 10 pasos si alguna necesidad está a 0; +1 cada 10 pasos si ninguna está a 0
        if self.comida == 0 or self.agua == 0 or self.energia == 0:
            self._acc_cura = 0
            self._acc_dano += 1
            if self._acc_dano >= UMBRAL_SALUD:
                self._acc_dano -= UMBRAL_SALUD
                self.salud = max(0, self.salud - 1)
                if self.salud <= 0:
                    self.terminado = True
                    if self.comida == 0:
                        self.causa_muerte = "hambre"
                    elif self.agua == 0:
                        self.causa_muerte = "sed"
                    else:
                        self.causa_muerte = "agotamiento"
        else:
            self._acc_dano = 0
            if self.salud < MAX_NECESIDAD:
                self._acc_cura += 1
                if self._acc_cura >= UMBRAL_SALUD:
                    self._acc_cura -= UMBRAL_SALUD
                    self.salud = min(MAX_NECESIDAD, self.salud + 1)
            else:
                self._acc_cura = 0
