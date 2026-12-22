"""Encargo 57, parte C: aplica la puerta de ``PREDICCION.md`` (escrito antes de medir).

Uso (desde la raíz):
    python datos/evaluacion/fase3_confirmacion_crafter/analiza.py <carpeta con main/, apagado/ y sin_memnec/> <salida.json>

Cada subcarpeta tiene ``crafter_<s>.json.gz`` (``evaluar_crafter.py --sin-herencia``, 20 000 pasos) para s = 132, 133, 134.

- Vida: pasos del entorno por vida, sin la última de cada ejecución (censurada); razón de Hodges–Lehmann sobre el
  logaritmo con el IC 95 % de Moses y la p de Mann–Whitney bilateral (``fase2_paso2/.../analiza_crafter.py``); y la razón
  con todas las vidas (``fase3_paso1b/fusion/analiza_fusion.crafter``).
- Logros: ``logros_d17_conducta`` (McNemar exacta, Holm entre los 22, α 0,05, ``pasos_minimos`` 20 000).
- Score: la de cada versión con IC 95 % por bootstrap de episodios (2000, semilla 42), por semilla y en conjunto; la
  diferencia pareada con ``comparar_pareado_conjunto`` (en conjunto) y ``comparar_pareado`` (por semilla).
"""
import json
import math
import os
import random
import statistics as st
import sys
from collections import Counter
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "opcionB", "medicion", "crafter"))
import resumen_evaluacion as re_  # noqa: E402
from analiza_crafter import hodges_lehmann_ic  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402

SEMILLAS = (132, 133, 134)
PREDICHOS = ("make_wood_pickaxe", "place_table", "make_wood_sword", "eat_cow")


def cargar(base: str, v: str, s: int) -> Dict[str, Any]:
    return re_.cargar_evaluacion(os.path.join(base, v, f"crafter_{s}.json.gz"))


def score_ic(eps: List[List[Dict[str, Any]]], n_boot: int = 2000, semilla: int = 42) -> Dict[str, Any]:
    """Score de los episodios (lista por semilla) con IC 95 % por bootstrap de episodios estratificado por semilla."""
    def score(grupos: List[List[set]]) -> float:
        todos = [e for g in grupos for e in g]
        return re_._score([100.0 * sum(lg in e for e in todos) / len(todos) for lg in re_.LOGROS_CRAFTER])
    grupos = [[set(e["logros"]) for e in g] for g in eps]
    rnd = random.Random(semilla)
    boot = sorted(score([[rnd.choice(g) for _ in g] for g in grupos]) for _ in range(n_boot))
    return {"score": round(score(grupos), 3), "ic95": [round(boot[int(0.025 * n_boot)], 3), round(boot[int(0.975 * n_boot) - 1], 3)],
            "episodios": sum(len(g) for g in grupos)}


def vida(nueva: List[Dict[str, Any]], ref: List[Dict[str, Any]]) -> Dict[str, Any]:
    def dur(ds: List[Dict[str, Any]], censura: bool) -> List[int]:
        return [int(e["pasos_entorno"]) for d in ds for e in (d["por_episodio"][:-1] if censura else d["por_episodio"])]
    a, b = dur(nueva, True), dur(ref, True)
    la, lb = [math.log(x) for x in a], [math.log(x) for x in b]
    hl, lo, hi = hodges_lehmann_ic(la, lb)
    ta, tb = dur(nueva, False), dur(ref, False)
    hl_todas = math.exp(st.median([math.log(x) - math.log(y) for x in ta for y in tb]))
    return {"vidas": [len(a), len(b)], "mediana": [st.median(a), st.median(b)], "media": [round(st.mean(a), 1), round(st.mean(b), 1)],
            "razon_hl": round(math.exp(hl), 4), "ic95_razon_hl": [round(math.exp(lo), 4), round(math.exp(hi), 4)],
            "p_mannwhitney": float(mannwhitneyu(la, lb, alternative="two-sided").pvalue),
            "razon_hl_todas_las_vidas": round(hl_todas, 4), "vidas_todas": [len(ta), len(tb)]}


def comparar(base: str, nueva: str, ref: str) -> Dict[str, Any]:
    dn = [cargar(base, nueva, s) for s in SEMILLAS]
    dr = [cargar(base, ref, s) for s in SEMILLAS]
    pares = list(zip(dr, dn))                   # (referencia, nueva)
    d17 = re_.logros_d17_conducta(pares, pasos_minimos=20000)
    conj = re_.comparar_pareado_conjunto([(n, r) for r, n in pares])["score"]
    por_sem = {}
    for s, (r, n) in zip(SEMILLAS, pares):
        x = re_.comparar_pareado(n, r)["score"]
        por_sem[s] = {"diferencia": round(x["diferencia"], 3), "ic95": [round(x["ic"][0], 3), round(x["ic"][1], 3)]}
    logros = {lg: {"tasa_ref": round(x["tasa_ref"], 2), "tasa_nueva": round(x["tasa_nueva"], 2), "diferencia": round(x["diferencia"], 2),
                   "ic95": [round(x["ic"][0], 2), round(x["ic"][1], 2)], "b": x["b"], "c": x["c"], "p": x["p"], "p_holm": x["p_holm"],
                   "cambio": x["cambio"], "baja": x["baja"]} for lg, x in d17["logros"].items()}
    v = vida(dn, dr)
    sube = {lg: logros[lg]["cambio"] and logros[lg]["diferencia"] > 0 for lg in PREDICHOS}
    return {"vida": v, "logros": logros, "cambios": d17["cambios"], "bajan": d17["bajan"],
            "episodios_pareados": d17["episodios_pareados"], "avisos": d17["avisos"],
            "score_diferencia": {"conjunto": {"diferencia": round(conj["diferencia"], 3),
                                              "ic95": [round(conj["ic"][0], 3), round(conj["ic"][1], 3)]}, "por_semilla": por_sem},
            "puerta": {"vida": v["razon_hl"] > 1 and v["ic95_razon_hl"][0] > 1, "suben": sube, "ningun_logro_baja": not d17["bajan"]}}


def resumen_version(base: str, v: str) -> Dict[str, Any]:
    ds = [cargar(base, v, s) for s in SEMILLAS]
    eps = [d["por_episodio"] for d in ds]
    return {"score_fichero": {s: d.get("score") for s, d in zip(SEMILLAS, ds)},
            "score_por_semilla": {s: score_ic([e]) for s, e in zip(SEMILLAS, eps)},
            "score_conjunto": score_ic(eps),
            "muertes": dict(Counter(str(e.get("causa_muerte")) for g in eps for e in g).most_common()),
            "latidos_cortados": sum(int(d.get("latidos_cortados", 0)) for d in ds),
            "pasos_entorno": [int(d.get("pasos_entorno", 0)) for d in ds]}


def main() -> None:
    base, salida = sys.argv[1], sys.argv[2]
    res: Dict[str, Any] = {"versiones": {v: resumen_version(base, v) for v in ("main", "apagado", "sin_memnec")},
                           "main_frente_a_apagado": comparar(base, "main", "apagado"),
                           "main_frente_a_sin_memnec": comparar(base, "main", "sin_memnec")}
    p = res["main_frente_a_apagado"]["puerta"]
    cortados = sum(x["latidos_cortados"] for x in res["versiones"].values())
    if cortados:
        veredicto = f"NO VÁLIDO: {cortados} latidos cortados"
    elif p["vida"] and p["ningun_logro_baja"] and all(p["suben"].values()):
        veredicto = "SE CONFIRMA LA MEJORA"
    elif p["vida"] and p["ningun_logro_baja"]:
        veredicto = "SE CONFIRMA EN PARTE (no suben: " + ", ".join(k for k, x in p["suben"].items() if not x) + ")"
    else:
        veredicto = "NO SE CONFIRMA"
    res["veredicto"] = veredicto
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for k in ("main_frente_a_apagado", "main_frente_a_sin_memnec"):
        x = res[k]
        print(k, json.dumps({"vida": x["vida"], "score": x["score_diferencia"], "cambios": x["cambios"], "bajan": x["bajan"],
                             "puerta": x["puerta"]}, ensure_ascii=False))
    for v, x in res["versiones"].items():
        print(v, json.dumps({kk: x[kk] for kk in ("score_conjunto", "score_por_semilla", "muertes", "latidos_cortados")}, ensure_ascii=False))
    print("VEREDICTO:", veredicto)


if __name__ == "__main__":
    main()
