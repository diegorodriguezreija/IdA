"""Encargo 75 · Qué combinación va al hito 2 (con correcciones de A2).

Evalúa combinaciones de las piezas F (familiaridad heredada), W (trazas cortadas de
Watkins), B (defensa innata +0,25 a ``tocar:<clase>`` en S1) y X (sin aprender,
``nucleo_sin=("aprender",)``) sobre el núcleo v2 (``contrato=2``, sin manual, plazo
lógico 40, 0 latidos cortados, semilla 41, 24 linajes), sin tocar ``ida/`` ni
``herramientas/arnes/``.

Ejecución en paralelo (2 procesos en total, 1 en WSL y 1 en Windows):
- WSL (``--bloque wsl``): ``Room-Monster-15x15`` (100 vidas; ``41–60`` y ``81–100``;
  condiciones ``R, X, XB, F, W, FW, RB, FB, WB, FWB``).
- Windows (``--bloque win``): ``Pradera 1`` (50 vidas; ``31–50``), ``UnlockPickup``
  (100 vidas; ``41–60`` y ``81–100``), ``DoorKey-8x8 → UnlockPickup`` (60 → 60;
  ``1–20`` y ``41–60``) y ``LavaGapS7`` (100 vidas; ``81–100``), con ``R, F, W, FW``.
"""

from __future__ import annotations

import argparse
import contextlib
import json
import os
import statistics
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any, Callable, Dict, Iterator, List, Optional, Sequence, Tuple

from herramientas.arnes.config import validar_procesos
from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    LatidoCortadoError,
    _ejecutar_vida_real,
    crear_mundo,
    ejecutar_linaje,
    preparar_perfil,
)
from herramientas.dosis_herencia import (
    _agregar_watkins_vidas,
    _agregar_watkins_condicion,
    cargar_legados,
    con_familiaridad_heredada,
    con_trazas_watkins,
    es_hundido,
    guardar_legados,
)
from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.azar import Azar
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, ValorPresente

SEMILLA_ENCARGO = 41
PLAZO_LOGICO = 40.0
N_LINAJES_DEFECTO = 24
BONO_DEFENSA = 0.25

TODAS_CONDICIONES: Tuple[str, ...] = ("R", "X", "XB", "F", "W", "FW", "RB", "FB", "WB", "FWB")
CONDICIONES_CON_B = frozenset({"XB", "RB", "FB", "WB", "FWB"})
CONDICIONES_CON_F = frozenset({"F", "FW", "FB", "FWB"})
CONDICIONES_CON_W = frozenset({"W", "FW", "WB", "FWB"})
CONDICIONES_CON_X = frozenset({"X", "XB"})
CONDICIONES_RACHAS = frozenset({"R", "FB"})

CANDIDATAS_REGLA: Tuple[str, ...] = ("F", "W", "RB", "FW", "FB", "WB", "FWB")
NUM_PIEZAS: Dict[str, int] = {
    "F": 1,
    "W": 1,
    "RB": 1,
    "FW": 2,
    "FB": 2,
    "WB": 2,
    "FWB": 3,
}
SIN_B_EQUIVALENTE: Dict[str, str] = {
    "F": "F",
    "W": "W",
    "RB": "R",
    "FW": "FW",
    "FB": "F",
    "WB": "W",
    "FWB": "FW",
}
BASE_SIN_APRENDER: Dict[str, str] = {
    "F": "X",
    "W": "X",
    "FW": "X",
    "RB": "XB",
    "FB": "XB",
    "WB": "XB",
    "FWB": "XB",
}

TAREAS_SPEC: Tuple[Dict[str, Any], ...] = (
    {
        "clave": "room_monster",
        "etiqueta": "Room-Monster-15x15",
        "bloque": "wsl",
        "tarea": "MiniHack-Room-Monster-15x15-v0",
        "tarea_origen": None,
        "n_vidas": 100,
        "deciden": (81, 100),
        "ventanas": ((41, 60), (81, 100)),
        "informa": ((1, 20), (41, 60), (81, 100)),
        "metrica": "exito",
        "condiciones": ("R", "X", "XB", "F", "W", "FW", "RB", "FB", "WB", "FWB"),
    },
    {
        "clave": "pradera",
        "etiqueta": "Pradera 1",
        "bloque": "win",
        "tarea": "pradera",
        "tarea_origen": None,
        "n_vidas": 50,
        "deciden": (31, 50),
        "ventanas": ((31, 50),),
        "informa": ((31, 50),),
        "metrica": "pasos",
        "condiciones": ("R", "F", "W", "FW"),
    },
    {
        "clave": "unlockpickup",
        "etiqueta": "UnlockPickup",
        "bloque": "win",
        "tarea": "MiniGrid-UnlockPickup-v0",
        "tarea_origen": None,
        "n_vidas": 100,
        "deciden": (81, 100),
        "ventanas": ((41, 60), (81, 100)),
        "informa": ((1, 20), (41, 60), (81, 100)),
        "metrica": "exito",
        "condiciones": ("R", "F", "W", "FW"),
    },
    {
        "clave": "doorkey_a_unlockpickup",
        "etiqueta": "DoorKey-8x8 → UnlockPickup",
        "bloque": "win",
        "tarea": "MiniGrid-UnlockPickup-v0",
        "tarea_origen": "MiniGrid-DoorKey-8x8-v0",
        "n_vidas": 60,
        "deciden": (41, 60),
        "ventanas": ((1, 20), (41, 60)),
        "informa": ((1, 20), (41, 60)),
        "metrica": "exito",
        "condiciones": ("R", "F", "W", "FW"),
    },
    {
        "clave": "lavagap",
        "etiqueta": "LavaGapS7",
        "bloque": "win",
        "tarea": "MiniGrid-LavaGapS7-v0",
        "tarea_origen": None,
        "n_vidas": 100,
        "deciden": (81, 100),
        "ventanas": ((81, 100),),
        "informa": ((41, 60), (81, 100)),
        "metrica": "exito",
        "condiciones": ("R", "F", "W", "FW"),
    },
)
TAREAS_POR_CLAVE: Dict[str, Dict[str, Any]] = {str(s["clave"]): s for s in TAREAS_SPEC}


# ---------------------------------------------------------------------------
# Pieza B (Defensa innata) y observador de rachas de golpes (diagnóstico A2)
# ---------------------------------------------------------------------------
@contextlib.contextmanager
def con_defensa_innata(contador_b: Optional[Dict[str, int]] = None) -> Iterator[None]:
    """Pieza B: suma +0,25 a ``tocar:<clase>`` en S1 si ATACAR está en ``ctx.verbos``,
    hay un agente contiguo de esa clase y su ``dano`` en ``Peligro`` es > 0."""
    orig_valorar = ValorPresente.valorar

    def valorar_con_defensa(
        self: ValorPresente,
        ctx: Any,
        sec: PesosActos,
        actos: List[Dict[str, Any]],
        rasgos: List[str],
        contexto: List[str],
    ) -> Dict[str, float]:
        valores = orig_valorar(self, ctx, sec, actos, rasgos, contexto)
        if Verbo.ATACAR not in ctx.verbos:
            return valores
        peligro = ctx.memoria.seccion(SECCION_PELIGRO) if ctx.memoria.tiene_seccion(SECCION_PELIGRO) else None
        dano: Dict[str, float] = getattr(peligro, "dano", {})
        if not dano:
            return valores
        disparos_latido = 0
        for a in actos:
            clave = str(a["clave"])
            if not clave.startswith("tocar:"):
                continue
            clase = str(a.get("clase") or clave.split(":", 1)[1])
            hacia = a.get("hacia")
            es_agente_contiguo = bool(hacia and len(hacia) >= 2 and hacia[1])
            if es_agente_contiguo and float(dano.get(clase, 0.0)) > 0.0:
                valores[clave] = valores.get(clave, 0.0) + BONO_DEFENSA
                disparos_latido += 1
        if disparos_latido > 0 and contador_b is not None:
            contador_b["disparos"] = contador_b.get("disparos", 0) + disparos_latido
            contador_b["latidos_con_disparo"] = contador_b.get("latidos_con_disparo", 0) + 1
        return valores

    ValorPresente.valorar = valorar_con_defensa  # type: ignore[method-assign]
    try:
        yield
    finally:
        ValorPresente.valorar = orig_valorar  # type: ignore[method-assign]


@contextlib.contextmanager
def con_combinacion(
    condicion: str,
    *,
    contador_watkins: Optional[Dict[str, int]] = None,
    contador_b: Optional[Dict[str, int]] = None,
) -> Iterator[None]:
    """Activa en memoria las piezas de ``condicion`` y las restaura al salir."""
    if condicion not in TODAS_CONDICIONES:
        raise ValueError(f"Condición desconocida: {condicion!r} (válidas: {TODAS_CONDICIONES})")
    with contextlib.ExitStack() as stack:
        if condicion in CONDICIONES_CON_F:
            stack.enter_context(con_familiaridad_heredada())
        if condicion in CONDICIONES_CON_W:
            stack.enter_context(con_trazas_watkins(contador=contador_watkins))
        if condicion in CONDICIONES_CON_B:
            stack.enter_context(con_defensa_innata(contador_b=contador_b))
        yield


@contextlib.contextmanager
def con_observador_rachas_minihack(mundo: Any, estado: Dict[str, Any]) -> Iterator[None]:
    """Observador de solo lectura de rachas de golpes seguidos a un agente contiguo en MiniHack.

    No modifica el entorno, el azar ni la Onda: la ejecución sale idéntica acto a acto.
    """
    from ida.mundos.minihack.adaptador import CRIATURAS

    orig_ejecutar = mundo.ejecutar_primitivas

    def _contar_criaturas() -> int:
        if getattr(mundo, "fin", False):
            return 0
        return sum(1 for _pos, (cls, _d) in mundo._pantalla().items() if cls in CRIATURAS)

    def ejecutar_obs(primitivas: List[str]) -> Any:
        if not estado.get("activo", False):
            return orig_ejecutar(primitivas)
        ataques_antes = int(mundo.hitos.get("ataques", 0))
        criaturas_antes = _contar_criaturas()
        ef = orig_ejecutar(primitivas)
        ataques_despues = int(mundo.hitos.get("ataques", 0))
        delta_ataques = ataques_despues - ataques_antes
        if delta_ataques > 0:
            estado["racha_actual"] = int(estado.get("racha_actual", 0)) + delta_ataques
            if getattr(mundo, "fin", False):
                msg = str(mundo._mensaje()).lower()
                desaparecio = ("kill" in msg) or ("destroy" in msg)
            else:
                criaturas_despues = _contar_criaturas()
                desaparecio = criaturas_despues < criaturas_antes
            if desaparecio:
                estado["rachas"].append((int(estado["racha_actual"]), True))
                estado["racha_actual"] = 0
        else:
            if int(estado.get("racha_actual", 0)) > 0:
                estado["rachas"].append((int(estado["racha_actual"]), False))
                estado["racha_actual"] = 0
        return ef

    mundo.ejecutar_primitivas = ejecutar_obs
    try:
        yield
    finally:
        mundo.ejecutar_primitivas = orig_ejecutar


def cerrar_racha_vida(estado: Dict[str, Any]) -> None:
    if int(estado.get("racha_actual", 0)) > 0:
        estado["rachas"].append((int(estado["racha_actual"]), False))
        estado["racha_actual"] = 0


def resumir_rachas(rachas: Sequence[Tuple[int, bool]]) -> Dict[str, Any]:
    n = len(rachas)
    if n == 0:
        return {
            "n_rachas": 0,
            "n_golpes": 0,
            "longitud_media": 0.0,
            "longitud_mediana": 0.0,
            "longitud_max": 0,
            "rachas_len_1": 0,
            "fraccion_len_1": 0.0,
            "rachas_len_2_mas": 0,
            "fraccion_len_2_mas": 0.0,
            "rachas_desaparecido": 0,
            "fraccion_desaparecido": 0.0,
            "histograma": {"1": 0, "2": 0, "3": 0, "4+": 0},
        }
    longitudes = [int(x[0]) for x in rachas]
    len1 = sum(1 for L in longitudes if L == 1)
    len2 = sum(1 for L in longitudes if L == 2)
    len3 = sum(1 for L in longitudes if L == 3)
    len4p = sum(1 for L in longitudes if L >= 4)
    desap = sum(1 for _, d in rachas if d)
    return {
        "n_rachas": n,
        "n_golpes": sum(longitudes),
        "longitud_media": round(sum(longitudes) / n, 3),
        "longitud_mediana": round(float(statistics.median(longitudes)), 3),
        "longitud_max": max(longitudes),
        "rachas_len_1": len1,
        "fraccion_len_1": round(len1 / n, 4),
        "rachas_len_2_mas": n - len1,
        "fraccion_len_2_mas": round((n - len1) / n, 4),
        "rachas_desaparecido": desap,
        "fraccion_desaparecido": round(desap / n, 4),
        "histograma": {"1": len1, "2": len2, "3": len3, "4+": len4p},
    }


def _agregar_disparos_b_vidas(
    disparos_por_vida: Sequence[Tuple[int, int]],
    ventanas: Sequence[Tuple[int, int]],
) -> Dict[str, Any]:
    n_tot = len(disparos_por_vida)

    def _bloque(tramo: Sequence[Tuple[int, int]]) -> Dict[str, Any]:
        k = len(tramo)
        disp = sum(x[0] for x in tramo)
        lat = sum(x[1] for x in tramo)
        vidas_con = sum(1 for x in tramo if x[0] > 0)
        return {
            "vidas": k,
            "disparos_totales": disp,
            "latidos_con_disparo": lat,
            "disparos_por_vida": round(disp / k, 4) if k > 0 else 0.0,
            "vidas_con_disparo": vidas_con,
            "fraccion_vidas_con_disparo": round(vidas_con / k, 4) if k > 0 else 0.0,
        }

    por_ventana = {f"{a}-{b}": _bloque(disparos_por_vida[max(0, a - 1) : b]) for a, b in ventanas}
    return {
        "todas": _bloque(disparos_por_vida),
        "por_ventana": por_ventana,
        "n_vidas": n_tot,
    }


def _agregar_disparos_b_condicion(
    filas: Sequence[Dict[str, Any]],
    ventanas: Sequence[Tuple[int, int]],
) -> Dict[str, Any]:
    def _agg(selector: Callable[[Dict[str, Any]], Dict[str, Any]]) -> Dict[str, Any]:
        vidas = sum(int(selector(f)["vidas"]) for f in filas)
        disp = sum(int(selector(f)["disparos_totales"]) for f in filas)
        lat = sum(int(selector(f)["latidos_con_disparo"]) for f in filas)
        v_con = sum(int(selector(f)["vidas_con_disparo"]) for f in filas)
        return {
            "vidas": vidas,
            "disparos_totales": disp,
            "latidos_con_disparo": lat,
            "disparos_por_vida": round(disp / vidas, 4) if vidas > 0 else 0.0,
            "vidas_con_disparo": v_con,
            "fraccion_vidas_con_disparo": round(v_con / vidas, 4) if vidas > 0 else 0.0,
        }

    por_ventana: Dict[str, Dict[str, Any]] = {}
    for a, b in ventanas:
        k = f"{a}-{b}"
        por_ventana[k] = _agg(lambda f, clave=k: f["disparos_b"]["por_ventana"][clave])  # type: ignore[misc]
    return {
        "todas": _agg(lambda f: f["disparos_b"]["todas"]),
        "por_ventana": por_ventana,
    }


# ---------------------------------------------------------------------------
# Ejecución de linajes
# ---------------------------------------------------------------------------
def _worker_linaje(args: Tuple[Any, ...]) -> Dict[str, Any]:
    (
        tarea,
        condicion,
        base_semilla,
        idx_linaje,
        n_vidas,
        deciden,
        ventanas_cuentan,
        informa,
        plazo_logico,
        metrica,
        legado_inicial,
        guardar_legado_vida,
        registrar_rachas,
    ) = args

    ablaciones: Tuple[str, ...] = ("aprender",) if condicion in CONDICIONES_CON_X else ()
    contador_w: Dict[str, int] = {"td_llamadas": 0, "td_con_traza_previa": 0, "cortes": 0, "cortes_efectivos": 0}
    contador_b: Dict[str, int] = {"disparos": 0, "latidos_con_disparo": 0}

    with con_combinacion(
        condicion,
        contador_watkins=contador_w if condicion in CONDICIONES_CON_W else None,
        contador_b=contador_b if condicion in CONDICIONES_CON_B else None,
    ):
        mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=ablaciones)
        legado_capturado: Dict[str, Any] = {}
        tragos_por_vida: List[int] = []
        watkins_por_vida: List[Dict[str, int]] = []
        disparos_b_por_vida: List[Tuple[int, int]] = []
        estado_rachas: Dict[str, Any] = {"activo": False, "racha_actual": 0, "rachas": []}

        def corredor(
            _tarea: str,
            semilla_vida: int,
            _idx: int,
            g: int,
            _base: int,
            _nucleo: str,
            _abl: Tuple[str, ...],
            plazo: float,
            legado: Dict[str, Any],
            grabar_actos: bool,
        ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
            contador_w["td_llamadas"] = 0
            contador_w["td_con_traza_previa"] = 0
            contador_w["cortes"] = 0
            contador_w["cortes_efectivos"] = 0
            contador_b["disparos"] = 0
            contador_b["latidos_con_disparo"] = 0
            estado_rachas["activo"] = bool(registrar_rachas and deciden[0] <= g <= deciden[1])
            estado_rachas["racha_actual"] = 0

            leg_entrada = legado_inicial if (g == 1 and legado_inicial) else legado
            res, nuevo_legado = _ejecutar_vida_real(
                mundo,
                Azar(semilla_vida),
                leg_entrada,
                True,
                plazo,
                grabar_actos=grabar_actos,
            )
            if estado_rachas["activo"]:
                cerrar_racha_vida(estado_rachas)
                estado_rachas["activo"] = False
            if condicion in CONDICIONES_CON_W:
                watkins_por_vida.append(dict(contador_w))
            if condicion in CONDICIONES_CON_B:
                disparos_b_por_vida.append((int(contador_b["disparos"]), int(contador_b["latidos_con_disparo"])))
            if tarea == "pradera":
                diag = mundo.diagnostico()
                tragos_por_vida.append(int(diag.get("tragos_bebidos", 0)))
            if guardar_legado_vida is not None and g == guardar_legado_vida:
                legado_capturado.clear()
                legado_capturado.update(nuevo_legado)
            return res, nuevo_legado

        try:
            if registrar_rachas:
                with con_observador_rachas_minihack(mundo, estado_rachas):
                    fila = ejecutar_linaje(
                        tarea,
                        base_semilla,
                        idx_linaje,
                        n_vidas,
                        deciden,
                        informa,
                        plazo_logico,
                        nucleo="v2",
                        ablaciones=ablaciones,
                        corredor_vida=corredor,
                        metrica=metrica,
                    )
            else:
                fila = ejecutar_linaje(
                    tarea,
                    base_semilla,
                    idx_linaje,
                    n_vidas,
                    deciden,
                    informa,
                    plazo_logico,
                    nucleo="v2",
                    ablaciones=ablaciones,
                    corredor_vida=corredor,
                    metrica=metrica,
                )
        finally:
            mundo.cerrar()

        if condicion in CONDICIONES_CON_W:
            fila["watkins_cortes"] = _agregar_watkins_vidas(watkins_por_vida, ventanas_cuentan)
        if condicion in CONDICIONES_CON_B:
            fila["disparos_b"] = _agregar_disparos_b_vidas(disparos_b_por_vida, ventanas_cuentan)
        if registrar_rachas:
            fila["rachas_brutas"] = [[int(L), bool(d)] for L, d in estado_rachas["rachas"]]
            fila["rachas_resumen"] = resumir_rachas(estado_rachas["rachas"])
        if tarea == "pradera":
            tramo_dec = tragos_por_vida[max(0, deciden[0] - 1) : deciden[1]]
            beben_dec = sum(1 for t in tramo_dec if t > 0)
            fila["pradera_bebida"] = {
                "vidas_beben_deciden": beben_dec,
                "n_deciden": len(tramo_dec),
                "fraccion_beben_deciden": round(beben_dec / len(tramo_dec), 6) if tramo_dec else 0.0,
            }
        if guardar_legado_vida is not None:
            fila["legado_capturado"] = legado_capturado
        return fila


def ejecutar_condicion(
    tarea: str,
    condicion: str,
    *,
    base_semilla: int = SEMILLA_ENCARGO,
    n_linajes: int = N_LINAJES_DEFECTO,
    n_vidas: int,
    deciden: Tuple[int, int],
    ventanas_cuentan: Sequence[Tuple[int, int]],
    informa: Sequence[Tuple[int, int]],
    plazo_logico: float = PLAZO_LOGICO,
    metrica: str,
    procesos: int = 1,
    legados_iniciales: Optional[Dict[int, Dict[str, Any]]] = None,
    guardar_legado_vida: Optional[int] = None,
    registrar_rachas: bool = False,
) -> Dict[str, Any]:
    """Mide ``n_linajes`` linajes de ``tarea`` bajo ``condicion``. Exige 0 latidos cortados."""
    validar_procesos(procesos)
    trabajos = [
        (
            tarea,
            condicion,
            int(base_semilla),
            idx,
            int(n_vidas),
            (int(deciden[0]), int(deciden[1])),
            tuple((int(a), int(b)) for a, b in ventanas_cuentan),
            tuple((int(a), int(b)) for a, b in informa),
            float(plazo_logico),
            metrica,
            (legados_iniciales or {}).get(idx),
            guardar_legado_vida,
            bool(registrar_rachas),
        )
        for idx in range(1, n_linajes + 1)
    ]

    t0 = time.perf_counter()
    if procesos > 1:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            filas = list(pool.map(_worker_linaje, trabajos))
    else:
        filas = [_worker_linaje(tr) for tr in trabajos]
    dt = time.perf_counter() - t0

    cortados = sum(int(f["latidos_cortados"]) for f in filas)
    if cortados > 0:
        raise LatidoCortadoError(
            f"Aparecieron {cortados} latidos cortados en {tarea} / {condicion}. Parando como exige el encargo."
        )

    filas.sort(key=lambda f: int(f["linaje"]))
    legados_salida: Dict[int, Dict[str, Any]] = {}
    rachas_todas: List[Tuple[int, bool]] = []
    filas_limpias: List[Dict[str, Any]] = []
    for f in filas:
        f_copia = dict(f)
        if "legado_capturado" in f_copia:
            legados_salida[int(f_copia["linaje"])] = f_copia.pop("legado_capturado")
        if "rachas_brutas" in f_copia:
            for item in f_copia.pop("rachas_brutas"):
                rachas_todas.append((int(item[0]), bool(item[1])))
        filas_limpias.append(f_copia)

    valores = [float(f["media_deciden"]) for f in filas_limpias]
    media, li, ls = ic95_t(valores)
    mediana = float(statistics.median(valores)) if valores else 0.0
    hundidos = sum(1 for v in valores if es_hundido(v, metrica))

    res: Dict[str, Any] = {
        "tarea": tarea,
        "condicion": condicion,
        "semilla": int(base_semilla),
        "n_linajes": n_linajes,
        "n_vidas": int(n_vidas),
        "deciden": [int(deciden[0]), int(deciden[1])],
        "metrica": metrica,
        "valores": [round(v, 4) for v in valores],
        "media": round(media, 3),
        "mediana": round(mediana, 3),
        "ic95": [round(li, 3), round(ls, 3)],
        "linajes_hundidos": hundidos,
        "latidos_cortados": cortados,
        "t_segundos": round(dt, 3),
        "linajes_detalle": filas_limpias,
    }
    if condicion in CONDICIONES_CON_W:
        res["watkins_cortes"] = _agregar_watkins_condicion(filas_limpias, ventanas_cuentan)
    if condicion in CONDICIONES_CON_B:
        res["disparos_b"] = _agregar_disparos_b_condicion(filas_limpias, ventanas_cuentan)
    if registrar_rachas:
        res["rachas_diagnostico"] = resumir_rachas(rachas_todas)
    if tarea == "pradera":
        beben_dec = sum(int(f["pradera_bebida"]["vidas_beben_deciden"]) for f in filas_limpias)
        n_dec_tot = sum(int(f["pradera_bebida"]["n_deciden"]) for f in filas_limpias)
        res["fraccion_beben"] = round(beben_dec / n_dec_tot, 4) if n_dec_tot else 0.0
    if guardar_legado_vida is not None:
        res["_legados_capturados"] = legados_salida
    return res


# ---------------------------------------------------------------------------
# Persistencia JSONL (admite varios ficheros separados para WSL + Windows)
# ---------------------------------------------------------------------------
def clave_registro(reg: Dict[str, Any]) -> Tuple[str, str]:
    return (str(reg["tarea_clave"]), str(reg["condicion"]))


def cargar_jsonls(rutas: Sequence[Path]) -> Dict[Tuple[str, str], Dict[str, Any]]:
    registros: Dict[Tuple[str, str], Dict[str, Any]] = {}
    for ruta in rutas:
        if not ruta.exists():
            continue
        with ruta.open("r", encoding="utf-8") as f:
            for linea in f:
                s = linea.strip()
                if not s:
                    continue
                reg = json.loads(s)
                registros[clave_registro(reg)] = reg
    return registros


def escribir_jsonl(ruta: Path, reg: Dict[str, Any]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    copia = {k: v for k, v in reg.items() if not k.startswith("_")}
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(copia, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


# ---------------------------------------------------------------------------
# Orquestación
# ---------------------------------------------------------------------------
def ejecutar_bloque(
    *,
    ruta_jsonl: Path,
    dir_legados: Path,
    bloque: Optional[str] = None,
    solo_tareas: Optional[Sequence[str]] = None,
    solo_condiciones: Optional[Sequence[str]] = None,
    base_semilla: int = SEMILLA_ENCARGO,
    procesos: int = 1,
    n_linajes: int = N_LINAJES_DEFECTO,
    umbral_disparos_xb: float = 0.05,
    log: Callable[[str], None] = print,
) -> Dict[Tuple[str, str], Dict[str, Any]]:
    registros = cargar_jsonls([ruta_jsonl])
    specs = list(TAREAS_SPEC)
    if bloque is not None:
        specs = [s for s in specs if s["bloque"] == bloque]
    if solo_tareas:
        permitidas_t = set(solo_tareas)
        specs = [s for s in specs if s["clave"] in permitidas_t]

    for spec in specs:
        clave = str(spec["clave"])
        tarea = str(spec["tarea"])
        tarea_origen: Optional[str] = spec["tarea_origen"]
        metrica = str(spec["metrica"])
        n_v = int(spec["n_vidas"])
        dec = spec["deciden"]
        ventanas = spec["ventanas"]
        inf = spec["informa"]

        conds = list(spec["condiciones"])
        if solo_condiciones:
            validas = set(conds)
            conds = [c for c in solo_condiciones if c in validas]

        for cond in conds:
            if (clave, cond) in registros:
                log(f"[SALTAR] {clave} / {cond}")
                continue

            # Regla 3 de A2: antes de medir RB, FB, WB, FWB, si XB ya se midió y sus disparos son casi 0, parar esa parte
            if clave == "room_monster" and cond in ("RB", "FB", "WB", "FWB"):
                reg_xb = registros.get(("room_monster", "XB"))
                if reg_xb is not None:
                    disp_xb = float(reg_xb["disparos_b"]["por_ventana"]["81-100"]["disparos_por_vida"])
                    if disp_xb < umbral_disparos_xb:
                        raise RuntimeError(
                            f"En XB los disparos de B en 81–100 son casi 0 ({disp_xb:.4f}/vida < {umbral_disparos_xb}). "
                            f"La comparación contra XB no vale: parando la parte de B como exige A2."
                        )

            legados_init: Optional[Dict[int, Dict[str, Any]]] = None
            t_origen = 0.0
            if tarea_origen is not None:
                legados_init = cargar_legados(dir_legados, tarea_origen, cond)
                if legados_init is None:
                    log(f"[ORIGEN] {clave} / {cond}: generando legados de {tarea_origen} ({n_linajes}×{n_v})")
                    res_orig = ejecutar_condicion(
                        tarea_origen,
                        cond,
                        base_semilla=base_semilla,
                        n_linajes=n_linajes,
                        n_vidas=n_v,
                        deciden=dec,
                        ventanas_cuentan=ventanas,
                        informa=inf,
                        metrica="exito",
                        procesos=procesos,
                        guardar_legado_vida=n_v,
                    )
                    legados_init = res_orig["_legados_capturados"]
                    t_origen = float(res_orig["t_segundos"])
                    guardar_legados(dir_legados, tarea_origen, cond, legados_init)
                    log(f"  -> origen {tarea_origen}/{cond}: media={res_orig['media']} t={t_origen:.1f}s")

            registrar_rachas = clave == "room_monster" and cond in CONDICIONES_RACHAS
            log(f"[EJECUTAR] {clave} / {cond} (s={base_semilla}, {n_linajes}×{n_v}, procesos={procesos})")
            res = ejecutar_condicion(
                tarea,
                cond,
                base_semilla=base_semilla,
                n_linajes=n_linajes,
                n_vidas=n_v,
                deciden=dec,
                ventanas_cuentan=ventanas,
                informa=inf,
                metrica=metrica,
                procesos=procesos,
                legados_iniciales=legados_init,
                registrar_rachas=registrar_rachas,
            )
            res["tarea_clave"] = clave
            res["etiqueta"] = spec["etiqueta"]
            res["tarea_origen"] = tarea_origen
            if t_origen > 0.0:
                res["t_segundos_origen"] = round(t_origen, 3)

            escribir_jsonl(ruta_jsonl, res)
            registros[(clave, cond)] = res

            extras: List[str] = []
            if "fraccion_beben" in res:
                extras.append(f"beben={res['fraccion_beben']:.3f}")
            if "watkins_cortes" in res:
                extras.append(f"cortes_W={res['watkins_cortes']['cuentan']['tasa_cortes']:.3f}")
            if "disparos_b" in res:
                d81 = res["disparos_b"]["por_ventana"].get("81-100", res["disparos_b"]["todas"])
                extras.append(f"B/vida={d81['disparos_por_vida']:.2f}")
            if "rachas_diagnostico" in res:
                rd = res["rachas_diagnostico"]
                extras.append(
                    f"rachas={rd['n_rachas']} (med={rd['longitud_media']:.2f}, len1={100*rd['fraccion_len_1']:.1f}%, "
                    f"desap={100*rd['fraccion_desaparecido']:.1f}%)"
                )
            extra_txt = (" " + " ".join(extras)) if extras else ""
            log(
                f"  -> {clave}/{cond}: media={res['media']} mediana={res['mediana']} "
                f"hundidos={res['linajes_hundidos']}/{n_linajes}{extra_txt} t={res['t_segundos']}s"
            )

    return registros


# ---------------------------------------------------------------------------
# Estadística, puertas y regla de elección (encargo 75 + correcciones A2)
# ---------------------------------------------------------------------------
def extraer_valores_ventana(reg: Dict[str, Any], ventana: Tuple[int, int]) -> List[float]:
    clave = f"{ventana[0]}-{ventana[1]}"
    detalles = reg.get("linajes_detalle") or []
    if detalles and clave in (detalles[0].get("ventanas") or {}):
        return [float(f["ventanas"][clave]) for f in detalles]
    if reg.get("deciden") == [ventana[0], ventana[1]]:
        return [float(v) for v in reg["valores"]]
    raise KeyError(f"Ventana {clave} no encontrada en {reg.get('tarea_clave')}/{reg.get('condicion')}")


def _media(xs: Sequence[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else 0.0


def evaluar_regla_eleccion(registros: Dict[Tuple[str, str], Dict[str, Any]]) -> Dict[str, Any]:
    """Aplica la regla fijada antes de medir (con correcciones de A2) sobre las 7 candidatas."""
    reg_rm_r = registros.get(("room_monster", "R"))
    reg_rm_x = registros.get(("room_monster", "X"))
    reg_rm_xb = registros.get(("room_monster", "XB"))
    if reg_rm_r is None or reg_rm_x is None or reg_rm_xb is None:
        return {"completa": False, "motivo": "Faltan R, X o XB de Room-Monster-15x15."}

    vals_rm_x = extraer_valores_ventana(reg_rm_x, (81, 100))
    vals_rm_xb = extraer_valores_ventana(reg_rm_xb, (81, 100))

    detalle: Dict[str, Dict[str, Any]] = {}
    pasan: List[str] = []

    for cand in CANDIDATAS_REGLA:
        eq = SIN_B_EQUIVALENTE[cand]
        base_x_nombre = BASE_SIN_APRENDER[cand]
        base_x_vals = vals_rm_x if base_x_nombre == "X" else vals_rm_xb

        reg_rm = registros.get(("room_monster", cand))
        reg_pr = registros.get(("pradera", eq))
        reg_up = registros.get(("unlockpickup", eq))
        reg_dk = registros.get(("doorkey_a_unlockpickup", eq))
        reg_lg = registros.get(("lavagap", eq))

        if any(r is None for r in (reg_rm, reg_pr, reg_up, reg_dk, reg_lg)):
            detalle[cand] = {"completa": False}
            continue

        assert reg_rm is not None and reg_pr is not None and reg_up is not None and reg_dk is not None and reg_lg is not None

        # Paso 1: descarte por caída frente a R (>5 pp o >100 pasos en cualquier ventana que cuenta)
        descartes: List[str] = []
        comprobaciones: List[Tuple[str, Dict[str, Any], Tuple[int, int], float]] = [
            ("room_monster", reg_rm, (41, 60), 5.0),
            ("room_monster", reg_rm, (81, 100), 5.0),
            ("pradera", reg_pr, (31, 50), 100.0),
            ("unlockpickup", reg_up, (41, 60), 5.0),
            ("unlockpickup", reg_up, (81, 100), 5.0),
            ("doorkey_a_unlockpickup", reg_dk, (1, 20), 5.0),
            ("doorkey_a_unlockpickup", reg_dk, (41, 60), 5.0),
            ("lavagap", reg_lg, (81, 100), 5.0),
        ]
        for t_clave, reg_c, vent, tol in comprobaciones:
            reg_r = registros[(t_clave, "R")]
            d_med = _media(extraer_valores_ventana(reg_c, vent)) - _media(extraer_valores_ventana(reg_r, vent))
            if d_med < -tol:
                descartes.append(f"{t_clave} {vent[0]}–{vent[1]} ({d_med:+.1f} < -{tol:g})")

        # Paso 2: puertas de Room-Monster (81–100) y LavaGapS7 (81–100)
        vals_rm_81 = extraer_valores_ventana(reg_rm, (81, 100))
        med_rm_81 = _media(vals_rm_81)
        diff_x, li_x, ls_x = ic95_emparejado(vals_rm_81, base_x_vals)
        puerta_rm_70 = med_rm_81 >= 70.0
        puerta_rm_15 = diff_x >= 15.0

        vals_lg_81 = extraer_valores_ventana(reg_lg, (81, 100))
        med_lg_81 = _media(vals_lg_81)
        puerta_lg_90 = med_lg_81 >= 90.0

        pasos_pradera = _media(extraer_valores_ventana(reg_pr, (31, 50)))
        cumple = (not descartes) and puerta_rm_70 and puerta_rm_15 and puerta_lg_90
        if cumple:
            pasan.append(cand)

        detalle[cand] = {
            "completa": True,
            "piezas": NUM_PIEZAS[cand],
            "descartes_regla_1": descartes,
            "rm_81_100": round(med_rm_81, 3),
            "base_sin_aprender": base_x_nombre,
            "sobre_sin_aprender": round(diff_x, 3),
            "ic95_sobre_sin_aprender": [round(li_x, 3), round(ls_x, 3)],
            "puerta_rm_70": puerta_rm_70,
            "puerta_rm_15": puerta_rm_15,
            "lavagap_81_100": round(med_lg_81, 3),
            "puerta_lg_90": puerta_lg_90,
            "pradera_pasos": round(pasos_pradera, 3),
            "pasa": cumple,
        }

    elegida: Optional[str] = None
    motivo = ""
    if not pasan:
        motivo = "Ninguna combinación supera todas las puertas y el filtro de no regresión."
    elif len(pasan) == 1:
        elegida = pasan[0]
        motivo = f"Única combinación que pasa todas las puertas: {elegida}."
    else:
        max_pradera = max(detalle[c]["pradera_pasos"] for c in pasan)
        en_empate = [c for c in pasan if max_pradera - detalle[c]["pradera_pasos"] < 100.0]
        en_empate.sort(key=lambda c: (detalle[c]["piezas"], -detalle[c]["pradera_pasos"]))
        elegida = en_empate[0]
        motivo = (
            f"Pasan {pasan}; máximo en Pradera 1 = {max_pradera:.1f} pasos; "
            f"empatadas a <100 pasos: {en_empate}; por menos piezas gana {elegida}."
        )

    return {
        "completa": all(detalle.get(c, {}).get("completa", False) for c in CANDIDATAS_REGLA),
        "pasan": pasan,
        "elegida": elegida,
        "motivo": motivo,
        "detalle": detalle,
    }


def _fmt_v(v: float, metrica: str) -> str:
    return f"{v:.0f}" if metrica == "pasos" else f"{v:.1f}"


def _fmt_d(diff: float, li: float, ls: float, metrica: str) -> str:
    if metrica == "pasos":
        return f"{diff:+.0f} [{li:+.0f}; {ls:+.0f}]"
    return f"{diff:+.1f} [{li:+.1f}; {ls:+.1f}]"


def renderizar_resumen_md(registros: Dict[Tuple[str, str], Dict[str, Any]]) -> str:
    lineas: List[str] = []
    for spec in TAREAS_SPEC:
        clave = str(spec["clave"])
        metrica = str(spec["metrica"])
        reg_r = registros.get((clave, "R"))
        if reg_r is None:
            continue
        for vent in spec["ventanas"]:
            vals_r = extraer_valores_ventana(reg_r, vent)
            lineas.append(f"### {spec['etiqueta']} (vidas {vent[0]}–{vent[1]})")
            cols = "| Cond. | Media | Mediana | Dif. vs R [IC 95 %] | Hundidos | Notas |"
            sep = "| --- | ---: | ---: | ---: | :---: | --- |"
            lineas.extend([cols, sep])
            for cond in spec["condiciones"]:
                reg = registros.get((clave, cond))
                if reg is None:
                    continue
                vals = extraer_valores_ventana(reg, vent)
                med = _media(vals)
                mdn = float(statistics.median(vals))
                hund = sum(1 for v in vals if es_hundido(v, metrica))
                dif_txt = "ref." if cond == "R" else _fmt_d(*ic95_emparejado(vals, vals_r), metrica)
                notas: List[str] = []
                if clave == "pradera" and "fraccion_beben" in reg:
                    notas.append(f"beben={reg['fraccion_beben']:.3f}")
                if "watkins_cortes" in reg:
                    wk = f"{vent[0]}-{vent[1]}"
                    pv = reg["watkins_cortes"]["por_ventana"].get(wk, reg["watkins_cortes"]["cuentan"])
                    notas.append(f"corta={100.0 * pv['tasa_cortes']:.1f}%")
                if "disparos_b" in reg:
                    wk = f"{vent[0]}-{vent[1]}"
                    pv_b = reg["disparos_b"]["por_ventana"].get(wk, reg["disparos_b"]["todas"])
                    notas.append(f"B={pv_b['disparos_por_vida']:.2f}/vida")
                lineas.append(
                    f"| {cond} | {_fmt_v(med, metrica)} | {_fmt_v(mdn, metrica)} | {dif_txt} | {hund}/{len(vals)} | {', '.join(notas)} |"
                )
            lineas.append("")

        if clave == "room_monster":
            # Diagnóstico de A2 (rachas en R y FB)
            rachas_lines: List[str] = []
            for c_r in ("R", "FB"):
                reg = registros.get(("room_monster", c_r))
                if reg and "rachas_diagnostico" in reg:
                    rd = reg["rachas_diagnostico"]
                    rachas_lines.append(
                        f"- **{c_r} (81–100):** {rd['n_rachas']} rachas ({rd['n_golpes']} golpes), "
                        f"media={rd['longitud_media']:.2f}, mediana={rd['longitud_mediana']:.1f}, máx={rd['longitud_max']}, "
                        f"sueltos (len=1)={100.0 * rd['fraccion_len_1']:.1f}%, "
                        f"agente desaparecido={100.0 * rd['fraccion_desaparecido']:.1f}% ({rd['rachas_desaparecido']}/{rd['n_rachas']}), "
                        f"hist={rd['histograma']}"
                    )
            if rachas_lines:
                lineas.append("#### Diagnóstico de A2 · Rachas de golpes a agente contiguo (Room-Monster 81–100)")
                lineas.extend(rachas_lines)
                lineas.append("")

            # Puertas de Room-Monster si ya están X y XB
            reg_x = registros.get(("room_monster", "X"))
            reg_xb = registros.get(("room_monster", "XB"))
            if reg_x is not None and reg_xb is not None:
                vx = extraer_valores_ventana(reg_x, (81, 100))
                vxb = extraer_valores_ventana(reg_xb, (81, 100))
                lineas.append("#### Puertas de Room-Monster (vidas 81–100)")
                lineas.append("| Cand. | Media (≥70) | Base | Sobre base (≥+15) [IC 95 % info] | Ambas |")
                lineas.append("| --- | ---: | :---: | ---: | :---: |")
                for cand in CANDIDATAS_REGLA:
                    rc = registros.get(("room_monster", cand))
                    if rc is None:
                        continue
                    vc = extraer_valores_ventana(rc, (81, 100))
                    m_c = _media(vc)
                    bn = BASE_SIN_APRENDER[cand]
                    bv = vx if bn == "X" else vxb
                    d_x, li_x, ls_x = ic95_emparejado(vc, bv)
                    ok = m_c >= 70.0 and d_x >= 15.0
                    lineas.append(f"| {cand} | {m_c:.1f} | {bn} | {d_x:+.1f} [{li_x:+.1f}; {ls_x:+.1f}] | {'SÍ' if ok else 'NO'} |")
                lineas.append("")

    regla = evaluar_regla_eleccion(registros)
    if regla.get("completa"):
        lineas.append("### Regla de elección")
        lineas.append(f"- **Elegida:** {regla['elegida'] or 'Ninguna (deciden Diego, A1 y A2)'}")
        lineas.append(f"- **Motivo:** {regla['motivo']}")
        for cand, info in regla["detalle"].items():
            lineas.append(
                f"  - `{cand}` ({info['piezas']}p): pasa={info['pasa']}, "
                f"RM81={info['rm_81_100']:.1f}, sobre {info['base_sin_aprender']}={info['sobre_sin_aprender']:+.1f}, "
                f"LG81={info['lavagap_81_100']:.1f}, Pradera={info['pradera_pasos']:.0f}, "
                f"descartes={info['descartes_regla_1']}"
            )
    return "\n".join(lineas)


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Encargo 75: qué combinación va al hito 2.")
    raiz = Path(__file__).resolve().parent.parent
    dir_def = raiz.parent / "tmp" / "combinaciones_75"
    parser.add_argument(
        "--bloque",
        choices=("wsl", "win"),
        default=None,
        help="Ejecuta solo el bloque de WSL (Room-Monster) o el de Windows (resto).",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=None,
        help="Ruta del JSONL de salida (por defecto separa resultados_wsl.jsonl y resultados_win.jsonl).",
    )
    parser.add_argument(
        "--legados",
        type=Path,
        default=dir_def / "legados",
        help="Carpeta temporal para legados de vida 60 en transferencias.",
    )
    parser.add_argument("--procesos", type=int, default=1, help="Procesos por bloque (1 en WSL + 1 en Windows = 2).")
    parser.add_argument("--semilla", type=int, default=SEMILLA_ENCARGO, help="Semilla base (41 por defecto).")
    parser.add_argument("--linajes", type=int, default=N_LINAJES_DEFECTO, help="Número de linajes (24).")
    parser.add_argument(
        "--tarea",
        action="append",
        choices=tuple(TAREAS_POR_CLAVE.keys()),
        default=None,
        help="Ejecuta solo la(s) tarea(s) indicada(s).",
    )
    parser.add_argument(
        "--condicion",
        action="append",
        choices=TODAS_CONDICIONES,
        default=None,
        help="Ejecuta solo la(s) condición(es) indicada(s).",
    )
    parser.add_argument(
        "--resumen",
        nargs="*",
        type=Path,
        default=None,
        help="Imprime resumen leyendo los JSONL indicados (o ambos de tmp/combinaciones_75 si se omite).",
    )
    args = parser.parse_args(argv)

    if args.resumen is not None:
        rutas = args.resumen if args.resumen else [dir_def / "resultados_wsl.jsonl", dir_def / "resultados_win.jsonl"]
        regs = cargar_jsonls(rutas)
        print(renderizar_resumen_md(regs))
        return 0

    if args.salida is not None:
        ruta_jsonl = args.salida
    elif args.bloque == "wsl":
        ruta_jsonl = dir_def / "resultados_wsl.jsonl"
    elif args.bloque == "win":
        ruta_jsonl = dir_def / "resultados_win.jsonl"
    else:
        ruta_jsonl = dir_def / "resultados.jsonl"

    ejecutar_bloque(
        ruta_jsonl=ruta_jsonl,
        dir_legados=args.legados,
        bloque=args.bloque,
        solo_tareas=args.tarea,
        solo_condiciones=args.condicion,
        base_semilla=args.semilla,
        procesos=args.procesos,
        n_linajes=args.linajes,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
