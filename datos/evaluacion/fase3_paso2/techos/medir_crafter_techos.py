"""Guion de medición de los dos techos de Crafter (fase 3, paso 2).

NO ejecutar mientras la máquina esté midiendo el encargo 44.
Uso previsto (semillas de desarrollo 31-33, 20 000 pasos por semilla):
    .venv\\Scripts\\python.exe datos/evaluacion/fase3_paso2/techos/medir_crafter_techos.py \\
        --semillas 31 32 33 --pasos 20000 --salida <tmp>/crafter_techos.json
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import statistics
import sys
from typing import Any, Dict, List

RAIZ = pathlib.Path(__file__).resolve().parents[4]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from datos.evaluacion.fase3_paso2.techos.crafter_techos import (  # noqa: E402
    AgenteLogrosCrafter,
    AgenteNocheCrafter,
    AgenteNocheCrafterV2,
    ejecutar_episodio_crafter,
)


def _score_crafter(episodios: List[Dict[str, Any]]) -> float:
    if not episodios:
        return 0.0
    todos = sorted({l for ep in episodios for l in ep["logros"]})
    if not todos:
        return 0.0
    tasas = [100.0 * sum(1 for ep in episodios if l in ep["logros"]) / len(episodios) for l in todos]
    # Media geométrica estándar de Crafter sobre los 22 logros
    tasas_22 = tasas + [0.0] * max(0, 22 - len(tasas))
    return round(math.exp(sum(math.log(1.0 + t) for t in tasas_22) / 22.0) - 1.0, 2)


def medir_agente(nombre: str, cls: type, semillas: List[int], presupuesto: int) -> Dict[str, Any]:
    episodios: List[Dict[str, Any]] = []
    for sem in semillas:
        usados = 0
        k = 0
        while usados < presupuesto:
            ep = ejecutar_episodio_crafter(cls, semilla=sem * 1000 + k, longitud=min(10000, presupuesto - usados))
            episodios.append(ep)
            usados += int(ep["pasos"])
            k += 1
    causas = collections.Counter(str(ep["causa_muerte"]) for ep in episodios)
    vidas = [int(ep["pasos"]) for ep in episodios]
    return {
        "agente": nombre,
        "semillas": semillas,
        "presupuesto_por_semilla": presupuesto,
        "episodios": len(episodios),
        "vida_media": round(statistics.mean(vidas), 1) if vidas else 0.0,
        "vida_mediana": statistics.median(vidas) if vidas else 0.0,
        "score_pct": _score_crafter(episodios),
        "causas_muerte": dict(causas.most_common()),
        "por_episodio": episodios,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Mide los techos 1 (logros) y 2 (noche) en Crafter.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32, 33])
    ap.add_argument("--pasos", type=int, default=20000)
    ap.add_argument("--solo-noche-v2", action="store_true", help="Mide solo el techo 2 mejorado (AgenteNocheCrafterV2).")
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    if args.solo_noche_v2:
        res = {
            "techo2_noche_v2": medir_agente("techo2_noche_v2", AgenteNocheCrafterV2, args.semillas, args.pasos),
        }
    else:
        res = {
            "techo1_logros": medir_agente("techo1_logros", AgenteLogrosCrafter, args.semillas, args.pasos),
            "techo2_noche": medir_agente("techo2_noche", AgenteNocheCrafter, args.semillas, args.pasos),
            "techo2_noche_v2": medir_agente("techo2_noche_v2", AgenteNocheCrafterV2, args.semillas, args.pasos),
        }
    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for k, v in res.items():
        print(
            f"{k}: ep={v['episodios']} vida_med={v['vida_mediana']} score={v['score_pct']}% "
            f"causas={v['causas_muerte']}"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
