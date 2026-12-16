"""Lanzador de las mediciones del encargo 16 (fase 2, paso 0b, parte 2), en una sola cola con como mucho 3 procesos.

Uso: python lanzar_parte2.py <raiz_repo> <carpeta_salida> [procesos]

Orden de la cola (la del encargo): A2 (todas las pruebas animales de la fase 1 con las opciones apagadas, semillas 31 y
32; los legados antes que el instinto), C2 (Crafter, semillas 31, 32 y 33, 230 000 pasos, sin herencia, vista oficial,
manual estricto, Equilibrado), B2 (5 réplicas del positivo de la extinción con elección del laboratorio con
--acceso-objeto) y A3 (5 réplicas de la versión S de olvido en los dos mundos: los cuatro sintéticos y los seis con el
contacto forzado). Plazo lógico 40 en todo. Réplica r de la semilla s: Azar(s).derivar(1000000 + r).semilla (la vida k,
Azar(esa).derivar(k), como en el lanzador del laboratorio).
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
sys.path.insert(0, RAIZ)
from ida.nucleo.azar import Azar  # noqa: E402

SEMILLAS = (31, 32)
PLAZO = "40"
REPLICAS = 5
EXT = ("ida", "ida+asistida", "positivo", "borrado", "habituacion", "azar", "referencia_azar")
PRUEBAS_A2 = {
    "minigrid": {"extincion": EXT, "extincion+eleccion": EXT,
                 "olvido": ("ida", "positivo", "sin_olvido", "borrado", "azar"),
                 "instinto": ("ida", "positivo", "obediente", "sin_herencia", "azar")},
    "camara": {"extincion": EXT, "extincion+eleccion": EXT,
               "apetito_especifico": ("ida", "positivo", "nutritivo_general", "azar"),
               "olvido": ("ida", "positivo", "sin_olvido", "borrado", "azar"),
               "instinto": ("ida", "positivo", "obediente", "sin_herencia", "azar")},
}
A3_AGENTES = ("positivo", "sin_olvido", "borrado", "azar") + tuple(
    f"{m}_contacto_{k}" for m in ("borrado", "positivo") for k in (1, 5, 8))
PREFIJO = {"minigrid": "", "camara": "camara_"}
os.makedirs(SALIDA, exist_ok=True)
log_lock = threading.Lock()


def semilla_replica(s: int, r: int) -> int:
    return int(Azar(s).derivar(1000000 + r).semilla)


def log(msg: str) -> None:
    with log_lock:
        with open(os.path.join(SALIDA, "_lanzador.log"), "a", encoding="utf-8") as f:
            f.write(time.strftime("%H:%M:%S ") + msg + "\n")


def correr(nombre: str, herramienta: str, args: list, salida: str) -> int:
    if os.path.exists(salida) or os.path.exists(salida + ".gz"):
        log(f"ya existe {nombre}")
        return 0
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    t0 = time.time()
    cmd = [PY, os.path.join(RAIZ, "herramientas", herramienta), *args, "--plazo-logico", PLAZO, "--quiet", "--salida", salida]
    with open(os.path.splitext(salida)[0] + ".err", "w", encoding="utf-8") as err:
        r = subprocess.run(cmd, cwd=RAIZ, stdout=err, stderr=subprocess.STDOUT)
    log(f"{nombre}: código {r.returncode} en {time.time() - t0:.0f} s")
    return r.returncode


def trabajos():
    a2 = os.path.join(SALIDA, "a2")
    legados, resto, instinto = [], [], []
    for mundo, pruebas in PRUEBAS_A2.items():
        for s in SEMILLAS:
            nombre = f"{mundo}_legados_{s}"
            legados.append((nombre, "laboratorio.py", ["legados", "--mundo", mundo, "--semilla", str(s)],
                            os.path.join(a2, nombre + ".json")))
            for prueba, agentes in pruebas.items():
                base, _, extra = prueba.partition("+")
                for ag in agentes:
                    agente, _, op = ag.partition("+")
                    nombre = f"{mundo}_{prueba.replace('+', '_')}_{ag.replace('+', '_')}_{s}"
                    args = ["ejecutar", "--mundo", mundo, "--prueba", base, "--agente", agente, "--semilla", str(s)]
                    if extra:
                        args.append("--" + extra)
                    if op:
                        args.append("--" + op)
                    t = (nombre, "laboratorio.py", args, os.path.join(a2, nombre + ".json"))
                    if base == "instinto":
                        args += ["--legados", os.path.join(a2, f"{mundo}_legados_{s}.json")]
                        instinto.append(t)
                    else:
                        resto.append(t)
    c2 = [(f"crafter_{s}", "evaluar_crafter.py",
           ["--pasos", "230000", "--semilla", str(s), "--sin-herencia", "--vista", "oficial", "--manual", "estricto",
            "--perfil", "Equilibrado", "--parcial", os.path.join(SALIDA, "c2", f"crafter_main_sh_{s}.jsonl")],
           os.path.join(SALIDA, "c2", f"crafter_main_sh_{s}.json")) for s in (31, 32, 33)]
    b2 = [(f"b2_r{r}_{s}", "laboratorio.py",
           ["ejecutar", "--prueba", "extincion", "--eleccion", "--acceso-objeto", "--agente", "positivo",
            "--semilla", str(semilla_replica(s, r))],
           os.path.join(SALIDA, "b2", f"r{r}", f"extincion_positivo_{s}.json"))
          for r in range(REPLICAS) for s in SEMILLAS]
    a3 = [(f"a3_{mundo}_r{r}_{ag}_{s}", "laboratorio.py",
           ["ejecutar", "--mundo", mundo, "--prueba", "olvido", "--ahorro-s", "--agente", ag,
            "--semilla", str(semilla_replica(s, r))],
           os.path.join(SALIDA, "a3", mundo, f"r{r}", f"{PREFIJO[mundo]}olvido_{ag}_{s}.json"))
          for mundo in ("camara", "minigrid") for r in range(REPLICAS) for ag in A3_AGENTES for s in SEMILLAS]
    return legados, resto + instinto + c2 + b2 + a3


def main() -> None:
    primero, cola = trabajos()
    log(f"inicio: {len(primero) + len(cola)} trabajos, {PROCESOS} procesos, raíz {RAIZ}")
    with ThreadPoolExecutor(PROCESOS) as ex:
        list(ex.map(lambda t: correr(*t), primero))
        list(ex.map(lambda t: correr(*t), cola))
    log("fin")


if __name__ == "__main__":
    main()
