"""Exporta resultados M7 de Crafter al formato oficial de ``danijar/crafter``.

Genera un JSON compatible con ``analysis/common.py`` de ``danijar/crafter``
(lista de ejecuciones por semilla con ``method``, ``seed``, ``xs``, ``reward``,
``length`` y los 22 campos ``achievement_<nombre>``) y reproduce exactamente
``compute_success_rates`` y ``compute_scores`` de ``danijar/crafter``.

Uso:
    python herramientas/exportar_scores_crafter.py --entrada "datos/evaluacion/m7_100?.json" --salida scores/crafter_noreward-ida.json
    python herramientas/exportar_scores_crafter.py --entrada "datos/evaluacion/m7_100?_sin_mundo.json" `
        --salida scores/crafter_noreward-ida_sin_piezas_de_mundo.json
"""

import argparse
import glob
import json
import math
import os
import statistics
import sys
from typing import Any, Dict, List, Sequence, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.resumen_m7 import resumir_m7  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import leer_json  # noqa: E402

LOGROS_OFICIALES: Tuple[str, ...] = (
    "collect_coal",
    "collect_diamond",
    "collect_drink",
    "collect_iron",
    "collect_sapling",
    "collect_stone",
    "collect_wood",
    "defeat_skeleton",
    "defeat_zombie",
    "eat_cow",
    "eat_plant",
    "make_iron_pickaxe",
    "make_iron_sword",
    "make_stone_pickaxe",
    "make_stone_sword",
    "make_wood_pickaxe",
    "make_wood_sword",
    "place_furnace",
    "place_plant",
    "place_stone",
    "place_table",
    "wake_up",
)


def convertir_a_crafter_runs(
    datos: Sequence[Dict[str, Any]],
    metodo: str = "ida",
) -> List[Dict[str, Any]]:
    """Convierte una lista de JSON de ``evaluar_crafter.py`` al formato oficial."""
    runs: List[Dict[str, Any]] = []
    for d in datos:
        if "por_episodio" not in d:
            raise ValueError(f"Falta 'por_episodio' en la semilla {d.get('semilla_base')}")
        xs: List[int] = []
        reward: List[float] = []
        length: List[int] = []
        achievements: Dict[str, List[int]] = {f"achievement_{lg}": [] for lg in LOGROS_OFICIALES}

        acumulado = 0
        for ep in d["por_episodio"]:
            pasos = int(ep.get("pasos_entorno", ep["pasos"]))
            acumulado += pasos
            xs.append(acumulado)
            reward.append(round(float(ep["recompensa"]), 4))
            length.append(pasos)
            logros_ep = set(ep["logros"])
            for lg in LOGROS_OFICIALES:
                achievements[f"achievement_{lg}"].append(1 if lg in logros_ep else 0)

        run: Dict[str, Any] = {
            "method": metodo,
            "seed": int(d["semilla_base"]),
            "xs": xs,
            "reward": reward,
            "length": length,
        }
        run.update(achievements)
        runs.append(run)
    return runs


def compute_success_rates(
    runs: Sequence[Dict[str, Any]],
    budget: float = 1e6,
) -> List[List[float]]:
    """Reproduce ``compute_success_rates`` de ``danijar/crafter`` (analysis/common.py).

    Para cada ejecución (semilla), filtra los episodios con ``xs <= budget``,
    considera éxito ``valor >= 1`` y devuelve el porcentaje (0–100) por logro.
    """
    rates: List[List[float]] = []
    for run in runs:
        xs = run["xs"]
        indices = [i for i, x in enumerate(xs) if x <= budget]
        if not indices:
            rates.append([math.nan for _ in LOGROS_OFICIALES])
            continue
        n_ep = len(indices)
        fila: List[float] = []
        for lg in LOGROS_OFICIALES:
            vals = run[f"achievement_{lg}"]
            exitos = sum(1 for i in indices if vals[i] >= 1)
            fila.append(100.0 * exitos / n_ep)
        rates.append(fila)
    return rates


def compute_scores(rates: Sequence[Sequence[float]]) -> List[float]:
    """Reproduce ``compute_scores`` de ``danijar/crafter``: ``exp(nanmean(log(1 + r))) - 1``."""
    scores: List[float] = []
    for fila in rates:
        logs = [math.log(1.0 + r) for r in fila if not math.isnan(r)]
        scores.append(math.exp(sum(logs) / len(logs)) - 1.0 if logs else math.nan)
    return scores


def verificar_contra_resumen_m7(
    runs: Sequence[Dict[str, Any]],
    datos: Sequence[Dict[str, Any]],
    rates: Sequence[Sequence[float]],
    scores: Sequence[float],
) -> None:
    """Comprueba que tasas y scores coinciden con los JSON originales y ``resumen_m7``."""
    for run, d, fila_rates, sc in zip(runs, datos, rates, scores, strict=True):
        if abs(sc - float(d["score"])) > 0.02:
            raise AssertionError(
                f"Semilla {run['seed']}: score {sc:.4f} != {d['score']}"
            )
        for lg, r in zip(LOGROS_OFICIALES, fila_rates, strict=True):
            tasa_orig = float(d["tasas_logros"][lg])
            if abs(round(r, 2) - tasa_orig) > 0.011:
                raise AssertionError(
                    f"Semilla {run['seed']}, logro {lg}: {r:.2f} != {tasa_orig:.2f}"
                )

    res = resumir_m7(datos)
    n_total = sum(len(r["xs"]) for r in runs)
    for lg in LOGROS_OFICIALES:
        exitos_total = sum(sum(1 for v in r[f"achievement_{lg}"] if v >= 1) for r in runs)
        tasa_global = round(100.0 * exitos_total / n_total, 2)
        if tasa_global != res["tasas_logros"][lg]:
            raise AssertionError(
                f"Tasa global {lg}: {tasa_global} != {res['tasas_logros'][lg]}"
            )


def imprimir_informe(
    titulo: str,
    runs: Sequence[Dict[str, Any]],
    scores: Sequence[float],
) -> None:
    """Imprime Score y Reward por semilla, media y desviación típica (n-1 y n)."""
    rewards_semilla = [statistics.mean(r["reward"]) for r in runs]
    score_media = statistics.mean(scores)
    score_std_n1 = statistics.stdev(scores) if len(scores) > 1 else 0.0
    score_std_n = statistics.pstdev(scores) if len(scores) > 1 else 0.0

    rew_media = statistics.mean(rewards_semilla)
    rew_std_n1 = statistics.stdev(rewards_semilla) if len(rewards_semilla) > 1 else 0.0
    rew_std_n = statistics.pstdev(rewards_semilla) if len(rewards_semilla) > 1 else 0.0

    n_ep_total = sum(len(r["xs"]) for r in runs)
    print(f"\n=== {titulo} ({len(runs)} semillas, {n_ep_total} episodios) ===")
    for r, sc, rw in zip(runs, scores, rewards_semilla, strict=True):
        print(f"  Semilla {r['seed']}: Score = {sc:6.2f} % | Reward = {rw:6.4f} | ep = {len(r['xs']):3d} | xs_max = {r['xs'][-1]}")
    print(f"Score media (por semilla) : {score_media:.2f} %")
    print(f"Score std (n - 1, sample) : {score_std_n1:.2f} %")
    print(f"Score std (n, population) : {score_std_n:.2f} %")
    print(f"Reward media (por semilla): {rew_media:.4f}")
    print(f"Reward std (n - 1, sample): {rew_std_n1:.4f}")
    print(f"Reward std (n, population): {rew_std_n:.4f}")


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--entrada",
        nargs="+",
        required=True,
        help="Rutas o patrones glob a los JSON de evaluar_crafter.py",
    )
    parser.add_argument("--salida", required=True, help="Fichero JSON de salida")
    parser.add_argument("--metodo", default="ida", help="Nombre del método (defecto: ida)")
    parser.add_argument("--presupuesto", type=float, default=1e6, help="Presupuesto de pasos (defecto: 1e6)")
    args = parser.parse_args(argv)

    rutas: List[str] = []
    for patron in args.entrada:
        coincidencias = sorted(glob.glob(patron))
        rutas.extend(coincidencias if coincidencias else [patron])
    if not rutas:
        raise ValueError("No se encontraron ficheros de entrada")

    datos: List[Dict[str, Any]] = []
    for ruta in rutas:
        datos.append(leer_json(ruta))
    datos.sort(key=lambda d: int(d["semilla_base"]))

    runs = convertir_a_crafter_runs(datos, metodo=args.metodo)
    rates = compute_success_rates(runs, budget=args.presupuesto)
    scores = compute_scores(rates)
    verificar_contra_resumen_m7(runs, datos, rates, scores)

    os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
    with open(args.salida, "w", encoding="utf-8") as f:
        json.dump(runs, f)

    imprimir_informe(args.salida, runs, scores)
    print("Verificación contra resumen_m7.py: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
