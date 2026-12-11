"""Humo del paso 4: la rama (R10, iteración 2) frente a main (ae21ac4), con los criterios del encargo. Uso:
    python humo.py <carpeta_datos> [<carpeta_salida>]
Crafter 31-33 a 20 000 pasos: Score de la rama ≥ 80 % del de main por semilla; ningún logro con ≥ 3 episodios en main
desaparece; muertes por causa (tabla). MiniGrid niveles 1-3, semilla 31, 50 episodios, con y sin manual: ninguna tarea
baja más de 20 pp y DoorKey-5x5 sin manual no empeora. Comprueba 0 latidos cortados y árbol limpio."""
import gzip
import json
import os
import sys

B = sys.argv[1]
SAL = sys.argv[2] if len(sys.argv) > 2 else B


def buscar(base):
    for p in (base + ".json.gz", base + ".json"):
        if os.path.exists(p):
            return json.load(gzip.open(p, "rt", encoding="utf-8")) if p.endswith(".gz") else json.load(open(p, encoding="utf-8"))
    raise FileNotFoundError(base)


out, ok = {}, True
res, cort, commits = {}, 0, set()
for n in (1, 2, 3):
    for c in ("con", "sin"):
        m = buscar(f"{B}/humo_mg/mg_main_n{n}_{c}_31")
        r = buscar(f"{B}/humo_mg/mg_rama_n{n}_{c}_31")
        assert r["arbol_limpio"] and m["arbol_limpio"], (r["commit"], m["commit"])
        commits.add((m["commit"][:7], r["commit"][:7]))
        for em, er in zip(m["entornos"], r["entornos"], strict=True):
            assert em["entorno"] == er["entorno"]
            cort += int(er["latidos_cortados"]) + int(em["latidos_cortados"])
            d = round(float(er["tasa_exito"]) - float(em["tasa_exito"]), 1)
            res[f"n{n}_{c}_{em['entorno']}"] = [float(em["tasa_exito"]), float(er["tasa_exito"]), d]
peor = min(v[2] for v in res.values())
dk = res.get("n1_sin_MiniGrid-DoorKey-5x5-v0") or next(v for k, v in res.items() if "DoorKey-5x5" in k and "_sin_" in k)
mg_ok = peor >= -20.0 and dk[2] >= 0.0 and cort == 0
ok &= mg_ok
out["minigrid_31"] = {"tareas": res, "peor_pp": peor, "doorkey5x5_sin": dk, "cortados": cort, "commits_main_rama": sorted(commits),
                      "cumple": mg_ok}
print(f"MiniGrid 31 (commits main/rama {sorted(commits)}, cortados {cort}):")
for k, v in res.items():
    print(f"   {k}: main {v[0]} rama {v[1]} dif {v[2]}")
print(f"   peor {peor} pp; DoorKey-5x5 sin manual {dk}; CUMPLE {mg_ok}")
cr = {}
for s in (31, 32, 33):
    m = buscar(f"{B}/humo_crafter/crafter_main_{s}")
    r = buscar(f"{B}/humo_crafter/crafter_rama_{s}")
    assert r["arbol_limpio"] and m["arbol_limpio"]
    perd = [k for k, t in m["tasas_logros"].items() if t / 100 * m["episodios"] >= 3 - 1e-6 and r["tasas_logros"].get(k, 0) == 0]
    ratio = round(r["score"] / m["score"], 3) if m["score"] else None
    c_ok = ratio is not None and ratio >= 0.8 and not perd and r["latidos_cortados"] == 0 and m["latidos_cortados"] == 0
    ok &= c_ok
    cr[s] = {"score_main": m["score"], "score_rama": r["score"], "ratio": ratio, "episodios": [m["episodios"], r["episodios"]],
             "logros_perdidos": perd, "muertes_main": m["causas_muerte"], "muertes_rama": r["causas_muerte"],
             "cortados": [m["latidos_cortados"], r["latidos_cortados"]], "commits": [m["commit"][:7], r["commit"][:7]],
             "cumple": c_ok}
    print(f"Crafter {s}: {m['score']:.2f} -> {r['score']:.2f} ({ratio}) ep {cr[s]['episodios']} perdidos {perd} "
          f"cortados {cr[s]['cortados']} muertes main {m['causas_muerte']} rama {r['causas_muerte']} CUMPLE {c_ok}")
out["crafter"] = cr
out["cumple"] = ok
print("HUMO:", "CUMPLE" if ok else "NO CUMPLE")
json.dump(out, open(os.path.join(SAL, "resumen_humo.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
