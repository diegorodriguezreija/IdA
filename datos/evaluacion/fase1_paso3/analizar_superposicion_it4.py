"""3c, iteración 4 (ESPECIFICACION.md): el criterio separado en dos, sobre el linaje corto de la rama. Uso:
    python analizar_superposicion_it4.py <carpeta> [--json salida.json]
DoorKey: ``doorkey10_rama_31.json(.gz)`` (por generación: ``legado_previos`` y ``evidencia_linaje``). Crafter:
``crafter31h_rama_legados.json`` y ``crafter31h_rama_legados.evidencia.json`` (una entrada por vida).
(a) Ningún previo del legado sin evidencia propia en su vida sale con más peso del que llegó: cumple o no.
(b) Previos con evidencia propia: peso máximo por generación y Spearman (información)."""
import argparse
import gzip
import json
import os

from scipy.stats import spearmanr

# El peso del legado y el recibido van redondeados a 3 decimales: la tolerancia cubre ese redondeo.
TOLERANCIA = 0.0015


def leer(ruta):
    for r in (ruta, ruta + ".gz"):
        if os.path.exists(r):
            if r.endswith(".gz"):
                with gzip.open(r, "rt", encoding="utf-8") as f:
                    return json.load(f)
            with open(r, encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError(ruta)


def separar(previos_por_gen, evidencias_por_gen):
    filas, violaciones, sin_registro = [], [], []
    for g, (previos, ev) in enumerate(zip(previos_por_gen, evidencias_por_gen, strict=True), start=1):
        ev_k = {(e["sujeto"], e["relacion"]): e for e in ev}
        sin_ev, con_ev = [], []
        for p in previos:
            e = ev_k.get((p["sujeto"], p["relacion"]))
            if e is None:
                sin_registro.append({"generacion": g, "previo": p})
                continue
            if e["evidencia_propia"] == 0:
                sin_ev.append((p["sujeto"], p["relacion"], float(p["peso"]), float(e["recibido"])))
                if float(p["peso"]) > float(e["recibido"]) + TOLERANCIA:
                    violaciones.append({"generacion": g, "previo": p, "recibido": e["recibido"]})
            else:
                con_ev.append((p["sujeto"], p["relacion"], float(p["peso"]), int(e["evidencia_propia"])))
        filas.append({"generacion": g,
                      "a_sin_evidencia": {"n": len(sin_ev), "peso_max": max((x[2] for x in sin_ev), default=0.0),
                                          "peso_max_recibido": max((x[3] for x in sin_ev), default=0.0)},
                      "b_con_evidencia": {"n": len(con_ev), "peso_max": max((x[2] for x in con_ev), default=0.0),
                                          "mayor": max(con_ev, key=lambda x: x[2], default=None)}})
    return filas, violaciones, sin_registro


def tendencia(ys):
    if len(set(ys)) < 2:
        return {"rho": None, "p_unilateral_crece": None}
    r = spearmanr(list(range(1, len(ys) + 1)), ys, alternative="greater")
    return {"rho": round(float(r.statistic), 4), "p_unilateral_crece": round(float(r.pvalue), 6)}


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    d = leer(os.path.join(a.carpeta, "doorkey10_rama_31.json"))
    eps = d["entornos"][0]["por_episodio"]
    dk = separar([e.get("legado_previos", []) for e in eps], [e["evidencia_linaje"] for e in eps])
    legs = leer(os.path.join(a.carpeta, "crafter31h_rama_legados.json"))
    evs = leer(os.path.join(a.carpeta, "crafter31h_rama_legados.evidencia.json"))
    cr = separar([x.get("previos", []) for x in legs], evs)
    salida = {}
    for mundo, (filas, viol, sinreg) in (("doorkey", dk), ("crafter", cr)):
        a_max = [f["a_sin_evidencia"]["peso_max"] for f in filas]
        b_max = [f["b_con_evidencia"]["peso_max"] for f in filas]
        salida[mundo] = {"generaciones": filas, "violaciones_a": viol, "previos_sin_registro": sinreg,
                         "a_cumple": not viol, "a_tendencia_10": tendencia(a_max[:10]),
                         "b_tendencia_10": tendencia(b_max[:10])}
        print(f"{mundo}: (a) peso máx sin evidencia propia {a_max} · violaciones {len(viol)} · sin registro "
              f"{len(sinreg)} · (b) peso máx con evidencia propia {b_max} · tendencia (b) {salida[mundo]['b_tendencia_10']}")
    salida["criterio_a"] = all(salida[m]["a_cumple"] for m in ("doorkey", "crafter"))
    salida["cortados_doorkey"] = sum(int(e.get("latidos_cortados", 0)) for e in eps)
    salida["commit"] = d.get("commit")
    print("CRITERIO 3c (a), lo heredado sin demostrar no crece:", "CUMPLE" if salida["criterio_a"] else "NO CUMPLE")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(salida, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    principal()
