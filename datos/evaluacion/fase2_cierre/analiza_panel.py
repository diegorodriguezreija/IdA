"""Cierre de la fase 2 (encargo 42): análisis del panel, con las reglas de DISENO.md, §3 (escrito antes de medir).

Uso (desde la raíz): analiza_panel.py <carpeta de datos> <salida.json> [celda ...]"""
import collections
import glob
import json
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas"), os.path.join(AQUI, "..", "fase2_paso2", "opcionB", "medicion", "crafter")]
from datos_json import leer_json  # noqa: E402
from resumen_minigrid import emparejar, mcnemar_exacto, newcombe_pareadas, veredicto_pareado, wilson  # noqa: E402

T = os.path.abspath(sys.argv[1])
TAREAS = ("KeyCorridorS3R2", "KeyCorridorS3R3", "BlockedUnlockPickup", "UnlockPickup", "ObstructedMaze-1Dl")
CONFS = ("rama", "ablacion")
REPLICAS = 10_000


def una(patron):
    rutas = glob.glob(patron)
    if len(rutas) != 1:
        raise SystemExit(f"se esperaba un fichero para {patron}: {rutas}")
    return leer_json(rutas[0])


def vidas(celda, c, nombre):
    return una(f"{T}/{celda}/{c}/vidas_{nombre}.json")


def contadores(filas):
    total = collections.Counter()
    for v in filas:
        total.update(v.get("contadores", {}))
    return {"vidas": len(filas), "latidos": sum(v["latidos"] for v in filas), "vidas_con_elecciones": sum("primera_eleccion" in v for v in filas),
            **dict(sorted(total.items()))}


# ---- MiniGrid y MemoryS7

def episodios(celda, c, t, s):
    eps = una(f"{T}/{celda}/{c}/{t}_{s}.json*")["entornos"][0]["por_episodio"]
    v = vidas(celda, c, f"{t}_{s}")
    if len(eps) != 200 or len(v["vidas"]) != 200:
        raise SystemExit(f"{celda} {c} {t} {s}: {len(eps)} episodios y {len(v['vidas'])} vidas, no 200")
    return eps, v


def minigrid(celda, tareas, semillas):
    res = {}
    for t in tareas:
        R, A, filas, distintos, cortados = [], [], [], [], 0
        for s in semillas:
            (er, vr), (ea, va) = (episodios(celda, c, t, s) for c in CONFS)
            cortados += vr["cortados"] + va["cortados"]
            filas += vr["vidas"]
            for x, y, hx, hy in zip(er, ea, vr["vidas"], va["vidas"], strict=True):
                if x["semilla"] != y["semilla"]:
                    raise SystemExit(f"{t} {s}: los episodios no casan")
                cambia = sorted(k for k in x if k != "t_segundos" and x[k] != y[k])
                if hx["huella"] != hy["huella"] or cambia:
                    distintos.append({"semilla": s, "episodio": x["episodio"], "trayectoria": hx["huella"] != hy["huella"], "campos": cambia,
                                      "exito": [x["exito"], y["exito"]], "pasos": [x["pasos"], y["pasos"]]})
            R += er
            A += ea
        a, b, c, d = emparejar(A, R)
        dif, lo, hi = newcombe_pareadas(a, b, c, d)
        p, n = mcnemar_exacto(b, c), len(R)
        ver = "NO INFERIOR por identidad" if not distintos else veredicto_pareado(p < 0.05 and b > c, lo > -0.05, b, c, p, hi)
        res[t] = {"n": n, "cortados": cortados, "idénticos": n - len(distintos), "distintos": distintos, "tabla_abcd": [a, b, c, d],
                  "exitos": {"rama": a + b, "ablacion": a + c}, "wilson": {"rama": wilson(a + b, n), "ablacion": wilson(a + c, n)},
                  "diferencia": dif, "ic95_newcombe": [lo, hi], "p_mcnemar": p,
                  "veredicto": ver if celda == "minigrid" else "sin veredicto (informativa)", "contadores": contadores(filas)}
    return res


def regresion():
    r, a = (vidas("regresion", c, "regresion") for c in CONFS)
    lr, la = (una(f"{T}/regresion/{c}/vidas_regresion_latidos.json") for c in CONFS)
    res = {m: {"vidas": sum(k.startswith(m) for k in lr), "idénticas": sum(lr[k] == la[k] for k in lr if k.startswith(m))} for m in ("ajedrez", "snake")}
    return {**res, "huellas_idénticas": [x["huella"] == y["huella"] for x, y in zip(r["vidas"], a["vidas"], strict=True)],
            "cortados": r["cortados"] + a["cortados"], "contadores": contadores(r["vidas"])}


# ---- Crafter

def crafter():
    import analiza_crafter as ac
    sem = range(125, 132)
    d = {c: {s: ac.cargar(os.path.join(T, "crafter"), c, s) for s in sem} for c in CONFS}
    v = {c: {s: vidas("crafter", c, str(s)) for s in sem} for c in CONFS}
    dur = {c: {s: ac.duraciones(d[c][s]) for s in sem} for c in CONFS}
    res = {"cortados": {c: sum(v[c][s]["cortados"] for s in sem) for c in CONFS},
           "scores": {c: {s: float(d[c][s]["score"]) for s in sem} for c in CONFS},
           "vidas": {c: {s: len(dur[c][s][0]) for s in sem} for c in CONFS},
           "vidas_en_el_limite": {c: sum(dur[c][s][1] for s in sem) for c in CONFS},
           "rama_ablacion": ac.comparar(d["rama"], d["ablacion"]),
           "contadores": contadores([x for s in sem for x in v["rama"][s]["vidas"]]),
           "contadores_por_semilla": {s: contadores(v["rama"][s]["vidas"]) for s in sem}}
    try:
        res["logros"] = ac.re_.evaluar_d17_conducta([(d["ablacion"][s], d["rama"][s]) for s in sem], alcance="paso").get("logros")
    except ValueError as e:
        res["logros"] = f"no calculado: {e}"
    return res


# ---- Pradera

def satisfecha(v, cual=None):
    m = v["muerte_necesidad"]
    return float(bool(m) and m["pasos_desde_ultimo"] != "nunca" and (cual is None or m["necesidad"] == cual))


def por100(v, clave):
    return 100.0 * v[clave] / v["pasos_despierta"] if v["pasos_despierta"] else 0.0


def llegadas(v):
    return v["vueltas_a_lo_recordado"] + v["descubrimientos"] + v["llegadas_a_la_vista"]


MEDIDAS = {
    "eficiencia (bayas/100 pasos despierta)": lambda v: por100(v, "bayas_comidas"),
    "visitas en vano (/100 pasos despierta)": lambda v: por100(v, "interacciones_arbusto_vacio"),
    "vida (pasos)": lambda v: float(v["pasos"]),
    "muerte por necesidad ya satisfecha": satisfecha,
    "… de sed habiendo bebido": lambda v: satisfecha(v, "sed"),
    "… de hambre habiendo comido": lambda v: satisfecha(v, "hambre"),
    **{f"muerte: {c}": (lambda v, c=c: float(v["causa_muerte"] == c)) for c in ("sed", "hambre", "agotamiento", "lobo")},
}
COCIENTES = {   # numerador y denominador de cada vida
    "vuelta a lo recordado (vueltas/llegadas)": (lambda v: v["vueltas_a_lo_recordado"], llegadas),
    "tiempo hasta la siguiente comida (pasos)": (lambda v: sum(v["tiempos_siguiente_comida"]), lambda v: len(v["tiempos_siguiente_comida"])),
}


def indices(grupos):
    """Réplicas del bootstrap: se remuestrean los pares dentro de cada semilla."""
    rng, grupos = np.random.default_rng(42), np.asarray(grupos)
    partes = [np.flatnonzero(grupos == g) for g in np.unique(grupos)]
    return np.concatenate([p[rng.integers(0, len(p), (REPLICAS, len(p)))] for p in partes], axis=1)


def percentiles(x):
    x = x[np.isfinite(x)]
    return [float(q) for q in np.percentile(x, (2.5, 97.5))] if len(x) else None


def diferencia(r, a, grupos):
    r, a = np.asarray(r, float), np.asarray(a, float)
    d = r - a
    return {"n": len(d), "rama": float(r.mean()), "ablacion": float(a.mean()), "diferencia": float(d.mean()),
            "ic95": percentiles(d[indices(grupos)].mean(axis=1)), "pares_distintos": int((d != 0).sum())}


def tramo_final(v):
    """De la última vez que satisfizo la necesidad de la que murió a la muerte. Filas de ``registro``: medir_panel.pradera."""
    m, reg = v["muerte_necesidad"], v["registro"]
    sed = m["necesidad"] == "sed"
    desde = v["paso_ultimo_trago" if sed else "paso_ultima_baya"]
    t = [f for f in reg if f[0] > desde]
    ve, col = 9 if sed else 10, 5 if sed else 4
    cero = next((f[0] for f in t if f[col] == 0), None)
    return {"sem_vida": v["sem_vida"], "necesidad": m["necesidad"], "pasos": m["pasos_desde_ultimo"], "reentradas_en_la_vista": m["entradas_ventana"],
            "latidos": len(t), "latidos_con_el_recurso_a_la_vista": sum(f[ve] for f in t), "latidos_dormida": sum(f[8] for f in t),
            "nivel_a_cero_desde_el_paso": cero, "latidos_a_la_vista_con_nivel_a_cero": sum(f[ve] for f in t if f[col] == 0),
            "verbos": dict(collections.Counter(f[1] or "(ninguno)" for f in t).most_common()),
            "estrategias": dict(collections.Counter(f[2] or "(ninguna)" for f in t).most_common()),
            "casillas": len({tuple(f[3]) for f in t}), "latidos_cambia_algo": sum(f[12] for f in t), "latidos_elecciones": sum(f[13] for f in t)}


def pradera(semillas=range(6000, 6010), n=30):
    V, filas, cortados, distintas = {c: [] for c in CONFS}, [], 0, 0
    for s in semillas:
        h = {}
        for c in CONFS:
            d = una(f"{T}/pradera/{c}/pradera_{s}.json*")["vidas"]
            v = vidas("pradera", c, str(s))
            if len(d) != n or not all(x["terminada"] for x in d):
                raise SystemExit(f"pradera {c} {s}: vidas incompletas")
            V[c] += d
            h[c] = [x["huella"] for x in v["vidas"]]
            cortados += v["cortados"]
            if c == "rama":
                filas += v["vidas"]
        distintas += sum(x != y for x, y in zip(h["rama"], h["ablacion"], strict=True))
    r, a = V["rama"], V["ablacion"]
    if [x["sem_vida"] for x in r] != [x["sem_vida"] for x in a]:
        raise SystemExit("las vidas no casan")
    g = [x["semilla"] for x in r]
    med = {k: diferencia([f(x) for x in r], [f(x) for x in a], g) for k, f in MEDIDAS.items()}
    ix = indices(g)
    for k, (num, den) in COCIENTES.items():
        t = {c: (np.array([num(x) for x in V[c]], float), np.array([den(x) for x in V[c]], float)) for c in CONFS}
        with np.errstate(divide="ignore", invalid="ignore"):
            reps = [t[c][0][ix].sum(axis=1) / t[c][1][ix].sum(axis=1) for c in CONFS]
            val = [float(t[c][0].sum() / t[c][1].sum()) for c in CONFS]
        med[k] = {"rama": val[0], "ablacion": val[1], "diferencia": val[0] - val[1], "ic95": percentiles(reps[0] - reps[1]),
                  "totales": {c: [float(t[c][0].sum()), float(t[c][1].sum())] for c in CONFS}}
        ambas = [i for i in range(len(r)) if den(r[i]) and den(a[i])]
        if ambas:
            med[k]["media_pareada"] = diferencia([num(r[i]) / den(r[i]) for i in ambas], [num(a[i]) / den(a[i]) for i in ambas], [g[i] for i in ambas])
    return {"vidas": len(r), "cortados": cortados, "vidas_distintas": distintas, "medidas": med,
            "mediana_vida": {c: float(np.median([x["pasos"] for x in V[c]])) for c in CONFS},
            "causas": {c: dict(collections.Counter(str(x["causa_muerte"]) for x in V[c])) for c in CONFS},
            "vidas_que_beben": {c: sum(x["tragos_bebidos"] > 0 for x in V[c]) for c in CONFS},
            "vidas_que_comen": {c: sum(x["bayas_comidas"] > 0 for x in V[c]) for c in CONFS},
            "llegadas": {c: {k: sum(x[k] for x in V[c]) for k in ("vueltas_a_lo_recordado", "descubrimientos", "llegadas_a_la_vista")} for c in CONFS},
            "contadores": contadores(filas),
            "tramo_final": {c: [tramo_final(x) for x in V[c] if satisfecha(x)] for c in CONFS}}


CELDAS = {"minigrid": lambda: minigrid("minigrid", TAREAS, range(89, 93)), "regresion": regresion,
          "memorys7": lambda: minigrid("memorys7", ("MemoryS7",), (31, 32)), "crafter": crafter, "pradera": pradera}

if __name__ == "__main__":
    salida = {k: CELDAS[k]() for k in sys.argv[3:] or CELDAS}
    with open(sys.argv[2], "w", encoding="utf-8", newline="\n") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1, default=str)
    print("escrito", sys.argv[2], list(salida))
