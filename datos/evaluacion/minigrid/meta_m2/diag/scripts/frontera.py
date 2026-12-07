"""Pasos de manipulación (acción «metas: probar a ...», con su desplazamiento) según si había frontera alcanzable en el
mapa (fa: pasos hasta ella; None: no hay; «?»: sin contexto de ese latido), por grupo pareado y versión."""
import gzip, json, sys
from collections import defaultdict
pm, pt, semillas = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
def carga(p): return json.load(gzip.open(p, "rt", encoding="utf-8"))
def mide(ep):
    d = defaultdict(float); prev = 0
    for r in ep["traza"]:
        dt = r["t"] - prev; prev = r["t"]
        juego = r["mot"].startswith("metas: probar a")
        k = "?" if r["fa"] == "?" else ("con" if r["fa"] is not None else "sin")
        d["pasos_" + k] += dt
        d["juego_" + k] += dt * juego
    return d
for s in semillas:
    dm, dtt = carga(f"{pm}_{s}.json.gz"), carga(f"{pt}_{s}.json.gz")
    gr = defaultdict(list)
    for em, et in zip(dm["episodios"], dtt["episodios"]):
        g = {(True, True): "ambos", (True, False): "solo_M", (False, True): "solo_T", (False, False): "ninguno"}[(em["exito"], et["exito"])]
        gr[g].append((mide(em), mide(et))); gr["TODOS"].append(gr[g][-1])
    print(f"semilla {s}: grupo n | ver: pasos con frontera, manipulando con frontera | pasos sin frontera, manipulando sin frontera | pasos «?», manip. «?»")
    for g in ("solo_T", "solo_M", "ambos", "ninguno", "TODOS"):
        v = gr[g]; n = max(1, len(v))
        for i, ver in ((0, "M"), (1, "T")):
            f = lambda k: sum(p[i][k] for p in v) / n
            print(f"  {g:8s} {len(v):3d} | {ver}: {f('pasos_con'):6.1f} {f('juego_con'):5.1f} | {f('pasos_sin'):6.1f} {f('juego_sin'):5.1f} | {f('pasos_?'):5.1f} {f('juego_?'):4.1f}")
