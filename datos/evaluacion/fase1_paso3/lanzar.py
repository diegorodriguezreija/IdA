"""Lanzador de las mediciones del paso 3 de la fase 1 (ESPECIFICACION.md, etapa 3 y control de humo). Uso:
    python lanzar.py <lote> [<lote> ...] --paralelos N
Variante del lanzador de L2c (rama conducta/linaje-l2c, datos/evaluacion/minigrid/linaje/l2c/lanzar.py) con las
rutas de este paso. Árboles: la rama (worktree F:/code/tmp/ida-p3) y main (worktree F:/code/tmp/ida-p3-main, en
origin/main). Plazo lógico 40 en todo. Cada invocación se ejecuta una sola vez; si una falla, no se lanza ninguna más.
Sin reintentos. Los trabajos más largos van primero dentro de cada lote. Datos en F:/code/tmp/paso3/<lote>/.
Iteración 4: datos en F:/code/tmp/paso3/it4/<lote>/, legados con contraste regenerados con el hash nuevo (lote
``lab_legados``) y lotes ``*_rama`` que solo miden la rama (main se reutiliza de la iteración 3)."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

PY = "F:/code/IdA/.venv/Scripts/python.exe"
BASE = "F:/code/tmp/paso3/it4"
ARBOL = {"rama": "F:/code/tmp/ida-p3", "main": "F:/code/tmp/ida-p3-main"}
LEGADOS_LAB = BASE + "/lab_legados/legados_contraste_{s}.json"
LEGADOS_CAM = BASE + "/cam_legados/legados_camara_{s}.json"
DK = ["MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"]
LAVA_SIN = ["MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0"]
LAVA_FALSO = ["MiniGrid-LavaGapS7-v0"]
FR = ["MiniGrid-FourRooms-v0"]
SIN = ["--sin-manual"]
FALSO = ["--manual-ablacion", "falso"]
LAB = "herramientas/laboratorio.py"
SINT_INSTINTO = ("positivo", "obediente", "sin_herencia", "azar")
PL = ["--plazo-logico", "40"]


def lab(lote_dir, nombre, arbol, args):
    return nombre, arbol, [LAB, *args, "--quiet", "--salida", f"{BASE}/{lote_dir}/{nombre}.json"], False


def instinto(mundo, lote_dir, arbol, agentes, ablaciones=(None,)):
    pref = "camara_" if mundo == "camara" else ""
    leg = LEGADOS_CAM if mundo == "camara" else LEGADOS_LAB
    for s in (31, 32):
        for a in agentes:
            for abl in ablaciones:
                extra = ["--ablacion", abl] if abl else []
                nombre = f"{pref}instinto_{a}{'_' + abl if abl else ''}_{s}"
                yield lab(lote_dir, nombre, arbol, ["ejecutar", "--mundo", mundo, "--prueba", "instinto", "--agente", a,
                                                    "--semilla", str(s), "--legados", leg.format(s=s), *PL, *extra])


def lab_legados():
    for s in (31, 32):
        yield (f"legados_contraste_{s}", "rama", [LAB, "legados", "--contraste", "--semilla", str(s), *PL, "--quiet",
                                                  "--salida", LEGADOS_LAB.format(s=s)], False)


VAR_LAB = range(5010, 5020)
VAR_CAM = range(5040, 5050)
VAR_LEG_LAB = BASE + "/var_legados/legados_contraste_{s}.json"
VAR_LEG_CAM = BASE + "/var_legados/legados_camara_{s}.json"
VR = ["--variante-reservada"]


def var_legados():
    """3e, una sola vez: legados con contraste de donantes de la variante (laboratorio) y de la cámara."""
    for s in VAR_LAB:
        yield (f"legados_contraste_{s}", "rama", [LAB, "legados", "--contraste", "--semilla", str(s), *VR, *PL, "--quiet",
                                                  "--salida", VAR_LEG_LAB.format(s=s)], False)
    for s in VAR_CAM:
        yield (f"legados_camara_{s}", "rama", [LAB, "legados", "--mundo", "camara", "--semilla", str(s), *VR, *PL,
                                               "--quiet", "--salida", VAR_LEG_CAM.format(s=s)], False)


def variantes(mundo, lote_dir):
    """3e, una sola vez: IdA y los sintéticos (para el criterio del instrumento) en la variante reservada."""
    pref, semillas, leg = ("camara_", VAR_CAM, VAR_LEG_CAM) if mundo == "camara" else ("", VAR_LAB, VAR_LEG_LAB)
    for s in semillas:
        for a in ("ida", *SINT_INSTINTO):
            yield lab(lote_dir, f"{pref}instinto_{a}_{s}", "rama",
                      ["ejecutar", "--mundo", mundo, "--prueba", "instinto", "--agente", a, "--semilla", str(s),
                       "--legados", leg.format(s=s), *VR, *PL])


def cam_legados():
    for s in (31, 32):
        yield (f"legados_camara_{s}", "rama", [LAB, "legados", "--mundo", "camara", "--semilla", str(s), *PL, "--quiet",
                                               "--salida", LEGADOS_CAM.format(s=s)], False)


def linajes(arbol, bandera, etiqueta, entornos, extra, generaciones=20, semillas=range(201, 211)):
    for s in semillas:
        cmd = ["herramientas/evaluar_minigrid.py", "--semilla", str(s), bandera, "--generaciones", str(generaciones),
               *PL, "--quiet", *extra]
        for e in entornos:
            cmd += ["--entorno", e]
        yield f"{etiqueta}_{s}", arbol, cmd, True


def crafter(arbol, etiqueta, semillas, pasos, extra=()):
    for s in semillas:
        cmd = ["herramientas/evaluar_crafter.py", "--pasos", str(pasos), "--semilla", str(s), "--vista", "oficial",
               "--manual", "estricto", "--perfil", "Equilibrado", *PL, *extra]
        yield f"crafter_{etiqueta}_{s}", arbol, cmd, True


def superposicion():
    """3c: linaje corto de 10 generaciones (DoorKey) y la 31h de la equivalencia con sus legados, rama y main."""
    for arbol in ("rama",):   # iteración 4: solo la rama
        yield from linajes(arbol, "--herencia", f"doorkey10_{arbol}", ["MiniGrid-DoorKey-8x8-v0"], SIN, 10, (31,))
        yield (f"crafter31h_{arbol}", arbol,
               ["herramientas/evaluar_crafter.py", "--pasos", "3000", "--semilla", "31", "--vista", "oficial",
                "--manual", "estricto", *PL, "--contar", "latidos", "--quiet",
                "--legado-salida", f"{BASE}/superposicion/crafter31h_{arbol}_legados.json"], True)


def regresion():
    """3f: extinción (laboratorio y cámara, sin asistir) y apetito específico (cámara), IdA y sus sintéticos."""
    for s in (31, 32):
        for a in ("ida", "positivo", "borrado", "habituacion", "azar", "referencia_azar"):
            yield lab("regresion", f"extincion_{a}_{s}", "rama",
                      ["ejecutar", "--prueba", "extincion", "--agente", a, "--semilla", str(s), *PL])
            yield lab("regresion", f"camara_extincion_{a}_{s}", "rama",
                      ["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--agente", a, "--semilla", str(s), *PL])
        for a in ("ida", "positivo", "nutritivo_general", "azar"):
            yield lab("regresion", f"camara_apetito_especifico_{a}_{s}", "rama",
                      ["ejecutar", "--mundo", "camara", "--prueba", "apetito_especifico", "--agente", a, "--semilla", str(s), *PL])


def humo_mg(arbol):
    for n in (1, 2, 3):
        for cond, extra in (("con", []), ("sin", SIN)):
            cmd = ["herramientas/evaluar_minigrid.py", "--nivel", str(n), "--episodios", "50", "--semilla", "31", *PL,
                   "--quiet", *extra]
            yield f"mg_{arbol}_n{n}_{cond}_31", arbol, cmd, True


LOTES = {
    "lab_legados": lab_legados,
    "lab_instinto": lambda: [*instinto("minigrid", "lab_instinto", "rama", ("ida",), (None, "sin_herencia", "sin_previo")),
                             *instinto("minigrid", "lab_instinto", "rama", SINT_INSTINTO)],
    "cam_legados": cam_legados,
    "cam_instinto": lambda: [*instinto("camara", "cam_instinto", "rama", ("ida",), (None, "sin_herencia", "sin_previo")),
                             *instinto("camara", "cam_instinto", "rama", SINT_INSTINTO)],
    "superposicion": superposicion,
    "linajes_rama": lambda: [*linajes("rama", "--herencia", "rama_her_sin", DK + LAVA_SIN + FR, SIN),
                             *linajes("rama", "--herencia", "rama_her_falso", LAVA_FALSO, FALSO)],
    "linajes_main": lambda: [*linajes("main", "--herencia", "main_her_sin", DK + LAVA_SIN + FR, SIN),
                             *linajes("main", "--herencia", "main_her_falso", LAVA_FALSO, FALSO),
                             *linajes("main", "--herencia-control", "main_ctl_sin", DK + LAVA_SIN + FR, SIN),
                             *linajes("main", "--herencia-control", "main_ctl_falso", LAVA_FALSO, FALSO)],
    "humo_crafter": lambda: [*crafter("rama", "rama", (31, 32, 33), 20000), *crafter("main", "main", (31, 32, 33), 20000)],
    "humo_mg": lambda: [*humo_mg("rama"), *humo_mg("main")],
    "humo_mg_32": lambda: [(n.replace("_31", "_32"), a, [x if x != "31" else "32" for x in c], t)
                           for n, a, c, t in [*humo_mg("rama"), *humo_mg("main")]],
    "regresion": regresion,
    "var_legados": var_legados,
    "var_lab": lambda: list(variantes("minigrid", "var_lab")),
    "var_cam": lambda: list(variantes("camara", "var_cam")),
    "humo_crafter_rama": lambda: list(crafter("rama", "rama", (31, 32, 33), 20000)),
    "humo_mg_rama": lambda: list(humo_mg("rama")),
    "humo_mg_32_rama": lambda: [(n.replace("_31", "_32"), a, [x if x != "31" else "32" for x in c], t)
                                for n, a, c, t in humo_mg("rama")],
}

fallo = [False]


def correr(lote, nombre, arbol, cmd, con_salida):
    if fallo[0]:
        return nombre, None, 0.0
    t = time.time()
    cmd = [PY] + cmd + (["--salida", f"{BASE}/{lote}/{nombre}.json"] if con_salida else [])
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
