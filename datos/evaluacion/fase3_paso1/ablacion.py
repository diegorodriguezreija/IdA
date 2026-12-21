"""Fase 3, paso 1 (encargo 44): los interruptores de las dos caras, apagados en este proceso para las ablaciones.

- ``ninguna``: todo encendido (la rama).
- ``sin_i``: sin la cara (i) (``Alimentarse.ACERCARSE_A_LO_NUEVO``).
- ``sin_ii``: sin la cara (ii), sus dos partes (``Explorar`` y ``SeguirEnMovimiento``, ``BUSCAR_POR_NECESIDAD``).
- ``sin_ambas``: las dos apagadas (= ``main``, salvo el registro de la pradera).
"""
from __future__ import annotations

from typing import Dict

ABLACIONES = ("ninguna", "sin_i", "sin_ii", "sin_ambas")


def aplicar(ablacion: str) -> Dict[str, bool]:
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    from ida.s1.reaccionar.estrategias.seguir_en_movimiento import SeguirEnMovimiento
    from ida.s2.reaccionar.estrategias.explorar import Explorar

    if ablacion not in ABLACIONES:
        raise SystemExit(f"ablación desconocida: {ablacion}")
    i = ablacion not in ("sin_i", "sin_ambas")
    ii = ablacion not in ("sin_ii", "sin_ambas")
    Alimentarse.ACERCARSE_A_LO_NUEVO = i
    Explorar.BUSCAR_POR_NECESIDAD = ii
    SeguirEnMovimiento.BUSCAR_POR_NECESIDAD = ii
    return {"cara_i": i, "cara_ii": ii}


def contar_caras(onda, caras: Dict[str, int]) -> None:  # type: ignore[no-untyped-def]
    """Suma las notas de las caras del latido; aparte, las que se dieron con peligro ≥ 0,3 o con destino recordado."""
    for c in onda.notas.get("caras", []):
        caras[c["cara"]] = caras.get(c["cara"], 0) + 1
        if c["peligro"] >= 0.3:
            caras["con_peligro"] = caras.get("con_peligro", 0) + 1
        if c.get("recordado"):
            caras["con_recordado"] = caras.get("con_recordado", 0) + 1
