import sys, tempfile
from pathlib import Path
sys.path.insert(0, ".")
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.s1.reaccionar.estrategias import Alimentarse
from ida.ejecutor import ejecutar
def vida(semilla, latidos=300):
    out = []
    def al(o, onda, reg):
        out.append((onda.ciclo, o.soma.valores()))
    with tempfile.TemporaryDirectory() as d:
        ejecutar("minimo", latidos=latidos, semilla=semilla, consola=False, datos=d, al_latir=al, nivel="vital", plazo_logico=40, tabula_rasa=True)
    return len(out)
for nombre, (le, inh, pc) in {"todo": (1,1,1), "sin_r11": (0,1,1), "sin_r2": (1,0,1), "sin_pc": (1,1,0), "nada": (0,0,0)}.items():
    Proposicion.LEY_DEL_EFECTO, Proposicion.INHIBICION, Alimentarse.PRIMER_CONTACTO = bool(le), bool(inh), bool(pc)
    print(nombre, [vida(s) for s in (5, 6, 7, 8)])
