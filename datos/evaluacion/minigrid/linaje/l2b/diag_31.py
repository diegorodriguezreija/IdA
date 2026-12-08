"""Diagnóstico (semilla 31, no es una puerta): linaje con herencia de main quitando una parte del legado al heredar.
Uso (cwd = worktree de main): python diag_31.py <parte|ninguna> <entorno> <salida.json>"""
import os
import sys

RAIZ = os.getcwd()
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

from ida.nucleo.memoria import Memoria  # noqa: E402

parte = sys.argv[1]
_heredar = Memoria.heredar


def heredar_sin(self, legado, tasa=1.0):
    if parte != "ninguna":
        legado = {k: v for k, v in legado.items() if k != parte}
    return _heredar(self, legado, tasa)


Memoria.heredar = heredar_sin

import evaluar_minigrid  # noqa: E402

sys.exit(evaluar_minigrid.main(["--semilla", "31", "--herencia", "--generaciones", "20", "--plazo-logico", "40", "--quiet",
                                "--sin-manual", "--entorno", sys.argv[2], "--salida", sys.argv[3]]))
