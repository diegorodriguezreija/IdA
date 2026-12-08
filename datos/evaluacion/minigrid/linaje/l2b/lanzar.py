"""Lanzador de linajes de desarrollo de L2b (201–210, G = 20, plazo lógico 40). Uso:
    python lanzar.py <lote> <paralelos>
Cada invocación se ejecuta una sola vez; si una falla, no se lanza ninguna más. Sin reintentos."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

PY = "C:/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe"
BASE = "C:/Users/aline/Documents/diego/IdA/tmp/l2b"
ARBOL = {
    "efeafe3": BASE + "/wt_efeafe3",
    "main": BASE + "/wt_main",
    "l2b": "C:/Users/aline/Documents/diego/IdA/IdA",
}
DK = ["MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"]
LAVA_SIN = ["MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0"]
LAVA_FALSO = ["MiniGrid-LavaGapS7-v0"]
FR = ["MiniGrid-FourRooms-v0"]

# lote -> lista de (etiqueta, árbol, bandera, entornos, extra)
LOTES = {
    "ablacion": [
        ("dk_efeafe3_her", "efeafe3", "--herencia", DK, ["--sin-manual"]),
        ("dk_main_ctl", "main", "--herencia-control", DK, ["--sin-manual"]),
        ("dk_main_her", "main", "--herencia", DK, ["--sin-manual"]),
    ],
}


def trabajos(lote):
    for etiqueta, arbol, bandera, entornos, extra in LOTES[lote]:
        for semilla in range(201, 211):
            nombre = f"{etiqueta}_{semilla}"
            cmd = [PY, "herramientas/evaluar_minigrid.py", "--semilla", str(semilla), bandera, "--generaciones", "20",
                   "--plazo-logico", "40", "--quiet", "--salida", f"{BASE}/{lote}/{nombre}.json"] + extra
            for e in entornos:
                cmd += ["--entorno", e]
            yield nombre, ARBOL[arbol], cmd


fallo = [False]


def correr(lote, nombre, cwd, cmd):
    if fallo[0]:
        return nombre, None, 0.0
    t = time.time()
    with open(f"{BASE}/{lote}/{nombre}.log", "w", encoding="utf-8") as log:
        log.write(" ".join(cmd) + f"\n(cwd {cwd})\n")
        log.flush()
        rc = subprocess.call(cmd, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)
    if rc != 0:
        fallo[0] = True
    return nombre, rc, time.time() - t


if __name__ == "__main__":
    lote = sys.argv[1]
    os.makedirs(f"{BASE}/{lote}", exist_ok=True)
    with ThreadPoolExecutor(max_workers=int(sys.argv[2]) if len(sys.argv) > 2 else 3) as ex:
        futuros = [ex.submit(correr, lote, n, cwd, c) for n, cwd, c in trabajos(lote)]
        for f in as_completed(futuros):
            n, rc, dt = f.result()
            print(f"{time.strftime('%H:%M:%S')} {n}: rc={rc} {dt:.0f}s", flush=True)
    print("FALLO" if fallo[0] else "FIN OK", flush=True)
