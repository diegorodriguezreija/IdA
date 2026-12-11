"""E y L por linaje (generaciones 2–20, emparejadas con el control), mediana, suma y Wilcoxon (scipy), como
PROTOCOLO_LINAJE.md. Variante de datos/evaluacion/minigrid/linaje/l2b/analizar.py con los brazos en carpetas distintas.
Uso: python analizar.py <dir_her> <etiqueta_her> <dir_ctl> <etiqueta_ctl> [--alternativa less] [--json salida.json]
Comprueba: 0 latidos cortados, 20 generaciones, árbol limpio, semillas por generación idénticas entre los dos brazos,
control sin herencia (heredados = 0) y marcado como control. Cuenta además, como diagnóstico, las vidas de g2–20 que
cogen la llave (hito «llave»), si el JSON lo lleva."""
import argparse
import glob
import gzip
import json
import os
import statistics

from scipy.stats import wilcoxon


def cargar(ruta):
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        return json.load(f)


def con_llave(p):
    return int(p.get("primera_llave") is not None)


def principal():
    ap = argparse.ArgumentParser()
    ap.add_argument("dir_her")
    ap.add_argument("her")
    ap.add_argument("dir_ctl")
    ap.add_argument("ctl")
    ap.add_argument("--alternativa", default="less")
    ap.add_argument("--json", default=None)
    a = ap.parse_args()
    filas = {}
    problemas = []
    for ruta in sorted(glob.glob(os.path.join(a.dir_her, f"{a.her}_*.json.gz"))):
        semilla = int(ruta.rsplit("_", 1)[1].split(".")[0])
        rc = os.path.join(a.dir_ctl, f"{a.ctl}_{semilla}.json.gz")
        if not os.path.exists(rc):
            problemas.append(f"falta el control {rc}")
            continue
        dh, dc = cargar(ruta), cargar(rc)
        for x, nombre in ((dh, "her"), (dc, "ctl")):
            if not x.get("arbol_limpio", False):
                problemas.append(f"{nombre} {semilla}: arbol_limpio false")
        cc = {e["entorno"]: e for e in dc["entornos"]}
        for eh in dh["entornos"]:
            ent = eh["entorno"]
            if ent not in cc:
                problemas.append(f"{ent} {semilla}: sin control")
                continue
            ec = cc[ent]
            if not ec.get("herencia_control", False):
                problemas.append(f"{ent} {semilla}: el control no está marcado como control")
            ph, pc = eh["por_episodio"], ec["por_episodio"]
            if len(ph) != 20 or len(pc) != 20:
                problemas.append(f"{ent} {semilla}: generaciones {len(ph)}/{len(pc)}")
            if eh["latidos_cortados"] or ec["latidos_cortados"]:
                problemas.append(f"{ent} {semilla}: latidos cortados {eh['latidos_cortados']}/{ec['latidos_cortados']}")
            if [p["semilla"] for p in ph] != [p["semilla"] for p in pc]:
                problemas.append(f"{ent} {semilla}: semillas por generación distintas")
            if any(p.get("heredados", 0) for p in pc):
                problemas.append(f"{ent} {semilla}: el control heredó")
            sh = [p for p in ph if p["generacion"] >= 2]
            sc = [p for p in pc if p["generacion"] >= 2]
            filas.setdefault(ent, []).append({
                "semilla": semilla,
                "E": sum(p["exito"] for p in sh) - sum(p["exito"] for p in sc),
                "L": sum(p["causa_fin"] == "lava" for p in sc) - sum(p["causa_fin"] == "lava" for p in sh),
                "exitos_her": sum(p["exito"] for p in sh), "exitos_ctl": sum(p["exito"] for p in sc),
                "lava_her": sum(p["causa_fin"] == "lava" for p in sh), "lava_ctl": sum(p["causa_fin"] == "lava" for p in sc),
                "g1_her": ph[0]["exito"], "g1_ctl": pc[0]["exito"],
                "llave_her": sum(map(con_llave, sh)), "llave_ctl": sum(map(con_llave, sc)),
                "commit_her": dh["commit"][:7], "commit_ctl": dc["commit"][:7],
            })
    print("INTEGRIDAD:", "OK" if not problemas else "PROBLEMAS")
    for p in problemas:
        print("  ", p)
    salida = {}
    for ent, fs in filas.items():
        Es = [f["E"] for f in fs]
        Ls = [f["L"] for f in fs]
        res = {"semillas": [f["semilla"] for f in fs], "E": Es, "L": Ls, "suma_E": sum(Es), "suma_L": sum(Ls),
               "mediana_E": statistics.median(Es), "exitos_her": sum(f["exitos_her"] for f in fs),
               "exitos_ctl": sum(f["exitos_ctl"] for f in fs), "lava_her": sum(f["lava_her"] for f in fs),
               "lava_ctl": sum(f["lava_ctl"] for f in fs), "llave_her": sum(f["llave_her"] for f in fs),
               "llave_ctl": sum(f["llave_ctl"] for f in fs), "g1_igual": all(f["g1_her"] == f["g1_ctl"] for f in fs),
               "commits": sorted({(f["commit_her"], f["commit_ctl"]) for f in fs})}
        for nombre, d in (("E", Es), ("L", Ls)):
            res[f"p_{nombre}_{a.alternativa}"] = (float(wilcoxon(d, zero_method="wilcox", alternative=a.alternativa).pvalue)
                                                  if any(d) else None)
        salida[ent] = res
        print(f"{ent}: E {Es} suma {res['suma_E']} mediana {res['mediana_E']} p({a.alternativa}) {res['p_E_' + a.alternativa]}"
              f" | L {Ls} suma {res['suma_L']} | éxitos g2–20 her/ctl {res['exitos_her']}/{res['exitos_ctl']}"
              f" | lava her/ctl {res['lava_her']}/{res['lava_ctl']} | llave her/ctl {res['llave_her']}/{res['llave_ctl']} | g1 igual {res['g1_igual']} | commits {res['commits']}")
    if a.json:
        with open(a.json, "w", encoding="utf-8") as f:
            json.dump({"integridad": not problemas, "problemas": problemas, "tareas": salida}, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    principal()
