"""Diagnóstico: juicio y evidencia de cada COMER del primer contacto en un episodio de Crafter."""
import sys, json, runpy
from collections import Counter
raiz, ep = sys.argv[1], int(sys.argv[2])
sys.path.insert(0, raiz)
from ida.nucleo.memoria import Memoria
from ida.nucleo.vocabulario import Verbo
vistos = Counter()
orig = Memoria.aprender
def aprender(self, verbo, clase, *a, **k):
    if verbo == Verbo.COMER and clase in ("planta", "diamante", "mesa", "piedra", "arbol", "hierro", "carbon", "horno"):
        vistos[(clase, str(k.get("juicio")), str(k.get("sin_evidencia")), bool(a[3]) if len(a) > 3 else k.get("exito"))] += 1
    return orig(self, verbo, clase, *a, **k)
Memoria.aprender = aprender
sys.argv = ["traza_crafter.py", raiz, str(ep)]
import io, contextlib
buf = io.StringIO()
with contextlib.redirect_stdout(buf):
    runpy.run_path("traza_crafter.py", run_name="__main__")
print(ep, dict(vistos))
