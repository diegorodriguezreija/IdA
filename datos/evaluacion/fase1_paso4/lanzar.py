"""Lanzador de las mediciones del paso 4 de la fase 1 (el olvido, R10, con lo letal aparte). Uso:
    python lanzar.py <lote> [<lote> ...] --paralelos N [--datos SUBCARPETA]
Variante del lanzador del paso 3 (datos/evaluacion/fase1_paso3/lanzar.py) con las rutas de este PC. Árboles: la rama
(worktree tmp/ida-p4) y main (worktree tmp/ida-p4-main, en origin/main ae21ac4). Plazo lógico 40 en todo. Cada invocación
se ejecuta una sola vez; si una falla, no se lanza ninguna más. Sin reintentos. Datos en tmp/paso4/<subcarpeta>/<lote>/;
se copian al repositorio al final."""
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

PY = "C:/Users/aline/Documents/diego/IdA/IdA/.venv/Scripts/python.exe"
RAIZ_TMP = "C:/Users/aline/Documents/diego/IdA/tmp"
ARBOL = {"rama": RAIZ_TMP + "/ida-p4", "main": RAIZ_TMP + "/ida-p4-main"}
BASE = RAIZ_TMP + "/paso4"
# Legados con contraste del paso 3 (iteración 4; mismo hash de la especificación del instinto), solo lectura
LEGADOS_LAB = ARBOL["rama"] + "/datos/evaluacion/fase1_paso3/iteracion4/lab_legados/legados_contraste_{s}.json"
LAVA_FALSO = ["MiniGrid-LavaGapS7-v0"]
SIN = ["--sin-manual"]
FALSO = ["--manual-ablacion", "falso"]
LAB = "herramientas/laboratorio.py"
SINT_INSTINTO = ("positivo", "obediente", "sin_herencia", "azar")
PL = ["--plazo-logico", "40"]


def lab(lote_dir, nombre, arbol, args):
    return nombre, arbol, [LAB, *args, "--quiet", "--salida", f"{BASE}/{lote_dir}/{nombre}.json"], False


def instinto(lote_dir, arbol, agentes, ablaciones=(None,)):
    for s in (31, 32):
        for a in agentes:
            for abl in ablaciones:
                extra = ["--ablacion", abl] if abl else []
                nombre = f"instinto_{a}{'_' + abl if abl else ''}_{s}"
                yield lab(lote_dir, nombre, arbol, ["ejecutar", "--mundo", "minigrid", "--prueba", "instinto", "--agente", a,
                                                    "--semilla", str(s), "--legados", LEGADOS_LAB.format(s=s), *PL, *extra])


def linajes(arbol, bandera, etiqueta, entornos, extra, generaciones=20, semillas=range(201, 211)):
    for s in semillas:
        cmd = ["herramientas/evaluar_minigrid.py", "--semilla", str(s), bandera, "--generaciones", str(generaciones),
               *PL, "--quiet", *extra]
        for e in entornos:
            cmd += ["--entorno", e]
        yield f"{etiqueta}_{s}", arbol, cmd, True


def superposicion(lote_dir):
    """3c del paso 3: linaje corto de 10 generaciones (DoorKey) y la 31h con sus legados, en la rama."""
    yield from linajes("rama", "--herencia", "doorkey10_rama", ["MiniGrid-DoorKey-8x8-v0"], SIN, 10, (31,))
    yield ("crafter31h_rama", "rama",
           ["herramientas/evaluar_crafter.py", "--pasos", "3000", "--semilla", "31", "--vista", "oficial",
            "--manual", "estricto", *PL, "--contar", "latidos", "--quiet",
            "--legado-salida", f"{BASE}/{lote_dir}/crafter31h_rama_legados.json"], True)


SINT_OLVIDO = ("positivo", "sin_olvido", "borrado", "azar")
E124 = '{"mecanismos": {"buffer": true, "consolidacion": true, "reduccion": true}}'


def olvido(lote_dir, arbol, agentes, ablaciones=(None,), mundos=("minigrid", "camara"), extra=(), semillas=(31, 32),
           sufijo=""):
    """Etapa 3: la prueba del olvido en los dos mundos (especificaciones olvido.json)."""
    for mundo in mundos:
        pref = "camara_" if mundo == "camara" else ""
        for s in semillas:
            for a in agentes:
                for abl in ablaciones:
                    ab = ["--ablacion", abl] if abl else []
                    nombre = f"{pref}olvido_{a}{'_' + abl if abl else ''}{sufijo}_{s}"
                    yield lab(lote_dir, nombre, arbol, ["ejecutar", "--mundo", mundo, "--prueba", "olvido", "--agente", a,
                                                        "--semilla", str(s), *PL, *ab, *extra])


DK = ["MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"]


def crafter(arbol, etiqueta, semillas, pasos, extra=()):
    """Humo: Crafter con la vista oficial, el manual estricto y el perfil Equilibrado (como el paso 3)."""
    for s in semillas:
        cmd = ["herramientas/evaluar_crafter.py", "--pasos", str(pasos), "--semilla", str(s), "--vista", "oficial",
               "--manual", "estricto", "--perfil", "Equilibrado", *PL, *extra]
        yield f"crafter_{etiqueta}_{s}", arbol, cmd, True


def humo_mg(arbol, semilla=31):
    """Humo: MiniGrid niveles 1-3, 50 episodios, con y sin manual."""
    for n in (1, 2, 3):
        for cond, extra in (("con", []), ("sin", SIN)):
            cmd = ["herramientas/evaluar_minigrid.py", "--nivel", str(n), "--episodios", "50", "--semilla", str(semilla),
                   *PL, "--quiet", *extra]
            yield f"mg_{arbol}_n{n}_{cond}_{semilla}", arbol, cmd, True


def regresion():
    """Regresión (como 3f del paso 3): extinción (laboratorio y cámara) y apetito específico (cámara), IdA y sintéticos."""
    for s in (31, 32):
        for a in ("ida", "positivo", "borrado", "habituacion", "azar", "referencia_azar"):
            yield lab("regresion", f"extincion_{a}_{s}", "rama",
                      ["ejecutar", "--prueba", "extincion", "--agente", a, "--semilla", str(s), *PL])
            yield lab("regresion", f"camara_extincion_{a}_{s}", "rama",
                      ["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--agente", a, "--semilla", str(s), *PL])
        for a in ("ida", "positivo", "nutritivo_general", "azar"):
            yield lab("regresion", f"camara_apetito_especifico_{a}_{s}", "rama",
                      ["ejecutar", "--mundo", "camara", "--prueba", "apetito_especifico", "--agente", a, "--semilla", str(s), *PL])


def var_olvido(mundo, lote_dir):
    """Etapa 3, una sola vez: IdA y los sintéticos (para el criterio del instrumento) en la variante reservada del olvido
    (cámara 5050-5059, laboratorio 5060-5069), sobre el código final. Como 3e del paso 3."""
    semillas = range(5050, 5060) if mundo == "camara" else range(5060, 5070)
    yield from olvido(lote_dir, "rama", ("ida", *SINT_OLVIDO), mundos=(mundo,), extra=["--variante-reservada"],
                      semillas=semillas)


LOTES = {
    "var_olvido_lab": lambda: list(var_olvido("minigrid", "var_olvido_lab")),
    "var_olvido_cam": lambda: list(var_olvido("camara", "var_olvido_cam")),
    # Regresión sobre el código final (extinción, apetito específico; el instinto y 3c con los lotes e1_*)
    "regresion": lambda: list(regresion()),
    # Regresión de F1-10 en la rama (main no cambia: sus linajes son los de la etapa 1)
    "reg_linajes": lambda: [*linajes("rama", "--herencia", "rama_her_falso", LAVA_FALSO, FALSO),
                            *linajes("rama", "--herencia-control", "rama_ctl_falso", LAVA_FALSO, FALSO)],
    # Control de humo frente a main (ae21ac4)
    "humo_crafter": lambda: [*crafter("rama", "rama", (31, 32, 33), 20000), *crafter("main", "main", (31, 32, 33), 20000)],
    # Iteración 3 (punto 1 del director): la puerta del humo de Crafter, sin herencia, rama y main en el mismo modo
    "humo_crafter_sh": lambda: [*crafter("rama", "rama_sh", (31, 32, 33), 20000, ["--sin-herencia"]),
                                *crafter("main", "main_sh", (31, 32, 33), 20000, ["--sin-herencia"])],
    "humo_crafter_sh_main": lambda: list(crafter("main", "main_sh", (31, 32, 33), 20000, ["--sin-herencia"])),
    "humo_crafter_rama": lambda: list(crafter("rama", "rama", (31, 32, 33), 20000)),
    "humo_crafter_sh_rama": lambda: list(crafter("rama", "rama_sh", (31, 32, 33), 20000, ["--sin-herencia"])),
    "humo_mg": lambda: [*humo_mg("rama"), *humo_mg("main")],
    "humo_mg_32": lambda: [*humo_mg("rama", 32), *humo_mg("main", 32)],
    "humo_mg_rama": lambda: list(humo_mg("rama")),
    # Etapa 3: el instrumento antes que IdA (los cuatro sintéticos, 31 y 32, las vidas de la especificación, en los dos mundos)
    "inst_olvido": lambda: list(olvido("inst_olvido", "rama", SINT_OLVIDO)),
    # Iteración de diseño 3 (solo MiniGrid: la firma (a) sobre las oportunidades): el instrumento antes que IdA
    "inst_olvido_mg": lambda: list(olvido("inst_olvido_mg", "rama", SINT_OLVIDO, mundos=("minigrid",))),
    # Etapa 3: IdA con R10 y la ablación sin_r10 (desarrollo, 31 y 32, en los dos mundos)
    "ida_olvido": lambda: list(olvido("ida_olvido", "rama", ("ida",), (None, "sin_r10"))),
    # Etapa 3, información (5.0.1): lo existente, E1, E2 y E4 encendidos, con R10 apagado
    "info_olvido": lambda: list(olvido("info_olvido", "rama", ("ida",), ("sin_r10",),
                                       extra=["--perfil", E124], sufijo="_e124")),
    # Etapa 1 (1c): LavaGapS7 con P02 invertido, el protocolo de 3d del paso 3; main es origin/main (ae21ac4, con el paso 3)
    "e1_linajes": lambda: [*linajes("rama", "--herencia", "rama_her_falso", LAVA_FALSO, FALSO),
                           *linajes("rama", "--herencia-control", "rama_ctl_falso", LAVA_FALSO, FALSO),
                           *linajes("main", "--herencia", "main_her_falso", LAVA_FALSO, FALSO)],
    # Etapa 1 (1c, regresión): el instinto (3a) y la superstición (3c) del paso 3
    "e1_instinto": lambda: [*instinto("e1_instinto", "rama", ("ida",), (None, "sin_herencia", "sin_previo")),
                            *instinto("e1_instinto", "rama", SINT_INSTINTO)],
    "e1_superposicion": lambda: list(superposicion("e1_superposicion")),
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
    if "--datos" in args:
        i = args.index("--datos")
        BASE = f"{BASE}/{args[i + 1]}"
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
