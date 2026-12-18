"""Fase 2, paso 2, iteración 2: con las trazas de solo lectura (``traza_vista.py``), qué fracción de las W comidas en la
muestra seguiría en el almacén al abrir la respuesta con cada regla de borrado por ausencia (código de la iteración 1,
sin el lector: la conducta de la demora no persigue lo recordado).

- literal: la posición está dentro de la vista (``espacio.percibidas``) en algún latido posterior a comerla y no hay W;
- transicion: la posición sale de la vista y vuelve a entrar vacía;
- llegar: el cuerpo vuelve a quedar al alcance de la posición (distancia 1) tras haberse alejado, y no hay W.
Uso: python supervivencia.py <traza.json.gz>...
"""
import collections
import gzip
import json
import sys

POS = [(i - 4, -(4 - abs(i - 4))) for i in range(9)]


def celda(u):
    _, x, y = u.rsplit("_", 2)
    return int(x), int(y)


tot = collections.Counter()
borr = collections.defaultdict(collections.Counter)
for ruta in sys.argv[1:]:
    d = json.load(gzip.open(ruta, "rt", encoding="utf-8"))
    for v in d["vidas"]:
        por = collections.defaultdict(list)
        for lat in v["latidos"]:
            por[lat["ensayo"]].append(lat)
        for ls in por.values():
            muestra = [x for x in ls if x["fase"] == "muestra"]
            if not muestra:
                continue
            hasta = [x for x in ls if x["fase"] != "respuesta"]
            prev_ceb = []
            comidas = {}   # pos -> índice del latido en que dejó de estar presente (comida)
            for i, x in enumerate(hasta):
                for p in x["cebadas"]:
                    if p not in prev_ceb:
                        comidas[p] = i
                prev_ceb = x["cebadas"]
            for p, i0 in comidas.items():
                k = len(ls[0]["cebadas"]) or len(max((x["cebadas"] for x in ls), key=len))
                tot[k] += 1
                lit = tran = lleg = False
                dentro_antes, lejos = True, False
                for x in hasta[i0 + 1:]:
                    ev = set(x["en_vista"] or [])
                    dentro = p in ev and p not in x["vistas"]
                    lit |= dentro
                    tran |= dentro and not dentro_antes
                    dentro_antes = p in ev
                    c = celda(x["ubicacion"]) if x["ubicacion"] else None
                    cerca = c is not None and abs(c[0] - POS[p][0]) + abs(c[1] - POS[p][1]) <= 1
                    lleg |= cerca and lejos
                    lejos = lejos or not cerca
                for regla, b in (("literal", lit), ("transicion", tran), ("llegar", lleg)):
                    borr[regla][k] += b
for regla, c in borr.items():
    print(regla, {k: f"sobrevive {1 - c[k] / tot[k]:.3f} ({tot[k]})" for k in sorted(tot)},
          f"total sobrevive {1 - sum(c.values()) / sum(tot.values()):.3f}")
