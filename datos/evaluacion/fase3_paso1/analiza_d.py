"""Fase 3, paso 1 (encargo 44), parte D: las pruebas animales de IdA (D.2, D.3) y la puerta de la pradera (D.4).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1/analiza_d.py lab <carpeta jsonl> <salida.json>
    python datos/evaluacion/fase3_paso1/analiza_d.py pradera <carpeta jsonl> <salida.json>

Laboratorio (DISENO.md, C.2b y decisión 2 del 21/12/2026): firma N = latencia de acceso en privado, ablación (sin la cara
i) − rama, pareada por vida; como información, lo mismo en saciado y la diferencia saciado − privado de cada versión.
Firma B = desplazamiento máximo alta − moderada, en la rama (debe aparecer) y en la ablación sin la cara (ii) (no debe).
Wilcoxon pareado, α = 0,01, márgenes ±10 pasos (N) y ±2 casillas (B).

Pradera (C.3): mediana de vida ≥ 600 sin y con manual (rama), y rama − ablación (las dos caras apagadas), pareada: límite
inferior del IC 95 % por bootstrap estratificado por semilla (10 000 réplicas, percentiles, semilla 42) > δ = 100 pasos.
Firmas de C.2: X − X sin la cara, con la otra encendida y con ella apagada (``sinteticos_pradera.firmas``).
"""
from __future__ import annotations

import glob
import json
import os
import random
import statistics
import sys
from typing import Any, Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)

from herramientas.laboratorio_estadistica import comparar_medias, veredicto_diferencia  # noqa: E402

ALFA = 0.01


def _jsonl(ruta: str) -> List[Dict[str, Any]]:
    with open(ruta, encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def _comparar(d: List[float], margen: float) -> Dict[str, Any]:
    if not d:
        return {"n": 0, "veredicto": "sin datos"}
    if all(x == 0 for x in d):
        c: Dict[str, Any] = {"n": len(d), "media": 0.0, "ic95": [0.0, 0.0], "p": 1.0, "dentro_margen": True,
                             "margen": margen}
    else:
        c = comparar_medias(d, ALFA, margen)
    c["veredicto"] = veredicto_diferencia(c, ALFA)
    return c


# --- laboratorio ------------------------------------------------------------------------------------------------
def lab(carpeta: str) -> Dict[str, Any]:
    def vidas(celda: str, cond: str, ab: str) -> List[Dict[str, Any]]:
        filas: List[Dict[str, Any]] = []
        for s in (31, 32):
            ruta = os.path.join(carpeta, f"{celda}_{cond}_{ab}_{s}.jsonl")
            filas += sorted(_jsonl(ruta), key=lambda f: f["k"]) if os.path.exists(ruta) else []
        return filas

    res: Dict[str, Any] = {"cortados": 0, "caras": {}, "medias": {}}
    for ruta in glob.glob(os.path.join(carpeta, "*.jsonl")):
        for f in _jsonl(ruta):
            res["cortados"] += int(f["latidos_cortados"])
            clave = f"{f['celda']} {f['condicion']} {f['ablacion']}"
            for k, v in f["caras"].items():
                res["caras"].setdefault(clave, {}).setdefault(k, 0)
                res["caras"][clave][k] += v

    def par(a: List[Dict[str, Any]], b: List[Dict[str, Any]], clave: str) -> List[float]:
        assert [x["k"] for x in a] == [y["k"] for y in b] and [x["semilla"] for x in a] == [y["semilla"] for y in b]
        return [float(x[clave] - y[clave]) for x, y in zip(a, b, strict=True)]

    for celda, conds, clave in (("N", ("saciado", "privado", "medio"), "latencia_acceso"),
                                ("B", ("moderada", "alta", "saciado"), "desplazamiento_max")):
        for cond in conds:
            for ab in ("ninguna", "sin_i", "sin_ii", "sin_ambas"):
                v = vidas(celda, cond, ab)
                if v:
                    res["medias"][f"{celda} {cond} {ab}"] = {"n": len(v), "media": round(statistics.mean(f[clave] for f in v), 2),
                                                             "mediana": statistics.median(f[clave] for f in v)}
    n_ram, n_abl = vidas("N", "privado", "ninguna"), vidas("N", "privado", "sin_i")
    res["firma_N"] = _comparar(par(n_abl, n_ram, "latencia_acceso"), 10.0)
    res["firma_N_saciado_info"] = _comparar(par(vidas("N", "saciado", "sin_i"), vidas("N", "saciado", "ninguna"),
                                                "latencia_acceso"), 10.0)
    res["firma_N_main_saciado_menos_privado_info"] = _comparar(
        par(vidas("N", "saciado", "sin_ambas"), vidas("N", "privado", "sin_ambas"), "latencia_acceso"), 10.0)
    res["firma_N_rama_saciado_menos_privado_info"] = _comparar(
        par(vidas("N", "saciado", "ninguna"), vidas("N", "privado", "ninguna"), "latencia_acceso"), 10.0)
    for ab in ("ninguna", "sin_ii", "sin_i", "sin_ambas"):
        a, m = vidas("B", "alta", ab), vidas("B", "moderada", ab)
        if a and m:
            res[f"firma_B_{ab}"] = _comparar(par(a, m, "desplazamiento_max"), 2.0)
    res["veredictos"] = {
        "N: firma (privado, sin_i − rama) aparece": res["firma_N"]["veredicto"],
        "B: firma en la rama aparece": res.get("firma_B_ninguna", {}).get("veredicto"),
        "B: ablación sin la cara ii, no aparece": res.get("firma_B_sin_ii", {}).get("veredicto"),
        "B: main (sin_ambas), no aparece": res.get("firma_B_sin_ambas", {}).get("veredicto"),
    }
    return res


# --- pradera ----------------------------------------------------------------------------------------------------
def bootstrap_estratificado(d_por_semilla: Dict[int, List[float]], reps: int = 10000, semilla: int = 42) -> List[float]:
    rng = random.Random(semilla)
    n = sum(len(v) for v in d_por_semilla.values())
    medias = []
    for _ in range(reps):
        total = 0.0
        for v in d_por_semilla.values():
            total += sum(rng.choice(v) for _ in v)
        medias.append(total / n)
    medias.sort()
    return [medias[int(0.025 * reps)], medias[int(0.975 * reps) - 1]]


def pradera(carpeta: str) -> Dict[str, Any]:
    import sinteticos_pradera as sp

    def vidas(m: str, ab: str) -> List[Dict[str, Any]]:
        filas: List[Dict[str, Any]] = []
        for s in (31, 32, 33):
            ruta = os.path.join(carpeta, f"{m}_{ab}_{s}.jsonl")
            filas += sorted(_jsonl(ruta), key=lambda f: f["sem_vida"]) if os.path.exists(ruta) else []
        return filas

    res: Dict[str, Any] = {"cortados": 0, "caras": {}, "vida": {}, "puerta": {}, "firmas": {}}
    for m in ("sin", "con"):
        for ab in ("ninguna", "sin_i", "sin_ii", "sin_ambas"):
            v = vidas(m, ab)
            if not v:
                continue
            res["cortados"] += sum(int(f["latidos_cortados"]) for f in v)
            caras: Dict[str, int] = {}
            for f in v:
                for k, x in f["caras"].items():
                    caras[k] = caras.get(k, 0) + x
            causas: Dict[str, int] = {}
            for f in v:
                causas[str(f["causa"])] = causas.get(str(f["causa"]), 0) + 1
            res["caras"][f"{m} {ab}"] = caras
            res["vida"][f"{m} {ab}"] = {"n": len(v), "mediana": statistics.median(f["pasos"] for f in v),
                                        "media": round(statistics.mean(f["pasos"] for f in v), 1),
                                        "bebio": sum(f["bebio"] for f in v), "nunca_ve_agua": sum(f["nunca_ve_agua"] for f in v),
                                        "noop_sin_nada": round(statistics.mean(f["noop_sin_nada"] for f in v
                                                                               if f["noop_sin_nada"] is not None), 4),
                                        "causas": causas}
        rama, abl = vidas(m, "ninguna"), vidas(m, "sin_ambas")
        if rama and abl:
            assert [f["sem_vida"] for f in rama] == [f["sem_vida"] for f in abl]
            por: Dict[int, List[float]] = {}
            for x, y in zip(rama, abl, strict=True):
                por.setdefault(int(x["semilla"]), []).append(float(x["pasos"] - y["pasos"]))
            d = [v for vs in por.values() for v in vs]
            ic = bootstrap_estratificado(por)
            med = statistics.median(f["pasos"] for f in rama)
            res["puerta"][m] = {"mediana_rama": med, "mediana_ablacion": statistics.median(f["pasos"] for f in abl),
                                "puerta_1_mediana_600": med >= 600, "media_diferencia": round(statistics.mean(d), 1),
                                "sigma_diferencia": round(statistics.stdev(d), 1), "ic95_bootstrap": [round(x, 1) for x in ic],
                                "puerta_2_limite_inferior_100": ic[0] > 100.0, "n": len(d)}
        for nombre, x, y in (("i: ninguna − sin_i", "ninguna", "sin_i"), ("i: sin_ii − sin_ambas", "sin_ii", "sin_ambas"),
                             ("ii: ninguna − sin_ii", "ninguna", "sin_ii"), ("ii: sin_i − sin_ambas", "sin_i", "sin_ambas")):
            a, b = vidas(m, x), vidas(m, y)
            if a and b:
                f = sp.firmas(a, b)
                res["firmas"][f"{m} {nombre}"] = {k: {kk: v.get(kk) for kk in ("n", "media", "ic95", "p", "b", "c", "veredicto")}
                                                  for k, v in f.items()}
    return res


if __name__ == "__main__":
    modo, carpeta, salida = sys.argv[1], os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
    r = lab(carpeta) if modo == "lab" else pradera(carpeta)
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(r, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in r.items() if k not in ("caras", "firmas", "medias")}, ensure_ascii=False, indent=1))
    if "firmas" in r:
        for k, fs in r["firmas"].items():
            print(k, {f: v["veredicto"] for f, v in fs.items()})
