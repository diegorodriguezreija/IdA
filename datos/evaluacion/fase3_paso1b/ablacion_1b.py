"""Fase 3, paso 1b (encargo 47): los interruptores del paso 1 y del paso 1b, para las ablaciones (DISENO.md, «Paso 1b»).

- ``ninguna``: todo encendido (la rama): caras (i) y (ii), B.1 (``Alimentarse.LO_NUEVO_RESPETA_PELIGRO``) y B.4
  (``Objeto.UNO_POR_CLASE``).
- ``sin_i``, ``sin_ii``, ``sin_ambas``: como en el encargo 44 (``fase3_paso1/ablacion.py``), con B.1 y B.4 encendidos.
- ``sin_atencion``: todo menos B.4.
- ``main``: todo apagado (el código de ``main``).
"""
from __future__ import annotations

import os
import sys
from typing import Dict

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fase3_paso1"))
from ablacion import contar_caras  # noqa: E402,F401  (se reexporta para los lanzadores)

ABLACIONES = ("ninguna", "sin_i", "sin_ii", "sin_ambas", "sin_atencion", "main")


def aplicar(ablacion: str) -> Dict[str, bool]:
    from ida.s1.interpretar.objeto import Objeto
    from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
    from ida.s1.reaccionar.estrategias.seguir_en_movimiento import SeguirEnMovimiento
    from ida.s2.reaccionar.estrategias.explorar import Explorar

    if ablacion not in ABLACIONES:
        raise SystemExit(f"ablación desconocida: {ablacion}")
    i = ablacion not in ("sin_i", "sin_ambas", "main")
    ii = ablacion not in ("sin_ii", "sin_ambas", "main")
    peligro = ablacion != "main"
    atencion = ablacion not in ("sin_atencion", "main")
    Alimentarse.ACERCARSE_A_LO_NUEVO = i
    Explorar.BUSCAR_POR_NECESIDAD = ii
    SeguirEnMovimiento.BUSCAR_POR_NECESIDAD = ii
    Alimentarse.LO_NUEVO_RESPETA_PELIGRO = peligro
    Objeto.UNO_POR_CLASE = atencion
    return {"cara_i": i, "cara_ii": ii, "b1_peligro": peligro, "b4_atencion": atencion}
