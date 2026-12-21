"""Mide el nivel actual de IdA en ajedrez frente a RivalLocal (fase 3, paso 2, encargo 46).

Usa exactamente las mismas semillas, dificultad y apertura que ``medir_ajedrez_techo.py``,
con plazo lógico 40 (``org.ops_por_ms = 40.0``) y comprobación de 0 latidos cortados.
"""

from __future__ import annotations

import argparse
import collections
import json
import pathlib
import statistics
import sys
from typing import Any, Dict, List

RAIZ = pathlib.Path(__file__).resolve().parents[4]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.ajedrez import MundoAjedrez  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402


def ejecutar_partida_ida(
    semilla: int,
    dificultad: int = 2,
    apertura: int = 4,
    max_jugadas: int = 150,
    plazo_logico: float = 40.0,
) -> Dict[str, Any]:
    mundo = MundoAjedrez(dificultad=dificultad, apertura=apertura, semilla=semilla)
    mundo.reiniciar(semilla)
    mem = Memoria(mundo.perfil.memoria)
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(semilla))
    org.ops_por_ms = float(plazo_logico)
    latidos = 0
    while not mundo.terminado() and mundo.jugadas < max_jugadas and latidos < max_jugadas * 3:
        org.latir()
        latidos += 1
    p = mundo.puntuacion()
    return {
        "semilla": semilla,
        "dificultad": dificultad,
        "apertura": apertura,
        "resultado": p["resultado"],
        "jugadas": int(p["jugadas"]),
        "material": list(p["material"]),
        "latidos": latidos,
        "cortados": int(org.contadores["guillotinas"]),
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mide IdA en ajedrez frente a RivalLocal.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32])
    ap.add_argument("--partidas", type=int, default=30)
    ap.add_argument("--dificultad", type=int, default=2)
    ap.add_argument("--apertura", type=int, default=4)
    ap.add_argument("--plazo-logico", type=float, default=40.0)
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    partidas: List[Dict[str, Any]] = []
    for sem in args.semillas:
        for k in range(args.partidas):
            partidas.append(
                ejecutar_partida_ida(
                    semilla=sem * 1000 + k,
                    dificultad=args.dificultad,
                    apertura=args.apertura,
                    plazo_logico=args.plazo_logico,
                )
            )
    resultados = collections.Counter(str(p["resultado"]) for p in partidas)
    jugadas = [int(p["jugadas"]) for p in partidas]
    cortados = sum(int(p["cortados"]) for p in partidas)
    res = {
        "agente": "ida_main_ajedrez",
        "semillas": args.semillas,
        "partidas_por_semilla": args.partidas,
        "dificultad": args.dificultad,
        "apertura": args.apertura,
        "plazo_logico": args.plazo_logico,
        "cortados": cortados,
        "resultados": dict(resultados),
        "jugadas_medias": round(statistics.mean(jugadas), 1) if jugadas else 0.0,
        "partidas": partidas,
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(
        f"ida_ajedrez (dif={args.dificultad}): {dict(resultados)} "
        f"jugadas_med={res['jugadas_medias']} cortados={cortados}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
