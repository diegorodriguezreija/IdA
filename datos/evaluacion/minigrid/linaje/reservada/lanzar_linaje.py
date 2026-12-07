"""Lanzador de la evaluación reservada del linaje (PROTOCOLO_LINAJE.md). Cada invocación se ejecuta una sola vez;
si una falla, no se lanza ninguna más (las que ya corren terminan). Sin reintentos."""
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

REPO = "C:/Users/aline/Documents/diego/IdA/IdA"
PY = REPO + "/.venv/Scripts/python.exe"
OUT = "C:/Users/aline/Documents/diego/IdA/tmp/linaje"
COND = {
    "c1": (["MiniGrid-LavaCrossingS9N2-v0", "MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0", "MiniGrid-FourRooms-v0",
            "MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"], ["--sin-manual"]),
    "c2": (["MiniGrid-LavaCrossingS9N2-v0", "MiniGrid-LavaGapS7-v0"], ["--manual-ablacion", "falso"]),
}
BRAZO = {"her": "--herencia", "ctl": "--herencia-control"}

trabajos = []
for c, (entornos, extra) in COND.items():
    for semilla in range(3100, 3110):
        for b, bandera in BRAZO.items():
            nombre = f"{c}_{b}_{semilla}"
            cmd = [PY, "herramientas/evaluar_minigrid.py", "--semilla", str(semilla), "--semilla-reservada", "linaje",
                   "--reservada", bandera, "--generaciones", "20", "--plazo-logico", "40", "--quiet",
                   "--salida", f"{OUT}/{nombre}.json"] + extra
            for e in entornos:
                cmd += ["--entorno", e]
            trabajos.append((nombre, cmd))

fallo = [False]


def correr(nombre, cmd):
    if fallo[0]:
        return nombre, None, 0.0
    t = time.time()
    with open(f"{OUT}/{nombre}.log", "w", encoding="utf-8") as log:
        log.write(" ".join(cmd) + "\n")
        log.flush()
        rc = subprocess.call(cmd, cwd=REPO, stdout=log, stderr=subprocess.STDOUT)
    if rc != 0:
        fallo[0] = True
    return nombre, rc, time.time() - t


with ThreadPoolExecutor(max_workers=int(sys.argv[1]) if len(sys.argv) > 1 else 3) as ex:
    futuros = [ex.submit(correr, n, c) for n, c in trabajos]
    for f in as_completed(futuros):
        n, rc, dt = f.result()
        print(f"{time.strftime('%H:%M:%S')} {n}: rc={rc} {dt:.0f}s", flush=True)
print("FALLO" if fallo[0] else "FIN OK", flush=True)
