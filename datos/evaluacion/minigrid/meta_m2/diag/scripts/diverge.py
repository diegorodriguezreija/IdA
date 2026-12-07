"""Primera divergencia de acción entre M y T por episodio pareado y qué hace cada uno ahí; y tipo de manipulación."""
import gzip, json, sys
from collections import Counter
pm, pt, semillas = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
def carga(p): return json.load(gzip.open(p, "rt", encoding="utf-8"))
for s in semillas:
    dm, dt = carga(f"{pm}_{s}.json.gz"), carga(f"{pt}_{s}.json.gz")
    for grupo in ("solo_T", "solo_M", "ambos", "ninguno"):
        cdiv, mani_m, mani_t, lat = Counter(), Counter(), Counter(), []
        n = 0
        for em, et in zip(dm["episodios"], dt["episodios"]):
            g = {(True, True): "ambos", (True, False): "solo_M", (False, True): "solo_T", (False, False): "ninguno"}[(em["exito"], et["exito"])]
            if g != grupo: continue
            n += 1
            for ep, c in ((em, mani_m), (et, mani_t)):
                for r in ep["traza"]:
                    if r["mot"].startswith("metas: probar a"):
                        imp = next((p[0] for p in r["props"] if p[4].startswith("metas: probar")), "?")
                        c[(imp, r["mot"].split("(")[0].replace("metas: probar a ", "").strip())] += 1
            for a, b in zip(em["traza"], et["traza"]):
                if (a["o"], a["mot"][:40]) != (b["o"], b["mot"][:40]):
                    cdiv[(a["o"] + " :: " + a["mot"][:45], b["o"] + " :: " + b["mot"][:45], "llave loc" if "llave" in a["loc"] else "llave no loc")] += 1
                    lat.append(a["l"]); break
        print(f"\n### semilla {s} · {grupo} (n={n}); latido medio de la 1.ª divergencia {sum(lat)/max(1,len(lat)):.1f}")
        for k, v in cdiv.most_common(6): print(f"  {v:3d}  M: {k[0]}  |  T: {k[1]}  [{k[2]}]")
        print("  manipulación M:", mani_m.most_common(6))
        print("  manipulación T:", mani_t.most_common(6))
