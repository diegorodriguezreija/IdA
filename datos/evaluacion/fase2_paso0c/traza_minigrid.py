"""Copia del trazador del paso 0b (``datos/evaluacion/fase2_paso0b/diagnostico/traza_minigrid.py``, rama
``mundo/respuesta-demorada``, ``382fd1c``) para la puerta N2 del paso 0c. Único cambio: el árbol de IdA que se ejecuta
se elige con la variable de entorno ``IDA_RAIZ`` (por defecto, el de este fichero), para medir ``main`` y la rama con
el mismo trazador.

Diagnóstico del paso 0b (parte 3a): eficiencia de la aproximación a objetivos visibles en las tareas normales de
MiniGrid, con IdA de main (el bucle de ``evaluar_minigrid.evaluar_entorno``: manual, Equilibrado, semillas de
desarrollo). Solo lectura: no consume el azar.

Por episodio y por clase objetivo (meta, llave, puerta, puerta_con_llave, caja, bola): el primer latido en que una cosa
de esa clase está a la vista; desde ahí, los pasos hasta estar delante de ella (o encima, la meta) y la ruta mínima en
ese instante (búsqueda en anchura sobre (casilla, rumbo) en la rejilla real, con las puertas cerradas como obstáculo),
si está fuera del eje (no en la fila ni en la columna del agente), los vaivenes (giro solo, deshecho en el latido
siguiente en la misma casilla) mientras tanto, y si el mapa se cree dinámico (``memoria.seccion("cuadricula").dinamico``).

Uso: traza_minigrid.py ENTORNO SEMILLA EPISODIOS SALIDA.json.gz
"""

import collections
import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.environ.get("IDA_RAIZ") or os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.minigrid import MundoMiniGrid  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from laboratorio import EQUILIBRADO  # noqa: E402

DIRS = ((1, 0), (0, 1), (-1, 0), (0, -1))
CLASES = {"goal": "meta", "key": "llave", "door": "puerta", "box": "caja", "ball": "bola"}


def libre(grid, x, y):
    o = grid.get(x, y)
    return o is None or o.can_overlap()


def ruta_minima(grid, pos, d, obj, encima):
    """Pasos mínimos hasta estar delante de ``obj`` mirándolo (+1, el acto) o encima (la meta)."""
    cola = collections.deque([(tuple(pos), d, 0)])
    visto = {(tuple(pos), d)}
    while cola:
        p, r, n = cola.popleft()
        delante = (p[0] + DIRS[r][0], p[1] + DIRS[r][1])
        if delante == tuple(obj):
            return n + 1
        for nr, np_ in (((r + 1) % 4, p), ((r - 1) % 4, p), (r, delante)):
            if np_ != p and not (0 <= np_[0] < grid.width and 0 <= np_[1] < grid.height and libre(grid, *np_)):
                continue
            if (np_, nr) not in visto:
                visto.add((np_, nr))
                cola.append((np_, nr, n + 1))
    return None


def main():
    entorno, semilla, episodios, salida = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    m = MundoMiniGrid(entorno=entorno)
    base = Azar(semilla)
    out = []
    try:
        for k in range(episodios):
            azar_k = base.derivar(k + 1)
            m.reiniciar(azar_k.semilla)
            memoria = Memoria(m.perfil.memoria)
            memoria.aplicar_manual(m.manual())
            org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **EQUILIBRADO), memoria, azar_k,
                            con_experiencia=True)
            org.ops_por_ms = 40.0
            lat = []
            minimos = {}

            def al_latir(o, onda, lat=lat, minimos=minimos):
                env = m._base
                a = onda.ef("Accion").get("Accion")
                vis = []
                g = env.grid
                for x in range(g.width):
                    for y in range(g.height):
                        ob = g.get(x, y)
                        if ob is not None and ob.type in CLASES and env.in_view(x, y):
                            vis.append([ob.type, x, y, bool(getattr(ob, "is_open", False))])
                for tipo, x, y, _ in vis:      # la ruta mínima con la rejilla de este instante, la primera vez
                    if (tipo, x, y) not in minimos and tipo in ("goal", "key", "door"):
                        mn = ruta_minima(g, env.agent_pos, int(env.agent_dir), (x, y), tipo == "goal")
                        minimos[(tipo, x, y)] = mn      # la meta: el último avance la pisa (el mismo +1)
                sec = o.memoria.seccion("cuadricula") if o.memoria.tiene_seccion("cuadricula") else None
                lat.append({"pos": [int(env.agent_pos[0]), int(env.agent_pos[1])], "dir": int(env.agent_dir),
                            "paso": int(env.step_count), "vis": vis,
                            "primitivas": list(a.carga.get("primitivas") or []) if a is not None else [],
                            "motivo": a.carga.get("motivo") if a is not None else None,
                            "dinamico": bool(getattr(sec, "dinamico", False))})

            # la rejilla al nacer (para la ruta mínima con lo que haya en ese instante se recalcula en el análisis
            # desde las posiciones: aquí se guarda la rejilla en cada cambio de puertas)
            vividos = org.vivir(20 * int(m.diagnostico()["max_pasos"]), al_latir=al_latir)
            d = m.diagnostico()
            # aproximaciones: por clase, desde la primera vez a la vista
            env = m._base
            aprox = []
            vistos = set()
            for i, la in enumerate(lat):
                for tipo, x, y, abierta in la["vis"]:
                    if (tipo, x, y) in vistos or tipo not in ("goal", "key", "door"):
                        continue
                    vistos.add((tipo, x, y))
                    encima = tipo == "goal"
                    llega = None
                    for j in range(i, len(lat)):
                        p, r = lat[j]["pos"], lat[j]["dir"]
                        delante = (p[0] + DIRS[r][0], p[1] + DIRS[r][1])
                        if (encima and tuple(p) == (x, y)) or (not encima and delante == (x, y)):
                            llega = j
                            break
                    vaiven = 0
                    fin = llega if llega is not None else len(lat) - 1
                    for a_, b_ in zip(lat[i:fin], lat[i + 1:fin + 1]):
                        if a_["pos"] == b_["pos"] and len(a_["primitivas"]) == 1 and len(b_["primitivas"]) == 1 and \
                                {a_["primitivas"][0], b_["primitivas"][0]} == {"left", "right"}:
                            vaiven += 1
                    p0 = la["pos"]
                    aprox.append({"clase": CLASES[tipo], "obj": [x, y], "desde": p0, "rumbo": la["dir"],
                                  "fuera_del_eje": p0[0] != x and p0[1] != y, "latido": i,
                                  "pasos": (lat[llega]["paso"] - la["paso"] + (0 if encima else 1)) if llega is not None else None,
                                  "minimo": minimos.get((tipo, x, y)),
                                  "vaivenes": vaiven, "dinamico": la["dinamico"],
                                  "motivos": dict(collections.Counter((lat[t]["motivo"] or "").split(" (")[0]
                                                                     for t in range(i, fin + 1)).most_common(4))})
            out.append({"episodio": k + 1, "latidos": vividos, "latidos_cortados": int(org.contadores["guillotinas"]),
                        "pasos": d["pasos"], "causa_fin": d.get("causa_fin"), "aproximaciones": aprox,
                        "vaivenes_vida": sum(1 for a_, b_ in zip(lat, lat[1:]) if a_["pos"] == b_["pos"]
                                             and len(a_["primitivas"]) == 1 and len(b_["primitivas"]) == 1
                                             and {a_["primitivas"][0], b_["primitivas"][0]} == {"left", "right"}),
                        "dinamico_final": lat[-1]["dinamico"] if lat else None})
            print(f"{entorno} {semilla} ep {k + 1}: pasos {d['pasos']} causa {d.get('causa_fin')} "
                  f"aprox {[(a['clase'], a['fuera_del_eje'], a['pasos'], a['minimo'], a['vaivenes']) for a in aprox]} "
                  f"cortados {org.contadores['guillotinas']}", flush=True)
    finally:
        m.cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"entorno": entorno, "semilla": semilla, "episodios": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
