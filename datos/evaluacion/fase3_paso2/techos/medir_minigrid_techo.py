"""Guion de medición del techo de MiniGrid (fase 3, paso 2).

NO ejecutar mientras la máquina esté midiendo el encargo 44.
Uso previsto (semillas de desarrollo 31-32, 50 episodios/semilla):
    .venv\\Scripts\\python.exe datos/evaluacion/fase3_paso2/techos/medir_minigrid_techo.py \\
        --semillas 31 32 --episodios 50 --salida <tmp>/minigrid_techo.json
"""

from __future__ import annotations

import argparse
import json
import pathlib
import statistics
import sys
from typing import Any, Dict, List

RAIZ = pathlib.Path(__file__).resolve().parents[4]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from datos.evaluacion.fase3_paso2.techos.minigrid_techo import ejecutar_episodio_minigrid  # noqa: E402

TAREAS: List[str] = [
    "MiniGrid-BlockedUnlockPickup-v0",
    "MiniGrid-UnlockPickup-v0",
    "MiniGrid-ObstructedMaze-1Dl-v0",
]


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mide el techo de subobjetivos encadenados en MiniGrid.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32])
    ap.add_argument("--episodios", type=int, default=50)
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    res: Dict[str, Any] = {}
    for tarea in TAREAS:
        eps: List[Dict[str, Any]] = []
        for sem in args.semillas:
            for k in range(args.episodios):
                eps.append(ejecutar_episodio_minigrid(tarea, semilla=sem * 1000 + k))
        ok = sum(1 for e in eps if e["exito"])
        pasos = [int(e["pasos"]) for e in eps]
        res[tarea] = {
            "episodios": len(eps),
            "exitos": ok,
            "tasa_exito_pct": round(100.0 * ok / len(eps), 2) if eps else 0.0,
            "pasos_medios": round(statistics.mean(pasos), 1) if pasos else 0.0,
            "por_episodio": eps,
        }
        print(f"{tarea}: {ok}/{len(eps)} ({res[tarea]['tasa_exito_pct']}%) pasos_med={res[tarea]['pasos_medios']}")

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
