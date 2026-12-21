"""Diagnóstico de solo lectura de la noche de Crafter a partir de datos guardados (fase 3, paso 2).

Analiza:
- Cierre de la fase 2 (``datos/evaluacion/fase2_cierre/datos/crafter/rama/`` y ``ablacion/``,
  semillas 125-131, 7 ficheros por condición).
- Encargo 46 (``datos/evaluacion/fase3_paso2/resultados/ida_crafter_31..33.json.gz``,
  semillas 31-33, 20 000 pasos/semilla).

No ejecuta ninguna vida de IdA ni tests.
"""

from __future__ import annotations

import gzip
import json
import math
import statistics
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List

RAIZ = Path(__file__).resolve().parents[3]


def _daylight(step: int) -> float:
    """Fórmula exacta de ``crafter/env.py:Env._update_time``."""
    progress = (step / 300.0) % 1.0 + 0.3
    return float(1.0 - abs(math.cos(math.pi * progress)) ** 3)


def _analizar_lote(nombre: str, ficheros: List[Path]) -> Dict[str, Any]:
    eps: List[Dict[str, Any]] = []
    herencia_flags: Counter[str] = Counter()
    primera_vida_por_fichero: List[Dict[str, Any]] = []
    vidas_siguientes: List[Dict[str, Any]] = []

    for p in sorted(ficheros):
        with gzip.open(p, "rt", encoding="utf-8") as f:
            d = json.load(f)
        herencia_flags[str(d.get("sin_herencia"))] += 1
        lista = d.get("por_episodio", [])
        eps.extend(lista)
        if lista:
            primera_vida_por_fichero.append(lista[0])
            vidas_siguientes.extend(lista[1:])

    causas = Counter(str(e.get("causa_muerte")) for e in eps)
    zombis = [e for e in eps if e.get("causa_muerte") == "zombi"]

    # Ciclo de Crafter: periodo = 300 pasos; step=0 -> daylight=0.80, step=60 -> 1.0,
    # step=150 -> ~0.20 (atardecer), step=210 -> 0.0 (medianoche), step=270 -> ~0.50 (amanecer),
    # step=300 -> 0.80 (mañana completa; zombis despawnean a 0 solo con daylight > 0.833, step ~305).
    z_primeros_60 = [e for e in zombis if int(e["pasos"]) <= 60]
    z_dia1_antes_noche = [e for e in zombis if 60 < int(e["pasos"]) < 150]
    z_noche1 = [e for e in zombis if 150 <= int(e["pasos"]) <= 270]
    z_manana_tras_noche1 = [e for e in zombis if 270 < int(e["pasos"]) <= 360]
    z_primer_ciclo_300 = [e for e in zombis if int(e["pasos"]) <= 300]
    z_despues_300 = [e for e in zombis if int(e["pasos"]) > 300]

    # En muertes por zombi de la primera noche (150..270): logros de piedra/pico/colocar piedra/despertar
    def _perfil_logros(sub: List[Dict[str, Any]]) -> Dict[str, Any]:
        if not sub:
            return {"n": 0}
        n = len(sub)
        def pct(logro: str) -> float:
            return round(100.0 * sum(1 for e in sub if logro in (e.get("logros") or [])) / n, 1)
        pasos = [int(e["pasos"]) for e in sub]
        return {
            "n": n,
            "pasos_mediana": round(float(statistics.median(pasos)), 1),
            "daylight_al_morir_mediana": round(float(statistics.median(_daylight(p) for p in pasos)), 3),
            "pct_collect_wood": pct("collect_wood"),
            "pct_place_table": pct("place_table"),
            "pct_make_wood_pickaxe": pct("make_wood_pickaxe"),
            "pct_make_wood_sword": pct("make_wood_sword"),
            "pct_collect_stone": pct("collect_stone"),
            "pct_place_stone": pct("place_stone"),
            "pct_wake_up": pct("wake_up"),
            "pct_sin_piedra_ni_pico": round(
                100.0
                * sum(
                    1
                    for e in sub
                    if "collect_stone" not in (e.get("logros") or [])
                    and "make_wood_pickaxe" not in (e.get("logros") or [])
                )
                / n,
                1,
            ),
            "pct_con_pico_sin_piedra": round(
                100.0
                * sum(
                    1
                    for e in sub
                    if "make_wood_pickaxe" in (e.get("logros") or [])
                    and "collect_stone" not in (e.get("logros") or [])
                )
                / n,
                1,
            ),
            "pct_con_piedra_sin_colocar": round(
                100.0
                * sum(
                    1
                    for e in sub
                    if "collect_stone" in (e.get("logros") or [])
                    and "place_stone" not in (e.get("logros") or [])
                )
                / n,
                1,
            ),
        }

    # Muertes por zombi de la mañana siguiente (271..360) con wake_up o place_stone (indicadores indirectos de recinto/sueño)
    z_manana_con_recinto_proxy = [
        e for e in z_manana_tras_noche1 if "place_stone" in (e.get("logros") or []) or "wake_up" in (e.get("logros") or [])
    ]

    return {
        "nombre": nombre,
        "ficheros": len(ficheros),
        "sin_herencia_flags": dict(herencia_flags),
        "total_episodios": len(eps),
        "causas_muerte": dict(causas.most_common()),
        "muertes_zombi_total": len(zombis),
        "pct_zombi_sobre_total": round(100.0 * len(zombis) / max(1, len(eps)), 1),
        "primera_vida_vs_siguientes": {
            "primera_vida_n": len(primera_vida_por_fichero),
            "primera_vida_zombi": sum(1 for e in primera_vida_por_fichero if e.get("causa_muerte") == "zombi"),
            "primera_vida_pasos_mediana": round(float(statistics.median(int(e["pasos"]) for e in primera_vida_por_fichero)), 1)
            if primera_vida_por_fichero
            else None,
            "siguientes_n": len(vidas_siguientes),
            "siguientes_zombi": sum(1 for e in vidas_siguientes if e.get("causa_muerte") == "zombi"),
            "siguientes_pasos_mediana": round(float(statistics.median(int(e["pasos"]) for e in vidas_siguientes)), 1)
            if vidas_siguientes
            else None,
        },
        "desglose_zombi_por_paso": {
            "pasos_0_60": len(z_primeros_60),
            "pasos_61_149_dia1": len(z_dia1_antes_noche),
            "pasos_150_270_noche1": len(z_noche1),
            "pasos_271_360_manana1": len(z_manana_tras_noche1),
            "pasos_le_300_ciclo1": len(z_primer_ciclo_300),
            "pct_zombi_en_ciclo1": round(100.0 * len(z_primer_ciclo_300) / max(1, len(zombis)), 1),
            "pasos_gt_300": len(z_despues_300),
        },
        "perfil_noche1_150_270": _perfil_logros(z_noche1),
        "perfil_manana1_271_360": _perfil_logros(z_manana_tras_noche1),
        "manana1_con_place_stone_o_wake_up": len(z_manana_con_recinto_proxy),
    }


def main() -> None:
    cierre_rama = sorted((RAIZ / "datos/evaluacion/fase2_cierre/datos/crafter/rama").glob("crafter_rama_*.json.gz"))
    cierre_abl = sorted((RAIZ / "datos/evaluacion/fase2_cierre/datos/crafter/ablacion").glob("crafter_ablacion_*.json.gz"))
    enc46 = sorted((RAIZ / "datos/evaluacion/fase3_paso2/resultados").glob("ida_crafter_*.json.gz"))

    res = {
        "fase2_cierre_rama": _analizar_lote("fase2_cierre_rama", cierre_rama),
        "fase2_cierre_ablacion": _analizar_lote("fase2_cierre_ablacion", cierre_abl),
        "encargo46_main": _analizar_lote("encargo46_main", enc46),
    }
    destino = Path(__file__).resolve().parent / "resultados_noche_crafter.json"
    destino.write_text(json.dumps(res, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(res, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
