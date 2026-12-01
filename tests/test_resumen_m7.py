"""Pruebas unitarias para ``herramientas/resumen_m7.py``."""

from herramientas.resumen_m7 import _score, resumir_m7


def test_resumir_m7_agrega_score_reward_y_metricas():
    """Verifica el cálculo global de Score, std de semillas, Reward y causas sobre dos semillas sintéticas."""
    logros_todos = [f"logro_{i}" for i in range(22)]
    d1 = {
        "semilla_base": 1,
        "score": 10.0,
        "latidos_cortados": 0,
        "tasas_logros": dict.fromkeys(logros_todos, 0.0),
        "por_episodio": [
            {"pasos": 100, "pasos_entorno": 102, "latidos": 100, "vivo": False,
             "causa_muerte": "zombi", "recompensa": 2.0, "logros": ["logro_0"]},
            {"pasos": 200, "pasos_entorno": 204, "latidos": 200, "vivo": False,
             "causa_muerte": "sed", "recompensa": 4.0, "logros": ["logro_0", "logro_1"]},
        ],
    }
    d2 = {
        "semilla_base": 2,
        "score": 20.0,
        "latidos_cortados": 1,
        "tasas_logros": dict.fromkeys(logros_todos, 0.0),
        "por_episodio": [
            {"pasos": 300, "pasos_entorno": 306, "latidos": 300, "vivo": True,
             "causa_muerte": None, "recompensa": 6.0, "logros": ["logro_0", "logro_1", "logro_2"]},
        ],
    }

    res = resumir_m7([d1, d2], n_boot=100, semilla_boot=7)
    assert res["episodios"] == 3
    assert res["pasos_entorno"] == 612
    assert res["latidos"] == 600
    assert res["latidos_cortados"] == 1
    assert res["causas_muerte"] == {"cortado por presupuesto": 1, "sed": 1, "zombi": 1}

    tasas_esperadas = [100.0, 200.0 / 3.0, 100.0 / 3.0] + [0.0] * 19
    assert res["score"] == round(_score(tasas_esperadas), 2)
    # std([10.0, 20.0]) = 7.071... -> 7.07
    assert res["score_std_semillas"] == 7.07
    # Reward media global = (2 + 4 + 6) / 3 = 4.0; medias por semilla = [3.0, 6.0] -> std = 2.1213
    assert res["recompensa_media"] == 4.0
    assert res["recompensa_std_semillas"] == 2.1213
