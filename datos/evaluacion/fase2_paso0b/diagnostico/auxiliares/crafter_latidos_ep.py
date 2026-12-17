"""Diagnóstico del paso 0b (parte 3a y 3b): aproximación a lo visible en Crafter con IdA de main (individuo recién
nacido, Equilibrado, manual estricto, sin herencia, plazo lógico 40). Solo lectura: no consume el azar.

Por episodio y material objetivo (agua, árbol): cada vez que entra en la vista tras no estarlo, un tramo; los pasos del
entorno hasta tenerlo delante (``facing``), la cota inferior en ese instante (búsqueda en anchura por hierba, arena y
camino hasta una casilla vecina de alguno a la vista, + 1 para encararlo), los vaivenes de posición (A, B, A, B) y los
motivos de las acciones del tramo. El tramo acaba al tenerlo delante, al salir de la vista o a los 200 pasos.

3b: tras el primer «beber» o «comer» con efecto, intervalos de latidos «sin candidatos» con agua o vaca a la vista.

Uso: traza_crafter.py SEMILLA EPISODIOS PASOS SALIDA.json.gz
"""

import collections
import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join("F:/code/tmp/fase2_paso0b/wt_diag"))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos import cargar  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from laboratorio import EQUILIBRADO  # noqa: E402

PISABLE = {"grass", "sand", "path"}
OBJETIVOS = ("water", "tree")


def cota(vista, pos, objetivo):
    metas = {p for p, mat in vista.items() if mat == objetivo}
    if not metas:
        return None
    vecinas = {(x + dx, y + dy) for x, y in metas for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))}
    cola = collections.deque([(tuple(pos), 0)])
    visto = {tuple(pos)}
    while cola:
        p, n = cola.popleft()
        if p in vecinas:
            return n + 1
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            q = (p[0] + dx, p[1] + dy)
            if q not in visto and vista.get(q) in PISABLE:
                visto.add(q)
                cola.append((q, n + 1))
    return None


def main():
    semilla, episodios, pasos, salida = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    clase = cargar("crafter")
    m = clase(vista="oficial", longitud=pasos, manual="estricto")
    azar = Azar(semilla)
    out = []
    try:
        for g in range(episodios):
            azar_g = azar.derivar(g + 1)
            memoria = Memoria(m.perfil.memoria)
            memoria.aplicar_manual(m.manual())
            m.reiniciar(azar_g.semilla, longitud=pasos)
            org = Organismo(m, crear_sistemas(), Arquetipo(linaje="Crafter", **EQUILIBRADO), memoria, azar_g,
                            con_experiencia=True)
            org.ops_por_ms = 40.0
            lat = []

            def al_latir(o, onda, lat=lat):
                p = m.jugador
                pos = tuple(int(c) for c in m._real())
                vista = m._vista_local()
                w = m.env._world
                delante = (pos[0] + int(p.facing[0]), pos[1] + int(p.facing[1]))
                mat_delante = w[delante][0] if 0 <= delante[0] < w.area[0] and 0 <= delante[1] < w.area[1] else None
                a = onda.ef("Accion").get("Accion")
                vacas = sum(1 for ob in w.objects if type(ob).__name__ == "Cow"
                            and abs(ob.pos[0] - pos[0]) <= 4 and abs(ob.pos[1] - pos[1]) <= 3)
                lat.append({"t": int(m.t), "pos": list(pos), "delante": mat_delante,
                            "ve": {obj: any(mat == obj for mat in vista.values()) for obj in OBJETIVOS},
                            "cota": {obj: cota(vista, pos, obj) for obj in OBJETIVOS}, "vacas": vacas,
                            "motivo": (a.carga.get("motivo") or "") if a is not None else "",
                            "verbo": str(getattr(a.carga.get("verbo"), "value", "")) if a is not None else "",
                            "objetivo": str(a.carga.get("objetivo", "")) if a is not None else "",
                            "inv": {k: int(v) for k, v in p.inventory.items() if k in ("drink", "food")}})

            org.vivir(pasos, al_latir=al_latir)
            json.dump(lat, open("F:/code/tmp/fase2_paso0b/diag/cr_31_ep1_lat.json", "w"))
            break
            tramos = []
            for obj in OBJETIVOS:
                i = 0
                while i < len(lat):
                    if not lat[i]["ve"][obj] or (i > 0 and lat[i - 1]["ve"][obj]) or lat[i]["cota"][obj] is None:
                        i += 1
                        continue
                    j, llega = i, None
                    while j < len(lat) and lat[j]["ve"][obj] and lat[j]["t"] - lat[i]["t"] <= 200:
                        if lat[j]["delante"] == obj:
                            llega = j
                            break
                        j += 1
                    fin = llega if llega is not None else min(j, len(lat) - 1)
                    pos = [tuple(x["pos"]) for x in lat[i:fin + 1]]
                    mov = [p for k, p in enumerate(pos) if k == 0 or p != pos[k - 1]]
                    vaiven = sum(1 for k in range(2, len(mov)) if mov[k] == mov[k - 2])
                    tramos.append({"objetivo": obj, "latido": i, "pasos": (lat[llega]["t"] - lat[i]["t"]) if llega is not None else None,
                                   "cota": lat[i]["cota"][obj], "vaivenes": vaiven, "llega": llega is not None,
                                   "motivos": dict(collections.Counter(x["motivo"].split(" (")[0] for x in lat[i:fin + 1]).most_common(4))})
                    i = fin + 1
            # 3b: tras la primera subida de drink o food, latidos «sin candidatos» con agua o vaca a la vista
            primera = {}
            for k in range(1, len(lat)):
                for nec in ("drink", "food"):
                    if nec not in primera and lat[k]["inv"].get(nec, 0) > lat[k - 1]["inv"].get(nec, 0):
                        primera[nec] = k
            sin_cand = {}
            for nec, k0 in primera.items():
                ver = (lambda x: x["ve"]["water"]) if nec == "drink" else (lambda x: x["vacas"] > 0)
                sub = [x for x in lat[k0:k0 + 300] if ver(x)]
                sin_cand[nec] = {"latido_primera": k0, "latidos_con_objeto_a_la_vista": len(sub),
                                 "sin_candidatos": sum(1 for x in sub if x["motivo"] == "sin candidatos")}
            out.append({"episodio": g + 1, "pasos": int(m.t), "latidos_cortados": int(org.contadores["guillotinas"]),
                        "tramos": tramos, "sin_candidatos_tras_primera": sin_cand,
                        "sin_candidatos_vida": sum(1 for x in lat if x["motivo"] == "sin candidatos"), "latidos": len(lat)})
            print(f"crafter {semilla} ep {g + 1}: pasos {m.t} tramos "
                  f"{[(t['objetivo'][0], t['pasos'], t['cota'], t['vaivenes']) for t in tramos][:12]} 3b {sin_cand} "
                  f"cortados {org.contadores['guillotinas']}", flush=True)
    finally:
        cerrar = getattr(m, "cerrar", None)
        if cerrar:
            cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"semilla": semilla, "episodios": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
