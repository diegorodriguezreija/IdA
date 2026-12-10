"""Diagnóstico: el primer contacto actúa, pero su COMER no deja rastro en la memoria (separa lo físico de lo aprendido):
tras aprender, se restauran las proposiciones de la clase y su registro (COMER, clase) a como estaban."""
import sys, runpy, copy
raiz = sys.argv[1]
sys.path.insert(0, raiz)
from ida.nucleo.vocabulario import Verbo
from ida.nucleo.memoria import Memoria
clases = {"pared", "llave", "puerta_con_llave", "bola", "puerta"}
orig = Memoria.aprender
def aprender(self, verbo, clase, *a, **k):
    if not (verbo == Verbo.COMER and clase in clases):
        return orig(self, verbo, clase, *a, **k)
    saber = {kk: copy.deepcopy(v) for kk, v in self.saber.items() if kk[0] == clase}
    reg = copy.deepcopy(self.registros.get((verbo, clase)))
    r = orig(self, verbo, clase, *a, **k)
    for kk in [kk for kk in self.saber if kk[0] == clase]:
        if kk in saber: self.saber[kk] = saber[kk]
        else: del self.saber[kk]
    if reg is None: self.registros.pop((verbo, clase), None)
    else: self.registros[(verbo, clase)] = reg
    return r
Memoria.aprender = aprender
sys.argv = ["traza_minigrid.py"] + sys.argv[1:]
runpy.run_path("traza_minigrid.py", run_name="__main__")
