"""Tests de las reglas de veredicto secuencial D17 y carga de JSONL parcial."""

import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from herramientas.resumen_evaluacion import cargar_evaluacion, veredicto_secuencial  # noqa: E402


def test_veredicto_limpieza() -> None:
    assert veredicto_secuencial("limpieza", None, 0.5, None) == "AÚN NO"
    assert veredicto_secuencial("limpieza", 0.25, -0.1, (-0.9, 0.7)) == "CUMPLE"
    assert veredicto_secuencial("limpieza", 0.50, -0.2, (-1.2, 0.8)) == "SEGUIR"
    assert veredicto_secuencial("limpieza", 0.50, -1.1, (-1.8, -0.4)) == "NO CUMPLE"
    assert veredicto_secuencial("limpieza", 1.00, -0.2, (-1.2, 0.8)) == "NO CUMPLE"


def test_veredicto_mejora() -> None:
    assert veredicto_secuencial("mejora", None, 1.0, None) == "AÚN NO"
    assert veredicto_secuencial("mejora", 0.25, 0.8, (0.1, 1.5)) == "CUMPLE"
    assert veredicto_secuencial("mejora", 0.50, 0.6, (-0.2, 1.4)) == "SEGUIR"
    assert veredicto_secuencial("mejora", 0.50, 0.1, (-0.2, 0.4)) == "NO CUMPLE"
    assert veredicto_secuencial("mejora", 1.00, 0.6, (-0.1, 1.3)) == "NO CUMPLE"


def test_cargar_jsonl_parcial(tmp_path: Path) -> None:
    ruta = tmp_path / "parcial.jsonl"
    lineas = [
        {"episodio": 1, "semilla_base": 31, "contabilidad": "entorno", "pasos": 250, "pasos_entorno": 250, "logros": ["collect_wood"]},
        {"episodio": 2, "semilla_base": 31, "contabilidad": "entorno", "pasos": 300, "pasos_entorno": 300, "logros": []},
    ]
    ruta.write_text("\n".join(json.dumps(x) for x in lineas) + "\n", encoding="utf-8")
    datos = cargar_evaluacion(str(ruta))
    assert datos["semilla_base"] == 31
    assert datos["contabilidad"] == "entorno"
    assert datos["pasos_entorno"] == 550
    assert len(datos["por_episodio"]) == 2


def _eval(semilla: int, logros: list, pasos: int = 100_000) -> dict:
    return {"semilla_base": semilla, "contabilidad": "entorno", "pasos_entorno": pasos, "tasas_logros": {"a": 0.0},
            "por_episodio": [{"logros": lg} for lg in logros]}


def _pares(semillas: tuple = (31, 32, 41, 42), pasos: int = 100_000) -> list:
    ref = [["a"], [], ["a"], [], ["a"], [], ["a"], []] * 5
    return [(_eval(s, ref), _eval(s, ref, pasos)) for s in semillas]


def test_ampliacion_d17_decide_con_cuatro_semillas_y_la_z_de_la_ultima_mirada() -> None:
    from herramientas.resumen_evaluacion import evaluar_ampliacion_d17, generar_tabla_secuencial

    res = evaluar_ampliacion_d17(_pares(), n_boot=100)
    assert res["mirada"] == 1.0 and res["z"] == 2.02 and res["presupuesto"] == 400_000
    assert res["delta"] == 0.0 and res["veredicto"] == "CUMPLE"
    assert "ampliación con cuatro semillas" in generar_tabla_secuencial([("r", "n")] * 4, res)


def test_ampliacion_d17_exige_cuatro_semillas_distintas_y_el_presupuesto_completo() -> None:
    import pytest

    from herramientas.resumen_evaluacion import evaluar_ampliacion_d17

    with pytest.raises(ValueError):
        evaluar_ampliacion_d17(_pares((31, 32)), n_boot=10)
    with pytest.raises(ValueError):
        evaluar_ampliacion_d17(_pares((31, 31, 41, 42)), n_boot=10)
    assert evaluar_ampliacion_d17(_pares(pasos=60_000), n_boot=10)["veredicto"] == "AÚN NO"


def test_ampliacion_d17_no_cumple_si_el_limite_inferior_cruza_el_margen() -> None:
    from herramientas.resumen_evaluacion import evaluar_ampliacion_d17

    pares = _pares()
    for _, nueva in pares:          # la nueva pierde el logro en la mitad de los episodios que lo tenían
        for i, ep in enumerate(nueva["por_episodio"]):
            if ep["logros"] and i % 4 == 0:
                ep["logros"] = []
    res = evaluar_ampliacion_d17(pares, n_boot=200)
    assert res["delta"] < -0.3 and res["veredicto"] == "NO CUMPLE"
