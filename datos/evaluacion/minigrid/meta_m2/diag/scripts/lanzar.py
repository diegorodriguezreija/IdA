"""Lanzador con N trabajadores: lee una lista de órdenes (una por línea: salida.log<TAB>orden) y las ejecuta."""
import subprocess, sys
from concurrent.futures import ThreadPoolExecutor
lista, n = sys.argv[1], int(sys.argv[2])
tareas = [l.rstrip("\n").split("\t", 1) for l in open(lista, encoding="utf-8") if l.strip()]
def correr(t):
    log, orden = t
    with open(log, "w", encoding="utf-8") as fh:
        r = subprocess.run(orden, shell=True, stdout=fh, stderr=subprocess.STDOUT)
    return log, r.returncode
with ThreadPoolExecutor(n) as ex:
    for log, rc in ex.map(correr, tareas):
        print(log, rc, flush=True)
