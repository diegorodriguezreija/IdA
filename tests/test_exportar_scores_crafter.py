"""Tests del formato oficial de Crafter exportado por ``herramientas/exportar_scores_crafter.py``."""

import json
import math
import os
from pathlib import Path

from herramientas.exportar_scores_crafter import (
    LOGROS_OFICIALES,
    compute_scores,
    compute_success_rates,
    convertir_a_crafter_runs,
)

RAIZ = Path(__file__).resolve().parent.parent


def _validar_run(run: dict) -> None:
    claves_base = {"method", "seed", "xs", "reward", "length"}
    claves_logros = {f"achievement_{lg}" for lg in LOGROS_OFICIALES}
    assert len(claves_logros) == 22
    assert set(run.keys()) == claves_base | claves_logros

    n = len(run["xs"])
    assert n > 0
    assert len(run["reward"]) == n
    assert len(run["length"]) == n
    for cl in claves_logros:
        assert len(run[cl]) == n
        assert all(isinstance(v, int) and v >= 0 for v in run[cl])

    acum = 0
    for x, lon in zip(run["xs"], run["length"], strict=True):
        acum += lon
        assert x == acum


def test_convertir_y_calcular_scores() -> None:
    datos = [
        {
            "semilla_base": 10,
            "por_episodio": [
                {"pasos": 100, "pasos_entorno": 100, "recompensa": 2.1, "logros": ["collect_wood", "place_table"]},
                {"pasos": 150, "pasos_entorno": 150, "recompensa": 0.0, "logros": []},
            ],
        }
    ]
    runs = convertir_a_crafter_runs(datos, metodo="ida")
    assert len(runs) == 1
    _validar_run(runs[0])
    assert runs[0]["method"] == "ida"
    assert runs[0]["seed"] == 10
    assert runs[0]["xs"] == [100, 250]

    rates = compute_success_rates(runs, budget=1e6)
    assert len(rates) == 1 and len(rates[0]) == 22
    # 2 logros al 50 %, 20 logros al 0 %
    esperado = math.exp((2 * math.log(51.0)) / 22.0) - 1.0
    scores = compute_scores(rates)
    assert abs(scores[0] - esperado) < 1e-9


def test_ficheros_scores_oficiales() -> None:
    for nombre in (
        "crafter_noreward-ida.json",
        "crafter_noreward-ida_sin_piezas_de_mundo.json",
    ):
        ruta = RAIZ / "scores" / nombre
        if not os.path.exists(ruta):
            continue
        with open(ruta, encoding="utf-8") as f:
            runs = json.load(f)
        assert isinstance(runs, list) and len(runs) == 10
        for run in runs:
            _validar_run(run)
