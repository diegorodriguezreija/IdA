"""Fase 2, paso 2 (encargo 27), opción B: el aprovechamiento en Crafter (escrito antes de medir, 18/12/2026).

Puertas fijadas antes de medir (``datos/evaluacion/fase2_paso0b/DISENO.md``, §6.1 y §6.3; ``docs/HOJA_DE_RUTA.md``,
fila 2 de la fase 2, y línea de la ablación):

1. **La duración de la vida** (pasos del entorno de cada episodio; la última vida de cada ejecución, censurada, fuera):
   rama frente a ``main``, Wilcoxon de rangos (Mann–Whitney, vidas independientes entre versiones) sobre el logaritmo de
   la duración, bilateral, α = 0,01. Pasa si p < 0,01 y la rama vive más (diferencia de Hodges–Lehmann > 0). Se da la
   razón de medias geométricas con su IC 95 % (bootstrap estratificado por semilla).
2. **La Score como no inferioridad** (D17): Δ (rama − ``main``) ≥ −0,3 pp y límite inferior del IC 95 % ≥ −1,0 pp, con
   el bootstrap pareado por episodio y estratificado por semilla de ``resumen_evaluacion.comparar_pareado_conjunto``.
3. **La ablación:** la misma prueba de la duración, rama frente a la ablación (``MemoriaTrabajo.ACTIVA`` apagado). Si
   la mejora frente a ``main`` no aparece también frente a la ablación, no se atribuye al mecanismo.
4. Información: los 22 logros con su IC y la p de McNemar con Holm (``evaluar_d17_conducta``); Kaplan–Meier no se
   calcula (ninguna vida llega al límite de 10 000 pasos en C2; si alguna llega, se dice); latidos cortados.

Uso (desde la raíz): analiza_crafter.py <carpeta con main/, rama/ y ablacion/> [salida.json]
"""
import glob
import json
import math
import os
import random
import sys
from typing import Any, Dict, List, Tuple

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import resumen_evaluacion as re_  # noqa: E402
from scipy.stats import mannwhitneyu  # noqa: E402

SEMILLAS = (31, 32, 33)
ALFA = 0.01


def cargar(carpeta: str, conf: str, semilla: int) -> Dict[str, Any]:
    rutas = glob.glob(os.path.join(carpeta, conf, f"crafter_{conf}_{semilla}.json*"))
    if len(rutas) != 1:
        raise SystemExit(f"falta {conf} {semilla} en {carpeta}")
    return re_.cargar_evaluacion(rutas[0])


def duraciones(d: Dict[str, Any]) -> Tuple[List[int], int]:
    """Pasos del entorno de cada vida, sin la última (censurada); y cuántas llegaron al límite de longitud."""
    eps = d["por_episodio"]
    pasos = [int(e.get("pasos_entorno", e.get("pasos"))) for e in eps[:-1]]
    return pasos, sum(1 for p in pasos if p >= 10000)


def hodges_lehmann(a: List[float], b: List[float]) -> float:
    difs = sorted(x - y for x in a for y in b)
    n = len(difs)
    return difs[n // 2] if n % 2 else 0.5 * (difs[n // 2 - 1] + difs[n // 2])


def razon_geometrica(a: Dict[int, List[int]], b: Dict[int, List[int]], n_boot: int = 2000) -> Tuple[float, float, float]:
    """exp(media log a − media log b), con IC 95 % por bootstrap estratificado por semilla (vidas independientes)."""
    def media_log(grupos: Dict[int, List[int]]) -> float:
        todos = [math.log(x) for s in SEMILLAS for x in grupos[s]]
        return sum(todos) / len(todos)
    punto = math.exp(media_log(a) - media_log(b))
    azar = random.Random(20261218)
    reps = []
    for _ in range(n_boot):
        ra = {s: [azar.choice(a[s]) for _ in a[s]] for s in SEMILLAS}
        rb = {s: [azar.choice(b[s]) for _ in b[s]] for s in SEMILLAS}
        reps.append(math.exp(media_log(ra) - media_log(rb)))
    reps.sort()
    return punto, reps[int(0.025 * n_boot)], reps[int(0.975 * n_boot) - 1]


def comparar_duracion(a: Dict[int, List[int]], b: Dict[int, List[int]]) -> Dict[str, Any]:
    la = [math.log(x) for s in SEMILLAS for x in a[s]]
    lb = [math.log(x) for s in SEMILLAS for x in b[s]]
    p = float(mannwhitneyu(la, lb, alternative="two-sided").pvalue)
    hl = hodges_lehmann(la, lb)
    r, lo, hi = razon_geometrica(a, b)
    return {"n": [len(la), len(lb)], "p_bilateral": p, "hodges_lehmann_log": hl, "razon_geometrica": r,
            "ic95_razon": [lo, hi], "media_pasos": [sum(sum(a[s]) for s in SEMILLAS) / len(la),
                                                    sum(sum(b[s]) for s in SEMILLAS) / len(lb)],
            "vive_mas": p < ALFA and hl > 0, "vive_menos": p < ALFA and hl < 0}


def main() -> None:
    carpeta = sys.argv[1]
    datos = {c: {s: cargar(carpeta, c, s) for s in SEMILLAS} for c in ("main", "rama", "ablacion")}
    dur = {c: {s: duraciones(datos[c][s])[0] for s in SEMILLAS} for c in datos}
    limite = {c: sum(duraciones(datos[c][s])[1] for s in SEMILLAS) for c in datos}
    cortados = {c: sum(int(datos[c][s].get("latidos_cortados", 0) or 0) for s in SEMILLAS) for c in datos}
    rama_main = comparar_duracion(dur["rama"], dur["main"])
    rama_abl = comparar_duracion(dur["rama"], dur["ablacion"])
    abl_main = comparar_duracion(dur["ablacion"], dur["main"])
    pares = [(datos["rama"][s], datos["main"][s]) for s in SEMILLAS]
    score = re_.comparar_pareado_conjunto(pares)
    delta = float(score["score"]["diferencia"])   # rama − main, en pp
    ic = score["score"]["ic"]
    no_inferior = delta >= -0.3 and float(ic[0]) >= -1.0
    try:   # pares (referencia, nueva); pide 100 000 pasos por semilla
        logros = re_.evaluar_d17_conducta([(m, r) for r, m in pares], alcance="paso")
    except ValueError as e:
        logros = {"logros": f"no calculado: {e}"}
    salida = {
        "semillas": SEMILLAS, "cortados": cortados, "vidas_en_el_limite": limite,
        "scores": {c: [float(datos[c][s]["score"]) for s in SEMILLAS] for c in datos},
        "duracion_rama_main": rama_main, "duracion_rama_ablacion": rama_abl, "duracion_ablacion_main": abl_main,
        "score_rama_main": {"delta": delta, "ic95": list(ic), "no_inferior": no_inferior},
        "logros": logros.get("logros", logros),
        "veredicto": {
            "duracion": rama_main["vive_mas"], "score_no_inferior": no_inferior,
            "ablacion": rama_abl["vive_mas"],
            "aprovechamiento": rama_main["vive_mas"] and no_inferior and rama_abl["vive_mas"],
        },
    }
    print(json.dumps({k: salida[k] for k in salida if k != "logros"}, ensure_ascii=False, indent=1, default=str))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(salida, f, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
