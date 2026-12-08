"""Lanzador de L2c (encargo del 8/12/2026). Uso:
    python lanzar.py <lote> [<lote> ...] --paralelos N
Linajes de desarrollo 201–210, G = 20, plazo lógico 40; firmas sin herencia (MiniGrid 31–32, 50 episodios, niveles 1–3,
con y sin manual; Crafter 31–33, 100 000 pasos). Cada invocación se ejecuta una sola vez; si una falla, no se lanza
ninguna más. Sin reintentos. Los trabajos más largos (Crafter) van primero."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

PY = "C:/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe"
BASE = "C:/Users/aline/Documents/diego/IdA/tmp/l2c"
ARBOL = {"A": BASE + "/wt_A", "B": BASE + "/wt_B", "main": BASE + "/wt_main"}
DK = ["MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"]
LAVA_SIN = ["MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0"]
LAVA_FALSO = ["MiniGrid-LavaGapS7-v0"]
FR = ["MiniGrid-FourRooms-v0"]
SIN = ["--sin-manual"]
FALSO = ["--manual-ablacion", "falso"]


def linajes(arbol, bandera, etiqueta, entornos, extra):
    for s in range(201, 211):
        cmd = ["herramientas/evaluar_minigrid.py", "--semilla", str(s), bandera, "--generaciones", "20",
               "--plazo-logico", "40", "--quiet"] + extra
        for e in entornos:
            cmd += ["--entorno", e]
        yield f"{etiqueta}_{s}", arbol, cmd


def firmas_mg(arbol, etiqueta):
    for n in (1, 2, 3):
        for cond, extra in (("con", []), ("sin", SIN)):
            for s in (31, 32):
                cmd = ["herramientas/evaluar_minigrid.py", "--nivel", str(n), "--episodios", "50", "--semilla", str(s),
                       "--plazo-logico", "40", "--quiet"] + extra
                yield f"mg_{etiqueta}_n{n}_{cond}_{s}", arbol, cmd


def crafter(arbol, etiqueta, semillas):
    for s in semillas:
        cmd = ["herramientas/evaluar_crafter.py", "--pasos", "100000", "--semilla", str(s), "--vista", "oficial",
               "--sin-herencia", "--manual", "estricto", "--perfil", "Equilibrado", "--plazo-logico", "40"]
        yield f"crafter_{etiqueta}_{s}", arbol, cmd


LOTES = {
    "crafter_A": lambda: crafter("A", "A", (31, 32, 33)),
    "firmas_A": lambda: firmas_mg("A", "A"),
    "linajes_A": lambda: [*linajes("A", "--herencia", "A_her_sin", DK + LAVA_SIN + FR, SIN),
                          *linajes("A", "--herencia", "A_her_falso", LAVA_FALSO, FALSO)],
    "linajes_main": lambda: [*linajes("main", "--herencia-control", "main_ctl_sin", DK + LAVA_SIN + FR, SIN),
                             *linajes("main", "--herencia-control", "main_ctl_falso", LAVA_FALSO, FALSO),
                             *linajes("main", "--herencia", "main_her_sin", LAVA_SIN, SIN),
                             *linajes("main", "--herencia", "main_her_falso", LAVA_FALSO, FALSO)],
    "crafter_B": lambda: crafter("B", "B", (31, 32, 33)),
    "firmas_B": lambda: firmas_mg("B", "B"),
    "linajes_B": lambda: [*linajes("B", "--herencia", "B_her_sin", DK + LAVA_SIN, SIN),
                          *linajes("B", "--herencia", "B_her_falso", LAVA_FALSO, FALSO)],
}

fallo = [False]


def correr(lote, nombre, arbol, cmd):
    if fallo[0]:
        return nombre, None, 0.0
    t = time.time()
    salida = f"{BASE}/{lote}/{nombre}.json"
    cmd = [PY] + cmd + ["--salida", salida]
    with open(f"{BASE}/{lote}/{nombre}.log", "w", encoding="utf-8") as log:
        log.write(" ".join(cmd) + f"\n(cwd {ARBOL[arbol]})\n")
        log.flush()
        rc = subprocess.call(cmd, cwd=ARBOL[arbol], stdout=log, stderr=subprocess.STDOUT)
    if rc != 0:
        fallo[0] = True
    return nombre, rc, time.time() - t


if __name__ == "__main__":
    args = sys.argv[1:]
    paralelos = 3
    if "--paralelos" in args:
        i = args.index("--paralelos")
        paralelos = int(args[i + 1])
        del args[i:i + 2]
    trabajos = []
    for lote in args:
        os.makedirs(f"{BASE}/{lote}", exist_ok=True)
        trabajos += [(lote, *t) for t in LOTES[lote]()]
    print(f"{len(trabajos)} trabajos, {paralelos} en paralelo", flush=True)
    with ThreadPoolExecutor(max_workers=paralelos) as ex:
        futuros = [ex.submit(correr, *t) for t in trabajos]
        for f in as_completed(futuros):
            n, rc, dt = f.result()
            print(f"{time.strftime('%H:%M:%S')} {n}: rc={rc} {dt:.0f}s", flush=True)
    print("FALLO" if fallo[0] else "FIN OK", flush=True)
