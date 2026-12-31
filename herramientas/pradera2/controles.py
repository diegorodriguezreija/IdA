"""Los cuatro controles y las comprobaciones fisiológicas de la pradera 2 (encargos 92 y 94). No usan IdA.

Controles:
- ``quieto``: no se mueve, ni come, ni bebe; solo cae dormido cuando el descanso (o la energía en ``simple``) llega a 0.
- ``azar``: elige al azar con probabilidad uniforme entre los actos primitivos del cuerpo (``ACCIONES``).
- ``reactivo``: bebe o come solo lo que ve en su ventana actual, duerme cuando el descanso baja (<= 2), sin memoria.
- ``cuesta_abajo``: reactivo sin memoria que, con sed y sin agua a la vista, baja siguiendo el desnivel percibido.
- ``buen_forrajeador``: conoce el mapa estático (terreno, rocas, relieve y arbustos), percibe lobos solo dentro de su
  radio de vista, va por el camino óptimo al agua o a las bayas cuando una necesidad aprieta, duerme lejos de los lobos y huye.
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import statistics
import time
from typing import Any, Callable, Deque, Dict, List, Optional, Set, Tuple

from ida.mundos.pradera2.entorno import (
    ACCIONES,
    ARIDA,
    CASCADA_AGUA_DORMIDA,
    CASCADA_AGUA_MOV,
    CASCADA_AGUA_REPOSO,
    CASCADA_COMIDA_DORMIDA,
    CASCADA_COMIDA_MOV,
    CASCADA_COMIDA_REPOSO,
    CASCADA_ENERGIA_BAJA_DESCANSO,
    CASCADA_ENERGIA_BAJA_HAMBRE,
    CASCADA_ENERGIA_BAJA_SED,
    CASCADA_ENERGIA_SUBE_DESPIERTA,
    CASCADA_ENERGIA_SUBE_DORMIDA,
    CUERPOS_PRADERA2,
    CUERPO_DEFECTO,
    DIRECCIONES,
    DURACION_DIA,
    LOBOS_DEFECTO,
    LONGITUD_DEFECTO,
    MAX_NECESIDAD,
    MOVIMIENTOS,
    PASOS_AGUA_DORMIDA,
    PASOS_AGUA_MOV,
    PASOS_AGUA_REPOSO,
    PASOS_HAMBRE_DORMIDA,
    PASOS_HAMBRE_MOV,
    PASOS_HAMBRE_REPOSO,
    RELIEVE_ALTURA_COLINA,
    RELIEVE_COEF_SUBIDA,
    REPOSICION_DEFECTO,
    RIO,
    TERRENOS_TRANSITABLES,
    EntornoPradera2,
    Lobo,
    Pos,
    _chebyshev,
    _manhattan,
)

ACCION_POR_DELTA: Dict[Pos, str] = {delta: nombre for nombre, delta in MOVIMIENTOS.items()}
NOMBRES_CONTROLES: Tuple[str, ...] = ("quieto", "azar", "reactivo", "cuesta_abajo", "buen_forrajeador")
PRIMO_SEMILLA = 1_000_003
PASOS_FONDO_SECO = 4


def semilla_episodio(semilla_base: int, indice: int) -> Tuple[int, int]:
    """Deriva de forma determinista ``(semilla_mapa, semilla_control)`` para la vida ``indice``."""
    s_mapa = int(semilla_base) * PRIMO_SEMILLA + int(indice)
    s_ctrl = s_mapa * PRIMO_SEMILLA + 1
    return s_mapa, s_ctrl


def _nivel_sueno(env: EntornoPradera2) -> int:
    return env.descanso if env.cuerpo == "cascada" else env.energia


# --- 1. Control quieto -------------------------------------------------------

class ControlQuieto:
    """No se mueve, ni come, ni bebe; solo duerme al agotarse el descanso (o la energía en ``simple``)."""

    nombre = "quieto"

    def reiniciar(self, env: EntornoPradera2) -> None:
        pass

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        if not env.dormido and _nivel_sueno(env) == 0:
            return "sleep"
        return "noop"


# --- 2. Control azar ---------------------------------------------------------

class ControlAzar:
    """Elige al azar con distribución uniforme entre los actos del cuerpo (``ACCIONES``)."""

    nombre = "azar"

    def reiniciar(self, env: EntornoPradera2) -> None:
        pass

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        return rng.choice(ACCIONES)


# --- 3. Control reactivo (sin memoria) ---------------------------------------

def _paso_bfs_ventana(
    env: EntornoPradera2,
    objetivos: Set[Pos],
    r: int,
) -> Optional[str]:
    """Primer movimiento por camino más corto dentro de la ventana visible ``[-r, r]`` hasta quedar adyacente a alguno
    de ``objetivos`` (o acercarse al máximo dentro de la ventana). No lee nada fuera de ``[-r, r]``."""
    px, py = env.pos
    x_lo, x_hi = max(0, px - r), min(env.lado - 1, px + r)
    y_lo, y_hi = max(0, py - r), min(env.lado - 1, py + r)

    for ox, oy in sorted(objetivos):
        if abs(ox - px) + abs(oy - py) == 1:
            delta = (ox - px, oy - py)
            if env.orientacion == delta:
                return "do"
            return ACCION_POR_DELTA[delta]

    metas: Set[Pos] = set()
    for ox, oy in objetivos:
        for dx, dy in DIRECCIONES:
            nx, ny = ox + dx, oy + dy
            if x_lo <= nx <= x_hi and y_lo <= ny <= y_hi and env.es_transitable((nx, ny)):
                metas.add((nx, ny))

    visitados: Set[Pos] = {env.pos}
    cola: Deque[Tuple[Pos, str]] = collections.deque()
    for dx, dy in DIRECCIONES:
        nx, ny = px + dx, py + dy
        np = (nx, ny)
        if x_lo <= nx <= x_hi and y_lo <= ny <= y_hi and env.es_transitable(np):
            act = ACCION_POR_DELTA[(dx, dy)]
            if np in metas:
                return act
            visitados.add(np)
            cola.append((np, act))

    mejor_fallback: Optional[Tuple[int, str]] = None
    for (nx, ny), act in cola:
        d_min = min(_manhattan((nx, ny), obj) for obj in objetivos)
        cand = (d_min, act)
        if mejor_fallback is None or cand < mejor_fallback:
            mejor_fallback = cand

    while cola:
        actual, primer_acto = cola.popleft()
        d_min = min(_manhattan(actual, obj) for obj in objetivos)
        cand = (d_min, primer_acto)
        if mejor_fallback is None or cand < mejor_fallback:
            mejor_fallback = cand
        for dx, dy in DIRECCIONES:
            nx, ny = actual[0] + dx, actual[1] + dy
            np = (nx, ny)
            if np not in visitados and x_lo <= nx <= x_hi and y_lo <= ny <= y_hi and env.es_transitable(np):
                if np in metas:
                    return primer_acto
                visitados.add(np)
                cola.append((np, primer_acto))

    return mejor_fallback[1] if mejor_fallback is not None else None


def _paseo_correlacionado(env: EntornoPradera2, rng: random.Random, prob_mantener: float = 0.80) -> str:
    px, py = env.pos
    adelante = (px + env.orientacion[0], py + env.orientacion[1])
    if env.es_transitable(adelante) and rng.random() < prob_mantener:
        return ACCION_POR_DELTA[env.orientacion]
    transitables = [
        ACCION_POR_DELTA[(dx, dy)]
        for dx, dy in DIRECCIONES
        if env.es_transitable((px + dx, py + dy))
    ]
    if transitables:
        return rng.choice(transitables)
    return "noop"


class ControlReactivo:
    """Bebe o come solo lo que ve actualmente, duerme cuando el descanso baja, sin memoria entre pasos."""

    nombre = "reactivo"
    UMBRAL_SUENO = 2
    PROB_MANTENER_RUMBO = 0.80

    def reiniciar(self, env: EntornoPradera2) -> None:
        # Sin estado entre pasos (0 memoria)
        pass

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        if env.dormido:
            return "noop"

        px, py = env.pos
        r = env.radio_vista()
        x_lo, x_hi = max(0, px - r), min(env.lado - 1, px + r)
        y_lo, y_hi = max(0, py - r), min(env.lado - 1, py + r)

        rios_visibles: Set[Pos] = set()
        bayas_visibles: Set[Pos] = set()
        for x in range(x_lo, x_hi + 1):
            col = env.terreno[x]
            for y in range(y_lo, y_hi + 1):
                if col[y] == RIO:
                    rios_visibles.add((x, y))
                arb = env.arbustos.get((x, y))
                if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                    bayas_visibles.add((x, y))

        sueno = _nivel_sueno(env)
        urgencia_vital = (env.agua == 0 and bool(rios_visibles)) or (env.comida == 0 and bool(bayas_visibles))
        if sueno == 0 or (sueno <= self.UMBRAL_SUENO and not urgencia_vital):
            return "sleep"

        quiere_agua = env.agua < MAX_NECESIDAD and bool(rios_visibles)
        quiere_comida = env.comida < MAX_NECESIDAD and bool(bayas_visibles)

        orden_busqueda: List[Set[Pos]] = []
        if quiere_agua and quiere_comida:
            if env.agua <= env.comida:
                orden_busqueda = [rios_visibles, bayas_visibles]
            else:
                orden_busqueda = [bayas_visibles, rios_visibles]
        elif quiere_agua:
            orden_busqueda = [rios_visibles]
        elif quiere_comida:
            orden_busqueda = [bayas_visibles]

        for objetivos in orden_busqueda:
            act = _paso_bfs_ventana(env, objetivos, r)
            if act is not None:
                return act

        return _paseo_correlacionado(env, rng, self.PROB_MANTENER_RUMBO)


# --- 3b. Control cuesta abajo (reactivo sin memoria + descenso con sed) ------

def _paso_cuesta_abajo_ventana(env: EntornoPradera2, r: int) -> Optional[str]:
    """Primer movimiento dentro de la ventana visible ``[-r, r]`` hacia la casilla transitable alcanzable con mayor
    bajada respecto a la casilla actual (``altura(q) - altura(pos) < 0``). Solo usa diferencias de altura visibles."""
    if not env.relieve or not env.altura:
        return None
    px, py = env.pos
    h_actual = env.altura_en(env.pos)
    x_lo, x_hi = max(0, px - r), min(env.lado - 1, px + r)
    y_lo, y_hi = max(0, py - r), min(env.lado - 1, py + r)

    visitados: Set[Pos] = {env.pos}
    cola: Deque[Tuple[Pos, str, int]] = collections.deque()
    mejor: Optional[Tuple[float, int, Pos, str]] = None

    for dx, dy in DIRECCIONES:
        nx, ny = px + dx, py + dy
        np = (nx, ny)
        if x_lo <= nx <= x_hi and y_lo <= ny <= y_hi and env.es_transitable(np):
            act = ACCION_POR_DELTA[(dx, dy)]
            visitados.add(np)
            cola.append((np, act, 1))
            desnivel = round(env.altura_en(np) - h_actual, 4)
            if desnivel < -1e-4:
                cand = (desnivel, 1, np, act)
                if mejor is None or cand < mejor:
                    mejor = cand

    while cola:
        actual, primer_acto, pasos = cola.popleft()
        for dx, dy in DIRECCIONES:
            nx, ny = actual[0] + dx, actual[1] + dy
            np = (nx, ny)
            if np not in visitados and x_lo <= nx <= x_hi and y_lo <= ny <= y_hi and env.es_transitable(np):
                visitados.add(np)
                pasos_sig = pasos + 1
                cola.append((np, primer_acto, pasos_sig))
                desnivel = round(env.altura_en(np) - h_actual, 4)
                if desnivel < -1e-4:
                    cand = (desnivel, pasos_sig, np, primer_acto)
                    if mejor is None or cand < mejor:
                        mejor = cand

    return mejor[3] if mejor is not None else None


class ControlCuestaAbajo:
    """Reactivo sin memoria que, con sed y sin agua a la vista, baja siguiendo las diferencias de altura visibles."""

    nombre = "cuesta_abajo"
    UMBRAL_SUENO = 2
    UMBRAL_SED_BAJAR = 5
    PROB_MANTENER_RUMBO = 0.80

    def reiniciar(self, env: EntornoPradera2) -> None:
        pass

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        if env.dormido:
            return "noop"

        px, py = env.pos
        r = env.radio_vista()
        x_lo, x_hi = max(0, px - r), min(env.lado - 1, px + r)
        y_lo, y_hi = max(0, py - r), min(env.lado - 1, py + r)

        rios_visibles: Set[Pos] = set()
        bayas_visibles: Set[Pos] = set()
        for x in range(x_lo, x_hi + 1):
            col = env.terreno[x]
            for y in range(y_lo, y_hi + 1):
                if col[y] == RIO:
                    rios_visibles.add((x, y))
                arb = env.arbustos.get((x, y))
                if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                    bayas_visibles.add((x, y))

        sueno = _nivel_sueno(env)
        urgencia_vital = (env.agua == 0 and bool(rios_visibles)) or (env.comida == 0 and bool(bayas_visibles))
        if sueno == 0 or (sueno <= self.UMBRAL_SUENO and not urgencia_vital):
            return "sleep"

        quiere_agua_vista = env.agua < MAX_NECESIDAD and bool(rios_visibles)
        quiere_comida_vista = env.comida < MAX_NECESIDAD and bool(bayas_visibles)

        if quiere_agua_vista and quiere_comida_vista:
            orden = [rios_visibles, bayas_visibles] if env.agua <= env.comida else [bayas_visibles, rios_visibles]
            for objetivos in orden:
                act = _paso_bfs_ventana(env, objetivos, r)
                if act is not None:
                    return act
        elif quiere_agua_vista:
            act = _paso_bfs_ventana(env, rios_visibles, r)
            if act is not None:
                return act
        elif quiere_comida_vista and (env.agua > self.UMBRAL_SED_BAJAR or env.comida <= env.agua):
            act = _paso_bfs_ventana(env, bayas_visibles, r)
            if act is not None:
                return act

        # Con sed y sin agua a la vista: bajar por el desnivel percibido
        if env.agua <= self.UMBRAL_SED_BAJAR and not rios_visibles:
            act_bajar = _paso_cuesta_abajo_ventana(env, r)
            if act_bajar is not None:
                return act_bajar

        if quiere_comida_vista:
            act = _paso_bfs_ventana(env, bayas_visibles, r)
            if act is not None:
                return act

        return _paseo_correlacionado(env, rng, self.PROB_MANTENER_RUMBO)


# --- 4. Control buen forrajeador (el techo) ----------------------------------

class ControlBuenForrajeador:
    """Conoce el mapa estático (terreno y arbustos), ve lobos solo dentro de ``radio_vista()``, va por el camino más
    corto al agua o a las bayas cuando una necesidad aprieta, duerme lejos de los lobos y huye."""

    nombre = "buen_forrajeador"
    UMBRAL_APRIETA_AGUA = 5
    UMBRAL_APRIETA_COMIDA = 5
    UMBRAL_NOCHE_AGUA = 3
    UMBRAL_NOCHE_COMIDA = 3
    UMBRAL_SUENO = 3
    DIST_DORMIR_SEGURO = 14
    DIST_REPOSO_SEGURO = 10
    PASOS_MEMORIA_LOBO = 15

    def __init__(self) -> None:
        self._dist_beber: List[List[int]] = []
        self._dist_seguro: List[List[int]] = []
        self._objetivo_arbusto: Optional[Pos] = None
        self._ruta_arbusto: Deque[Pos] = collections.deque()
        self._lobos_recientes: Dict[str, Tuple[Pos, int]] = {}

    def reiniciar(self, env: EntornoPradera2) -> None:
        lado = env.lado
        self._objetivo_arbusto = None
        self._ruta_arbusto.clear()
        self._lobos_recientes.clear()

        def _transitable_estatico(x: int, y: int) -> bool:
            return (
                0 <= x < lado
                and 0 <= y < lado
                and env.terreno[x][y] in TERRENOS_TRANSITABLES
                and (x, y) not in env.arbustos
            )

        orillas_rio: List[Pos] = []
        for x in range(lado):
            for y in range(lado):
                if not _transitable_estatico(x, y):
                    continue
                if any(
                    0 <= x + dx < lado and 0 <= y + dy < lado and env.terreno[x + dx][y + dy] == RIO
                    for dx, dy in DIRECCIONES
                ):
                    orillas_rio.append((x, y))
        self._dist_beber = self._bfs_estatico(lado, orillas_rio, _transitable_estatico)

        seguras: List[Pos] = [
            (x, y)
            for x in range(lado)
            for y in range(lado)
            if _transitable_estatico(x, y)
            and (env.terreno[x][y] == ARIDA or env.dist_agua[x][y] >= self.DIST_DORMIR_SEGURO)
        ]
        if not seguras:
            seguras = [
                (x, y)
                for x in range(lado)
                for y in range(lado)
                if _transitable_estatico(x, y)
            ]
        self._dist_seguro = self._bfs_estatico(lado, seguras, _transitable_estatico)

    @staticmethod
    def _bfs_estatico(
        lado: int,
        fuentes: List[Pos],
        es_libre: Callable[[int, int], bool],
    ) -> List[List[int]]:
        INF = 10**9
        dist = [[INF for _ in range(lado)] for _ in range(lado)]
        cola: Deque[Pos] = collections.deque()
        for fx, fy in fuentes:
            if dist[fx][fy] == INF:
                dist[fx][fy] = 0
                cola.append((fx, fy))
        while cola:
            x, y = cola.popleft()
            d_sig = dist[x][y] + 1
            for dx, dy in DIRECCIONES:
                nx, ny = x + dx, y + dy
                if es_libre(nx, ny) and dist[nx][ny] == INF:
                    dist[nx][ny] = d_sig
                    cola.append((nx, ny))
        return dist

    @staticmethod
    def _lobos_visibles(env: EntornoPradera2) -> List[Lobo]:
        r = env.radio_vista()
        return [lobo for lobo in env.lobos if _chebyshev(lobo.pos, env.pos) <= r]

    @staticmethod
    def _rio_adyacente(env: EntornoPradera2) -> Optional[Pos]:
        px, py = env.pos
        delante = env.casilla_delante()
        if delante is not None and env.terreno[delante[0]][delante[1]] == RIO:
            return delante
        for dx, dy in DIRECCIONES:
            nx, ny = px + dx, py + dy
            if 0 <= nx < env.lado and 0 <= ny < env.lado and env.terreno[nx][ny] == RIO:
                return (nx, ny)
        return None

    @staticmethod
    def _arbusto_maduro_adyacente(env: EntornoPradera2) -> Optional[Pos]:
        px, py = env.pos
        delante = env.casilla_delante()
        if delante is not None:
            arb = env.arbustos.get(delante)
            if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                return delante
        for dx, dy in DIRECCIONES:
            np = (px + dx, py + dy)
            arb = env.arbustos.get(np)
            if arb is not None and arb.bayas(env.paso, env.reposicion) > 0:
                return np
        return None

    def _huir_posiciones(self, env: EntornoPradera2, amenazas: List[Pos]) -> str:
        px, py = env.pos
        mejor_clave: Optional[Tuple[int, int, int, int, int]] = None
        mejor_acto = "noop"
        for idx, (dx, dy) in enumerate(DIRECCIONES):
            np = (px + dx, py + dy)
            if not env.es_transitable(np):
                continue
            d_min = min(_manhattan(pos_l, np) for pos_l in amenazas)
            es_arida = 1 if env.terreno[np[0]][np[1]] == ARIDA else 0
            salidas = sum(1 for ex, ey in DIRECCIONES if env.es_transitable((np[0] + ex, np[1] + ey)))
            grado_salida = 2 if salidas >= 2 else (1 if salidas == 1 else 0)
            d_suma = sum(_manhattan(pos_l, np) for pos_l in amenazas)
            clave = (d_min, es_arida, grado_salida, d_suma, -idx)
            if mejor_clave is None or clave > mejor_clave:
                mejor_clave = clave
                mejor_acto = ACCION_POR_DELTA[(dx, dy)]
        return mejor_acto

    def _dormir_lejos_de_lobos(self, env: EntornoPradera2, amenazas_recientes: List[Pos]) -> str:
        px, py = env.pos
        sueno = _nivel_sueno(env)
        lejos_recientes = not amenazas_recientes or min(_manhattan(p, env.pos) for p in amenazas_recientes) >= 10
        if amenazas_recientes and not lejos_recientes and sueno > 0:
            return self._huir_posiciones(env, amenazas_recientes)
        if env.terreno[px][py] == ARIDA or env.dist_agua[px][py] >= self.DIST_DORMIR_SEGURO or sueno == 0:
            return "sleep"
        if self._dist_seguro[px][py] <= sueno * 15:
            paso_seguro = self._avanzar_por_mapa_dist(env, self._dist_seguro)
            if paso_seguro is not None:
                return paso_seguro
        if env.dist_agua[px][py] >= 8:
            return "sleep"
        mejor_d = env.dist_agua[px][py]
        mejor_acto: Optional[str] = None
        for dx, dy in DIRECCIONES:
            np = (px + dx, py + dy)
            if env.es_transitable(np) and env.dist_agua[np[0]][np[1]] > mejor_d:
                mejor_d = env.dist_agua[np[0]][np[1]]
                mejor_acto = ACCION_POR_DELTA[(dx, dy)]
        return mejor_acto if mejor_acto is not None else "sleep"

    def _avanzar_por_mapa_dist(self, env: EntornoPradera2, mapa_dist: List[List[int]]) -> Optional[str]:
        px, py = env.pos
        d_actual = mapa_dist[px][py]
        mejor_d = d_actual
        mejor_acto: Optional[str] = None
        for dx, dy in DIRECCIONES:
            np = (px + dx, py + dy)
            if not env.es_transitable(np):
                continue
            d_np = mapa_dist[np[0]][np[1]]
            if d_np < mejor_d:
                mejor_d = d_np
                mejor_acto = ACCION_POR_DELTA[(dx, dy)]
        if mejor_acto is not None:
            return mejor_acto
        visitados: Set[Pos] = {env.pos}
        cola: Deque[Tuple[Pos, str, int]] = collections.deque()
        for dx, dy in DIRECCIONES:
            np = (px + dx, py + dy)
            if env.es_transitable(np):
                act = ACCION_POR_DELTA[(dx, dy)]
                visitados.add(np)
                cola.append((np, act, 1))
        while cola:
            pos_c, act_0, prof = cola.popleft()
            if mapa_dist[pos_c[0]][pos_c[1]] < d_actual:
                return act_0
            if prof >= 16:
                continue
            for dx, dy in DIRECCIONES:
                np = (pos_c[0] + dx, pos_c[1] + dy)
                if np not in visitados and env.es_transitable(np):
                    visitados.add(np)
                    cola.append((np, act_0, prof + 1))
        return None

    def _ir_a_agua(self, env: EntornoPradera2) -> Optional[str]:
        rio_adj = self._rio_adyacente(env)
        if rio_adj is not None:
            delta = (rio_adj[0] - env.pos[0], rio_adj[1] - env.pos[1])
            if env.orientacion == delta:
                return "do"
            return ACCION_POR_DELTA[delta]
        return self._avanzar_por_mapa_dist(env, self._dist_beber)

    def _calcular_ruta_a_baya(self, env: EntornoPradera2) -> bool:
        """BFS exacto desde ``env.pos`` hasta la casilla transitable más cercana adyacente a un arbusto con bayas."""
        self._objetivo_arbusto = None
        self._ruta_arbusto.clear()

        metas_arbusto: Dict[Pos, Pos] = {}
        metas_respaldo: Dict[Pos, Pos] = {}
        amenazas_act = [lpos for lpos, p in self._lobos_recientes.values() if env.paso - p <= self.PASOS_MEMORIA_LOBO]
        for arb_pos, arb in env.arbustos.items():
            if arb.bayas(env.paso, env.reposicion) > 0:
                lejos_lobo = all(_manhattan(arb_pos, lp) > 7 for lp in amenazas_act)
                for dx, dy in DIRECCIONES:
                    np = (arb_pos[0] + dx, arb_pos[1] + dy)
                    if np == env.pos or env.es_transitable(np):
                        metas_respaldo.setdefault(np, arb_pos)
                        if lejos_lobo:
                            metas_arbusto.setdefault(np, arb_pos)
        if not metas_arbusto:
            metas_arbusto = metas_respaldo

        if not metas_arbusto:
            mejor_t: Optional[Tuple[int, Pos]] = None
            for arb_pos, arb in env.arbustos.items():
                faltan = max(0, env.reposicion - (env.paso - arb.paso_ref))
                cand = (faltan + _manhattan(env.pos, arb_pos), arb_pos)
                if mejor_t is None or cand < mejor_t:
                    mejor_t = cand
            if mejor_t is None:
                return False
            arb_pos = mejor_t[1]
            for dx, dy in DIRECCIONES:
                np = (arb_pos[0] + dx, arb_pos[1] + dy)
                if np == env.pos or env.es_transitable(np):
                    metas_arbusto[np] = arb_pos
            if not metas_arbusto:
                return False

        if env.pos in metas_arbusto:
            self._objetivo_arbusto = metas_arbusto[env.pos]
            return True

        padre: Dict[Pos, Optional[Pos]] = {env.pos: None}
        cola: Deque[Pos] = collections.deque([env.pos])
        destino_encontrado: Optional[Pos] = None

        while cola:
            actual = cola.popleft()
            for dx, dy in DIRECCIONES:
                np = (actual[0] + dx, actual[1] + dy)
                if np not in padre and env.es_transitable(np):
                    padre[np] = actual
                    if np in metas_arbusto:
                        destino_encontrado = np
                        break
                    cola.append(np)
            if destino_encontrado is not None:
                break

        if destino_encontrado is None:
            return False

        camino: List[Pos] = []
        cur: Optional[Pos] = destino_encontrado
        while cur is not None and cur != env.pos:
            camino.append(cur)
            cur = padre[cur]
        camino.reverse()
        self._ruta_arbusto = collections.deque(camino)
        self._objetivo_arbusto = metas_arbusto[destino_encontrado]
        return True

    def _ir_a_bayas(self, env: EntornoPradera2) -> Optional[str]:
        baya_adj = self._arbusto_maduro_adyacente(env)
        if baya_adj is not None:
            self._ruta_arbusto.clear()
            self._objetivo_arbusto = baya_adj
            delta = (baya_adj[0] - env.pos[0], baya_adj[1] - env.pos[1])
            if env.orientacion == delta:
                return "do"
            return ACCION_POR_DELTA[delta]

        ruta_valida = (
            self._objetivo_arbusto is not None
            and bool(self._ruta_arbusto)
            and env.arbustos[self._objetivo_arbusto].bayas(env.paso, env.reposicion) > 0
            and _manhattan(env.pos, self._ruta_arbusto[0]) == 1
            and env.es_transitable(self._ruta_arbusto[0])
        )
        if not ruta_valida:
            if not self._calcular_ruta_a_baya(env):
                return None
            if not self._ruta_arbusto:
                if self._objetivo_arbusto is not None and _manhattan(env.pos, self._objetivo_arbusto) == 1:
                    delta = (self._objetivo_arbusto[0] - env.pos[0], self._objetivo_arbusto[1] - env.pos[1])
                    return "do" if env.orientacion == delta else ACCION_POR_DELTA[delta]
                return None

        sig = self._ruta_arbusto.popleft()
        delta = (sig[0] - env.pos[0], sig[1] - env.pos[1])
        return ACCION_POR_DELTA[delta]

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        if env.dormido:
            return "noop"

        px, py = env.pos
        sueno = _nivel_sueno(env)
        lobos_vis = self._lobos_visibles(env)
        for lobo in lobos_vis:
            self._lobos_recientes[lobo.id] = (lobo.pos, env.paso)
        self._lobos_recientes = {
            lid: (lpos, p)
            for lid, (lpos, p) in self._lobos_recientes.items()
            if env.paso - p <= self.PASOS_MEMORIA_LOBO
        }
        amenazas_recientes = [lpos for lpos, _ in self._lobos_recientes.values()]

        # 1. Huir de lobos visibles (en zona árida solo si un lobo está a distancia Manhattan <= 2)
        if lobos_vis:
            self._ruta_arbusto.clear()
            pos_vis = [lobo.pos for lobo in lobos_vis]
            d_min_lobo = min(_manhattan(p, env.pos) for p in pos_vis)
            en_arida_segura = env.terreno[px][py] == ARIDA and d_min_lobo >= 3
            if not en_arida_segura:
                if d_min_lobo >= 2 and env.salud <= 2:
                    if env.agua == 0 and self._rio_adyacente(env) == env.casilla_delante():
                        return "do"
                    if env.comida == 0 and self._arbusto_maduro_adyacente(env) == env.casilla_delante():
                        return "do"
                return self._huir_posiciones(env, pos_vis)

        recientes_cerca = [
            lpos
            for lpos, paso_v in self._lobos_recientes.values()
            if env.paso - paso_v <= 10 and _manhattan(lpos, env.pos) <= 8
        ]
        if recientes_cerca and env.terreno[px][py] != ARIDA and env.agua > 0 and env.comida > 0:
            return self._huir_posiciones(env, recientes_cerca)

        rio_adj = self._rio_adyacente(env)
        baya_adj = self._arbusto_maduro_adyacente(env)

        # 2. Si el descanso llegó a 0 y ni el agua ni la comida corren peligro durante el sueño (~99 pasos), dormir ya
        if sueno == 0 and env.agua >= 2 and env.comida >= 2:
            return "sleep"

        # 3. Necesidades que aprietan (en cascada, de noche espera al día salvo que agua/comida <= 3)
        if env.cuerpo == "cascada" and not env.es_dia():
            umbral_agua = self.UMBRAL_NOCHE_AGUA
            umbral_comida = self.UMBRAL_NOCHE_COMIDA
        else:
            umbral_agua = self.UMBRAL_APRIETA_AGUA
            umbral_comida = self.UMBRAL_APRIETA_COMIDA

        quiere_agua = (env.agua <= umbral_agua) or (rio_adj is not None and env.agua < MAX_NECESIDAD)
        quiere_comida = (env.comida <= umbral_comida) or (baya_adj is not None and env.comida < MAX_NECESIDAD)

        if sueno <= self.UMBRAL_SUENO and env.agua > 3 and env.comida > 3:
            return self._dormir_lejos_de_lobos(env, amenazas_recientes)

        if quiere_agua or quiere_comida:
            orden: Tuple[str, ...]
            if quiere_agua and quiere_comida:
                if rio_adj is not None and env.agua < MAX_NECESIDAD and env.comida > 1:
                    orden = ("agua", "comida")
                elif baya_adj is not None and env.comida < MAX_NECESIDAD and env.agua > 1:
                    orden = ("comida", "agua")
                elif env.agua * env.pasos_agua_mov <= env.comida * env.pasos_hambre_mov:
                    orden = ("agua", "comida")
                else:
                    orden = ("comida", "agua")
            elif quiere_agua:
                orden = ("agua",)
            else:
                orden = ("comida",)

            for nec in orden:
                act = self._ir_a_agua(env) if nec == "agua" else self._ir_a_bayas(env)
                if act is not None:
                    return act

        # 4. Dormir lejos de los lobos cuando el descanso baja
        if sueno <= self.UMBRAL_SUENO:
            return self._dormir_lejos_de_lobos(env, amenazas_recientes)

        # 5. Saciado: apartarse de la orilla (donde bajan los lobos en el crepúsculo) y reposar para ahorrar
        if env.dist_agua[px][py] < self.DIST_REPOSO_SEGURO:
            paso_apartar = self._avanzar_por_mapa_dist(env, self._dist_seguro)
            if paso_apartar is not None:
                return paso_apartar
        return "noop"


# --- Comprobaciones fisiológicas sin lobos (encargo 94) ----------------------

class ControlComprobacion(ControlBuenForrajeador):
    """Variante sin lobos del buen forrajeador para aislar cada privación fisiológica:
    - ``permitir_beber=False``: nunca bebe (busca cuando la sed aprieta).
    - ``permitir_comer=False``: bebe y duerme con normalidad, nunca come (busca cuando el hambre aprieta).
    - ``permitir_dormir=False``: bebe y come con normalidad, nunca ejecuta ``sleep`` por voluntad propia.
    """

    def __init__(
        self,
        *,
        permitir_beber: bool = True,
        permitir_comer: bool = True,
        permitir_dormir: bool = True,
    ) -> None:
        super().__init__()
        self.permitir_beber = permitir_beber
        self.permitir_comer = permitir_comer
        self.permitir_dormir = permitir_dormir

    def actuar(self, env: EntornoPradera2, rng: random.Random) -> str:
        if env.dormido:
            return "noop"

        sueno = _nivel_sueno(env)
        rio_adj = self._rio_adyacente(env) if self.permitir_beber else None
        baya_adj = self._arbusto_maduro_adyacente(env) if self.permitir_comer else None

        if self.permitir_dormir and sueno <= self.UMBRAL_SUENO and (not self.permitir_beber or env.agua > 2) and (
            not self.permitir_comer or env.comida > 2
        ):
            return "sleep"

        quiere_agua = self.permitir_beber and (
            (env.agua <= self.UMBRAL_APRIETA_AGUA) or (rio_adj is not None and env.agua < MAX_NECESIDAD)
        )
        quiere_comida = self.permitir_comer and (
            (env.comida <= self.UMBRAL_APRIETA_COMIDA) or (baya_adj is not None and env.comida < MAX_NECESIDAD)
        )

        if quiere_agua or quiere_comida:
            if quiere_agua and quiere_comida:
                orden: Tuple[str, ...] = (
                    ("agua", "comida")
                    if env.agua * env.pasos_agua_mov <= env.comida * env.pasos_hambre_mov
                    else ("comida", "agua")
                )
            elif quiere_agua:
                orden = ("agua",)
            else:
                orden = ("comida",)
            for nec in orden:
                act = self._ir_a_agua(env) if nec == "agua" else self._ir_a_bayas(env)
                if act is not None:
                    return act

        if self.permitir_dormir and sueno <= self.UMBRAL_SUENO:
            return "sleep"

        # Si una necesidad privada aprieta, el animal camina buscando en lugar de quedarse inmóvil
        if (not self.permitir_beber and env.agua <= self.UMBRAL_APRIETA_AGUA) or (
            not self.permitir_comer and env.comida <= self.UMBRAL_APRIETA_COMIDA
        ):
            return _paseo_correlacionado(env, rng, 0.80)

        return "noop"


def comprobar_fisiologia_sin_lobos(
    semilla: int,
    vidas: int = 30,
    *,
    reposicion: int = REPOSICION_DEFECTO,
    tasas_agua: Optional[Tuple[int, int, int]] = None,
    tasas_hambre: Optional[Tuple[int, int, int]] = None,
    tasas_energia_carencia: Tuple[int, int, int] = (
        CASCADA_ENERGIA_BAJA_SED,
        CASCADA_ENERGIA_BAJA_HAMBRE,
        CASCADA_ENERGIA_BAJA_DESCANSO,
    ),
    tasas_energia_sube: Tuple[int, int] = (
        CASCADA_ENERGIA_SUBE_DESPIERTA,
        CASCADA_ENERGIA_SUBE_DORMIDA,
    ),
) -> Dict[str, Any]:
    """Ejecuta las cuatro comprobaciones sin lobos en cuerpo ``cascada`` (horizonte amplio 20000 pasos)."""
    casos: Dict[str, Tuple[Dict[str, bool], bool]] = {
        "nunca_bebe": ({"permitir_beber": False, "permitir_comer": True, "permitir_dormir": True}, True),
        "bebe_y_no_come": ({"permitir_beber": True, "permitir_comer": False, "permitir_dormir": True}, True),
        "nunca_se_acuesta_sin_microsuenos": ({"permitir_beber": True, "permitir_comer": True, "permitir_dormir": False}, False),
        "nunca_se_acuesta_con_microsuenos": ({"permitir_beber": True, "permitir_comer": True, "permitir_dormir": False}, True),
    }
    salida: Dict[str, Any] = {}
    for nombre_caso, (kwargs_ctrl, usar_micro) in casos.items():
        pasos_l: List[int] = []
        micro_iniciados: List[int] = []
        causas: Dict[str, int] = {}
        for i in range(int(vidas)):
            s_mapa, s_ctrl = semilla_episodio(semilla, i)
            env = EntornoPradera2(
                n_lobos=0,
                reposicion=reposicion,
                longitud=20000,
                cuerpo="cascada",
                tasas_agua=tasas_agua,
                tasas_hambre=tasas_hambre,
                tasas_energia_carencia=tasas_energia_carencia,
                tasas_energia_sube=tasas_energia_sube,
                microsuenos=usar_micro,
            )
            env.reiniciar(s_mapa)
            ctrl = ControlComprobacion(**kwargs_ctrl)
            ctrl.reiniciar(env)
            rng = random.Random(s_ctrl)
            while not env.terminado:
                env.step(ctrl.actuar(env, rng))
            pasos_l.append(env.paso)
            micro_iniciados.append(int(env.registro.get("microsuenos_iniciados", 0)))
            c = "horizonte" if env.causa_muerte is None else str(env.causa_muerte)
            causas[c] = causas.get(c, 0) + 1
        media_p = statistics.fmean(pasos_l)
        mediana_p = float(statistics.median(pasos_l))
        salida[nombre_caso] = {
            "vidas": int(vidas),
            "media_pasos": round(media_p, 1),
            "media_dias": round(media_p / DURACION_DIA, 2),
            "mediana_pasos": round(mediana_p, 1),
            "mediana_dias": round(mediana_p / DURACION_DIA, 2),
            "min_dias": round(min(pasos_l) / DURACION_DIA, 2),
            "max_dias": round(max(pasos_l) / DURACION_DIA, 2),
            "media_microsuenos": round(statistics.fmean(micro_iniciados), 1),
            "causas": causas,
        }
    return salida


def crear_control(nombre: str) -> Any:
    if nombre == "quieto":
        return ControlQuieto()
    if nombre == "azar":
        return ControlAzar()
    if nombre == "reactivo":
        return ControlReactivo()
    if nombre == "cuesta_abajo":
        return ControlCuestaAbajo()
    if nombre == "buen_forrajeador":
        return ControlBuenForrajeador()
    raise ValueError(f"Control desconocido: {nombre!r}. Disponibles: {', '.join(NOMBRES_CONTROLES)}")


def _hay_rio_visible(env: EntornoPradera2) -> bool:
    if env.dormido:
        return False
    px, py = env.pos
    r = env.radio_vista()
    for x in range(max(0, px - r), min(env.lado, px + r + 1)):
        col = env.terreno[x]
        for y in range(max(0, py - r), min(env.lado, py + r + 1)):
            if col[y] == RIO:
                return True
    return False


def _hay_baya_visible(env: EntornoPradera2) -> bool:
    if env.dormido:
        return False
    px, py = env.pos
    r = env.radio_vista()
    for pos, arb in env.arbustos.items():
        if abs(pos[0] - px) <= r and abs(pos[1] - py) <= r and arb.bayas(env.paso, env.reposicion) > 0:
            return True
    return False


# --- Ejecución y resumen de controles ----------------------------------------

def _tasas_por_defecto(
    cuerpo: str,
    tasas_agua: Optional[Tuple[int, int, int]],
    tasas_hambre: Optional[Tuple[int, int, int]],
) -> Tuple[Tuple[int, int, int], Tuple[int, int, int]]:
    if tasas_agua is None:
        tasas_agua = (
            (CASCADA_AGUA_REPOSO, CASCADA_AGUA_MOV, CASCADA_AGUA_DORMIDA)
            if cuerpo == "cascada"
            else (PASOS_AGUA_REPOSO, PASOS_AGUA_MOV, PASOS_AGUA_DORMIDA)
        )
    if tasas_hambre is None:
        tasas_hambre = (
            (CASCADA_COMIDA_REPOSO, CASCADA_COMIDA_MOV, CASCADA_COMIDA_DORMIDA)
            if cuerpo == "cascada"
            else (PASOS_HAMBRE_REPOSO, PASOS_HAMBRE_MOV, PASOS_HAMBRE_DORMIDA)
        )
    return tasas_agua, tasas_hambre


def ejecutar_vida_control(
    nombre_control: str,
    semilla_mapa: int,
    semilla_ctrl: int,
    *,
    n_lobos: int = LOBOS_DEFECTO,
    reposicion: int = REPOSICION_DEFECTO,
    longitud: int = LONGITUD_DEFECTO,
    cuerpo: str = CUERPO_DEFECTO,
    tasas_agua: Optional[Tuple[int, int, int]] = None,
    tasas_hambre: Optional[Tuple[int, int, int]] = None,
    tasas_energia_carencia: Tuple[int, int, int] = (
        CASCADA_ENERGIA_BAJA_SED,
        CASCADA_ENERGIA_BAJA_HAMBRE,
        CASCADA_ENERGIA_BAJA_DESCANSO,
    ),
    tasas_energia_sube: Tuple[int, int] = (
        CASCADA_ENERGIA_SUBE_DESPIERTA,
        CASCADA_ENERGIA_SUBE_DORMIDA,
    ),
    microsuenos: bool = True,
    relieve: bool = False,
    rocas: bool = False,
    coef_subida: float = RELIEVE_COEF_SUBIDA,
    altura_colina: float = RELIEVE_ALTURA_COLINA,
    n_hondonadas: Optional[int] = None,
) -> Dict[str, Any]:
    t_agua, t_hambre = _tasas_por_defecto(cuerpo, tasas_agua, tasas_hambre)
    env = EntornoPradera2(
        n_lobos=n_lobos,
        reposicion=reposicion,
        longitud=longitud,
        cuerpo=cuerpo,
        tasas_agua=t_agua,
        tasas_hambre=t_hambre,
        tasas_energia_carencia=tasas_energia_carencia,
        tasas_energia_sube=tasas_energia_sube,
        microsuenos=microsuenos,
        relieve=relieve,
        rocas=rocas,
        coef_subida=coef_subida,
        altura_colina=altura_colina,
        n_hondonadas=n_hondonadas,
    )
    env.reiniciar(semilla_mapa)
    ctrl = crear_control(nombre_control)
    ctrl.reiniciar(env)
    rng = random.Random(semilla_ctrl)

    medir_descenso = nombre_control == "cuesta_abajo"
    intentos_cuesta_abajo = 0
    llegadas_agua_cuesta_abajo = 0
    buscando_agua = False
    pasos_sin_bajada = 0
    pasos_descenso_activo = 0
    atrapado_en_hondonada = False

    while not env.terminado:
        if medir_descenso and not env.dormido:
            rio_vis = _hay_rio_visible(env)
            if rio_vis:
                if buscando_agua:
                    llegadas_agua_cuesta_abajo += 1
                    buscando_agua = False
                    pasos_sin_bajada = 0
                    pasos_descenso_activo = 0
                atrapado_en_hondonada = False
            elif env.agua > ControlCuestaAbajo.UMBRAL_SED_BAJAR:
                atrapado_en_hondonada = False
            else:
                sueno = _nivel_sueno(env)
                baya_prioritaria = (
                    env.comida < MAX_NECESIDAD
                    and env.comida <= env.agua
                    and _hay_baya_visible(env)
                )
                if (
                    not buscando_agua
                    and not atrapado_en_hondonada
                    and env.agua <= ControlCuestaAbajo.UMBRAL_SED_BAJAR
                    and sueno > ControlCuestaAbajo.UMBRAL_SUENO
                    and not baya_prioritaria
                ):
                    intentos_cuesta_abajo += 1
                    if _paso_cuesta_abajo_ventana(env, env.radio_vista()) is None:
                        # Sin relieve o ya en un mínimo local seco: bajar no lleva al agua
                        atrapado_en_hondonada = True
                    else:
                        buscando_agua = True
                        pasos_sin_bajada = 0
                        pasos_descenso_activo = 0

        hay_bajada_antes = (
            _paso_cuesta_abajo_ventana(env, env.radio_vista()) is not None
            if (medir_descenso and buscando_agua and not env.dormido)
            else False
        )
        accion = ctrl.actuar(env, rng)
        res = env.step(accion)

        if medir_descenso and buscando_agua:
            if res["bebio"] or _hay_rio_visible(env):
                llegadas_agua_cuesta_abajo += 1
                buscando_agua = False
                pasos_sin_bajada = 0
                pasos_descenso_activo = 0
                atrapado_en_hondonada = False
            elif not env.dormido:
                pasos_descenso_activo += 1
                if hay_bajada_antes:
                    pasos_sin_bajada = 0
                else:
                    pasos_sin_bajada += 1
                if pasos_sin_bajada >= PASOS_FONDO_SECO or pasos_descenso_activo >= 160:
                    buscando_agua = False
                    pasos_sin_bajada = 0
                    pasos_descenso_activo = 0
                    atrapado_en_hondonada = True

    llego_horizonte = env.causa_muerte is None and env.paso >= env.longitud
    if medir_descenso and buscando_agua and llego_horizonte and pasos_descenso_activo < 40:
        intentos_cuesta_abajo = max(0, intentos_cuesta_abajo - 1)

    salida: Dict[str, Any] = {
        "pasos": env.paso,
        "dias": round(env.paso / DURACION_DIA, 3),
        "llego_horizonte": llego_horizonte,
        "causa_muerte": env.causa_muerte,
        "necesidades_a_cero": list(env.necesidades_a_cero),
        "bayas_comidas": int(env.registro["bayas_comidas"]),
        "tragos_bebidos": int(env.registro["tragos_bebidos"]),
        "mordiscos_recibidos": int(env.registro["mordiscos_recibidos"]),
    }
    if cuerpo == "cascada":
        salida["microsuenos_iniciados"] = int(env.registro.get("microsuenos_iniciados", 0))
    if medir_descenso:
        salida["intentos_cuesta_abajo"] = intentos_cuesta_abajo
        salida["llegadas_agua_cuesta_abajo"] = llegadas_agua_cuesta_abajo
    return salida


def medir_control(
    nombre_control: str,
    semilla: int,
    vidas: int,
    *,
    n_lobos: int = LOBOS_DEFECTO,
    reposicion: int = REPOSICION_DEFECTO,
    longitud: int = LONGITUD_DEFECTO,
    cuerpo: str = CUERPO_DEFECTO,
    tasas_agua: Optional[Tuple[int, int, int]] = None,
    tasas_hambre: Optional[Tuple[int, int, int]] = None,
    tasas_energia_carencia: Tuple[int, int, int] = (
        CASCADA_ENERGIA_BAJA_SED,
        CASCADA_ENERGIA_BAJA_HAMBRE,
        CASCADA_ENERGIA_BAJA_DESCANSO,
    ),
    tasas_energia_sube: Tuple[int, int] = (
        CASCADA_ENERGIA_SUBE_DESPIERTA,
        CASCADA_ENERGIA_SUBE_DORMIDA,
    ),
    microsuenos: bool = True,
    relieve: bool = False,
    rocas: bool = False,
    coef_subida: float = RELIEVE_COEF_SUBIDA,
    altura_colina: float = RELIEVE_ALTURA_COLINA,
    n_hondonadas: Optional[int] = None,
) -> Dict[str, Any]:
    t_agua, t_hambre = _tasas_por_defecto(cuerpo, tasas_agua, tasas_hambre)
    t0 = time.perf_counter()
    episodios: List[Dict[str, Any]] = []
    for i in range(int(vidas)):
        s_mapa, s_ctrl = semilla_episodio(semilla, i)
        episodios.append(
            ejecutar_vida_control(
                nombre_control,
                s_mapa,
                s_ctrl,
                n_lobos=n_lobos,
                reposicion=reposicion,
                longitud=longitud,
                cuerpo=cuerpo,
                tasas_agua=t_agua,
                tasas_hambre=t_hambre,
                tasas_energia_carencia=tasas_energia_carencia,
                tasas_energia_sube=tasas_energia_sube,
                microsuenos=microsuenos,
                relieve=relieve,
                rocas=rocas,
                coef_subida=coef_subida,
                altura_colina=altura_colina,
                n_hondonadas=n_hondonadas,
            )
        )
    dt = time.perf_counter() - t0
    pasos_lista = [int(e["pasos"]) for e in episodios]
    total_pasos = sum(pasos_lista)
    n = len(episodios)
    horizonte_n = sum(1 for e in episodios if e["llego_horizonte"])
    causas: Dict[str, int] = {"vivo": 0, "sed": 0, "hambre": 0, "agotamiento": 0, "lobo": 0}
    for e in episodios:
        c = e["causa_muerte"]
        causas["vivo" if c is None else str(c)] = causas.get("vivo" if c is None else str(c), 0) + 1

    media_pasos = statistics.fmean(pasos_lista)
    mediana_pasos = statistics.median(pasos_lista)
    res: Dict[str, Any] = {
        "control": nombre_control,
        "cuerpo": cuerpo,
        "relieve": bool(relieve),
        "rocas": bool(rocas),
        "semilla": int(semilla),
        "vidas": n,
        "horizonte": int(longitud),
        "reposicion": int(reposicion),
        "tasas_agua": list(t_agua),
        "tasas_hambre": list(t_hambre),
        "media_pasos": round(media_pasos, 1),
        "media_dias": round(media_pasos / DURACION_DIA, 2),
        "mediana_pasos": round(float(mediana_pasos), 1),
        "mediana_dias": round(float(mediana_pasos) / DURACION_DIA, 2),
        "fraccion_horizonte": round(horizonte_n / n, 4),
        "pct_horizonte": round(100.0 * horizonte_n / n, 2),
        "pct_muerte_lobo": round(100.0 * causas.get("lobo", 0) / n, 2),
        "pct_muerte_sed": round(100.0 * causas.get("sed", 0) / n, 2),
        "pct_muerte_hambre": round(100.0 * causas.get("hambre", 0) / n, 2),
        "pct_muerte_agotamiento": round(100.0 * causas.get("agotamiento", 0) / n, 2),
        "causas": causas,
        "segundos": round(dt, 2),
        "ms_por_paso": round(1000.0 * dt / max(1, total_pasos), 4),
    }
    if cuerpo == "cascada":
        res["tasas_energia_carencia"] = list(tasas_energia_carencia)
        res["tasas_energia_sube"] = list(tasas_energia_sube)
    if nombre_control == "cuesta_abajo":
        tot_int = sum(int(e.get("intentos_cuesta_abajo", 0)) for e in episodios)
        tot_lleg = sum(int(e.get("llegadas_agua_cuesta_abajo", 0)) for e in episodios)
        res["intentos_cuesta_abajo"] = tot_int
        res["llegadas_agua_cuesta_abajo"] = tot_lleg
        res["pct_llega_agua_cuesta_abajo"] = round(100.0 * tot_lleg / max(1, tot_int), 2) if tot_int > 0 else 0.0
    return res


def medir_todos(
    semilla: int,
    vidas: int,
    *,
    n_lobos: int = LOBOS_DEFECTO,
    reposicion: int = REPOSICION_DEFECTO,
    longitud: int = LONGITUD_DEFECTO,
    cuerpo: str = CUERPO_DEFECTO,
    tasas_agua: Optional[Tuple[int, int, int]] = None,
    tasas_hambre: Optional[Tuple[int, int, int]] = None,
    tasas_energia_carencia: Tuple[int, int, int] = (
        CASCADA_ENERGIA_BAJA_SED,
        CASCADA_ENERGIA_BAJA_HAMBRE,
        CASCADA_ENERGIA_BAJA_DESCANSO,
    ),
    tasas_energia_sube: Tuple[int, int] = (
        CASCADA_ENERGIA_SUBE_DESPIERTA,
        CASCADA_ENERGIA_SUBE_DORMIDA,
    ),
    microsuenos: bool = True,
    relieve: bool = False,
    rocas: bool = False,
    coef_subida: float = RELIEVE_COEF_SUBIDA,
    altura_colina: float = RELIEVE_ALTURA_COLINA,
    n_hondonadas: Optional[int] = None,
) -> Dict[str, Any]:
    t_agua, t_hambre = _tasas_por_defecto(cuerpo, tasas_agua, tasas_hambre)
    resultados = {
        nombre: medir_control(
            nombre,
            semilla,
            vidas,
            n_lobos=n_lobos,
            reposicion=reposicion,
            longitud=longitud,
            cuerpo=cuerpo,
            tasas_agua=t_agua,
            tasas_hambre=t_hambre,
            tasas_energia_carencia=tasas_energia_carencia,
            tasas_energia_sube=tasas_energia_sube,
            microsuenos=microsuenos,
            relieve=relieve,
            rocas=rocas,
            coef_subida=coef_subida,
            altura_colina=altura_colina,
            n_hondonadas=n_hondonadas,
        )
        for nombre in NOMBRES_CONTROLES
    }
    cfg: Dict[str, Any] = {
        "cuerpo": cuerpo,
        "relieve": bool(relieve),
        "rocas": bool(rocas),
        "n_lobos": int(n_lobos),
        "reposicion": int(reposicion),
        "longitud": int(longitud),
        "tasas_agua": list(t_agua),
        "tasas_hambre": list(t_hambre),
    }
    if relieve:
        cfg["coef_subida"] = float(coef_subida)
        cfg["altura_colina"] = float(altura_colina)
        cfg["n_hondonadas"] = n_hondonadas
    if cuerpo == "cascada":
        cfg["tasas_energia_carencia"] = list(tasas_energia_carencia)
        cfg["tasas_energia_sube"] = list(tasas_energia_sube)
        cfg["microsuenos"] = bool(microsuenos)
    return {
        "semilla": int(semilla),
        "vidas_por_control": int(vidas),
        "configuracion": cfg,
        "controles": resultados,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Mide los cinco controles y comprobaciones sin IdA en la pradera 2.")
    parser.add_argument("--semilla", type=int, required=True, help="Semilla base del lote.")
    parser.add_argument("--vidas", type=int, default=100, help="Número de vidas por control.")
    parser.add_argument("--cuerpo", type=str, default=CUERPO_DEFECTO, choices=list(CUERPOS_PRADERA2))
    parser.add_argument("--relieve", action="store_true", help="Activa el relieve suave.")
    parser.add_argument("--rocas", action="store_true", help="Activa los grupos de rocas intransitables.")
    parser.add_argument("--coef-subida", type=float, default=RELIEVE_COEF_SUBIDA)
    parser.add_argument("--altura-colina", type=float, default=RELIEVE_ALTURA_COLINA)
    parser.add_argument("--n-hondonadas", type=int, default=-1, help="Fija el número de hondonadas secas (-1: 2 o 3).")
    parser.add_argument("--lobos", type=int, default=LOBOS_DEFECTO)
    parser.add_argument("--reposicion", type=int, default=REPOSICION_DEFECTO)
    parser.add_argument("--longitud", type=int, default=LONGITUD_DEFECTO)
    parser.add_argument("--tasas-agua", type=str, default="", help="Pasos por punto de agua: reposo,mov,dormida")
    parser.add_argument("--tasas-hambre", type=str, default="", help="Pasos por punto de hambre: reposo,mov,dormida")
    parser.add_argument(
        "--tasas-energia-carencia",
        type=str,
        default=f"{CASCADA_ENERGIA_BAJA_SED},{CASCADA_ENERGIA_BAJA_HAMBRE},{CASCADA_ENERGIA_BAJA_DESCANSO}",
        help="Pasos por punto de energía perdida en cascada: sed,hambre,descanso",
    )
    parser.add_argument(
        "--tasas-energia-sube",
        type=str,
        default=f"{CASCADA_ENERGIA_SUBE_DESPIERTA},{CASCADA_ENERGIA_SUBE_DORMIDA}",
        help="Pasos por punto de energía ganada en cascada: despierta,dormida",
    )
    parser.add_argument("--comprobaciones", action="store_true", help="Ejecuta las comprobaciones fisiológicas sin lobos.")
    parser.add_argument("--salida", type=str, default="", help="Ruta JSON opcional (en carpeta temporal).")
    args = parser.parse_args()

    t_agua: Optional[Tuple[int, int, int]] = None
    if args.tasas_agua.strip():
        pa = [int(x) for x in args.tasas_agua.split(",")]
        assert len(pa) == 3
        t_agua = (pa[0], pa[1], pa[2])

    t_hambre: Optional[Tuple[int, int, int]] = None
    if args.tasas_hambre.strip():
        ph = [int(x) for x in args.tasas_hambre.split(",")]
        assert len(ph) == 3
        t_hambre = (ph[0], ph[1], ph[2])

    pe_b = [int(x) for x in args.tasas_energia_carencia.split(",")]
    pe_s = [int(x) for x in args.tasas_energia_sube.split(",")]
    assert len(pe_b) == 3 and len(pe_s) == 2
    n_hond_arg: Optional[int] = None if args.n_hondonadas < 0 else int(args.n_hondonadas)

    if args.comprobaciones:
        resumen: Dict[str, Any] = {
            "semilla": int(args.semilla),
            "vidas": int(args.vidas),
            "comprobaciones": comprobar_fisiologia_sin_lobos(
                args.semilla,
                args.vidas,
                reposicion=args.reposicion,
                tasas_agua=t_agua,
                tasas_hambre=t_hambre,
                tasas_energia_carencia=(pe_b[0], pe_b[1], pe_b[2]),
                tasas_energia_sube=(pe_s[0], pe_s[1]),
            ),
        }
    else:
        resumen = medir_todos(
            args.semilla,
            args.vidas,
            n_lobos=args.lobos,
            reposicion=args.reposicion,
            longitud=args.longitud,
            cuerpo=args.cuerpo,
            tasas_agua=t_agua,
            tasas_hambre=t_hambre,
            tasas_energia_carencia=(pe_b[0], pe_b[1], pe_b[2]),
            tasas_energia_sube=(pe_s[0], pe_s[1]),
            relieve=args.relieve,
            rocas=args.rocas,
            coef_subida=args.coef_subida,
            altura_colina=args.altura_colina,
            n_hondonadas=n_hond_arg,
        )
    texto = json.dumps(resumen, indent=2, ensure_ascii=False)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    print(texto)


if __name__ == "__main__":
    main()
