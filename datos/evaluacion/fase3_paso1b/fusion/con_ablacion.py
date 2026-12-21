"""Fase 3, paso 1b, decisión de fusión (encargo 52): ejecuta una herramienta (``evaluar_crafter.py``,
``evaluar_minigrid.py``) con los interruptores de una ablación del paso 1b, en el mismo proceso.

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/fusion/con_ablacion.py <ablación> herramientas/<script>.py [args]
Versiones del encargo: rama = ``ninguna``, solo_i = ``sin_ii``, solo_ii = ``sin_i``.
"""
import os
import runpy
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, ".."))
from ablacion_1b import aplicar  # noqa: E402

if __name__ == "__main__":
    ablacion, script = sys.argv[1], sys.argv[2]
    print("interruptores:", aplicar(ablacion), flush=True)
    sys.argv = [script] + sys.argv[3:]
    sys.path.insert(0, os.path.dirname(os.path.abspath(script)))
    runpy.run_path(script, run_name="__main__")
