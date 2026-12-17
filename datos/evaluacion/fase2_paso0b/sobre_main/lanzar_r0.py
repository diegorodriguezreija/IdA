# Nota del 17/12/2026 (encargo 25, F2-3): este guion genera órdenes «ida+asistida» para la extinción con elección
# (EXT en «extincion+eleccion»), una condición que no existe (datos/evaluacion/fase2_paso0/INFORME.md:89). Terminaban
# con KeyError: 'asistida'. No se reescribe: es registro de un paso anterior. Desde el encargo 25, laboratorio.py
# rechaza --eleccion con --asistida con un error claro al leer los argumentos.
"""Lanzador de R0 sobre el main nuevo (encargo 23): copia de ../parte1/lanzar_r0.py con 10 vidas por prueba y semilla (--vidas 10; los legados, sin cambios).

Uso: python lanzar_lab.py <raiz_repo> <carpeta_salida> [procesos]
Semillas 31 y 32, plazo lógico 40. Como máximo ``procesos`` (3) a la vez. Los legados van antes que el instinto.
"""
import os
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor

PY = r"F:\code\IdA\.venv\Scripts\python.exe"
RAIZ, SALIDA = sys.argv[1], sys.argv[2]
PROCESOS = int(sys.argv[3]) if len(sys.argv) > 3 else 3
SEMILLAS = (31, 32)
PLAZO = "40"
VIDAS = "10"
EXT = ("ida", "ida+asistida", "positivo", "borrado", "habituacion", "azar", "referencia_azar")
PRUEBAS = {
    "minigrid": {"extincion": EXT, "extincion+eleccion": EXT,
                 "olvido": ("ida", "positivo", "sin_olvido", "borrado", "azar"),
                 "instinto": ("ida", "positivo", "obediente", "sin_herencia", "azar")},
    "camara": {"extincion": EXT, "extincion+eleccion": EXT,
               "apetito_especifico": ("ida", "positivo", "nutritivo_general", "azar"),
               "olvido": ("ida", "positivo", "sin_olvido", "borrado", "azar"),
               "instinto": ("ida", "positivo", "obediente", "sin_herencia", "azar")},
}
os.makedirs(SALIDA, exist_ok=True)
log_lock = threading.Lock()


def log(msg: str) -> None:
    with log_lock:
        with open(os.path.join(SALIDA, "_lanzador.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def correr(nombre: str, args: list) -> int:
    out = os.path.join(SALIDA, nombre + ".json")
    if os.path.exists(out):
        log(f"ya existe {nombre}")
        return 0
    t0 = time.time()
    cmd = [PY, os.path.join(RAIZ, "herramientas", "laboratorio.py"), *args, "--plazo-logico", PLAZO, "--quiet",
           "--salida", out]
    with open(os.path.join(SALIDA, nombre + ".err"), "w", encoding="utf-8") as err:
        r = subprocess.run(cmd, cwd=RAIZ, stdout=err, stderr=subprocess.STDOUT)
    log(f"{nombre}: código {r.returncode} en {time.time() - t0:.0f} s")
    return r.returncode


def trabajos():
    legados, resto, instinto = [], [], []
    for mundo, pruebas in PRUEBAS.items():
        for s in SEMILLAS:
            legados.append((f"{mundo}_legados_{s}", ["legados", "--mundo", mundo, "--semilla", str(s)]))
            for prueba, agentes in pruebas.items():
                base, _, extra = prueba.partition("+")
                for ag in agentes:
                    agente, _, op = ag.partition("+")
                    nombre = f"{mundo}_{prueba.replace('+', '_')}_{ag.replace('+', '_')}_{s}"
                    args = ["ejecutar", "--mundo", mundo, "--prueba", base, "--agente", agente, "--semilla", str(s), "--vidas", VIDAS]
                    if extra:
                        args.append("--" + extra)
                    if op:
                        args.append("--" + op)
                    if base == "instinto":
                        args += ["--legados", os.path.join(SALIDA, f"{mundo}_legados_{s}.json")]
                        instinto.append((nombre, args))
                    else:
                        resto.append((nombre, args))
    return legados, resto, instinto


def main() -> None:
    legados, resto, instinto = trabajos()
    log(f"inicio: {len(legados) + len(resto) + len(instinto)} trabajos, {PROCESOS} procesos, raíz {RAIZ}")
    with ThreadPoolExecutor(PROCESOS) as ex:
        list(ex.map(lambda t: correr(*t), legados))
        list(ex.map(lambda t: correr(*t), resto + instinto))
    log("fin")


if __name__ == "__main__":
    main()
