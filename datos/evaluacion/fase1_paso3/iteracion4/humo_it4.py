"""Humo de la iteración 4: rama (it4) frente a main (iteración 3, mismo código de main). Uso: humo_it4.py <salida_dir>"""
import gzip
import json
import os
import sys

B = "F:/code/tmp/paso3"
SAL = sys.argv[1]


def leer(p):
    return json.load(gzip.open(p, "rt", encoding="utf-8")) if p.endswith(".gz") else json.load(open(p, encoding="utf-8"))


def buscar(base):
    for p in (base + ".json.gz", base + ".json"):
        if os.path.exists(p):
            return leer(p)
    raise FileNotFoundError(base)


out = {}
for s, lote in ((31, "humo_mg"), (32, "humo_mg_32")):
    res, cort = {}, 0
    for n in (1, 2, 3):
        for c in ("con", "sin"):
            m = buscar(f"{B}/{lote}/mg_main_n{n}_{c}_{s}")
            r = buscar(f"{B}/it4/{lote}_rama/mg_rama_n{n}_{c}_{s}")
            assert r["arbol_limpio"], r["commit"]
            for em, er in zip(m["entornos"], r["entornos"], strict=True):
                assert em["entorno"] == er["entorno"]
                cort += int(er["latidos_cortados"])
                res[f"n{n}_{c}_{em['entorno']}"] = [float(em["tasa_exito"]), float(er["tasa_exito"])]
    for k, v in res.items():
        v.append(round(v[1] - v[0], 1))
    out[f"mg_{s}"] = {"tareas": res, "cortados_rama": cort, "commit_rama": r["commit"]}
    print(f"MiniGrid {s} (cortados rama {cort}, commit {r['commit'][:7]}):")
    for k, v in res.items():
        if v[2] != 0:
            print(f"   {k}: main {v[0]} rama {v[1]} dif {v[2]}")
    print("   peor:", min(v[2] for v in res.values()))
cr = {}
for s in (31, 32, 33):
    m = buscar(f"{B}/humo_crafter/crafter_main_{s}")
    r = buscar(f"{B}/it4/humo_crafter_rama/crafter_rama_{s}")
    perd = [k for k, t in m["tasas_logros"].items() if t / 100 * m["episodios"] >= 3 - 1e-6 and r["tasas_logros"].get(k, 0) == 0]
    cr[s] = {"score_main": m["score"], "score_rama": r["score"], "ratio": round(r["score"] / m["score"], 2),
             "episodios": [m["episodios"], r["episodios"]], "logros_perdidos": perd,
             "muertes_main": m["causas_muerte"], "muertes_rama": r["causas_muerte"], "cortados_rama": r["latidos_cortados"],
             "commit_rama": r["commit"], "arbol_limpio": r["arbol_limpio"]}
    print(f"Crafter {s}: {cr[s]['score_main']:.2f} -> {cr[s]['score_rama']:.2f} ({cr[s]['ratio']}) ep {cr[s]['episodios']} "
          f"perdidos {perd} cortados {r['latidos_cortados']}")
out["crafter"] = cr
json.dump(out, open(os.path.join(SAL, "resumen_humo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
