"""Guion de medición del techo de ajedrez (fase 3, paso 2).

NO ejecutar mientras la máquina esté midiendo el encargo 44.
Uso previsto (semillas de desarrollo 31-32, 30 partidas/semilla):
    .venv\\Scripts\\python.exe datos/evaluacion/fase3_paso2/techos/medir_ajedrez_techo.py \\
        --semillas 31 32 --partidas 30 --dificultad 2 --salida <tmp>/ajedrez_techo.json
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

from datos.evaluacion.fase3_paso2.techos.ajedrez_techo import ejecutar_partida_ajedrez  # noqa: E402


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mide el techo de 1 ply en ajedrez frente a RivalLocal.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32])
    ap.add_argument("--partidas", type=int, default=30)
    ap.add_argument("--dificultad", type=int, default=2)
    ap.add_argument("--apertura", type=int, default=4)
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    partidas: List[Dict[str, Any]] = []
    for sem in args.semillas:
        for k in range(args.partidas):
            partidas.append(
                ejecutar_partida_ajedrez(
                    semilla=sem * 1000 + k,
                    dificultad=args.dificultad,
                    apertura=args.apertura,
                )
            )
    resultados = collections.Counter(str(p["resultado"]) for p in partidas)
    jugadas = [int(p["jugadas"]) for p in partidas]
    res = {
        "agente": "techo_ajedrez_1ply",
        "semillas": args.semillas,
        "partidas_por_semilla": args.partidas,
        "dificultad": args.dificultad,
        "apertura": args.apertura,
        "resultados": dict(resultados),
        "jugadas_medias": round(statistics.mean(jugadas), 1) if jugadas else 0.0,
        "partidas": partidas,
    }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"ajedrez_techo (dif={args.dificultad}): {dict(resultados)} jugadas_med={res['jugadas_medias']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
