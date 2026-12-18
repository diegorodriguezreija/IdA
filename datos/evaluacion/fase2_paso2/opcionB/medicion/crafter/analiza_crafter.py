"""Fase 2, paso 2 (encargo 27), opción B: el aprovechamiento en Crafter (escrito antes de medir).

Corrección antes de medir (18/12/2026): el análisis seguía el DISENO del 0b (§6.1); se alinea con la HOJA (fila 2,
dos medidas con Holm). No se ha ejecutado ninguna orden del paso 11.

Puertas fijadas antes de medir (``docs/HOJA_DE_RUTA.md``, fila 2 de la fase 2; ``datos/evaluacion/fase2_paso2/DISENO.md``,
H.14.8; la diferencia mínima detectable del 4,0 % viene de ``datos/evaluacion/fase2_paso0b/DISENO.md``, §6.3):

1. **Dos medidas principales, rama frente a ``main``:**
   - **la duración de la vida** (pasos del entorno de cada episodio; la última vida de cada ejecución, censurada,
     fuera): Wilcoxon de rangos (Mann–Whitney, vidas independientes entre versiones) sobre el logaritmo de la duración,
     bilateral; diferencia de Hodges–Lehmann en logaritmo con su IC 95 % (el de Moses, que invierte la misma prueba:
     los estadísticos de orden k y nm − k + 1 de las nm diferencias, con k por la aproximación normal);
   - **la Score:** Δ (rama − ``main``, pp) con el IC 95 % del bootstrap pareado por episodio y estratificado por semilla
     de la herramienta de D17 (``resumen_evaluacion.comparar_pareado_conjunto``, 2000 réplicas, semilla 42). La
     herramienta no calcula ninguna p para la Score ni usa permutación; la p bilateral sale del mismo bootstrap, con su
     error típico ``ee``: p = 2·(1 − Φ(|Δ| / ee)).
   - **Holm** sobre las dos p, α = 0,01 para la familia.
2. **No inferioridad:** la vida no empeora si el límite inferior del IC 95 % de la diferencia en logaritmo es
   ≥ log(0,96); la Score no empeora con D17 (Δ ≥ −0,3 pp e IC inferior ≥ −1,0 pp).
3. **Veredicto:** EMPEORA si alguna de las dos no cumple su no inferioridad (el paso PARA); MEJORA si al menos una mejora
   (p de Holm < 0,01 y diferencia > 0) y ninguna empeora; SIN MEJORA en otro caso (no es un fallo del mecanismo).
4. **Atribución a la memoria:** si hay MEJORA frente a ``main``, la misma prueba frente a la ablación
   (``MemoriaTrabajo.ACTIVA`` apagado, la comparación encendida); se atribuye a la memoria si también da MEJORA.
5. Información: la razón de medias geométricas con IC por bootstrap estratificado; los 22 logros con la p de McNemar
   y Holm (``evaluar_d17_conducta``); las vidas que llegan al límite de 10 000 pasos; los latidos cortados.

Uso (desde la raíz): analiza_crafter.py <carpeta con main/, rama/ y ablacion/> [salida.json]
"""
import glob
import json
import math
import os
import random
import sys
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy.stats import mannwhitneyu, norm

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import resumen_evaluacion as re_  # noqa: E402

SEMILLAS = (31, 32, 33)
ALFA = 0.01
LOG_MARGEN_VIDA = math.log(0.96)      # 0b, §6.3: diferencia mínima detectable del 4,0 %
SCORE_DELTA_MIN = -0.3                # D17
SCORE_IC_MIN = -1.0                   # D17, alcance de un paso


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


def hodges_lehmann_ic(a: List[float], b: List[float], confianza: float = 0.95) -> Tuple[float, float, float]:
    """Hodges–Lehmann (mediana de las nm diferencias a_i − b_j) y su IC de Moses, que invierte Mann–Whitney."""
    difs = np.sort(np.subtract.outer(np.asarray(a), np.asarray(b)).ravel())
    n, m = len(a), len(b)
    nm = n * m
    z = float(norm.ppf(0.5 + confianza / 2.0))
    k = int(math.floor(nm / 2.0 - z * math.sqrt(nm * (n + m + 1) / 12.0)))
    k = max(1, min(k, nm))
    return float(np.median(difs)), float(difs[k - 1]), float(difs[nm - k])


def razon_geometrica(a: Dict[int, List[int]], b: Dict[int, List[int]], n_boot: int = 2000) -> Tuple[float, float, float]:
    """exp(media log a − media log b), con IC 95 % por bootstrap estratificado por semilla (vidas independientes)."""
    def media_log(grupos: Dict[int, List[int]]) -> float:
        todos = [math.log(x) for s in grupos for x in grupos[s]]
        return sum(todos) / len(todos)
    punto = math.exp(media_log(a) - media_log(b))
    azar = random.Random(20261218)
    reps = []
    for _ in range(n_boot):
        ra = {s: [azar.choice(a[s]) for _ in a[s]] for s in a}
        rb = {s: [azar.choice(b[s]) for _ in b[s]] for s in b}
        reps.append(math.exp(media_log(ra) - media_log(rb)))
    reps.sort()
    return punto, reps[int(0.025 * n_boot)], reps[int(0.975 * n_boot) - 1]


def comparar_duracion(a: Dict[int, List[int]], b: Dict[int, List[int]]) -> Dict[str, Any]:
    la = [math.log(x) for s in a for x in a[s]]
    lb = [math.log(x) for s in b for x in b[s]]
    p = float(mannwhitneyu(la, lb, alternative="two-sided").pvalue)
    hl, lo, hi = hodges_lehmann_ic(la, lb)
    r, rlo, rhi = razon_geometrica(a, b)
    return {"n": [len(la), len(lb)], "p_bilateral": p, "hodges_lehmann_log": hl, "ic95_hodges_lehmann_log": [lo, hi],
            "razon_hodges_lehmann": math.exp(hl), "razon_geometrica": r, "ic95_razon_geometrica": [rlo, rhi],
            "media_pasos": [sum(sum(a[s]) for s in a) / len(la), sum(sum(b[s]) for s in b) / len(lb)],
            "no_inferior": lo >= LOG_MARGEN_VIDA}


def comparar_score(pares: List[Tuple[Dict[str, Any], Dict[str, Any]]]) -> Dict[str, Any]:
    """Pares (nueva, referencia). Δ e IC de la herramienta de D17; p bilateral normal con el ``ee`` del mismo bootstrap."""
    res = re_.comparar_pareado_conjunto(pares)["score"]
    delta, ee = float(res["diferencia"]), float(res["ee"])
    p = (1.0 if delta == 0.0 else 0.0) if ee <= 0.0 else float(2.0 * norm.sf(abs(delta) / ee))
    ic = [float(res["ic"][0]), float(res["ic"][1])]
    return {"delta": delta, "ic95": ic, "ee": ee, "p_bilateral": p, "a": float(res["a"]), "b": float(res["b"]),
            "no_inferior": delta >= SCORE_DELTA_MIN and ic[0] >= SCORE_IC_MIN}


def veredicto(vida: Dict[str, Any], score: Dict[str, Any]) -> Dict[str, Any]:
    """MEJORA, EMPEORA o SIN MEJORA con las dos medidas y Holm (α = 0,01 para la familia)."""
    holm = re_.holm({"vida": vida["p_bilateral"], "score": score["p_bilateral"]})
    mejora_vida = holm["vida"] < ALFA and vida["hodges_lehmann_log"] > 0
    mejora_score = holm["score"] < ALFA and score["delta"] > 0
    if not (vida["no_inferior"] and score["no_inferior"]):
        v = "EMPEORA"
    elif mejora_vida or mejora_score:
        v = "MEJORA"
    else:
        v = "SIN MEJORA"
    return {"p_holm": holm, "mejora_vida": mejora_vida, "mejora_score": mejora_score,
            "vida_no_inferior": vida["no_inferior"], "score_no_inferior": score["no_inferior"], "veredicto": v}


def comparar(nueva: Dict[int, Dict[str, Any]], ref: Dict[int, Dict[str, Any]]) -> Dict[str, Any]:
    semillas = sorted(nueva)
    vida = comparar_duracion({s: duraciones(nueva[s])[0] for s in semillas}, {s: duraciones(ref[s])[0] for s in semillas})
    score = comparar_score([(nueva[s], ref[s]) for s in semillas])
    return {"vida": vida, "score": score, **veredicto(vida, score)}


def analizar(datos: Dict[str, Dict[int, Dict[str, Any]]]) -> Dict[str, Any]:
    """``datos[conf][semilla]`` con conf en main, rama y ablacion."""
    semillas = sorted(datos["main"])
    rama_main = comparar(datos["rama"], datos["main"])
    rama_abl = comparar(datos["rama"], datos["ablacion"])
    try:   # pares (referencia, nueva); pide 100 000 pasos por semilla
        logros: Any = re_.evaluar_d17_conducta([(datos["main"][s], datos["rama"][s]) for s in semillas],
                                               alcance="paso").get("logros")
    except ValueError as e:
        logros = f"no calculado: {e}"
    final = rama_main["veredicto"]
    return {
        "semillas": semillas,
        "cortados": {c: sum(int(datos[c][s].get("latidos_cortados", 0) or 0) for s in semillas) for c in datos},
        "vidas_en_el_limite": {c: sum(duraciones(datos[c][s])[1] for s in semillas) for c in datos},
        "scores": {c: [float(datos[c][s]["score"]) for s in semillas] for c in datos},
        "rama_main": rama_main,
        "rama_ablacion": rama_abl,
        "logros": logros,
        "veredicto": final,
        "para": final == "EMPEORA",
        "atribuible_a_la_memoria": (rama_abl["veredicto"] == "MEJORA") if final == "MEJORA" else None,
    }


def main() -> None:
    carpeta = sys.argv[1]
    datos = {c: {s: cargar(carpeta, c, s) for s in SEMILLAS} for c in ("main", "rama", "ablacion")}
    salida = analizar(datos)
    print(json.dumps({k: salida[k] for k in salida if k != "logros"}, ensure_ascii=False, indent=1, default=str))
    if len(sys.argv) > 2:
        with open(sys.argv[2], "w", encoding="utf-8") as f:
            json.dump(salida, f, ensure_ascii=False, indent=1, default=str)


if __name__ == "__main__":
    main()
