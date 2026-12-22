"""Encargo 61: comparación de Crafter entre dos carpetas (``crafter_<s>.json.gz`` de ``evaluar_crafter.py --sin-herencia``,
20 000 pasos, semillas 31–33). Reutiliza ``datos/evaluacion/fase3_confirmacion_crafter/analiza.py`` (encargo 57):
vida (razón de Hodges–Lehmann sin la última vida de cada ejecución, IC 95 % de Moses, p de Mann–Whitney), logros (D17,
McNemar exacta con Holm, α 0,05) y Score con IC 95 % por bootstrap de episodios estratificado por semilla, más la
diferencia pareada de Score (``comparar_pareado_conjunto``).

Se importa desde los análisis de cada parte; ``RAIZ`` es la raíz del árbol desde el que se ejecuta (``os.getcwd()``)."""
import importlib.util
import os
import random
import sys
from collections import Counter
from typing import Any, Callable, Dict, List, Sequence

RAIZ = os.getcwd()
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
_spec = importlib.util.spec_from_file_location(
    "analiza_e57", os.path.join(RAIZ, "datos", "evaluacion", "fase3_confirmacion_crafter", "analiza.py"))
e57 = importlib.util.module_from_spec(_spec)  # type: ignore[arg-type]
_spec.loader.exec_module(e57)  # type: ignore[union-attr]
re_ = e57.re_
SEMILLAS = (31, 32, 33)


def cargar(carpeta: str, s: int) -> Dict[str, Any]:
    return re_.cargar_evaluacion(os.path.join(carpeta, f"crafter_{s}.json.gz"))


def resumen(carpeta: str) -> Dict[str, Any]:
    ds = [cargar(carpeta, s) for s in SEMILLAS]
    eps = [d["por_episodio"] for d in ds]
    return {"score_fichero": {s: d.get("score") for s, d in zip(SEMILLAS, ds)},
            "score_conjunto": e57.score_ic(eps),
            "score_por_semilla": {s: e57.score_ic([e]) for s, e in zip(SEMILLAS, eps)},
            "vidas": sum(len(e) for e in eps),
            "muertes": dict(Counter(str(e.get("causa_muerte")) for g in eps for e in g).most_common()),
            "latidos_cortados": sum(int(d.get("latidos_cortados", 0)) for d in ds),
            "pasos_entorno": [int(d.get("pasos_entorno", 0)) for d in ds]}


def comparar(nueva: str, ref: str) -> Dict[str, Any]:
    dn = [cargar(nueva, s) for s in SEMILLAS]
    dr = [cargar(ref, s) for s in SEMILLAS]
    pares = list(zip(dr, dn))
    d17 = re_.logros_d17_conducta(pares, pasos_minimos=20000)
    conj = re_.comparar_pareado_conjunto([(n, r) for r, n in pares])["score"]
    logros = {lg: {"tasa_ref": round(x["tasa_ref"], 2), "tasa_nueva": round(x["tasa_nueva"], 2),
                   "diferencia": round(x["diferencia"], 2), "b": x["b"], "c": x["c"], "p_holm": x["p_holm"],
                   "cambio": x["cambio"], "baja": x["baja"]} for lg, x in d17["logros"].items()}
    v = e57.vida(dn, dr)
    return {"vida": v, "logros": logros, "cambios": d17["cambios"], "bajan": d17["bajan"],
            "episodios_pareados": d17["episodios_pareados"],
            "score_diferencia": {"diferencia": round(conj["diferencia"], 3), "ic95": [round(conj["ic"][0], 3), round(conj["ic"][1], 3)]},
            "puerta_no_inferioridad": {"vida_hl_0.95": v["razon_hl"] >= 0.95, "ningun_logro_baja": not d17["bajan"]}}


def episodios(carpeta: str) -> List[List[Dict[str, Any]]]:
    """Episodios por semilla (lista de listas)."""
    return [cargar(carpeta, s)["por_episodio"] for s in SEMILLAS]


def bootstrap_diferencia(a: Sequence[Sequence[Dict[str, Any]]], b: Sequence[Sequence[Dict[str, Any]]],
                         f: Callable[[Dict[str, Any]], float], n_boot: int = 2000, semilla: int = 42) -> Dict[str, Any]:
    """Diferencia de totales (a − b) de una medida por episodio, con IC 95 % por bootstrap de episodios estratificado por
    semilla (cada remuestreo conserva el número de episodios de cada ejecución, es decir, el mismo presupuesto de pasos)."""
    ta = sum(f(e) for g in a for e in g)
    tb = sum(f(e) for g in b for e in g)
    rnd = random.Random(semilla)
    fa = [[f(e) for e in g] for g in a]
    fb = [[f(e) for e in g] for g in b]
    difs = sorted(sum(sum(rnd.choice(g) for _ in g) for g in fa) - sum(sum(rnd.choice(g) for _ in g) for g in fb)
                  for _ in range(n_boot))
    lo, hi = difs[int(0.025 * n_boot)], difs[int(0.975 * n_boot) - 1]
    cambio = (ta - tb) / tb if tb else None
    return {"nueva": ta, "ref": tb, "diferencia": ta - tb, "ic95": [lo, hi], "cambio_relativo": round(cambio, 4) if cambio is not None else None,
            "ic_excluye_0": lo > 0 or hi < 0}
