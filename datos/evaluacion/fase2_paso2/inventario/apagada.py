"""Fase 2, paso 2 (encargo 27): ejecuta una herramienta con la memoria de trabajo apagada (``MemoriaTrabajo.ACTIVA`` =
False en este proceso), sin cambiar el código. Para la ablación por identidad (DISENO, D7).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/inventario/apagada.py herramientas/<herramienta>.py <argumentos>
"""
import os
import runpy
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402

MemoriaTrabajo.ACTIVA = False
herramienta = os.path.abspath(sys.argv[1])
sys.argv = [herramienta] + sys.argv[2:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
