"""Medidas de los puzles sin IdA (encargo 102). Dos órdenes, en este orden:

    python -m herramientas.puzles.medir resolver --salida <carpeta>
    python -m herramientas.puzles.medir azar --salida <carpeta>

``resolver``: 200 semillas de mapa por entorno; pasos mínimos, repetición del plan en ``MundoMiniGrid`` (contrato 2) y
qué interacciones hacen falta; da el límite de pasos (10 × la mediana, redondeado a entero) que se copia a
``entornos.LIMITES``. ``azar``: 200 vidas por entorno, en los mismos mapas, con una política uniforme sobre las 7
acciones de MiniGrid (la misma regla que ``evaluar_minigrid.py --azar``), con el límite ya fijado.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import random
import statistics
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

from herramientas.puzles import IDS
from herramientas.puzles.entornos import LIMITES
from herramientas.puzles.resolvedor import resolver
from ida.mundos.minigrid import MundoMiniGrid

SEMILLAS = range(102_000, 102_200)
TROZO = 25
# Por entorno: interacciones que, al quitarlas de una en una, dejan el puzle sin solución, y las que se pueden quitar
# todas a la vez sin que deje de tenerla. ``{puerta}`` es el color de la primera puerta que se abre en el plan.
NECESARIAS: Dict[str, Tuple[str, ...]] = {
    "IdA-Puzle-DosLlaves-v0": ("coger:key:{puerta}", "usar:door"),
    "IdA-Puzle-DosPuertas-v0": ("coger:key:{puerta}", "coger:key:{segunda}", "usar:door:{puerta}", "usar:door:{segunda}"),
    "IdA-Puzle-PasoTapado-v0": ("coger:ball", "coger:key", "usar:door"),
    "IdA-Puzle-MetaALaVista-v0": ("coger:key", "usar:door"),
    "IdA-Puzle-LlaveInutil-v0": (),
    "IdA-Puzle-EscuelaPuerta-v0": ("coger:key", "usar:door"),
    "IdA-Puzle-EscuelaCaja-v0": ("usar:box",),
    "IdA-Puzle-Examen-v0": ("usar:box", "coger:key", "usar:door"),
}
SOBRAN: Dict[str, Tuple[str, ...]] = {
    "IdA-Puzle-DosLlaves-v0": ("coger:key:{otra}",),
    "IdA-Puzle-LlaveInutil-v0": ("coger", "usar"),
    "IdA-Puzle-EscuelaCaja-v0": ("coger",),
}


def colores(env: Any) -> Dict[str, str]:
    """Los colores de las puertas, en el orden en que se cruzan, y el de la llave que no es de ninguna."""
    base = env.unwrapped
    cosas = [(x, base.grid.get(x, y)) for x in range(base.width) for y in range(base.height) if base.grid.get(x, y)]
    cosas.sort(key=lambda c: abs(c[0] - int(base.agent_pos[0])))
    puertas = [o.color for _, o in cosas if o.type == "door"]
    otras = [o.color for _, o in cosas if o.type == "key" and o.color not in puertas]
    return {"puerta": puertas[0] if puertas else "", "segunda": puertas[1] if len(puertas) > 1 else "",
            "otra": otras[0] if otras else ""}


def meta_a_la_vista(env: Any) -> bool:
    """Si la meta está en la primera imagen que recibe el agente."""
    from minigrid.core.constants import OBJECT_TO_IDX
    return bool((env.unwrapped.gen_obs()["image"][:, :, 0] == OBJECT_TO_IDX["goal"]).any())


def resolver_semilla(mundo: MundoMiniGrid, entorno: str, semilla: int) -> Dict[str, Any]:
    mundo.reiniciar(semilla)
    plan = resolver(mundo.env)
    c = colores(mundo.env)
    fila: Dict[str, Any] = {"semilla": semilla, "pasos": len(plan) if plan else None, "a_la_vista": meta_a_la_vista(mundo.env)}
    fila["necesarias"] = all(resolver(mundo.env, (p.format(**c),)) is None for p in NECESARIAS[entorno])
    fila["sobran"] = resolver(mundo.env, tuple(p.format(**c) for p in SOBRAN.get(entorno, ()))) is not None
    nombres = mundo.primitivas()
    for accion in plan or []:
        mundo.ejecutar_primitivas([nombres[accion]])
    d = mundo.diagnostico()
    fila["repetido"] = bool(d["exito"]) and d["pasos"] == fila["pasos"]
    fila["mision_reconocida"] = bool(d["mision_reconocida"])
    return fila


def azar_semilla(mundo: MundoMiniGrid, entorno: str, semilla: int) -> Dict[str, Any]:
    rng = random.Random(semilla)
    mundo.reiniciar(semilla)
    acciones = mundo.primitivas()
    while not mundo.terminado():
        mundo.ejecutar_primitivas([rng.choice(acciones)])
    d = mundo.diagnostico()
    return {"semilla": semilla, "exito": bool(d["exito"]), "causa_fin": d["causa_fin"], "pasos": d["pasos"]}


def trozo(orden: str, entorno: str, semillas: List[int]) -> List[Dict[str, Any]]:
    mundo = MundoMiniGrid(entorno=entorno, contrato=2)
    hacer = resolver_semilla if orden == "resolver" else azar_semilla
    try:
        return [hacer(mundo, entorno, s) for s in semillas]
    finally:
        mundo.cerrar()


def wilson(k: int, n: int, z: float = 1.96) -> List[float]:
    p, q = k / n, 1 + z * z / n
    centro, radio = p + z * z / (2 * n), z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return [round(100 * (centro - radio) / q, 1), round(100 * (centro + radio) / q, 1)]


def resumir(orden: str, filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    n = len(filas)
    if orden == "azar":
        exitos = sum(f["exito"] for f in filas)
        return {"vidas": n, "exitos": exitos, "exito_pct": round(100 * exitos / n, 1), "ic95_wilson": wilson(exitos, n)}
    pasos = [f["pasos"] for f in filas if f["pasos"] is not None]
    mediana = statistics.median(pasos)
    cuentas = {k: sum(f[k] for f in filas) for k in ("repetido", "mision_reconocida", "necesarias", "sobran", "a_la_vista")}
    return {"mapas": n, "con_solucion": len(pasos), "minimo": min(pasos), "mediana": mediana, "maximo": max(pasos),
            "limite": round(10 * mediana), **cuentas}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("resolver", "azar"))
    parser.add_argument("--salida", type=pathlib.Path, required=True)
    parser.add_argument("--semillas", type=int, nargs=2, default=(SEMILLAS.start, SEMILLAS.stop), metavar=("DESDE", "HASTA"))
    parser.add_argument("--trabajadores", type=int, default=2)
    args = parser.parse_args()
    if args.orden == "azar" and set(LIMITES) != set(IDS):
        parser.error("faltan límites de pasos en entornos.LIMITES: primero, resolver")
    semillas = list(range(*args.semillas))
    inicio = time.time()
    resultado: Dict[str, Any] = {"orden": args.orden, "semillas": [semillas[0], semillas[-1]], "entornos": {}}
    with ProcessPoolExecutor(args.trabajadores) as grupo:
        futuros = {e: [grupo.submit(trozo, args.orden, e, semillas[i:i + TROZO]) for i in range(0, len(semillas), TROZO)]
                   for e in IDS}
        for e in IDS:
            filas = [f for futuro in futuros[e] for f in futuro.result()]
            resultado["entornos"][e] = {"resumen": resumir(args.orden, filas), "filas": filas}
            if args.orden == "azar":
                resultado["entornos"][e]["resumen"]["limite"] = LIMITES[e]
            print(e, json.dumps(resultado["entornos"][e]["resumen"], ensure_ascii=False), flush=True)
    args.salida.mkdir(parents=True, exist_ok=True)
    with open(args.salida / f"{args.orden}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump(resultado, f, ensure_ascii=False, separators=(",", ":"))
        f.write("\n")
    print(f"{time.time() - inicio:.0f} s")


if __name__ == "__main__":
    main()
