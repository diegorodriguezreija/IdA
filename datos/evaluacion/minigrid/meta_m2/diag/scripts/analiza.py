"""Análisis del diagnóstico de M2: episodios pareados M frente a T (main), por grupo (solo M gana, solo T gana, ...).

Por latido (traza de diag_m2.py):
- juego: la acción es una prueba de manipulación («metas: probar a ...»), del juego (saber) o del balbuceo G3-b;
- busqueda: explorar o seguir_en_movimiento (MOVER);
- plan: la acción es de perseguir_metas al servicio de hambre/progresar (no una prueba);
- abierto: M6c evaluado y sin tarea en marcha (tarea == False) con hambre activa;
- frustrado: agotamiento de perseguir_metas (hambre o progresar) >= 1;
- obj: la clase que pide el siguiente paso de la tarea (llave si no se lleva ni la puerta está abierta; si no, el objeto
  de la misión), y si está localizada (en el mapa del cuerpo).
"""
import gzip
import json
import sys
from collections import Counter, defaultdict

pref_m, pref_t, tarea, objeto_mision = sys.argv[1], sys.argv[2], sys.argv[3], sys.argv[4]
semillas = sys.argv[5].split(",")


def carga(p):
    return json.load(gzip.open(p, "rt", encoding="utf-8"))


def clasifica(r, ep):
    o, mot = r["o"], r["mot"]
    juego = mot.startswith("metas: probar a")
    busq = o in ("explorar · MOVER", "seguir_en_movimiento · MOVER")
    plan = o.startswith("perseguir_metas") and not juego
    lleva = r["inv"].get("llave", 0) >= 1
    abierta = ep.get("primera_llave") is not None and r["t"] >= ep["primera_llave"]
    obj = objeto_mision if (lleva or abierta) else "llave"
    loc = obj in r["loc"]
    frus = any(v >= 1.0 for k, v in r["agot"].items() if k != "saber")
    return juego, busq, plan, obj, loc, frus


def resumen(ep):
    tr = ep["traza"]
    c = Counter()
    primero_frus = None
    for r in tr:
        juego, busq, plan, obj, loc, frus = clasifica(r, ep)
        c["lat"] += 1
        c["juego"] += juego
        c["busq"] += busq
        c["plan"] += plan
        c[f"juego_{'loc' if loc else 'noloc'}"] += juego
        c[f"busq_{'loc' if loc else 'noloc'}"] += busq
        c[f"lat_{'loc' if loc else 'noloc'}"] += 1
        c["abierto"] += r["tarea"] is False
        c["frus"] += frus
        if frus and primero_frus is None:
            primero_frus = (r, obj, loc)
    return c, primero_frus


grupos = defaultdict(list)
for s in semillas:
    dm, dt = carga(f"{pref_m}_{s}.json.gz"), carga(f"{pref_t}_{s}.json.gz")
    assert dm["latidos_cortados"] == 0 and dt["latidos_cortados"] == 0, (s, dm["latidos_cortados"], dt["latidos_cortados"])
    for em, et in zip(dm["episodios"], dt["episodios"]):
        g = {(True, True): "ambos", (True, False): "solo_M", (False, True): "solo_T", (False, False): "ninguno"}[(em["exito"], et["exito"])]
        grupos[(s, g)].append((em, et))

print(f"## {tarea}")
cab = ("sem", "grupo", "n", "ver", "lat/ep", "juego%", "busq%", "plan%", "lat obj no loc%", "juego|noloc%", "juego|loc%",
       "busq|noloc%", "eps con frus", "frus: obj loc", "llave cogida")
print(" | ".join(cab))
for (s, g), pares in sorted(grupos.items()):
    for ver, idx in (("M", 0), ("T", 1)):
        tot = Counter()
        nfrus = nfrus_loc = llave = 0
        for par in pares:
            ep = par[idx]
            c, pf = resumen(ep)
            tot += c
            llave += ep.get("primera_llave") is not None
            if pf is not None:
                nfrus += 1
                nfrus_loc += pf[2]
        n = len(pares)
        L = max(1, tot["lat"])
        def pct(a, b):
            return f"{100 * a / max(1, b):.0f}"
        print(" | ".join(map(str, (s, g, n, ver, f"{tot['lat'] / max(1, n):.0f}", pct(tot['juego'], L), pct(tot['busq'], L),
                                   pct(tot['plan'], L), pct(tot['lat_noloc'], L),
                                   pct(tot['juego_noloc'], tot['lat_noloc']), pct(tot['juego_loc'], tot['lat_loc']),
                                   pct(tot['busq_noloc'], tot['lat_noloc']), nfrus, nfrus_loc, llave))))
