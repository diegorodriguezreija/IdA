"""Lanzador del encargo 25 (fase 2, paso 0b, parte 1): la comprobación del instrumento ajustado (paso 1) y B1 (paso 2).

Uso: python lanzar.py <raiz_worktree> <carpeta_salida> <sint|b1> [procesos]

- sint: réplicas r = 0..4, semillas 31 y 32, 60 vidas, los dos mundos (el laboratorio primero, por ser el más largo),
  la base pareada y los 9 sintéticos del encargo: ``laboratorio_rd.py ejecutar --replica r``.
- b1: IdA de main y la base pareada (sin réplica), semillas 31 y 32, 60 vidas, plazo lógico 40, los dos mundos.
Como mucho ``procesos`` (3) a la vez. Un fichero que ya existe no se repite. Registro en ``_lanzador.log``.
"""
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

PY = r"F:\code\IdA\.venv\Scripts\python.exe"
RAIZ, SALIDA, MODO = sys.argv[1], sys.argv[2], sys.argv[3]
PROCESOS = min(3, int(sys.argv[4]) if len(sys.argv) > 4 else 3)
MUNDOS = ("minigrid", "camara")
SEMILLAS = (31, 32)
VIDAS = "60"
PLAZO = "40"
REPLICAS = 5
SINTETICOS = ("sin_memoria", "capacidad_2", "perfecta", "decaimiento", "motiv_nulo", "un_lugar", "motiv_cap2",
              "ruido_cap2", "ruido_cap4")
os.makedirs(SALIDA, exist_ok=True)
log_lock = threading.Lock()


def log(msg: str) -> None:
    with log_lock:
        with open(os.path.join(SALIDA, "_lanzador.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def correr(nombre: str, args: list) -> int:
    out = os.path.join(SALIDA, nombre + ".json")
    if os.path.exists(out + ".gz"):
        log(f"ya existe {nombre}")
        return 0
    t0 = time.time()
    cmd = [PY, os.path.join(RAIZ, "herramientas", "laboratorio_rd.py"), *args, "--quiet", "--salida", out]
    with open(os.path.join(SALIDA, nombre + ".err"), "w", encoding="utf-8") as err:
        r = subprocess.run(cmd, cwd=RAIZ, stdout=err, stderr=subprocess.STDOUT)
    log(f"{nombre}: código {r.returncode} en {time.time() - t0:.0f} s")
    return r.returncode


def trabajos() -> list:
    lista = []
    for mundo in MUNDOS:
        if MODO == "b1":
            for s in SEMILLAS:
                for ag in ("ida", "base"):
                    args = ["ejecutar", "--mundo", mundo, "--agente", ag, "--semilla", str(s), "--vidas", VIDAS]
                    if ag == "ida":
                        args += ["--plazo-logico", PLAZO]
                    lista.append((f"rd_{mundo}_{ag}_b1_{s}", args))
        else:
            for r in range(REPLICAS):
                for s in SEMILLAS:
                    for ag in ("base",) + SINTETICOS:
                        lista.append((f"rd_{mundo}_{ag}_r{r:02d}_{s}",
                                      ["ejecutar", "--mundo", mundo, "--agente", ag, "--semilla", str(s),
                                       "--vidas", VIDAS, "--replica", str(r)]))
    return lista


def main() -> None:
    lista = trabajos()
    log(f"inicio {MODO}: {len(lista)} trabajos, {PROCESOS} procesos, mundos {list(MUNDOS)}, raíz {RAIZ}")
    with ThreadPoolExecutor(PROCESOS) as ex:
        codigos = list(ex.map(lambda t: correr(*t), lista))
    log(f"fin: {sum(1 for c in codigos if c != 0)} con error")


if __name__ == "__main__":
    main()
