"""Paso 5b, iteración 2, tarea 3 (solo información; no se adopta): la variante del suelo de la prueba de lo nuevo,
incentivo = max(PRUEBA_MIN, u) en lugar de u, aplicada en tiempo de ejecución sobre el árbol de la rama sin cambiar su
código. Uso:
    python variante_suelo.py <raiz_rama> <herramienta.py> [argumentos de la herramienta...]
Ejecuta herramientas/<herramienta.py> del árbol de la rama con ``Alimentarse._prob_probar`` sustituido."""
import os
import runpy
import sys

raiz, herramienta = os.path.abspath(sys.argv[1]), sys.argv[2]
sys.path.insert(0, raiz)
sys.path.insert(1, os.path.join(raiz, "herramientas"))

from ida.nucleo.pieza import acotar  # noqa: E402
from ida.s1.reaccionar.estrategias import alimentarse as al  # noqa: E402

Alimentarse = al.Alimentarse


def _prob_probar_suelo(self, ctx, impulso):
    """Como ``Alimentarse._prob_probar`` de la rama (18b6f03), con el factor del incentivo max(PRUEBA_MIN, u)."""
    u = self._intensidad(ctx, impulso) if impulso and self._por_necesidad(ctx) else ctx.soma.hambre()
    incentivo = max(self.PRUEBA_MIN, acotar(u)) if self.INCENTIVO else 1.0
    fuentes = self._fuentes(ctx, impulso)
    if not fuentes:
        return incentivo
    a_la_vista = [o for o in al.objetos(ctx) if o.clase in fuentes]
    disponible = max([o.rasgo("proximidad") * (1.0 - o.rasgo("peligro")) for o in a_la_vista], default=0.0)
    return incentivo * al.probabilidad_de_probar(u, disponible, self.PRUEBA_MIN)


Alimentarse._prob_probar = _prob_probar_suelo
sys.argv = [os.path.join(raiz, "herramientas", herramienta)] + sys.argv[3:]
runpy.run_path(sys.argv[0], run_name="__main__")
