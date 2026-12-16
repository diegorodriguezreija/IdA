"""Fase 2, paso 0c, iteración 2 (paso previo): de dónde salen, latido a latido, los vaivenes que quedan. Solo lectura.

Mismo bucle que ``traza_minigrid.py`` (manual, Equilibrado, plazo lógico 40). Envuelve ``Cuadricula.ir_a_la_frontera``
para anotar qué devuelve en cada latido (no consume el azar ni escribe nada). Un vaivén es un latido de solo giro
deshecho en el latido siguiente en la misma casilla (definición de 0b). Para cada uno de sus dos latidos se anota la
estrategia ganadora (``origen.estrategia`` de la ``Accion``), el motivo, el objetivo y si ese objetivo es el paso que
devolvió ``ir_a_la_frontera`` en ese latido (entonces la curiosidad lo tomó de la frontera, sin pasar por
``lugares(ctx)``: ``explorar.py:44-47``). Reparto de cada vaivén:

- ``curiosidad, frontera``: los dos latidos de la curiosidad y al menos uno con el paso de la frontera;
- ``curiosidad, lugares``: los dos de la curiosidad y ninguno de la frontera (lugar más nuevo, por ``lugares``);
- ``misma estrategia, otra``: la misma estrategia en los dos latidos, que no es la curiosidad;
- ``cambio de estrategia``: estrategias ganadoras distintas.

Uso: atribucion_vaivenes.py ARBOL SEMILLA EPISODIOS SALIDA.json [ENTORNO]
"""

import collections
import json
import sys


def main() -> int:
    raiz, semilla, episodios, salida = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    entorno = sys.argv[5] if len(sys.argv) > 5 else "MiniGrid-Dynamic-Obstacles-8x8-v0"
    sys.path.insert(0, raiz)
    sys.path.insert(0, raiz + "/herramientas")
    from ida.core.latido import Organismo
    from ida.cuerpos.cuadricula import Cuadricula
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas
    from laboratorio import EQUILIBRADO

    fronteras: list = []
    original = Cuadricula.ir_a_la_frontera

    def envuelta(self, ctx):  # type: ignore[no-untyped-def]
        r = original(self, ctx)
        fronteras.append(r)
        return r

    Cuadricula.ir_a_la_frontera = envuelta  # type: ignore[method-assign]
    m = MundoMiniGrid(entorno=entorno)
    base = Azar(semilla)
    reparto: collections.Counter = collections.Counter()
    pares: collections.Counter = collections.Counter()
    ejemplos = []
    latidos = cortados = 0
    try:
        for k in range(episodios):
            az = base.derivar(k + 1)
            m.reiniciar(az.semilla)
            mem = Memoria(m.perfil.memoria)
            mem.aplicar_manual(m.manual())
            org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **EQUILIBRADO), mem, az, con_experiencia=True)
            org.ops_por_ms = 40.0
            lat = []

            def al(o, onda, lat=lat):  # type: ignore[no-untyped-def]
                a = onda.ef("Accion").get("Accion")
                env = m._base
                devueltas = [f for f in fronteras if f is not None]
                fronteras.clear()
                c = a.carga if a is not None else {}
                lat.append({"pos": [int(env.agent_pos[0]), int(env.agent_pos[1])],
                            "estrategia": str((c.get("origen") or {}).get("estrategia") or c.get("sistema") or ""),
                            "motivo": str(c.get("motivo") or "").split(" (")[0],
                            "primitivas": list(c.get("primitivas") or []), "objetivo": c.get("objetivo"),
                            "frontera": c.get("objetivo") in devueltas})

            org.vivir(20 * int(m.diagnostico()["max_pasos"]), al_latir=al)
            latidos += len(lat)
            cortados += int(org.contadores["guillotinas"])
            for i, (x, y) in enumerate(zip(lat, lat[1:], strict=False)):
                if not (x["pos"] == y["pos"] and len(x["primitivas"]) == 1 and len(y["primitivas"]) == 1
                        and {x["primitivas"][0], y["primitivas"][0]} == {"left", "right"}):
                    continue
                cur = "explorar" in x["estrategia"] and "explorar" in y["estrategia"]
                if cur:
                    clase = "curiosidad, frontera" if (x["frontera"] or y["frontera"]) else "curiosidad, lugares"
                elif x["estrategia"] == y["estrategia"]:
                    clase = "misma estrategia, otra"
                else:
                    clase = "cambio de estrategia"
                reparto[clase] += 1
                pares[(x["estrategia"], y["estrategia"], x["frontera"], y["frontera"])] += 1
                if len(ejemplos) < 12:
                    ejemplos.append({"episodio": k + 1, "latido": i, "a": x, "b": y, "clase": clase})
    finally:
        m.cerrar()
        Cuadricula.ir_a_la_frontera = original  # type: ignore[method-assign]
    res = {"arbol": raiz, "entorno": entorno, "semilla": semilla, "episodios": episodios, "latidos": latidos,
           "latidos_cortados": cortados, "vaivenes": sum(reparto.values()), "reparto": dict(reparto),
           "pares": [{"estrategias": [a, b], "frontera": [fa, fb], "n": n} for (a, b, fa, fb), n in pares.most_common()],
           "ejemplos": ejemplos}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: res[k] for k in ("semilla", "episodios", "latidos_cortados", "vaivenes", "reparto")}, ensure_ascii=False))
    for p in res["pares"][:10]:
        print(" ", p)
    return 0


if __name__ == "__main__":
    sys.exit(main())
