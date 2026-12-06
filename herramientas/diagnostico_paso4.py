"""Diagnóstico del paso 4 (umbrales de necesidad) en MiniGrid: qué pasa con la meta vista y qué hace el organismo mientras
el hambre absoluta (``Soma.hambre``) vale 0.

Ejecuta los mismos episodios que ``evaluar_minigrid.py`` (vida nueva por episodio, arquetipo Equilibrado, manual estricto
salvo ``--sin-manual``, semilla de episodio ``Azar(semilla).derivar(k)``) con un gancho en cada latido que solo lee. No
cambia la conducta. Por episodio:

- ``paso_vista``: primer paso del entorno en que la meta está entre lo percibido en el latido (piezas ``Exterocepcion``);
- ``paso_mapa``: primer paso en que la meta está en el mapa local del cuerpo (sección «cuadricula» de la Memoria);
- ``donde_meta``: si la memoria de lugares llegó a saber dónde está la meta (``Memoria.donde_esta``, la que lee
  ``RecordarComida``);
- ``paso_donde``: primer paso en que la memoria de lugares sabe dónde está la meta; ``recordando``: latidos en que gana
  una acción cuyo motivo es recordar o volver a lo recordado (``RecordarComida`` o ``acercarse_a_clase`` de S3);
- ``latidos_perdida``:latidos con la meta en el mapa y fuera de la vista; ``ganadores_perdida``: quién ganó el Tribunal en
  ellos;
- ganadores por tramo del episodio: hambre absoluta 0 (< 30 % del plazo), de 30 % a 54,5 % y desde 54,5 % (hambre ≥ 0,35);
- ``recordar_posible``: latidos en que ``RecordarComida`` tendría ruta si no hubiera umbral de hambre (dónde está la meta
  en la memoria de lugares, ruta del hipocampo y la puerta a la vista), calculado sin tocar la memoria.

    python herramientas/diagnostico_paso4.py --entorno MiniGrid-FourRooms-v0 --episodios 50 --semilla 31 --plazo-logico 40 --salida d31.json
    python herramientas/diagnostico_paso4.py --resumir d31.json d32.json

Las semillas, una tras otra (la guillotina depende de la carga de la máquina sin ``--plazo-logico``).
"""

import argparse
import os
import sys
from collections import Counter
from typing import Any, Dict, List, Optional

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

TRAMOS = ((0.0, 0.30, "hambre 0 (<30 %)"), (0.30, 0.545, "30-54,5 %"), (0.545, 1.01, ">=54,5 %"))


def _tramo(frac: float) -> str:
    return next(n for a, b, n in TRAMOS if a <= frac < b)


def ejecutar(args: argparse.Namespace) -> int:
    import evaluar_minigrid as ev
    from ida.core.latido import Organismo
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno=args.entorno)
    base = Azar(args.semilla)
    filas: List[Dict[str, Any]] = []
    try:
        for k in range(args.episodios):
            azar_k = base.derivar(k + 1)
            m.reiniciar(azar_k.semilla)
            memoria = Memoria(m.perfil.memoria)
            if not args.sin_manual:
                memoria.aplicar_manual(m.manual())
            org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **ev.EQUILIBRADO), memoria, azar_k,
                            con_experiencia=True)
            org.ops_por_ms = args.plazo_logico
            maximo = int(m.diagnostico()["max_pasos"])
            e: Dict[str, Any] = {"paso_vista": None, "paso_mapa": None, "donde_meta": False, "paso_donde": None, "recordando": 0, "junto_meta": 0,
                                 "latidos_perdida": 0,
                                 "ganadores_perdida": Counter(), "ganadores_tramo": {n: Counter() for _, _, n in TRAMOS},
                                 "recordar_posible": 0, "hambre_al_perder": None, "impulso_tramo": {n: [] for _, _, n in TRAMOS}}

            def anotar(o: Any, onda: Any, e: Dict[str, Any] = e, maximo: int = maximo) -> None:
                paso = int(m._base.step_count)
                frac = paso / maximo
                vista = any(p.carga.get("clase") == "meta" for p in onda.ev("Exterocepcion").values())
                if any(p.carga.get("clase") == "meta" and p.rasgo("proximidad") >= 0.9 for p in onda.ev("Exterocepcion").values()):
                    e["junto_meta"] += 1
                mapa = o.memoria.seccion("cuadricula") if o.memoria.tiene_seccion("cuadricula") else None
                en_mapa = mapa is not None and "meta" in set(mapa.casillas.values())
                if vista and e["paso_vista"] is None:
                    e["paso_vista"] = paso
                if en_mapa and e["paso_mapa"] is None:
                    e["paso_mapa"] = paso
                donde = o.memoria.donde_esta("meta")
                e["donde_meta"] = e["donde_meta"] or donde is not None
                if donde is not None and e["paso_donde"] is None:
                    e["paso_donde"] = paso
                accion = onda.ef("Accion").get("Accion")
                origen = ev._origen(onda, accion) if accion is not None else "sin acción"
                motivo = str(accion.carga.get("motivo", "")) if accion is not None else ""
                if "recordar" in motivo or "recordado" in motivo:
                    e["recordando"] += 1
                e["ganadores_tramo"][_tramo(frac)][origen] += 1
                imp = onda.ef("Impulso").get("hambre")
                if imp is not None:
                    e["impulso_tramo"][_tramo(frac)].append(float(imp.carga.get("intensidad", 0.0)))
                if en_mapa and not vista:
                    if e["hambre_al_perder"] is None:
                        e["hambre_al_perder"] = round(o.soma.hambre(), 3)
                    e["latidos_perdida"] += 1
                    e["ganadores_perdida"][origen] += 1
                yo = onda.ev("Propiocepcion").get("yo")
                aqui = str(yo.carga.get("ubicacion") or "") if yo is not None else ""
                if donde and aqui and donde != aqui and o.memoria.ruta(aqui, donde):
                    e["recordar_posible"] += 1

            org.vivir(ev.LATIDOS_POR_PASO * maximo, al_latir=anotar)
            diag = m.diagnostico()
            imp = {n: (round(sum(v) / len(v), 3) if v else None) for n, v in e["impulso_tramo"].items()}
            filas.append({"episodio": k + 1, "semilla": azar_k.semilla, "exito": bool(diag["exito"]),
                          "causa_fin": diag["causa_fin"] or "latidos agotados", "pasos": diag["pasos"], "max_pasos": maximo,
                          "latidos_cortados": int(org.contadores["guillotinas"]),
                          "paso_vista": e["paso_vista"], "paso_mapa": e["paso_mapa"], "donde_meta": e["donde_meta"],
                          "paso_donde": e["paso_donde"], "recordando": e["recordando"], "junto_meta": e["junto_meta"],
                          "latidos_perdida": e["latidos_perdida"], "hambre_al_perder": e["hambre_al_perder"],
                          "ganadores_perdida": dict(e["ganadores_perdida"].most_common(6)),
                          "ganadores_tramo": {n: dict(c.most_common(6)) for n, c in e["ganadores_tramo"].items()},
                          "impulso_hambre_medio": imp, "recordar_posible": e["recordar_posible"],
                          "casillas_visitadas": diag["casillas_visitadas"]})
            f = filas[-1]
            if not args.quiet:
                print(f"ep {k + 1:3d}: {f['causa_fin']:16s} pasos {f['pasos']:3d} vista {f['paso_vista']} mapa {f['paso_mapa']}"
                      f" perdida {f['latidos_perdida']} donde {f['donde_meta']}")
    finally:
        m.cerrar()
    real = escribir_episodios(args.salida, {"entorno": args.entorno, "semilla": args.semilla, "manual": not args.sin_manual,
                                            "plazo_logico": args.plazo_logico, "episodios": filas}, ensure_ascii=False, indent=1)
    print(f"Guardado en {real}")
    return 0


def resumir(rutas: List[str]) -> int:
    for ruta in rutas:
        d = leer_json(ruta)
        eps = d["episodios"]
        fallos = [f for f in eps if not f["exito"]]
        print(f"\n## {d['entorno']} · semilla {d['semilla']} · manual {d['manual']}: {len(eps) - len(fallos)}/{len(eps)} éxitos,"
              f" latidos cortados {sum(f['latidos_cortados'] for f in eps)}")
        print(f"causas de los fallos: {dict(Counter(f['causa_fin'] for f in fallos))}")
        for nombre, grupo in (("fallos", fallos), ("éxitos", [f for f in eps if f["exito"]])):
            n = len(grupo) or 1
            vista = [f for f in grupo if f["paso_vista"] is not None]
            antes = [f for f in vista if f["paso_vista"] < 0.545 * f["max_pasos"]]
            print(f"- {nombre} ({len(grupo)}): ven la meta {len(vista)}; antes del 54,5 % {len(antes)};"
                  f" la pierden de vista con ella en el mapa {sum(1 for f in grupo if f['latidos_perdida'] > 0)};"
                  f" memoria de lugares sabe dónde está {sum(1 for f in grupo if f['donde_meta'])};"
                  f" RecordarComida tendría ruta (sin umbral) en {sum(1 for f in grupo if f['recordar_posible'] > 0)};"
                  f" casillas visitadas media {sum(f['casillas_visitadas'] for f in grupo) / n:.1f};"
                  f" con la meta al lado alguna vez {sum(1 for f in grupo if f.get('junto_meta', 0) > 0)}")
        perdida: Counter = Counter()
        for f in fallos:
            perdida.update(f["ganadores_perdida"])
        print(f"- ganadores con la meta en el mapa y fuera de la vista (fallos): {dict(perdida.most_common(8))}")
        for _, _, tramo in TRAMOS:
            c: Counter = Counter()
            for f in fallos:
                c.update(f["ganadores_tramo"][tramo])
            total = sum(c.values()) or 1
            imp = [f["impulso_hambre_medio"][tramo] for f in fallos if f["impulso_hambre_medio"][tramo] is not None]
            print(f"- tramo {tramo} (fallos, {sum(c.values())} latidos, impulso de hambre medio "
                  f"{(sum(imp) / len(imp)) if imp else 0:.3f}): "
                  + ", ".join(f"{k} {100 * v / total:.0f} %" for k, v in c.most_common(6)))
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--entorno", default="MiniGrid-FourRooms-v0")
    p.add_argument("--episodios", type=int, default=50)
    p.add_argument("--semilla", type=int, default=31)
    p.add_argument("--sin-manual", action="store_true")
    p.add_argument("--plazo-logico", type=float, default=40.0)
    p.add_argument("--salida", default=None)
    p.add_argument("--quiet", action="store_true")
    p.add_argument("--resumir", nargs="+", default=None)
    args = p.parse_args(argv)
    if args.resumir:
        return resumir(args.resumir)
    if args.semilla not in (31, 32):
        p.error("el diagnóstico del paso 4 solo usa las semillas de desarrollo 31 y 32")
    if not args.salida:
        p.error("falta --salida")
    return ejecutar(args)


if __name__ == "__main__":
    raise SystemExit(main())
