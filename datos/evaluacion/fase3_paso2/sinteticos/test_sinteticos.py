"""Tests pequeños para los sintéticos de las pruebas animales de F1 (fase 3, paso 2).

NO ejecutar en el encargo 45 (la máquina está midiendo el encargo 44).
"""

from __future__ import annotations

from datos.evaluacion.fase3_paso2.sinteticos.medir_sinteticos import (
    validar_devaluacion,
    validar_latente,
    validar_medios_fines,
)


def test_devaluacion_sinteticos_cumplen() -> None:
    r = validar_devaluacion([31, 32], vidas=30)
    assert r["instrumento_ok"] is True


def test_latente_sinteticos_cumplen() -> None:
    r = validar_latente([31, 32], vidas=30)
    assert r["instrumento_ok"] is True


def test_medios_fines_sinteticos_cumplen() -> None:
    r = validar_medios_fines([31, 32], vidas=30)
    assert r["instrumento_ok"] is True
