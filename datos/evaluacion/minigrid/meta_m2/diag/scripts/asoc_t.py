"""Éxito de M según si su juego manipuló algo con frontera alcanzable (y objeto de la tarea sin localizar), y si probó la
puerta cerrada; comparación con T en los mismos episodios."""
import gzip, json, sys
pm, pt, semillas = sys.argv[1], sys.argv[2], sys.argv[3].split(",")
LIM = int(sys.argv[4])
def carga(p): return json.load(gzip.open(p, "rt", encoding="utf-8"))
def rasgos(ep):
    jf = jsf = pcl = 0; prev = 0; lleva_t = ep.get("primera_llave")
    for r in ep["traza"]:
        dt = r["t"] - prev; prev = r["t"]
        if r["t"] > LIM: break
        if not r["mot"].startswith("metas: probar a"): continue
        sinloc = "llave" not in r["loc"] and (lleva_t is None or r["t"] < lleva_t)
        if r["fa"] not in (None, "?"):
            jf += dt
            jsf += dt * sinloc
        if "puerta_con_llave" in r["mot"]: pcl += dt
    return jf, jsf, pcl
for s in semillas:
    dm, dt = carga(f"{pm}_{s}.json.gz"), carga(f"{pt}_{s}.json.gz")
    filas = [(rasgos(em), em["exito"], et["exito"]) for em, et in zip(dm["episodios"], dt["episodios"])]
    print(f"semilla {s}")
    for nombre, cond in (("M manipula con frontera y llave sin localizar (≥ 1 paso)", lambda r: r[1] >= 1),
                         ("   ... ≥ 5 pasos", lambda r: r[1] >= 5),
                         ("M prueba la puerta cerrada (≥ 1 paso)", lambda r: r[2] >= 1)):
        for v in (True, False):
            sub = [f for f in filas if cond(f[0]) == v]
            n = len(sub); m = sum(f[1] for f in sub); t = sum(f[2] for f in sub)
            solo_m = sum(f[1] and not f[2] for f in sub); solo_t = sum(f[2] and not f[1] for f in sub)
            print(f"  {nombre:55s} {'sí' if v else 'no'}: n={n:3d}  éxitos M {m:3d}  T {t:3d}  (solo M {solo_m}, solo T {solo_t}, neto {solo_m - solo_t:+d})")
