"""Fase 2, paso 2 (encargo 27), iteración de diseño 2: ejecuta una herramienta con los dos interruptores fijados en este
proceso, sin cambiar el código: ``MemoriaTrabajo.ACTIVA`` (la memoria) y ``Alimentarse.GANANCIA_NETA`` (la comparación).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/iter2/medicion/interruptores.py <memoria 0|1> <comparacion 0|1> \
        herramientas/<herramienta>.py <argumentos>
"""
import os
import runpy
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402

MemoriaTrabajo.ACTIVA = sys.argv[1] == "1"
Alimentarse.GANANCIA_NETA = sys.argv[2] == "1"
print(f"[interruptores] MemoriaTrabajo.ACTIVA={MemoriaTrabajo.ACTIVA} Alimentarse.GANANCIA_NETA={Alimentarse.GANANCIA_NETA}",
      file=sys.stderr)
herramienta = os.path.abspath(sys.argv[3])
sys.argv = [herramienta] + sys.argv[4:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
