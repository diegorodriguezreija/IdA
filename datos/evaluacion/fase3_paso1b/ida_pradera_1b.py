"""Fase 3, paso 1b (encargo 47): vidas de IdA en la pradera con las ablaciones del paso 1b (``ablacion_1b.py``).

Es ``fase3_paso1/ida_pradera.py`` sin cambios, con dos sustituciones: ``aplicar`` (las ablaciones del paso 1b, también
``sin_atencion`` y ``main``) y el contador de caras, que separa por cara las propuestas con peligro (``con_peligro_<cara>``)
y con destino recordado (``con_recordado_<cara>``).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/ida_pradera_1b.py <sin|con> <ablacion> <salida.jsonl> <semilla> <k_desde> <k_hasta>
"""
from __future__ import annotations

import os
import sys
from typing import Any, Dict

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
sys.path.insert(0, os.path.join(AQUI, "..", "fase3_paso1"))

import ida_pradera as ip  # noqa: E402
from ablacion_1b import aplicar  # noqa: E402


def contar_caras(onda: Any, caras: Dict[str, int]) -> None:
    for c in onda.notas.get("caras", []):
        caras[c["cara"]] = caras.get(c["cara"], 0) + 1
        if c["peligro"] >= 0.3:
            caras["con_peligro"] = caras.get("con_peligro", 0) + 1
            caras["con_peligro_" + c["cara"]] = caras.get("con_peligro_" + c["cara"], 0) + 1
        if c.get("recordado"):
            caras["con_recordado"] = caras.get("con_recordado", 0) + 1
            caras["con_recordado_" + c["cara"]] = caras.get("con_recordado_" + c["cara"], 0) + 1


ip.aplicar = aplicar
ip.contar_caras = contar_caras

if __name__ == "__main__":
    ip.main()
