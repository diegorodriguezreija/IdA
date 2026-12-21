"""Fase 3, paso 1b (encargo 47), parte D: la puerta de la pradera (C.3) y las firmas (C.2) con las ablaciones del paso 1b.

Como ``fase3_paso1/analiza_d.py pradera``, con dos cambios: la ablación de la puerta es ``main`` (todo apagado; en el
paso 1 era ``sin_ambas``) y se añade la atribución de B.4 (``ninguna − sin_atencion``, pareada, el mismo bootstrap).

Laboratorio: como ``analiza_d.py lab`` (firma N = sin_i − rama en privado; firma B = alta − moderada en la rama, en
``sin_ii`` y en ``sin_ambas``), más la firma B y las medias de ``main``, y el criterio del techo de la celda B (sala de 61).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/analiza_1b.py pradera <carpeta jsonl> <salida.json>
    python datos/evaluacion/fase3_paso1b/analiza_1b.py lab <carpeta jsonl> <salida.json>
"""
from __future__ import annotations

import gzip
import json
import os
import statistics
import sys
from collections import Counter
from typing import Any, Dict, List

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fase3_paso1"))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "..")))
sys.path.insert(0, AQUI)

from analiza_d import _comparar, bootstrap_estratificado  # noqa: E402
import analiza_d  # noqa: E402

def _jsonl(ruta: str) -> List[Dict[str, Any]]:
    """Las vidas de un .jsonl, o de su .jsonl.gz si es lo que hay."""
    if not os.path.exists(ruta) and os.path.exists(ruta + ".gz"):
        with gzip.open(ruta + ".gz", "rt", encoding="utf-8") as f:
            return [json.loads(linea) for linea in f if linea.strip()]
    with open(ruta, encoding="utf-8") as f:
        return [json.loads(linea) for linea in f if linea.strip()]


def _existe(ruta: str) -> bool:
    return os.path.exists(ruta) or os.path.exists(ruta + ".gz")


ABL = ("ninguna", "sin_i", "sin_ii", "sin_ambas", "sin_atencion", "main")


def _par(rama: List[Dict[str, Any]], abl: List[Dict[str, Any]]) -> Dict[str, Any]:
    assert [f["sem_vida"] for f in rama] == [f["sem_vida"] for f in abl]
    por: Dict[int, List[float]] = {}
    for x, y in zip(rama, abl, strict=True):
        por.setdefault(int(x["semilla"]), []).append(float(x["pasos"] - y["pasos"]))
    d = [v for vs in por.values() for v in vs]
    ic = bootstrap_estratificado(por)
    return {"n": len(d), "media_diferencia": round(statistics.mean(d), 1), "sigma_diferencia": round(statistics.stdev(d), 1),
            "ic95_bootstrap": [round(x, 1) for x in ic], "limite_inferior_mayor_que_100": ic[0] > 100.0}


def pradera(carpeta: str) -> Dict[str, Any]:
    import sinteticos_pradera as sp

    def vidas(m: str, ab: str) -> List[Dict[str, Any]]:
        filas: List[Dict[str, Any]] = []
        for s in (31, 32, 33):
            ruta = os.path.join(carpeta, f"{m}_{ab}_{s}.jsonl")
            filas += sorted(_jsonl(ruta), key=lambda f: f["sem_vida"]) if _existe(ruta) else []
        return filas

    res: Dict[str, Any] = {"cortados": 0, "caras": {}, "vida": {}, "puerta": {}, "atribucion_b4": {}, "firmas": {}}
    for m in ("sin", "con"):
        for ab in ABL:
            v = vidas(m, ab)
            if not v:
                continue
            res["cortados"] += sum(int(f["latidos_cortados"]) for f in v)
            caras: Counter = Counter()
            for f in v:
                caras.update(f["caras"])
            res["caras"][f"{m} {ab}"] = dict(caras)
            res["vida"][f"{m} {ab}"] = {
                "n": len(v), "mediana": statistics.median(f["pasos"] for f in v),
                "media": round(statistics.mean(f["pasos"] for f in v), 1), "bebio": sum(f["bebio"] for f in v),
                "comio": sum(f["comio"] for f in v), "nunca_ve_agua": sum(f["nunca_ve_agua"] for f in v),
                "noop_sin_nada": round(statistics.mean(f["noop_sin_nada"] for f in v if f["noop_sin_nada"] is not None), 4),
                "causas": dict(Counter(str(f["causa"]) for f in v))}
        rama, abl = vidas(m, "ninguna"), vidas(m, "main")
        if rama and abl:
            med = statistics.median(f["pasos"] for f in rama)
            res["puerta"][m] = {"mediana_rama": med, "mediana_main": statistics.median(f["pasos"] for f in abl),
                                "puerta_1_mediana_600": med >= 600, **_par(rama, abl)}
        sa = vidas(m, "sin_atencion")
        if rama and sa:
            res["atribucion_b4"][m] = _par(rama, sa)
        for nombre, x, y in (("i: ninguna − sin_i", "ninguna", "sin_i"), ("i: sin_ii − sin_ambas", "sin_ii", "sin_ambas"),
                             ("ii: ninguna − sin_ii", "ninguna", "sin_ii"), ("ii: sin_i − sin_ambas", "sin_i", "sin_ambas")):
            a, b = vidas(m, x), vidas(m, y)
            if a and b:
                f = sp.firmas(a, b)
                res["firmas"][f"{m} {nombre}"] = {k: {kk: w.get(kk) for kk in ("n", "media", "ic95", "p", "b", "c", "veredicto")}
                                                  for k, w in f.items()}
    return res


def lab(carpeta: str) -> Dict[str, Any]:
    import lab_paso1b

    res = analiza_d.lab(carpeta)

    def vidas(celda: str, cond: str, ab: str) -> List[Dict[str, Any]]:
        filas: List[Dict[str, Any]] = []
        for s in (31, 32):
            ruta = os.path.join(carpeta, f"{celda}_{cond}_{ab}_{s}.jsonl")
            filas += sorted(_jsonl(ruta), key=lambda f: f["k"]) if _existe(ruta) else []
        return filas

    for celda, conds, clave in (("N", ("saciado", "privado", "medio"), "latencia_acceso"),
                                ("B", ("moderada", "alta", "saciado"), "desplazamiento_max")):
        for cond in conds:
            v = vidas(celda, cond, "main")
            if v:
                res["medias"][f"{celda} {cond} main"] = {"n": len(v), "media": round(statistics.mean(f[clave] for f in v), 2),
                                                        "mediana": statistics.median(f[clave] for f in v)}
    a, m = vidas("B", "alta", "main"), vidas("B", "moderada", "main")
    if a and m:
        res["firma_B_main"] = _comparar([float(x["desplazamiento_max"] - y["desplazamiento_max"])
                                         for x, y in zip(a, m, strict=True)], 2.0)
        res["veredictos"]["B: main (todo apagado), no aparece"] = res["firma_B_main"]["veredicto"]
    res["techo_B"] = lab_paso1b.techo(61, [carpeta])
    res["comedero_visto_en_B"] = sum(f["comedero_visto_pasos"] > 0 for r in os.listdir(carpeta) if r.startswith("B_")
                                     for f in _jsonl(os.path.join(carpeta, r)))
    return res


if __name__ == "__main__":
    carpeta, salida = os.path.abspath(sys.argv[2]), os.path.abspath(sys.argv[3])
    if sys.argv[1] == "lab":
        r = lab(carpeta)
        with open(salida, "w", encoding="utf-8") as fh:
            json.dump(r, fh, ensure_ascii=False, indent=1)
        print(json.dumps({k: v for k, v in r.items() if k not in ("caras", "medias")}, ensure_ascii=False, indent=1)[:6000])
        sys.exit(0)
    r = pradera(carpeta)
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(r, fh, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in r.items() if k not in ("firmas",)}, ensure_ascii=False, indent=1))
    for k, fs in r["firmas"].items():
        print(k, {f: v["veredicto"] for f, v in fs.items()})
