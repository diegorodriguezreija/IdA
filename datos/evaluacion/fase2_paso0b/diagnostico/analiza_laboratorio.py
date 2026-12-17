"""Diagnóstico del paso 0b (parte 2, H2): resumen de las trazas del laboratorio (``traza_laboratorio.py``).

1. Identidad con ``encaje/piloto`` (recogidas, anulado, duración de la muestra).
2. Por recogida de los previos, por posición: si la W cebada estaba a la vista y al alcance al decidir (primer latido);
   la estrategia y el motivo que ganan los latidos; las primitivas; los giros y tramos de la ruta seguida; la ruta mínima
   (búsqueda en anchura sobre (casilla, rumbo) por el interior, con izquierda, derecha y avanzar, hasta estar al lado
   de la W mirándola, más el toggle) y lo que sobra.

Uso: analiza_laboratorio.py CARPETA_TRAZAS SALIDA.json
"""

import collections
import glob
import gzip
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(AQUI, "..", "..", "..", "..")))
from ida.mundos.minigrid.laboratorio.respuesta_demorada import geometria  # noqa: E402

PILOTO = os.path.join(AQUI, "..", "encaje", "piloto")
DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))     # MiniGrid: 0 este, 1 sur, 2 oeste, 3 norte


def leer(r):
    with gzip.open(r, "rt", encoding="utf-8") as f:
        return json.load(f)


def pos_de_id(i):
    """(x, y) de un id «clase_x_y» (marco de la odometría)."""
    _, x, y = i.rsplit("_", 2)
    return int(x), int(y)


def oscilaciones(lats):
    """Latidos en que solo se gira y el giro deshace el del latido anterior en la misma casilla (izquierda tras derecha
    o derecha tras izquierda): el vaivén entre dos lugares empatados."""
    n = 0
    for a, b in zip(lats, lats[1:]):
        if a["pos"] == b["pos"] and len(a["primitivas"]) == 1 and len(b["primitivas"]) == 1 and \
                {a["primitivas"][0], b["primitivas"][0]} == {"left", "right"}:
            n += 1
    return n


def ruta_minima(inicio, rumbo, w, interior):
    """(pasos, giros) mínimos hasta estar al lado de ``w`` mirándola, + 1 toggle."""
    cola = collections.deque([(tuple(inicio), rumbo, 0, 0)])
    visto = {(tuple(inicio), rumbo): 0}
    mejor = None
    while cola:
        pos, d, n, g = cola.popleft()
        delante = (pos[0] + DIRS[d][0], pos[1] + DIRS[d][1])
        if delante == tuple(w):
            if mejor is None or (n, g) < mejor:
                mejor = (n, g)
            continue
        for nd, npos, ng in (((d + 1) % 4, pos, g + 1), ((d - 1) % 4, pos, g + 1), (d, delante, g)):
            if npos != pos and npos not in interior:
                continue
            clave = (npos, nd)
            if clave not in visto or visto[clave] > n + 1:
                visto[clave] = n + 1
                cola.append((npos, nd, n + 1, ng))
    return (mejor[0] + 1, mejor[1]) if mejor else (None, None)


def tramos_y_giros(lats):
    """Giros (primitivas left/right ejecutadas) y tramos (series de avances en un mismo rumbo con éxito) de la ruta."""
    giros = sum(p in ("left", "right") for la in lats for p in la["primitivas"])
    pos = [tuple(la["pos"]) for la in lats]
    rumbos = []
    for a, b in zip(pos, pos[1:]):
        if a != b:
            rumbos.append((b[0] - a[0], b[1] - a[1]))
    tramos = sum(1 for i, r in enumerate(rumbos) if i == 0 or r != rumbos[i - 1])
    casillas = len(set(pos))
    return giros, tramos, casillas, len(rumbos)


def main():
    carpeta, salida = sys.argv[1], sys.argv[2]
    inicio, rumbo, posiciones, interior, _ = geometria(False)
    minimas = {i: ruta_minima(inicio, rumbo, w, interior) for i, w in enumerate(posiciones)}
    res = {"identidad": {}, "ruta_minima_por_posicion": {i: {"pasos": a, "giros": b} for i, (a, b) in minimas.items()},
           "posiciones": {i: list(w) for i, w in enumerate(posiciones)}, "inicio": list(inicio), "por_nivel": {}}
    for r in sorted(glob.glob(os.path.join(carpeta, "lab_*_*.json.gz"))):
        tr = leer(r)
        nivel = str(int(tr["nivel"]))
        pil = leer(os.path.join(PILOTO, f"piloto_minigrid_{nivel}_{tr['semilla']}.json.gz"))
        ig = sum([(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vt["ensayos"]]
                 == [(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vp["ensayos"]]
                 for vt, vp in zip(tr["vidas"], pil["vidas_filas"], strict=True))
        res["identidad"][os.path.basename(r)] = [ig, len(tr["vidas"])]
        filas = res["por_nivel"].setdefault(nivel, [])
        for v in tr["vidas"]:
            por = collections.defaultdict(list)
            for la in v["latidos"]:
                por[la["ensayo"]].append(la)
            for e in v["ensayos"]:
                if not e["previo"]:
                    continue
                ls = por.get(e["ensayo"], [])
                if not ls:
                    continue
                ceb = e["cebadas"][0]
                wpos = posiciones[ceb]
                # el marco de la odometría: real − odo en el primer latido
                off = (ls[0]["pos"][0] - ls[0]["odo"][0], ls[0]["pos"][1] - ls[0]["odo"][1])
                l0 = ls[0]
                def real(i, off=off):
                    q = pos_de_id(i)
                    return q[0] + off[0], q[1] + off[1]
                # al decidir: el primer latido de la muestra con la W cebada ya en la observación
                l0 = next((la for la in ls if any(real(x[0]) == tuple(wpos) for x in la["W_vista"])), ls[0])
                vista0 = [x for x in l0["W_vista"] if real(x[0]) == tuple(wpos)]
                muestra = [la for la in ls if la["fase"] == "muestra" or la is ls[0]]
                # latidos de la muestra hasta la recogida (incluido el de la recogida: el primero que ya no es muestra)
                hasta = []
                for la in ls:
                    hasta.append(la)
                    if la["fase"] != "muestra":
                        break
                giros, tramos, casillas, avances = tramos_y_giros(hasta)
                vista_lat = sum(1 for la in hasta if any(real(x[0]) == tuple(wpos) for x in la["W_vista"]))
                motivos = collections.Counter((la["ganadora"], (la["motivo"] or "").split(" (")[0]) for la in hasta)
                filas.append({
                    "semilla": tr["semilla"], "vida": v["vida"], "ensayo": e["ensayo"], "pos": ceb,
                    "linea_recta": ceb in (0, 4, 8), "anulado": e["anulado"],
                    "latencia": e["recogidas"][0]["latencia"] + 1 if e["recogidas"] else None,
                    "a_la_vista_al_decidir": bool(vista0), "nutritivo_W_l0": vista0[0][3] if vista0 else None,
                    "latidos": len(hasta), "latidos_W_a_la_vista": vista_lat,
                    "conf_l0": l0["conf"], "valor_l0": l0["valor"],
                    "ganadoras": dict(collections.Counter(la["ganadora"] for la in hasta)),
                    "motivos": {f"{a}: {b}": n for (a, b), n in motivos.most_common()},
                    "primitivas": dict(collections.Counter(p for la in hasta for p in la["primitivas"])),
                    "oscilaciones": oscilaciones(hasta), "giros": giros, "tramos": tramos, "avances": avances, "casillas_distintas": casillas,
                    "minimo_pasos": minimas[ceb][0], "minimo_giros": minimas[ceb][1],
                    "recorrido": [[la["pos"][0], la["pos"][1], la["dir"], la["ganadora"], (la["motivo"] or ""),
                                   "".join(p[0] for p in la["primitivas"])] for la in hasta],
                })
    resumen = {}
    for nivel, filas in res["por_nivel"].items():
        por_pos = {}
        for i in range(9):
            sub = [f for f in filas if f["pos"] == i and not f["anulado"]]
            if not sub:
                continue
            med = sorted(f["latencia"] for f in sub)[len(sub) // 2]
            mot = sum((collections.Counter(f["motivos"]) for f in sub), collections.Counter())
            tot = sum(mot.values())
            por_pos[i] = {
                "n": len(sub), "anulados": sum(1 for f in filas if f["pos"] == i and f["anulado"]),
                "latencia_mediana": med, "minimo": sub[0]["minimo_pasos"], "minimo_giros": sub[0]["minimo_giros"],
                "a_la_vista_al_decidir": sum(f["a_la_vista_al_decidir"] for f in sub),
                "nutritivo_W_l0>0": sum(1 for f in sub if (f["nutritivo_W_l0"] or 0) > 0),
                "oscilaciones_mediana": sorted(f["oscilaciones"] for f in sub)[len(sub) // 2],
                "latidos_W_a_la_vista_fraccion": round(sum(f["latidos_W_a_la_vista"] for f in sub) / sum(f["latidos"] for f in sub), 3),
                "giros_mediana": sorted(f["giros"] for f in sub)[len(sub) // 2],
                "tramos_mediana": sorted(f["tramos"] for f in sub)[len(sub) // 2],
                "casillas_mediana": sorted(f["casillas_distintas"] for f in sub)[len(sub) // 2],
                "motivos": {k: round(n / tot, 3) for k, n in mot.most_common(6)},
            }
        resumen[nivel] = por_pos
    res["resumen"] = resumen
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res["identidad"]))
    print("mínimos:", json.dumps(res["ruta_minima_por_posicion"]))
    for nivel, pp in resumen.items():
        for i, x in pp.items():
            print(nivel, i, json.dumps(x, ensure_ascii=False))


if __name__ == "__main__":
    main()
