"""Los cuatro controles del prado solar (encargo 98). No usan IdA.

Controles:
- ``quieto``: permanece parado en su casilla inicial (``noop``), sin moverse ni suspenderse.
- ``azar``: elige al azar con distribución uniforme entre los actos primitivos (mediana objetivo: 1 a 4 días).
- ``reactivo``: sin memoria; se queda quieto si está en una casilla al sol, va hacia el sol si lo ve en su ventana
  actual y, si no ve sol, camina buscándolo cuando percibe luz diurna (objetivo: < 30 % al horizonte).
- ``buen_forrajeador``: conoce el mapa estático y la hora; planifica estancias en claros duraderos cargando suspendido
  y se suspende durante la noche para ahorrar batería (objetivo: 80-95 % al horizonte).
"""

from __future__ import annotations

import argparse
import collections
import json
import random
import statistics
import time
from typing import Any, Deque, Dict, List, Optional, Set, Tuple

from ida.mundos.prado_solar.entorno import (
    ACCIONES,
    ALTURA_SOMBRA_ARBOL_DEFECTO,
    ARBOLES_FRAC_MAX_DEFECTO,
    ARBOLES_FRAC_MIN_DEFECTO,
    CARGA_SOL_MEDIODIA_DEFECTO,
    DIRECCIONES,
    DURACION_DIA,
    LONGITUD_DEFECTO,
    MOVIMIENTOS,
    PASOS_LUZ,
    ROCAS_FRAC_MAX,
    ROCAS_FRAC_MIN,
    SOL,
    EntornoPradoSolar,
    Pos,
)

ACCION_POR_DELTA: Dict[Pos, str] = {delta: nombre for nombre, delta in MOVIMIENTOS.items()}
NOMBRES_CONTROLES: Tuple[str, ...] = ("quieto", "azar", "reactivo", "buen_forrajeador")
PRIMO_SEMILLA = 1_000_003


def semilla_episodio(semilla_base: int, indice: int) -> Tuple[int, int]:
    s_mapa = int(semilla_base) * PRIMO_SEMILLA + int(indice)
    s_ctrl = s_mapa * PRIMO_SEMILLA + 1
    return s_mapa, s_ctrl


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# --- 1. Control quieto -------------------------------------------------------

class ControlQuieto:
    """Permanece parado en su casilla inicial (``noop``)."""

    nombre = "quieto"

    def reiniciar(self, env: EntornoPradoSolar) -> None:
        pass

    def actuar(self, env: EntornoPradoSolar, rng: random.Random) -> str:
        return "noop"


# --- 2. Control azar ---------------------------------------------------------

class ControlAzar:
    """Elige al azar con probabilidad uniforme entre los actos primitivos del cuerpo."""

    nombre = "azar"

    def reiniciar(self, env: EntornoPradoSolar) -> None:
        pass

    def actuar(self, env: EntornoPradoSolar, rng: random.Random) -> str:
        return rng.choice(ACCIONES)


# --- 3. Control reactivo (sin memoria) ---------------------------------------

def _paso_hacia_sol_visible(env: EntornoPradoSolar, r: int) -> Optional[str]:
    """Primer movimiento dentro de la ventana visible ``[-r, r]`` hacia la casilla ``sol`` alcanzable más cercana."""
    px, py = env.pos
    x_lo, x_hi = max(0, px - r), min(env.lado - 1, px + r)
    y_lo, y_hi = max(0, py - r), min(env.lado - 1, py + r)

    soleadas: Set[Pos] = set()
    for x in range(x_lo, x_hi + 1):
        for y in range(y_lo, y_hi + 1):
            if (x, y) != env.pos and env.clase_casilla(x, y) == SOL:
                soleadas.add((x, y))
    if not soleadas:
        return None

    visitados: Set[Pos] = {env.pos}
    cola: Deque[Tuple[Pos, str]] = collections.deque()
    for dx, dy in DIRECCIONES:
        np = (px + dx, py + dy)
        if x_lo <= np[0] <= x_hi and y_lo <= np[1] <= y_hi and env.es_transitable(np):
            act = ACCION_POR_DELTA[(dx, dy)]
            if np in soleadas:
                return act
            visitados.add(np)
            cola.append((np, act))

    mejor_fallback: Optional[Tuple[int, str]] = None
    for pos_c, act in cola:
        d_min = min(_manhattan(pos_c, obj) for obj in soleadas)
        cand = (d_min, act)
        if mejor_fallback is None or cand < mejor_fallback:
            mejor_fallback = cand

    while cola:
        actual, primer_acto = cola.popleft()
        d_min = min(_manhattan(actual, obj) for obj in soleadas)
        cand = (d_min, primer_acto)
        if mejor_fallback is None or cand < mejor_fallback:
            mejor_fallback = cand
        for dx, dy in DIRECCIONES:
            np = (actual[0] + dx, actual[1] + dy)
            if np not in visitados and x_lo <= np[0] <= x_hi and y_lo <= np[1] <= y_hi and env.es_transitable(np):
                if np in soleadas:
                    return primer_acto
                visitados.add(np)
                cola.append((np, primer_acto))

    return mejor_fallback[1] if mejor_fallback is not None else None


def _paseo_correlacionado(env: EntornoPradoSolar, rng: random.Random, prob_mantener: float = 0.80) -> str:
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
    """Sin memoria: si está en una casilla al sol se queda quieto; si ve sol en su ventana avanza hacia él; si está en
    sombra diurna sin ver sol, camina buscándolo; de noche (luz 0) permanece quieto."""

    nombre = "reactivo"
    PROB_MANTENER_RUMBO = 0.80

    def reiniciar(self, env: EntornoPradoSolar) -> None:
        pass

    def actuar(self, env: EntornoPradoSolar, rng: random.Random) -> str:
        if env.clase_casilla(env.pos[0], env.pos[1]) == SOL:
            return "noop"

        r = env.radio_vista()
        act_sol = _paso_hacia_sol_visible(env, r)
        if act_sol is not None:
            return act_sol

        # Percibe la luz en su propia casilla: a oscuras (noche) no gasta movimiento a ciegas
        if env.luz_en_casilla(env.pos) <= 0.0:
            return "noop"

        return _paseo_correlacionado(env, rng, self.PROB_MANTENER_RUMBO)


# --- 4. Control buen forrajeador (conoce el mapa y la hora) ------------------

class ControlBuenForrajeador:
    """Conoce el mapa estático y el paso del día: busca claros que permanezcan soleados, carga suspendido sobre ellos
    para minimizar el consumo basal y se suspende toda la noche."""

    nombre = "buen_forrajeador"
    RADIO_BUSQUEDA = 28
    HORIZONTE_PLAN = 54
    PASO_MUESTREO = 3

    def __init__(self) -> None:
        self._ruta: Deque[Pos] = collections.deque()
        self._destino: Optional[Pos] = None

    def reiniciar(self, env: EntornoPradoSolar) -> None:
        self._ruta.clear()
        self._destino = None

    def _ganancia_estancia(self, env: EntornoPradoSolar, pos: Pos, dist_pasos: int, horizonte: int) -> float:
        """Balance aproximado de batería en ``horizonte`` pasos si camina ``dist_pasos`` hasta ``pos`` y se suspende."""
        if dist_pasos >= horizonte:
            return -dist_pasos * env.gasto_mov
        paso_base = env.paso
        pasos_estancia = horizonte - dist_pasos
        # Muestreo cada PASO_MUESTREO pasos para mantener coste O(1) muy ligero
        muestras = 0
        suma_carga = 0.0
        for dt in range(dist_pasos, horizonte, self.PASO_MUESTREO):
            muestras += 1
            inst = paso_base + dt
            if env.esta_al_sol_en(pos[0], pos[1], inst):
                suma_carga += env.tasa_carga_en(inst)
        carga_media = (suma_carga / muestras) if muestras > 0 else 0.0
        carga_est = carga_media * pasos_estancia
        gasto_est = dist_pasos * env.gasto_mov + pasos_estancia * env.gasto_suspendida
        return carga_est - gasto_est

    def _planificar_claro(self, env: EntornoPradoSolar) -> bool:
        self._ruta.clear()
        self._destino = None
        pd = env.paso_del_dia()
        restantes_dia = PASOS_LUZ - pd
        if restantes_dia <= 6:
            return False
        horizonte = min(self.HORIZONTE_PLAN, restantes_dia)
        max_pasos_bateria = max(0, int((env.bateria - 1.5) / env.gasto_mov))
        limite_radio = min(self.RADIO_BUSQUEDA, max_pasos_bateria, restantes_dia - 3)
        if limite_radio <= 0:
            return False

        valor_quedarse = self._ganancia_estancia(env, env.pos, 0, horizonte)
        mejor_valor = valor_quedarse + 0.6
        mejor_pos: Optional[Pos] = None

        padre: Dict[Pos, Optional[Pos]] = {env.pos: None}
        cola: Deque[Tuple[Pos, int]] = collections.deque([(env.pos, 0)])
        while cola:
            actual, dist = cola.popleft()
            if dist > 0:
                # Prefiltro rápido: descartar casillas que ni siquiera tendrán sol pronto si su cota superior no supera mejor_valor
                pasos_est = horizonte - dist
                cota_max = pasos_est * (env.carga_mediodia - env.gasto_suspendida) - dist * env.gasto_mov
                if cota_max > mejor_valor:
                    val = self._ganancia_estancia(env, actual, dist, horizonte)
                    if val > mejor_valor:
                        mejor_valor = val
                        mejor_pos = actual
            if dist >= limite_radio:
                continue
            for dx, dy in DIRECCIONES:
                np = (actual[0] + dx, actual[1] + dy)
                if np not in padre and env.es_transitable(np):
                    padre[np] = actual
                    cola.append((np, dist + 1))

        if mejor_pos is None:
            return False

        camino: List[Pos] = []
        cur: Optional[Pos] = mejor_pos
        while cur is not None and cur != env.pos:
            camino.append(cur)
            cur = padre[cur]
        camino.reverse()
        self._ruta = collections.deque(camino)
        self._destino = mejor_pos
        return bool(self._ruta)

    def actuar(self, env: EntornoPradoSolar, rng: random.Random) -> str:
        # De noche: suspensión voluntaria para gastar lo mínimo
        if not env.es_dia():
            self._ruta.clear()
            self._destino = None
            return "sleep"

        # Si sigue una ruta planificada válida hacia un claro mejor
        if self._ruta:
            sig = self._ruta[0]
            if _manhattan(env.pos, sig) == 1 and env.es_transitable(sig):
                # Si al pasar por el camino ya pisa un claro con sol duradero y tiene batería alta o sigue soleado, evaluar
                if env.esta_al_sol_en(env.pos[0], env.pos[1]) and env.esta_al_sol_en(env.pos[0], env.pos[1], env.paso + 12):
                    self._ruta.clear()
                    self._destino = None
                    return "sleep"
                self._ruta.popleft()
                return ACCION_POR_DELTA[(sig[0] - env.pos[0], sig[1] - env.pos[1])]
            self._ruta.clear()
            self._destino = None

        al_sol_ahora = env.esta_al_sol_en(env.pos[0], env.pos[1])
        if al_sol_ahora:
            # Con batería casi llena o si el sol aguanta en esta casilla unos pasos más, cargar suspendido sin moverse
            if env.bateria >= 98.5 or env.esta_al_sol_en(env.pos[0], env.pos[1], env.paso + 6):
                return "sleep"

        # En sombra (o a punto de perder el sol con batería incompleta): buscar claro óptimo
        if env.bateria < 98.5 and self._planificar_claro(env):
            sig = self._ruta.popleft()
            return ACCION_POR_DELTA[(sig[0] - env.pos[0], sig[1] - env.pos[1])]

        return "sleep"


def crear_control(nombre: str) -> Any:
    if nombre == "quieto":
        return ControlQuieto()
    if nombre == "azar":
        return ControlAzar()
    if nombre == "reactivo":
        return ControlReactivo()
    if nombre == "buen_forrajeador":
        return ControlBuenForrajeador()
    raise ValueError(f"Control desconocido: {nombre!r}. Disponibles: {', '.join(NOMBRES_CONTROLES)}")


# --- Ejecución y resumen de controles ----------------------------------------

def ejecutar_vida_control(
    nombre_control: str,
    semilla_mapa: int,
    semilla_ctrl: int,
    *,
    longitud: int = LONGITUD_DEFECTO,
    carga_mediodia: float = CARGA_SOL_MEDIODIA_DEFECTO,
    arboles_frac_rango: Tuple[float, float] = (ARBOLES_FRAC_MIN_DEFECTO, ARBOLES_FRAC_MAX_DEFECTO),
    rocas_frac_rango: Tuple[float, float] = (ROCAS_FRAC_MIN, ROCAS_FRAC_MAX),
    altura_sombra_arbol: float = ALTURA_SOMBRA_ARBOL_DEFECTO,
) -> Dict[str, Any]:
    env = EntornoPradoSolar(
        longitud=longitud,
        carga_mediodia=carga_mediodia,
        arboles_frac_rango=arboles_frac_rango,
        rocas_frac_rango=rocas_frac_rango,
        altura_sombra_arbol=altura_sombra_arbol,
    )
    env.reiniciar(semilla_mapa)
    ctrl = crear_control(nombre_control)
    ctrl.reiniciar(env)
    rng = random.Random(semilla_ctrl)

    while not env.terminado:
        accion = ctrl.actuar(env, rng)
        env.step(accion)

    llego_horizonte = env.causa_muerte is None and env.paso >= env.longitud
    return {
        "pasos": env.paso,
        "dias": round(env.paso / DURACION_DIA, 3),
        "llego_horizonte": llego_horizonte,
        "causa_muerte": env.causa_muerte,
        "bateria_final": round(env.bateria, 2),
        "carga_solar_total": round(float(env.registro["carga_solar_total"]), 2),
        "pasos_al_sol": int(env.registro["pasos_al_sol"]),
        "pasos_mov": int(env.registro["pasos_mov"]),
        "pasos_parada": int(env.registro["pasos_parada"]),
        "pasos_suspendida": int(env.registro["pasos_suspendida"]),
    }


def medir_control(
    nombre_control: str,
    semilla: int,
    vidas: int,
    *,
    longitud: int = LONGITUD_DEFECTO,
    carga_mediodia: float = CARGA_SOL_MEDIODIA_DEFECTO,
    arboles_frac_rango: Tuple[float, float] = (ARBOLES_FRAC_MIN_DEFECTO, ARBOLES_FRAC_MAX_DEFECTO),
    rocas_frac_rango: Tuple[float, float] = (ROCAS_FRAC_MIN, ROCAS_FRAC_MAX),
    altura_sombra_arbol: float = ALTURA_SOMBRA_ARBOL_DEFECTO,
) -> Dict[str, Any]:
    t0 = time.perf_counter()
    episodios: List[Dict[str, Any]] = []
    for i in range(int(vidas)):
        s_mapa, s_ctrl = semilla_episodio(semilla, i)
        episodios.append(
            ejecutar_vida_control(
                nombre_control,
                s_mapa,
                s_ctrl,
                longitud=longitud,
                carga_mediodia=carga_mediodia,
                arboles_frac_rango=arboles_frac_rango,
                rocas_frac_rango=rocas_frac_rango,
                altura_sombra_arbol=altura_sombra_arbol,
            )
        )
    dt = time.perf_counter() - t0
    pasos_lista = [int(e["pasos"]) for e in episodios]
    total_pasos = sum(pasos_lista)
    n = len(episodios)
    horizonte_n = sum(1 for e in episodios if e["llego_horizonte"])
    causas: Dict[str, int] = {"vivo": 0, "bateria": 0}
    for e in episodios:
        c = e["causa_muerte"]
        clave = "vivo" if c is None else str(c)
        causas[clave] = causas.get(clave, 0) + 1

    media_pasos = statistics.fmean(pasos_lista)
    mediana_pasos = float(statistics.median(pasos_lista))
    return {
        "control": nombre_control,
        "semilla": int(semilla),
        "vidas": n,
        "horizonte": int(longitud),
        "media_pasos": round(media_pasos, 1),
        "media_dias": round(media_pasos / DURACION_DIA, 2),
        "mediana_pasos": round(mediana_pasos, 1),
        "mediana_dias": round(mediana_pasos / DURACION_DIA, 2),
        "fraccion_horizonte": round(horizonte_n / n, 4),
        "pct_horizonte": round(100.0 * horizonte_n / n, 2),
        "pct_muerte_bateria": round(100.0 * causas.get("bateria", 0) / n, 2),
        "causas": causas,
        "segundos": round(dt, 2),
        "ms_por_paso": round(1000.0 * dt / max(1, total_pasos), 4),
    }


def medir_todos(
    semilla: int,
    vidas: int,
    *,
    longitud: int = LONGITUD_DEFECTO,
    carga_mediodia: float = CARGA_SOL_MEDIODIA_DEFECTO,
    arboles_frac_rango: Tuple[float, float] = (ARBOLES_FRAC_MIN_DEFECTO, ARBOLES_FRAC_MAX_DEFECTO),
    rocas_frac_rango: Tuple[float, float] = (ROCAS_FRAC_MIN, ROCAS_FRAC_MAX),
    altura_sombra_arbol: float = ALTURA_SOMBRA_ARBOL_DEFECTO,
) -> Dict[str, Any]:
    resultados = {
        nombre: medir_control(
            nombre,
            semilla,
            vidas,
            longitud=longitud,
            carga_mediodia=carga_mediodia,
            arboles_frac_rango=arboles_frac_rango,
            rocas_frac_rango=rocas_frac_rango,
            altura_sombra_arbol=altura_sombra_arbol,
        )
        for nombre in NOMBRES_CONTROLES
    }
    return {
        "semilla": int(semilla),
        "vidas_por_control": int(vidas),
        "configuracion": {
            "longitud": int(longitud),
            "carga_mediodia": float(carga_mediodia),
            "arboles_frac_rango": list(arboles_frac_rango),
            "rocas_frac_rango": list(rocas_frac_rango),
            "altura_sombra_arbol": float(altura_sombra_arbol),
        },
        "controles": resultados,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Mide los cuatro controles sin IdA en el prado solar (encargo 98).")
    parser.add_argument("--semilla", type=int, required=True, help="Semilla base del lote.")
    parser.add_argument("--vidas", type=int, default=200, help="Número de vidas por control.")
    parser.add_argument("--longitud", type=int, default=LONGITUD_DEFECTO)
    parser.add_argument("--carga-mediodia", type=float, default=CARGA_SOL_MEDIODIA_DEFECTO)
    parser.add_argument(
        "--arboles-frac",
        type=str,
        default=f"{ARBOLES_FRAC_MIN_DEFECTO},{ARBOLES_FRAC_MAX_DEFECTO}",
        help="Rango min,max de fracción de árboles por mapa.",
    )
    parser.add_argument("--altura-arbol", type=float, default=ALTURA_SOMBRA_ARBOL_DEFECTO)
    parser.add_argument("--salida", type=str, default="", help="Ruta JSON opcional (en carpeta temporal).")
    args = parser.parse_args()

    partes_a = [float(x) for x in args.arboles_frac.split(",")]
    assert len(partes_a) == 2

    resumen = medir_todos(
        args.semilla,
        args.vidas,
        longitud=args.longitud,
        carga_mediodia=args.carga_mediodia,
        arboles_frac_rango=(partes_a[0], partes_a[1]),
        altura_sombra_arbol=args.altura_arbol,
    )
    texto = json.dumps(resumen, indent=2, ensure_ascii=False)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    print(texto)


if __name__ == "__main__":
    main()
