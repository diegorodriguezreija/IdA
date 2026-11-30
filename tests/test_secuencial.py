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
