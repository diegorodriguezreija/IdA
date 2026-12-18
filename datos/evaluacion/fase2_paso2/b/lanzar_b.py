"""Lanzador de la parte B (encargo 27): lo apagado en el laboratorio.

Uso: python lanzar_b.py <carpeta_salida> <vidas_por_semilla> <condicion>[,<condicion>...] [procesos]

Condiciones: main (ninguno), e1 (buffer), e5 (evocacion), e6 (repaso), e156 (los tres). Semillas 31 y 32, agente
``ida``, plazo lógico 40, laboratorio (``minigrid``). Como mucho 3 procesos. Un fichero que ya existe no se repite.
Registro en ``_lanzador.log``.
"""
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
PY = os.path.join(RAIZ, ".venv", "Scripts", "python.exe")
GUION = os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "b", "ejecutar_mecanismos.py")
MECS = {"main": "ninguno", "e1": "buffer", "e5": "evocacion", "e6": "repaso", "e156": "buffer,evocacion,repaso"}
SALIDA, VIDAS = sys.argv[1], sys.argv[2]
CONDS = sys.argv[3].split(",")
PROCESOS = min(3, int(sys.argv[4]) if len(sys.argv) > 4 else 3)
os.makedirs(SALIDA, exist_ok=True)
lock = threading.Lock()


def log(msg: str) -> None:
    with lock, open(os.path.join(SALIDA, "_lanzador.log"), "a", encoding="utf-8") as f:
        f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def correr(cond: str, s: int) -> int:
    nombre = f"rd_minigrid_{cond}_{s}"
    out = os.path.join(SALIDA, nombre + ".json")
    if os.path.exists(out + ".gz"):
        log(f"ya existe {nombre}")
        return 0
    t0 = time.time()
    cmd = [PY, GUION, MECS[cond], "ejecutar", "--mundo", "minigrid", "--agente", "ida", "--semilla", str(s),
           "--vidas", VIDAS, "--plazo-logico", "40", "--quiet", "--salida", out]
    with open(os.path.join(SALIDA, nombre + ".err"), "w", encoding="utf-8") as err:
        r = subprocess.run(cmd, cwd=RAIZ, stdout=err, stderr=subprocess.STDOUT)
    log(f"{nombre}: código {r.returncode} en {time.time() - t0:.0f} s")
    return r.returncode


trabajos = [(c, s) for c in CONDS for s in (31, 32)]
log(f"inicio: {len(trabajos)} trabajos, {VIDAS} vidas por semilla, {PROCESOS} procesos, raíz {RAIZ}")
with ThreadPoolExecutor(PROCESOS) as ex:
    codigos = list(ex.map(lambda t: correr(*t), trabajos))
log(f"fin: {sum(1 for c in codigos if c != 0)} con error")
