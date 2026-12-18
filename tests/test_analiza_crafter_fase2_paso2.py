"""Comprobación de ``analiza_crafter.py`` con vidas inventadas (sin ejecutar Crafter): un caso por veredicto.

Estaba junto al script, en ``datos/evaluacion/fase2_paso2/opcionB/medicion/crafter/``; se movió a ``tests/`` al cerrar el
paso 11 para que lo recoja la integración continua.

Uso (desde la raíz): .venv\\Scripts\\python.exe -m pytest -q tests/test_analiza_crafter_fase2_paso2.py
"""
import importlib.util
import json
import os
import random
import sys
from typing import Any, Dict, List

import pytest

pytest.importorskip("scipy")

_RUTA = os.path.join(os.path.dirname(__file__), "..", "datos", "evaluacion", "fase2_paso2", "opcionB", "medicion", "crafter",
                     "analiza_crafter.py")
_spec = importlib.util.spec_from_file_location("analiza_crafter", _RUTA)
assert _spec is not None and _spec.loader is not None
ac = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(ac)

LOGROS = ["collect_wood", "place_table", "collect_coal", "eat_cow"]
N_VIDAS = 800      # unas 2390 vidas por versión, como en el 0b (§6.3)
DESV_LOG = 0.385   # la desviación del logaritmo de la duración del 0b (§6.3)


def ejecucion(semilla: int, escala: float, p_carbon: float, ruido: int) -> Dict[str, Any]:
    """Una ejecución inventada: N_VIDAS + 1 vidas (la última, censurada) con duración lognormal × escala. Los logros
    salen de un azar que solo depende de la semilla (episodios emparejados entre versiones, como pide D17); la
    duración, de uno que depende también de ``ruido``."""
    azar_logros = random.Random(semilla)
    azar = random.Random(semilla * 1000 + ruido)
    eps: List[Dict[str, Any]] = []
    for _ in range(N_VIDAS + 1):
        logros = ["collect_wood", "place_table"]
        if azar_logros.random() < p_carbon:
            logros.append("collect_coal")
        if azar_logros.random() < 0.5:
            logros.append("eat_cow")
        eps.append({"pasos_entorno": max(10, int(escala * azar.lognormvariate(5.66, DESV_LOG))), "logros": logros})
    tasas = {lg: 100.0 * sum(lg in e["logros"] for e in eps) / len(eps) for lg in LOGROS}
    return {"semilla_base": semilla, "contabilidad": "entorno", "por_episodio": eps, "tasas_logros": tasas,
            "score": ac.re_._score(list(tasas.values())), "latidos_cortados": 0}


def conf(escala: float = 1.0, p_carbon: float = 0.3, ruido: int = 0) -> Dict[int, Dict[str, Any]]:
    return {s: ejecucion(s, escala, p_carbon, ruido) for s in ac.SEMILLAS}


def test_mejora_por_la_vida_y_se_atribuye_a_la_memoria() -> None:
    main = conf()
    r = ac.analizar({"main": main, "rama": conf(escala=1.1, ruido=1), "ablacion": conf(ruido=2)})
    assert r["rama_main"]["mejora_vida"] and r["rama_main"]["score_no_inferior"]
    assert r["veredicto"] == "MEJORA" and not r["para"] and r["atribuible_a_la_memoria"] is True


def test_mejora_que_tambien_da_la_ablacion_no_se_atribuye() -> None:
    r = ac.analizar({"main": conf(), "rama": conf(escala=1.1, ruido=1), "ablacion": conf(escala=1.1, ruido=1)})
    assert r["veredicto"] == "MEJORA" and r["rama_ablacion"]["veredicto"] == "SIN MEJORA"
    assert r["atribuible_a_la_memoria"] is False


def test_mejora_por_la_score() -> None:
    main = conf()
    rama = {s: dict(main[s]) for s in main}
    for s in rama:   # las mismas vidas, con más carbón: la vida no cambia y la Score sube
        azar = random.Random(s)
        eps = [{**e, "logros": sorted({*e["logros"], "collect_coal"}) if azar.random() < 0.6 else e["logros"]}
               for e in main[s]["por_episodio"]]
        tasas = {lg: 100.0 * sum(lg in e["logros"] for e in eps) / len(eps) for lg in LOGROS}
        rama[s] = {**main[s], "por_episodio": eps, "tasas_logros": tasas, "score": ac.re_._score(list(tasas.values()))}
    r = ac.analizar({"main": main, "rama": rama, "ablacion": main})
    assert r["rama_main"]["mejora_score"] and not r["rama_main"]["mejora_vida"]
    assert r["veredicto"] == "MEJORA"


def test_empeora_la_vida() -> None:
    r = ac.analizar({"main": conf(), "rama": conf(escala=0.9, ruido=1), "ablacion": conf(ruido=2)})
    assert not r["rama_main"]["vida_no_inferior"]
    assert r["veredicto"] == "EMPEORA" and r["para"] and r["atribuible_a_la_memoria"] is None


def test_empeora_la_score_aunque_la_vida_mejore() -> None:
    r = ac.analizar({"main": conf(p_carbon=0.6), "rama": conf(escala=1.1, p_carbon=0.1, ruido=1),
                     "ablacion": conf(ruido=2)})
    assert r["rama_main"]["mejora_vida"] and not r["rama_main"]["score_no_inferior"]
    assert r["veredicto"] == "EMPEORA" and r["para"]


def test_sin_mejora() -> None:
    main = conf()
    r = ac.analizar({"main": main, "rama": main, "ablacion": main})
    assert r["rama_main"]["p_holm"] == {"vida": 1.0, "score": 1.0}
    assert r["veredicto"] == "SIN MEJORA" and not r["para"] and r["atribuible_a_la_memoria"] is None


def test_sin_mejora_con_vidas_distintas_de_la_misma_ley() -> None:
    r = ac.analizar({"main": conf(), "rama": conf(escala=1.01, ruido=1), "ablacion": conf(ruido=2)})
    assert r["rama_main"]["vida_no_inferior"] and not r["rama_main"]["mejora_vida"]
    assert r["veredicto"] == "SIN MEJORA"


def test_hodges_lehmann_y_su_ic() -> None:
    hl, lo, hi = ac.hodges_lehmann_ic([1.0, 2.0, 3.0, 4.0, 5.0], [0.0, 1.0, 2.0, 3.0, 4.0])
    assert hl == 1.0 and lo <= 1.0 <= hi


def test_main_lee_las_tres_carpetas(tmp_path: Any, monkeypatch: Any, capsys: Any) -> None:
    datos = {"main": conf(), "rama": conf(escala=1.1, ruido=1), "ablacion": conf(ruido=2)}
    for c, por_semilla in datos.items():
        os.makedirs(tmp_path / c)
        for s, d in por_semilla.items():
            with open(tmp_path / c / f"crafter_{c}_{s}.json", "w", encoding="utf-8") as f:
                json.dump(d, f)
    salida = tmp_path / "analisis.json"
    monkeypatch.setattr(sys, "argv", ["analiza_crafter.py", str(tmp_path), str(salida)])
    ac.main()
    with open(salida, encoding="utf-8") as f:
        assert json.load(f)["veredicto"] == "MEJORA"
    assert "MEJORA" in capsys.readouterr().out
