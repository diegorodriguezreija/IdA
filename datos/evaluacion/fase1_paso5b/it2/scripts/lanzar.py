"""Lanzador de las mediciones del paso 5b (F1-8: el primer contacto frente a la curiosidad). Uso:
    python lanzar.py <lote> [<lote> ...] --paralelos N
Variante del lanzador del paso 4 (datos/evaluacion/fase1_paso4/lanzar.py) con las rutas de este paso. Árboles: la rama
(worktree tmp/p5b/wt_f18, conducta/f1-8-primer-contacto) y main (worktree tmp/p5b/wt_main, en origin/main 1f4a64b).
Plazo lógico 40 en todo. Cada invocación se ejecuta una sola vez; si una falla, no se lanza ninguna más. Sin reintentos.
Datos en tmp/p5b/datos/<lote>/; se copian al repositorio al final."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

PY = "C:/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe"
RAIZ_TMP = "C:/Users/aline/Documents/diego/IdA/tmp/p5b"
ARBOL = {"rama": RAIZ_TMP + "/wt_f18", "main": RAIZ_TMP + "/wt_main", "linaje": RAIZ_TMP + "/wt_linaje"}
SUELO = ARBOL["rama"] + "/datos/evaluacion/fase1_paso5b/it2/variante_suelo.py"
BASE = RAIZ_TMP + "/datos"
DIAG = RAIZ_TMP + "/scripts/diag_f18.py"
# Legados con contraste del paso 3 (iteración 4; mismo hash de la especificación del instinto), solo lectura, como en el
# paso 4 y en el cierre de la fase 1
LEGADOS_LAB = ARBOL["rama"] + "/datos/evaluacion/fase1_paso3/iteracion4/lab_legados/legados_contraste_{s}.json"
SIN = ["--sin-manual"]
LAB = "herramientas/laboratorio.py"
PL = ["--plazo-logico", "40"]
DK5 = "MiniGrid-DoorKey-5x5-v0"


def lab(lote_dir, nombre, arbol, args):
    return nombre, arbol, [LAB, *args, "--quiet", "--salida", f"{BASE}/{lote_dir}/{nombre}.json"], False


def p1(arbol, etiqueta, semillas=(61, 62)):
    """P1: DoorKey-5x5 sin manual, 200 episodios (evaluador oficial)."""
    for s in semillas:
        yield (f"dk5_{etiqueta}_{s}", arbol, ["herramientas/evaluar_minigrid.py", "--entorno", DK5, "--episodios", "200",
                                              "--semilla", str(s), *PL, "--quiet", *SIN], True)


def p2(semillas=(61, 62)):
    """P2: la rama con la regla nueva apagada (``Alimentarse.INCENTIVO = False``), con el diagnóstico de la tarea 1."""
    for s in semillas:
        yield (f"dk5_rama_sin_regla_{s}", "rama", [DIAG, ARBOL["rama"], f"{BASE}/p2/dk5_rama_sin_regla_{s}.json",
                                                   "--semilla", str(s), "--episodios", "200", "--sin-manual",
                                                   "--plazo-logico", "40", "--sin-regla"], False)


def humo_mg(arbol, semilla):
    """P3: MiniGrid niveles 1-3, 50 episodios, con y sin manual."""
    for n in (1, 2, 3):
        for cond, extra in (("con", []), ("sin", SIN)):
            cmd = ["herramientas/evaluar_minigrid.py", "--nivel", str(n), "--episodios", "50", "--semilla", str(semilla),
                   *PL, "--quiet", *extra]
            yield f"mg_{arbol}_n{n}_{cond}_{semilla}", arbol, cmd, True


def crafter(arbol, etiqueta, semillas, pasos, extra=()):
    """P4: Crafter con la vista oficial, el manual estricto y el perfil Equilibrado (como el paso 4)."""
    for s in semillas:
        cmd = ["herramientas/evaluar_crafter.py", "--pasos", str(pasos), "--semilla", str(s), "--vista", "oficial",
               "--manual", "estricto", "--perfil", "Equilibrado", *PL, "--quiet", *extra]
        yield f"crafter_{etiqueta}_{s}", arbol, cmd, True


SINT = {"extincion": ("positivo", "borrado", "habituacion", "azar", "referencia_azar"),
        "apetito_especifico": ("positivo", "nutritivo_general", "azar"),
        "instinto": ("positivo", "obediente", "sin_herencia", "azar"),
        "olvido": ("positivo", "sin_olvido", "borrado", "azar")}
ABL = {"extincion": (None, "sin_r11", "sin_r2", "sin_primer_contacto"),
       "apetito_especifico": (None, "sin_apetito_especifico"),
       "instinto": (None, "sin_herencia", "sin_previo"),
       "olvido": (None, "sin_r10")}
PRUEBAS = (("minigrid", "extincion"), ("camara", "extincion"), ("camara", "apetito_especifico"), ("minigrid", "instinto"),
           ("minigrid", "olvido"), ("camara", "olvido"))


def animales(lote_dir="animales"):
    """P5: las 6 pruebas animales del cierre de la fase 1 en la rama (semillas 31 y 32): IdA, sus ablaciones y los
    sintéticos (para el criterio del instrumento)."""
    for mundo, prueba in PRUEBAS:
        pref = "camara_" if mundo == "camara" else ""
        for s in (31, 32):
            extra_s = ["--legados", LEGADOS_LAB.format(s=s)] if prueba == "instinto" else []
            for abl in ABL[prueba]:
                ab = ["--ablacion", abl] if abl else []
                yield lab(lote_dir, f"{pref}{prueba}_ida{'_' + abl if abl else ''}_{s}", "rama",
                          ["ejecutar", "--mundo", mundo, "--prueba", prueba, "--agente", "ida", "--semilla", str(s),
                           *PL, *ab, *extra_s])
            for a in SINT[prueba]:
                yield lab(lote_dir, f"{pref}{prueba}_{a}_{s}", "rama",
                          ["ejecutar", "--mundo", mundo, "--prueba", prueba, "--agente", a, "--semilla", str(s),
                           *PL, *extra_s])


def extincion_main(lote_dir="extincion_main"):
    """P5 (comparación): IdA y sus ablaciones de la extinción en main (los dos mundos, 31 y 32); el cierre de la fase 1
    no repitió estas ablaciones."""
    for mundo in ("minigrid", "camara"):
        pref = "camara_" if mundo == "camara" else ""
        for s in (31, 32):
            for abl in ABL["extincion"]:
                ab = ["--ablacion", abl] if abl else []
                yield lab(lote_dir, f"{pref}extincion_ida{'_' + abl if abl else ''}_{s}", "main",
                          ["ejecutar", "--mundo", mundo, "--prueba", "extincion", "--agente", "ida", "--semilla", str(s),
                           *PL, *ab])


def suelo_dk5():
    """Iteración 2, tarea 3: la variante del suelo en DoorKey-5x5 sin manual, 31-32, 200 episodios."""
    for s in (31, 32):
        yield (f"dk5_suelo_{s}", "rama", [SUELO, ARBOL["rama"], "evaluar_minigrid.py", "--entorno", DK5, "--episodios",
                                          "200", "--semilla", str(s), *PL, "--quiet", *SIN], True)


def suelo_animales(lote_dir="suelo_animales"):
    """Iteración 2, tarea 3: IdA y sus ablaciones en las 6 pruebas animales con la variante del suelo (31-32)."""
    for mundo, prueba in PRUEBAS:
        pref = "camara_" if mundo == "camara" else ""
        for s in (31, 32):
            extra_s = ["--legados", LEGADOS_LAB.format(s=s)] if prueba == "instinto" else []
            for abl in ABL[prueba]:
                ab = ["--ablacion", abl] if abl else []
                yield (f"{pref}{prueba}_ida{'_' + abl if abl else ''}_{s}", "rama",
                       [SUELO, ARBOL["rama"], "laboratorio.py", "ejecutar", "--mundo", mundo, "--prueba", prueba,
                        "--agente", "ida", "--semilla", str(s), *PL, *ab, *extra_s, "--quiet", "--salida",
                        f"{BASE}/{lote_dir}/{pref}{prueba}_ida{'_' + abl if abl else ''}_{s}.json"], False)


def linaje_base(entorno, etiqueta):
    """Iteración 2, tarea 4c: tasa base de una tarea candidata, con y sin manual, 31-32, 100 episodios (código de main)."""
    for s in (31, 32):
        for cond, extra in (("con", []), ("sin", SIN)):
            yield (f"{etiqueta}_{cond}_{s}", "linaje", ["herramientas/evaluar_minigrid.py", "--entorno", entorno,
                                                         "--episodios", "100", "--semilla", str(s), *PL, "--quiet",
                                                         *extra], True)


LOTES = {
    "suelo_dk5": lambda: list(suelo_dk5()),
    "suelo_animales": lambda: list(suelo_animales()),
    "linaje_s9n3": lambda: list(linaje_base("MiniGrid-LavaCrossingS9N3-v0", "s9n3")),
    "linaje_gaps6": lambda: list(linaje_base("MiniGrid-LavaGapS6-v0", "gaps6")),
    "extincion_main": lambda: list(extincion_main()),
    "p1": lambda: [*p1("rama", "rama"), *p1("main", "main")],
    "p2": lambda: list(p2()),
    "humo_mg_31": lambda: [*humo_mg("rama", 31), *humo_mg("main", 31)],
    "humo_mg_32": lambda: [*humo_mg("rama", 32), *humo_mg("main", 32)],
    "humo_crafter_sh": lambda: [*crafter("rama", "rama_sh", (31, 32, 33), 20000, ["--sin-herencia"]),
                                *crafter("main", "main_sh", (31, 32, 33), 20000, ["--sin-herencia"])],
    "humo_crafter_ch": lambda: [*crafter("rama", "rama_ch", (31, 32, 33), 20000),
                                *crafter("main", "main_ch", (31, 32, 33), 20000)],
    "animales": lambda: list(animales()),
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
    print(f"{len(trabajos)} trabajos, {paralelos} en paralelo, datos en {BASE}", flush=True)
    with ThreadPoolExecutor(max_workers=paralelos) as ex:
        futuros = [ex.submit(correr, *t) for t in trabajos]
        for f in as_completed(futuros):
            n, rc, dt = f.result()
            print(f"{time.strftime('%H:%M:%S')} {n}: rc={rc} {dt:.0f}s", flush=True)
    print("FALLO" if fallo[0] else "FIN OK", flush=True)
