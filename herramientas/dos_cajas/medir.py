"""Medidas de las dos cajas sin IdA (encargo 105). Dos órdenes, en este orden:

    python -m herramientas.dos_cajas.medir resolver --salida <carpeta>
    python -m herramientas.dos_cajas.medir azar --salida <carpeta>

``resolver``: 200 semillas de cada tipo; pasos mínimos, repetición del plan en ``MundoDosCajas`` y si lo percibido delata el
contenido; da el límite de pasos (10 × la mediana) que se copia a ``mundo.LIMITES``. ``azar``: 10 vidas por cada una de las
200 semillas del EXAMEN, con una política uniforme sobre las 6 acciones elementales y el límite ya fijado.
En los dos, la semilla s usa el linaje (s // 2) % 200: cada linaje ve las dos necesidades.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import random
import statistics
from typing import Any, Dict, List, Tuple

from herramientas.dos_cajas.mundo import ACCIONES, CAJAS, LIMITES, SACIA, TIPOS, MundoDosCajas
from herramientas.dos_cajas.resolvedor import resolver

SEMILLAS = range(105_000, 105_200)
VIDAS_AZAR = 10


def linaje_de(semilla: int) -> int:
    return semilla // 2 % 200


def resolver_semilla(tipo: str, semilla: int) -> Dict[str, Any]:
    mundo = MundoDosCajas(tipo, linaje_de(semilla), max_pasos=1000)
    opuesto = MundoDosCajas(tipo, mundo.linaje ^ 1, max_pasos=1000)      # la pareja: el contenido contrario
    mundo.reiniciar(semilla)
    opuesto.reiniciar(semilla)
    plan = resolver(mundo.estado, tipo, mundo.contenido)
    fila: Dict[str, Any] = {"semilla": semilla, "linaje": mundo.linaje, "necesidad": mundo.necesidad,
                            "pasos": len(plan) if plan else None}
    if tipo == "EXAMEN":
        fila["buena"] = next(c for c in CAJAS if SACIA[mundo.contenido[c]] == mundo.necesidad)
        fila["hace_falta_la_buena"] = resolver(mundo.estado, tipo, mundo.contenido, vetada=fila["buena"]) is None
    igual = opuesto.contenido != mundo.contenido and mundo.observar() == opuesto.observar()
    for accion in plan or []:
        mundo.ejecutar_primitivas([accion])
        opuesto.ejecutar_primitivas([accion])
        if not mundo.estado.abiertas:                                    # hasta abrir la primera caja
            igual = igual and mundo.observar() == opuesto.observar()
    d = mundo.diagnostico()
    fila["sin_pistas"] = igual
    fila["repetido"] = d["causa_fin"] in ("abiertas", "saciado") and d["pasos"] == fila["pasos"] and d["error_posicion"] == 0
    return fila


def azar_vida(semilla: int, vida: int) -> Dict[str, Any]:
    rng = random.Random(f"azar|{semilla}|{vida}")
    mundo = MundoDosCajas("EXAMEN", linaje_de(semilla))
    mundo.reiniciar(semilla)
    while not mundo.terminado():
        mundo.ejecutar_primitivas([rng.choice(ACCIONES)])
    d = mundo.diagnostico()
    return {"semilla": semilla, "vida": vida, **{k: d[k] for k in ("necesidad", "primera", "acierto", "saciado", "pasos")}}


def proporcion_por_semilla(filas: List[Dict[str, Any]]) -> Tuple[float, List[float]]:
    """El porcentaje de aciertos entre las vidas que abrieron alguna caja y su IC 95 %, con las semillas como unidad (las
    vidas de una misma semilla comparten sala): razón de sumas y su error típico por linealización."""
    grupos: Dict[int, List[bool]] = {}
    for f in filas:
        if f["acierto"] is not None:
            grupos.setdefault(f["semilla"], []).append(f["acierto"])
    n, k = len(grupos), sum(len(g) for g in grupos.values())
    p = sum(sum(g) for g in grupos.values()) / k
    error = math.sqrt(n / (n - 1) * sum((sum(g) - p * len(g)) ** 2 for g in grupos.values())) / k
    return round(100 * p, 1), [round(100 * (p - 1.96 * error), 1), round(100 * (p + 1.96 * error), 1)]


def medir_resolver() -> Dict[str, Any]:
    salida: Dict[str, Any] = {}
    for tipo in TIPOS:
        filas = [resolver_semilla(tipo, s) for s in SEMILLAS]
        pasos = [f["pasos"] for f in filas if f["pasos"] is not None]
        resumen = {"semillas": len(filas), "con_solucion": len(pasos), "minimo": min(pasos), "mediana": statistics.median(pasos),
                   "maximo": max(pasos), "limite": round(10 * statistics.median(pasos)),
                   "repetido": sum(f["repetido"] for f in filas), "sin_pistas": sum(f["sin_pistas"] for f in filas)}
        if tipo == "EXAMEN":
            resumen["hace_falta_la_buena"] = sum(f["hace_falta_la_buena"] for f in filas)
            resumen["con_hambre"] = sum(f["necesidad"] == "hambre" for f in filas)
            resumen["buena_es_la_roja"] = sum(f["buena"] == CAJAS[0] for f in filas)
        salida[tipo] = {"resumen": resumen, "filas": filas}
    return salida


def medir_azar() -> Dict[str, Any]:
    filas = [azar_vida(s, v) for s in SEMILLAS for v in range(VIDAS_AZAR)]
    abrieron = [f for f in filas if f["primera"]]
    pct, ic = proporcion_por_semilla(filas)
    return {"EXAMEN": {"resumen": {
        "vidas": len(filas), "limite": LIMITES["EXAMEN"], "abrieron": len(abrieron),
        "aciertos": sum(f["acierto"] for f in abrieron), "acierto_pct": pct, "ic95": ic,
        "saciadas": sum(f["saciado"] for f in filas)}, "filas": filas}}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("resolver", "azar"))
    parser.add_argument("--salida", type=pathlib.Path, required=True)
    args = parser.parse_args()
    if args.orden == "azar" and set(LIMITES) != set(TIPOS):
        parser.error("faltan límites de pasos en mundo.LIMITES: primero, resolver")
    resultado = medir_resolver() if args.orden == "resolver" else medir_azar()
    for tipo, r in resultado.items():
        print(tipo, json.dumps(r["resumen"], ensure_ascii=False))
    args.salida.mkdir(parents=True, exist_ok=True)
    with open(args.salida / f"{args.orden}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"orden": args.orden, "semillas": [SEMILLAS[0], SEMILLAS[-1]], "tipos": resultado}, f, ensure_ascii=False,
                  separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
