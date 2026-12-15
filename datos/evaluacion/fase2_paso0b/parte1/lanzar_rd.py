"""Lanzador de la respuesta demorada (fase 2, paso 0b, parte 1): R2 (sintéticos en el aparato) y B1 (IdA de main).

Uso: python lanzar_rd.py <raiz_repo> <carpeta_salida> <r2|b1> [procesos] [mundos separados por comas] [réplicas]

- r2: para cada mundo, réplica r = 0..réplicas − 1 (20 por defecto; el laboratorio, 5 por decisión del autor), semilla 31 y 32 y agente (la base y los 15 sintéticos de la especificación),
  60 vidas: ``laboratorio_rd.py ejecutar --replica r``. 120 vidas por réplica y agente.
- b1: IdA y la base pareada, semillas 31 y 32, 60 vidas cada una (120 por mundo), plazo lógico 40.
Como mucho ``procesos`` (3) a la vez. Un fichero que ya existe no se repite. Registro en ``_lanzador.log``.
"""
import json
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

PY = r"F:\code\IdA\.venv\Scripts\python.exe"
RAIZ, SALIDA, MODO = sys.argv[1], sys.argv[2], sys.argv[3]
PROCESOS = int(sys.argv[4]) if len(sys.argv) > 4 else 3
MUNDOS = sys.argv[5].split(",") if len(sys.argv) > 5 else ["camara", "minigrid"]
SEMILLAS = (31, 32)
VIDAS = "60"
PLAZO = "40"
REPLICAS = int(sys.argv[6]) if len(sys.argv) > 6 else 20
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
        carpeta = (os.path.join(RAIZ, "ida", "mundos", "camara", "pruebas") if mundo == "camara"
                   else os.path.join(RAIZ, "ida", "mundos", "minigrid", "laboratorio", "pruebas"))
        with open(os.path.join(carpeta, "respuesta_demorada.json"), encoding="utf-8") as f:
            agentes = ["base"] + list(json.load(f)["sinteticos"]["agentes"])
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
                    for ag in agentes:
                        lista.append((f"rd_{mundo}_{ag}_r{r:02d}_{s}",
                                      ["ejecutar", "--mundo", mundo, "--agente", ag, "--semilla", str(s),
                                       "--vidas", VIDAS, "--replica", str(r)]))
    return lista


def main() -> None:
    lista = trabajos()
    log(f"inicio {MODO}: {len(lista)} trabajos, {PROCESOS} procesos, mundos {MUNDOS}, raíz {RAIZ}")
    with ThreadPoolExecutor(PROCESOS) as ex:
        codigos = list(ex.map(lambda t: correr(*t), lista))
    log(f"fin: {sum(1 for c in codigos if c != 0)} con error")


if __name__ == "__main__":
    main()
