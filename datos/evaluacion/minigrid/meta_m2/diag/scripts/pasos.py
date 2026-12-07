"""Pasos del entorno gastados en manipular (acción «metas: probar a ...», con su desplazamiento) según si el objeto que pide
la tarea está localizado; paso en que se localiza por primera vez; por grupo pareado y versión."""
import gzip, json, sys
from collections import defaultdict
pm, pt, objm, semillas = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4].split(",")
def carga(p): return json.load(gzip.open(p, "rt", encoding="utf-8"))
def obj(r, ep):
    if objm.startswith("="):
        return objm[1:]
    lleva = r["inv"].get("llave", 0) >= 1
    abierta = ep.get("primera_llave") is not None and r["t"] >= ep["primera_llave"]
    return objm if (lleva or abierta or objm == "llave") else "llave"
def mide(ep):
    d = defaultdict(float); prev = 0; loc_t = None
    for r in ep["traza"]:
        dt = r["t"] - prev; prev = r["t"]
        o = obj(r, ep); loc = o in r["loc"]
        if loc and loc_t is None and (objm.startswith("=") or o == "llave"): loc_t = r["t"]
        juego = r["mot"].startswith("metas: probar a")
        sab = juego and any(p[0] == "saber" and p[4].startswith("metas: probar") for p in r["props"])
        d["pasos"] += dt
        d["juego_noloc" if not loc else "juego_loc"] += dt * juego
        d["saber_noloc" if not loc else "saber_loc"] += dt * sab
        d["noloc"] += dt * (not loc)
    d["loc_t"] = loc_t if loc_t is not None else float("nan")
    d["loc_nunca"] = loc_t is None
    return d
for s in semillas:
    dm, dtt = carga(f"{pm}_{s}.json.gz"), carga(f"{pt}_{s}.json.gz")
    grupos = defaultdict(list)
    for em, et in zip(dm["episodios"], dtt["episodios"]):
        g = {(True, True): "ambos", (True, False): "solo_M", (False, True): "solo_T", (False, False): "ninguno"}[(em["exito"], et["exito"])]
        grupos[g].append((mide(em), mide(et)))
    tot = [x for v in grupos.values() for x in v]
    grupos["TODOS"] = tot
    print(f"semilla {s}: grupo n | versión: pasos/ep, pasos sin localizar/ep, manipulando sin localizar/ep (de ellos juego «saber»), manipulando localizado/ep, eps sin localizar nunca, paso medio en que se localiza")
    for g in ("solo_T", "solo_M", "ambos", "ninguno", "TODOS"):
        v = grupos[g]; n = len(v)
        for i, ver in ((0, "M"), (1, "T")):
            xs = [p[i] for p in v]
            f = lambda k: sum(x[k] for x in xs) / max(1, n)
            lt = [x["loc_t"] for x in xs if not x["loc_nunca"]]
            print(f"  {g:8s} {n:3d} | {ver}: {f('pasos'):6.1f}  {f('noloc'):6.1f}  {f('juego_noloc'):5.1f} ({f('saber_noloc'):5.1f})  {f('juego_loc'):5.1f}  {sum(x['loc_nunca'] for x in xs):3d}  {sum(lt)/max(1,len(lt)):6.1f}")
