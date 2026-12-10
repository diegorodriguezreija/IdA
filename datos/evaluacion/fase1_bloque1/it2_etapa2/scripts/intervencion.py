"""Diagnóstico: episodio de MiniGrid con el primer contacto activo pero sin poder probar las clases dadas."""
import sys, json, runpy
raiz, entorno, ep, prohibidas = sys.argv[1], sys.argv[2], int(sys.argv[3]), set(sys.argv[4].split(",")) if sys.argv[4] != "-" else set()
sys.path.insert(0, raiz)
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse
orig = Alimentarse._por_probar
Alimentarse._por_probar = lambda self, ctx, com: [o for o in orig(self, ctx, com) if o.clase not in prohibidas]
sys.argv = ["traza_minigrid.py", raiz, entorno, str(ep)] + sys.argv[5:]
runpy.run_path("traza_minigrid.py", run_name="__main__")
