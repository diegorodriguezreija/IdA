"""Diagnóstico (solo información): el evaluador de MiniGrid de la rama con un interruptor de la parte C apagado."""
import runpy, sys
raiz, ablacion = sys.argv[1], sys.argv[2]
sys.path.insert(0, raiz)
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
if ablacion == "sin_primer_contacto":
    Alimentarse.PRIMER_CONTACTO = False
elif ablacion == "sin_r11":
    Proposicion.LEY_DEL_EFECTO = False
elif ablacion == "sin_r2":
    Proposicion.INHIBICION = False
sys.argv = [raiz + "/herramientas/evaluar_minigrid.py"] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
