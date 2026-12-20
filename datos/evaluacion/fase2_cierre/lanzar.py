"""Cierre de la fase 2 (encargo 42): lanza las mediciones del panel, 3 procesos como máximo, en el orden del encargo y con una
barrera entre celdas. Para si una ejecución falla o corta un latido. No repite una orden ya terminada.

Uso: lanzar.py <árbol rama> <árbol ablación> <carpeta de datos> [celda ...]     (celdas: minigrid regresion memorys7 crafter pradera)
Para cancelar: primero este proceso (su PID está en <carpeta>/lanzador.pid) y después los hijos."""
import json
import os
import subprocess
import sys
import time

AQUI = os.path.dirname(os.path.abspath(__file__))
ARBOL = {"rama": os.path.abspath(sys.argv[1]), "ablacion": os.path.abspath(sys.argv[2])}
T = os.path.abspath(sys.argv[3])
CONFS = ("rama", "ablacion")
TAREAS = ("KeyCorridorS3R2", "KeyCorridorS3R3", "BlockedUnlockPickup", "UnlockPickup", "ObstructedMaze-1Dl")
RESERVADAS = ("KeyCorridorS3R3", "BlockedUnlockPickup", "ObstructedMaze-1Dl")
MG = ["--episodios", "200", "--plazo-logico", "40", "--quiet"]


def ordenes(celda):
    """(conf, nombre, argumentos de medir_panel.py tras el fichero de vidas)."""
    for c in CONFS if celda == "regresion" else ():
        yield c, "regresion", ["regresion", "ajedrez", "snake"]
    if celda == "minigrid":
        for s in range(89, 93):
            for t in TAREAS:
                for c in CONFS:
                    yield c, f"{t}_{s}", ["herramienta", "evaluar_minigrid", "--entorno", f"MiniGrid-{t}-v0", "--semilla", str(s), *MG,
                                          *(["--reservada"] if t in RESERVADAS else []), "--salida", f"{T}/{celda}/{c}/{t}_{s}.json"]
    if celda == "memorys7":
        for s in (31, 32):
            for c in CONFS:
                yield c, f"MemoryS7_{s}", ["herramienta", "evaluar_minigrid", "--entorno", "MiniGrid-MemoryS7-v0", "--semilla", str(s), *MG,
                                           "--salida", f"{T}/{celda}/{c}/MemoryS7_{s}.json"]
    if celda == "crafter":
        for s in range(125, 132):
            for c in CONFS:
                yield c, str(s), ["herramienta", "evaluar_crafter", "--pasos", "230000", "--semilla", str(s), "--sin-herencia", "--vista", "oficial",
                                  "--manual", "estricto", "--perfil", "Equilibrado", "--plazo-logico", "40", "--quiet",
                                  "--salida", f"{T}/{celda}/{c}/crafter_{c}_{s}.json"]
    if celda == "pradera":
        for s in range(6000, 6010):
            for c in CONFS:
                yield c, str(s), ["pradera", str(s), "30", f"{T}/{celda}/{c}/pradera_{s}.json"]


def anota(texto):
    linea = f"{time.strftime('%d/%m %H:%M:%S')} {texto}"
    print(linea, flush=True)
    with open(os.path.join(T, "lanzador.log"), "a", encoding="utf-8") as f:
        f.write(linea + "\n")


def correcta(vidas):
    if not os.path.exists(vidas):
        return False
    with open(vidas, encoding="utf-8") as f:
        return json.load(f)["cortados"] == 0


def ejecuta(celda):
    cola, vivos, fallo = list(ordenes(celda)), [], False
    while vivos or (cola and not fallo):
        while cola and len(vivos) < 3 and not fallo:
            c, n, args = cola.pop(0)
            d = os.path.join(T, celda, c)
            os.makedirs(d, exist_ok=True)
            vidas = os.path.join(d, f"vidas_{n}.json")
            if correcta(vidas):
                continue
            log = open(os.path.join(d, f"log_{n}.txt"), "w", encoding="utf-8")
            p = subprocess.Popen([sys.executable, os.path.join(AQUI, "medir_panel.py"), c, vidas, *args], cwd=ARBOL[c], stdout=log,
                                 stderr=subprocess.STDOUT, env={**os.environ, "IDA_RAIZ": ARBOL[c], "PYTHONIOENCODING": "utf-8"},
                                 creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0))
            vivos.append((p, c, n, vidas, log, time.time()))
        time.sleep(1)
        for v in [v for v in vivos if v[0].poll() is not None]:
            vivos.remove(v)
            p, c, n, vidas, log, t0 = v
            log.close()
            bien = p.returncode == 0 and correcta(vidas)
            anota(f"{celda} {c} {n} salida={p.returncode} {'0 cortados' if bien else 'FALLA'} en {time.time() - t0:.0f} s")
            fallo = fallo or not bien
    return not fallo


def main():
    os.makedirs(T, exist_ok=True)
    with open(os.path.join(T, "lanzador.pid"), "w") as f:
        f.write(str(os.getpid()))
    for celda in sys.argv[4:] or ("minigrid", "regresion", "memorys7", "crafter", "pradera"):
        anota(f"INICIO {celda}")
        if not ejecuta(celda):
            anota(f"PARADA en {celda}")
            return 1
        anota(f"FIN {celda}")
    anota("LOTE TERMINADO")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
