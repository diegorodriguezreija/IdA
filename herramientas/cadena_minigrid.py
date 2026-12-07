"""La cadena de la llave en MiniGrid sin manual (M6b, iteración en desarrollo; solo lee, no cambia la conducta).

Por episodio de las tareas del nivel 2 (G3), sin manual: si coge la llave, si USA una puerta cerrada con llave llevando la
llave (la Acción ejecutada es USAR sobre ``puerta_con_llave`` y lleva una llave), si esa puerta queda abierta y si llega
a la meta. Cuenta también las pruebas del balbuceo ejecutadas (motivo «metas: probar a …»), por (verbo, clase).

    python herramientas/cadena_minigrid.py ejecutar --raiz <código> --semilla 31 --salida cadena_31.json
    python herramientas/cadena_minigrid.py resumir cadena_31.json cadena_32.json

Solo con las semillas de desarrollo 31 y 32.
"""

import argparse
import os
import sys
from collections import Counter
from typing import Any, Dict, List, Optional, cast
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402



def ejecutar(raiz: str, semilla: int, episodios: int, salida: str, entornos: Optional[List[str]]) -> None:
    raiz = os.path.abspath(raiz)
    sys.path[:0] = [raiz, os.path.join(raiz, "herramientas")]
    import evaluar_minigrid as ev
    from ida.core.latido import Organismo

    vidas: List[Dict[str, Any]] = []          # una por episodio, en orden
    vivir = Organismo.vivir

    def vivir_con_gancho(org: Any, n: int, al_latir: Any = None) -> int:
        actual: Dict[str, Any] = {"usar_puerta_con_llave": 0, "pruebas": Counter()}
        vidas.append(actual)

        def gancho(o: Any, onda: Any) -> None:
            if al_latir is not None:
                al_latir(o, onda)
            a = onda.ef("Accion").get("Accion")
            if a is None:
                return
            verbo = str(getattr(a.carga.get("verbo"), "value", a.carga.get("verbo")))
            clase = str(a.carga.get("clase", ""))
            if str(a.carga.get("motivo", "")).startswith("metas: probar a "):
                actual["pruebas"][f"{verbo} {clase}"] += 1
            llevado = o.mundo._base.carrying         # diagnóstico: lo que lleva de verdad (el organismo no lo lee)
            if verbo == "USAR" and clase == "puerta_con_llave" and llevado is not None and llevado.type == "key":
                actual["usar_puerta_con_llave"] += 1
        vividos = cast(int, vivir(org, n, al_latir=gancho))
        actual["puerta_abierta"] = org.mundo.diagnostico().get("con_llave_abierta") is not None
        return vividos

    Organismo.vivir = vivir_con_gancho   # type: ignore[method-assign]
    resultados = []
    for entorno in entornos or list(ev.NIVELES[2]):
        vidas.clear()
        res = ev.evaluar_entorno(entorno, episodios, semilla, sin_manual=True, plazo_logico=40.0, constantes=False, quiet=True)
        assert len(vidas) == len(res["por_episodio"])
        resultados.append({"entorno": entorno, "exitos": res["exitos"], "episodios": res["episodios"],
                           "latidos_cortados": res["latidos_cortados"], "filas": [
                               {"llave": f.get("primera_llave") is not None, "puerta_abierta": v["puerta_abierta"],
                                "meta": bool(f["exito"]), "usar_puerta_con_llave": v["usar_puerta_con_llave"],
                                "pruebas": dict(v["pruebas"])} for f, v in zip(res["por_episodio"], vidas, strict=True)]})
        print(f"{entorno}: {res['exitos']}/{res['episodios']} éxitos", flush=True)
    escribir_episodios(salida, {"herramienta": "cadena_minigrid.py", "raiz": raiz, "semilla": semilla, "episodios": episodios,
                                "entornos": resultados}, ensure_ascii=False, indent=1)


def resumir(rutas: List[str]) -> int:
    ds = []
    for r in rutas:
        ds.append(leer_json(r))
    print("| Tarea | Semilla | Coge la llave | USAR puerta con la llave | Puerta abierta | Meta | Pruebas del balbuceo "
          "(por episodio) | Las 3 más frecuentes |")
    print("|---|---|---|---|---|---|---|---|")
    for d in ds:
        for e in d["entornos"]:
            filas = e["filas"]
            pr: Counter = Counter()
            for f in filas:
                pr.update(f["pruebas"])
            usar = sum(1 for f in filas if f["usar_puerta_con_llave"])
            print(f"| {e['entorno'].replace('MiniGrid-', '').replace('-v0', '')} | {d['semilla']} | "
                  f"{sum(f['llave'] for f in filas)} | {usar} | {sum(f['puerta_abierta'] for f in filas)} | "
                  f"{sum(f['meta'] for f in filas)} | {sum(pr.values()) / max(1, len(filas)):.1f} | "
                  + ", ".join(f"{k} {v}" for k, v in pr.most_common(3)) + " |")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--raiz", required=True)
    e.add_argument("--semilla", type=int, required=True)
    e.add_argument("--episodios", type=int, default=50)
    e.add_argument("--entorno", action="append")
    e.add_argument("--salida", required=True)
    r = sub.add_parser("resumir")
    r.add_argument("rutas", nargs="+")
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        if args.semilla not in (31, 32):
            p.error("solo las semillas de desarrollo 31 y 32")
        ejecutar(args.raiz, args.semilla, args.episodios, args.salida, args.entorno)
        return 0
    return resumir(args.rutas)


if __name__ == "__main__":
    raise SystemExit(main())
