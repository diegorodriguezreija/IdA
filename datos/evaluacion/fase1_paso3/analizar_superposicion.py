"""3c (ESPECIFICACION.md): el peso de lo heredado sin demostrar por generación, rama frente a main. Uso:
    python analizar_superposicion.py <carpeta superposicion> [--json salida.json]
DoorKey: ``doorkey10_<arbol>_31.json(.gz)`` (evaluar_minigrid, linaje de 10 generaciones; ``legado_previos`` de cada
generación). Crafter: ``crafter31h_<arbol>_legados.json`` (evaluar_crafter --legado-salida, el legado de cada vida).
Por generación: el peso máximo y la suma de los pesos de los previos y, de Crafter, cuántos requisitos pasan y la suma
de sus éxitos. Criterio (rama): Spearman entre la generación (1–10) y el peso máximo con ρ ≤ 0 o p unilateral ≥ 0,05."""
import argparse
import gzip
import json
import os

from scipy.stats import spearmanr


def leer(ruta):
    for r in (ruta, ruta + ".gz"):
        if os.path.exists(r):
            if r.endswith(".gz"):
                with gzip.open(r, "rt", encoding="utf-8") as f:
                    return json.load(f)
            with open(r, encoding="utf-8") as f:
                return json.load(f)
    raise FileNotFoundError(ruta)


def por_generacion(legados_previos, requisitos=None):
    filas = []
    for g, previos in enumerate(legados_previos, start=1):
        pesos = [float(p["peso"]) for p in previos]
        fila = {"generacion": g, "previos": len(pesos), "peso_max": round(max(pesos), 3) if pesos else 0.0,
                "peso_suma": round(sum(pesos), 3),
                "mayor": max(((p["sujeto"], p["relacion"], p["peso"]) for p in previos), key=lambda x: x[2], default=None)}
        if requisitos is not None:
            reqs = requisitos[g - 1]
            fila.update({"requisitos": len(reqs), "exitos_requisitos": sum(int(r.get("exitos", 0)) for r in reqs)})
        filas.append(fila)
    return filas


def tendencia(filas, hasta=10):
    xs = [f["generacion"] for f in filas[:hasta]]
    ys = [f["peso_max"] for f in filas[:hasta]]
    if len(set(ys)) < 2:
        return {"rho": None, "p_unilateral_crece": None, "no_crece": True, "n": len(xs)}
    r = spearmanr(xs, ys, alternative="greater")
    return {"rho": round(float(r.statistic), 4), "p_unilateral_crece": round(float(r.pvalue), 6),
            "no_crece": bool(r.statistic <= 0 or r.pvalue >= 0.05), "n": len(xs)}


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("carpeta")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    salida = {}
    for arbol in ("rama", "main"):
        d = leer(os.path.join(a.carpeta, f"doorkey10_{arbol}_31.json"))
        eps = d["entornos"][0]["por_episodio"]
        dk = por_generacion([e.get("legado_previos", []) for e in eps])
        legs = leer(os.path.join(a.carpeta, f"crafter31h_{arbol}_legados.json"))
        legs = legs.get("legados", legs) if isinstance(legs, dict) else legs
        cr = por_generacion([x.get("previos", []) for x in legs], [x.get("requisitos", []) for x in legs])
        salida[arbol] = {"doorkey": {"generaciones": dk, "tendencia": tendencia(dk),
                                     "cortados": sum(int(e.get("latidos_cortados", 0)) for e in eps),
                                     "commit": d.get("commit"), "arbol_limpio": d.get("arbol_limpio")},
                         "crafter": {"generaciones": cr, "tendencia": tendencia(cr), "vidas": len(cr)}}
        for mundo in ("doorkey", "crafter"):
            x = salida[arbol][mundo]
            print(f"{arbol} {mundo}: peso máx por generación {[f['peso_max'] for f in x['generaciones']]} "
                  f"tendencia {x['tendencia']}")
            if mundo == "crafter":
                print(f"   requisitos {[f['requisitos'] for f in x['generaciones']]} "
                      f"éxitos {[f['exitos_requisitos'] for f in x['generaciones']]}")
    salida["criterio_rama"] = all(salida["rama"][m]["tendencia"]["no_crece"] for m in ("doorkey", "crafter"))
    print("CRITERIO 3c (rama, el peso máximo no crece):", "CUMPLE" if salida["criterio_rama"] else "NO CUMPLE")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump(salida, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    principal()
