"""Evaluador de los sintéticos de las tres firmas de exploración (sin ejecutar en encargo 51).

Uso futuro (cuando la máquina esté libre):
    python datos/evaluacion/fase3_exploracion/sinteticos/evaluar_sinteticos.py --salida <fichero.json>
"""

from __future__ import annotations

import argparse
import json
import math
import random
import statistics
from pathlib import Path
from typing import Any, Dict, List

from agentes_sinteticos import correr_arena, correr_predictivo, correr_vuelta


Z_99 = 2.5758  # alfa = 0,01 bilateral


def _veredicto_diferencia(xs: List[float], margen: float) -> Dict[str, Any]:
    n = len(xs)
    media = statistics.mean(xs)
    sd = statistics.stdev(xs) if n > 1 else 0.0
    se = sd / math.sqrt(max(1, n))
    lo = media - Z_99 * se
    hi = media + Z_99 * se
    if lo > margen:
        veredicto = "aparece"
    elif abs(lo) <= margen and abs(hi) <= margen:
        veredicto = "no aparece"
    elif hi <= margen and lo >= -margen:
        veredicto = "no aparece"
    else:
        veredicto = "sin potencia"
    return {
        "n": n,
        "media": round(media, 4),
        "ic99": [round(lo, 4), round(hi, 4)],
        "margen": margen,
        "veredicto": veredicto,
    }


def evaluar(replicas: int = 5, vidas: int = 60, semilla_base: int = 31) -> Dict[str, Any]:
    salida: Dict[str, Any] = {"replicas": replicas, "vidas": vidas, "semilla_base": semilla_base}

    # 1. Celda M (modos sin techo)
    celda_m: Dict[str, List[Dict[str, Any]]] = {}
    for agente in ("modos_completo", "local_como_main", "azar"):
        reps = []
        for r in range(replicas):
            diff_alta_mod: List[float] = []
            diff_mod_sac: List[float] = []
            toques = 0
            for v in range(vidas):
                sem = semilla_base * 10000 + r * 1000 + v
                res_sac = correr_arena(agente, "saciado", random.Random(sem), pasos=60)
                res_mod = correr_arena(agente, "moderada", random.Random(sem), pasos=60)
                res_alt = correr_arena(agente, "alta", random.Random(sem), pasos=60)
                toques += res_sac.toques_pared + res_mod.toques_pared + res_alt.toques_pared
                diff_alta_mod.append(float(res_alt.desplazamiento_max - res_mod.desplazamiento_max))
                diff_mod_sac.append(float(res_mod.desplazamiento_max - res_sac.desplazamiento_max))
            reps.append({
                "replica": r,
                "toques_pared": toques,
                "alta_menos_moderada": _veredicto_diferencia(diff_alta_mod, margen=3.0),
                "moderada_menos_saciado": _veredicto_diferencia(diff_mod_sac, margen=3.0),
            })
        celda_m[agente] = reps
    salida["celda_m"] = celda_m

    # 2. Celda ARS (M2 tras hallazgo)
    celda_ars: Dict[str, List[Dict[str, Any]]] = {}
    for agente in ("modos_completo", "local_como_main", "azar"):
        reps = []
        for r in range(replicas):
            diff_desp: List[float] = []
            diff_giro: List[float] = []
            hallazgos_con = 0
            hallazgos_sin = 0
            for v in range(vidas):
                sem = semilla_base * 10000 + 500 + r * 1000 + v
                res_con = correr_arena(agente, "moderada", random.Random(sem), pasos=20, con_hallazgo=True, ars=True)
                res_sin = correr_arena(agente, "moderada", random.Random(sem), pasos=20, con_hallazgo=False, ars=True)
                hallazgos_con += int(res_con.hallazgo_ocurrido)
                hallazgos_sin += int(res_sin.hallazgo_ocurrido)
                diff_desp.append(float(res_sin.desplazamiento_max - res_con.desplazamiento_max))
                diff_giro.append(float(res_con.tasa_giros - res_sin.tasa_giros))
            reps.append({
                "replica": r,
                "hallazgos_con": hallazgos_con,
                "hallazgos_sin": hallazgos_sin,
                "desplazamiento_sin_menos_con": _veredicto_diferencia(diff_desp, margen=2.0),
                "tasa_giros_con_menos_sin": _veredicto_diferencia(diff_giro, margen=0.10),
            })
        celda_ars[agente] = reps
    salida["celda_ars"] = celda_ars

    # 3. Firma 2 (vuelta a casa con distractor y demora > 150)
    firma_vuelta: List[Dict[str, Any]] = []
    for r in range(replicas):
        diffs = []
        for v in range(vidas):
            sem = semilla_base * 10000 + 800 + r * 1000 + v
            ex_c = 1.0 if correr_vuelta("vuelta_completa", random.Random(sem)) else 0.0
            ex_s = 1.0 if correr_vuelta("sin_vuelta", random.Random(sem)) else 0.0
            diffs.append(ex_c - ex_s)
        firma_vuelta.append({"replica": r, "vuelta_menos_ablacion": _veredicto_diferencia(diffs, margen=0.25)})
    salida["firma_vuelta"] = firma_vuelta

    # 4. Firma 3 (rasgos predictivos)
    firma_pred: Dict[str, List[Dict[str, Any]]] = {}
    for agente in ("predictivo_completo", "sin_predictivo"):
        reps = []
        for r in range(replicas):
            diffs = []
            for v in range(vidas):
                sem = semilla_base * 10000 + 900 + r * 1000 + v
                diffs.append(correr_predictivo(agente, random.Random(sem)) - 0.5)
            reps.append({"replica": r, "preferencia_sobre_azar": _veredicto_diferencia(diffs, margen=0.15)})
        firma_pred[agente] = reps
    salida["firma_predictivo"] = firma_pred
    return salida


def main() -> None:
    ap = argparse.ArgumentParser(description="Evalúa los sintéticos de las firmas de exploración (fase 3).")
    ap.add_argument("--replicas", type=int, default=5)
    ap.add_argument("--vidas", type=int, default=60)
    ap.add_argument("--salida", type=Path, required=True)
    args = ap.parse_args()
    res = evaluar(replicas=args.replicas, vidas=args.vidas)
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Resultados escritos en {args.salida}")


if __name__ == "__main__":
    main()
