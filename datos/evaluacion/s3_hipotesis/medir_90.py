"""Encargo 90, puertas B, C y D: el núcleo actual con las cuatro mejoras de D24 («base») contra lo mismo con
``probar_hipotesis`` («S3», D25). Plazo lógico 40.

    python medir_90.py --puerta C --salida CARPETA_TEMPORAL [--procesos 2]
    python medir_90.py --puerta C --resumir CARPETA

Los dos grupos usan los mismos sorteos (mapa y azar de cada vida). Entre vidas de un linaje pasan solo las pistas en «base» y
las pistas y la sección «valor_actos» (pesos y veces) en «S3». Cada linaje se guarda al acabar: si se corta, se reanuda donde
estaba. Un latido cortado para la medición. MiniHack solo corre en Linux (WSL). Puertas y predicciones: PREDICCIONES.md."""

import argparse
import collections
import dataclasses
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any, Dict, List, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D24 = ("volver_a_lo_visto", "buscar_siempre", "no_acostarse_con_necesidad", "formas_de_buscar")
TAREAS = {"UnlockPickup": "MiniGrid-UnlockPickup-v0", "KeyCorridor": "MiniGrid-KeyCorridorS3R2-v0", "MultiRoom": "MiniGrid-MultiRoom-N2-S4-v0",
          "LockedDoor": "MiniHack-LockedDoor-v0", "RoomMonster": "MiniHack-Room-Monster-15x15-v0"}
PUERTAS: Dict[str, Dict[str, Any]] = {
    **{f"B_{k}": {"mundo": v, "semilla": 7095, "linajes": 24, "vidas": 40, "desde": 21} for k, v in TAREAS.items()},
    "C": {"mundo": "pradera", "semilla": 7096, "linajes": 24, "vidas": 16, "desde": 9},
    "D": {"mundo": "crafter", "semilla": 7097, "linajes": 24, "vidas": 12, "desde": 7},
    **{f"ensayo_B_{k}": {"mundo": v, "semilla": 31, "linajes": 8, "vidas": 30, "desde": 16} for k, v in TAREAS.items()},
    "ensayo_C": {"mundo": "pradera", "semilla": 31, "linajes": 4, "vidas": 4, "desde": 3},
    "ensayo_D": {"mundo": "crafter", "semilla": 31, "linajes": 4, "vidas": 2, "desde": 2},
}
GRUPOS = ("base", "S3")
HEREDA = {"base": ("pistas",), "S3": ("pistas", "valor_actos", "valor_actos_veces")}
PLAZO_LOGICO = 40.0
REMUESTREOS = 10000


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    puerta, grupo, i = arg
    sys.path.insert(0, RAIZ)
    import ida
    if os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(ida.__file__)))) != os.path.realpath(RAIZ):
        raise RuntimeError(f"PARA: ida se importa de {ida.__file__}, no de {RAIZ}")
    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    cfg = PUERTAS[puerta]
    nombre, tarea = cfg["mundo"], cfg["mundo"].startswith(("MiniGrid", "MiniHack"))
    mundo: Any
    if tarea:
        from herramientas.arnes.medicion import crear_mundo
        mundo = crear_mundo(nombre, contrato=2)      # sin manual
    elif nombre == "crafter":
        from ida.mundos.crafter import MundoCrafter
        mundo = MundoCrafter(vista="oficial", longitud=10000)
    else:
        from ida.mundos.pradera import MundoPradera
        mundo = MundoPradera(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24, True), probar_hipotesis=grupo == "S3")
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    for g in range(1, cfg["vidas"] + 1):
        azar = Azar(cfg["semilla"]).derivar(i).derivar(g)
        mundo.reiniciar(azar.semilla % (2**31 - 1))
        memoria = Memoria(mundo.perfil.memoria)
        if not tarea:
            memoria.aplicar_manual(mundo.manual())
        if legado:
            memoria.heredar(legado)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), memoria, azar)
        org.ops_por_ms = PLAZO_LOGICO
        n: collections.Counter[str] = collections.Counter()

        def contar(_o: Any, onda: Any, n: Any = n) -> None:
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            hip = onda.notas.get("hipotesis")
            gana = accion is not None and accion.carga.get("motivo") == "hipotesis"
            n["latidos"] += 1
            n["s3_decide"] += gana
            n["s3_pierde"] += hip is not None and not gana
            n["s3_cadena"] += hip is not None and hip["cadena"]

        diag = mundo.diagnostico() if tarea else {}
        tope = 20 * int(diag.get("max_pasos") or 3000) if tarea else 60000 if nombre == "pradera" else 10000
        org.vivir(tope, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {puerta} {grupo} linaje {i} vida {g}")
        fin = mundo.diagnostico() if tarea else {}
        vidas.append({
            "vida": g, "cortados": 0, **n, "pasos": int(fin.get("pasos", 0)) if tarea else int(mundo.t),
            "exito": bool(fin.get("exito")) and bool(mundo.terminado()),
            "logros": sorted(mundo.logros()) if nombre == "crafter" else [],
            "causa": str(mundo.env.causa_muerte) if nombre == "pradera" else str(fin.get("causa_fin") or ""),
        })
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k in HEREDA[grupo]}
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas}


def medir(puerta: str, salida: str, procesos: int) -> None:
    cfg = PUERTAS[puerta]
    os.makedirs(salida, exist_ok=True)
    git = ["git", "-c", "safe.directory=*"]
    if os.path.isfile(os.path.join(RAIZ, ".git")) and os.name != "nt":     # worktree de Windows visto desde WSL
        git = ["git.exe"]
    commit, sucio = (subprocess.run([*git, *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
                     for a in (["rev-parse", "HEAD"], ["status", "--porcelain", "--", "ida"]))
    if sucio and not puerta.startswith("ensayo"):
        sys.exit("PARA: ida/ tiene cambios sin confirmar")
    faltan = [(puerta, g, i) for i in range(1, cfg["linajes"] + 1) for g in GRUPOS
              if not os.path.exists(os.path.join(salida, f"{puerta}_{g}_{i:02d}.json"))]
    t = time.time()
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        for k, f in enumerate(as_completed([pool.submit(linaje, a) for a in faltan]), 1):
            r = {**f.result(), "commit": commit}
            with open(os.path.join(salida, f"{puerta}_{r['grupo']}_{r['linaje']:02d}.json"), "w", encoding="utf-8") as fh:
                json.dump(r, fh, ensure_ascii=False)
            print(f"{puerta} {k}/{len(faltan)} {r['grupo']} linaje {r['linaje']} ({time.time() - t:.0f} s)", flush=True)


def score(vidas: List[Dict[str, Any]]) -> float:
    """La Score de Crafter (Hafner, 2021): media geométrica de los porcentajes de éxito de los 22 logros, en %."""
    import numpy as np
    n = collections.Counter(x for v in vidas for x in v["logros"])
    tasas = [100.0 * k / len(vidas) for k in n.values()] + [0.0] * (22 - len(n))
    return float(np.exp(np.mean(np.log1p(tasas))) - 1.0)


def resumir(puerta: str, carpeta: str) -> Dict[str, Any]:
    import numpy as np
    cfg = PUERTAS[puerta]
    r: Dict[str, List[Dict[str, Any]]] = {}
    for g in GRUPOS:
        r[g] = []
        for i in range(1, cfg["linajes"] + 1):
            with open(os.path.join(carpeta, f"{puerta}_{g}_{i:02d}.json"), encoding="utf-8") as f:
                r[g].append(json.load(f))
    cuentan = {g: [[v for v in x["vidas"] if v["vida"] >= cfg["desde"]] for x in r[g]] for g in GRUPOS}
    es_b = "B_" in puerta
    y = {g: np.array([np.mean([100.0 * v["exito"] if es_b else v["pasos"] for v in x]) for x in cuentan[g]]) for g in GRUPOS}
    dif = y["S3"] - y["base"]
    muestras = np.random.default_rng(0).integers(0, len(dif), (REMUESTREOS, len(dif)))    # por linaje, pareado

    def ic(x: Any) -> List[float]:
        return [round(float(q), 2) for q in np.percentile(x, [2.5, 97.5])]

    unidad = "exito_%" if es_b else "pasos"
    res: Dict[str, Any] = {
        "puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in GRUPOS for x in r[g]}),
        "latidos_cortados": sum(v["cortados"] for g in GRUPOS for x in r[g] for v in x["vidas"]),
        unidad: {g: round(float(y[g].mean()), 1) for g in GRUPOS}, f"ic95_{unidad}": {g: ic(y[g][muestras].mean(1)) for g in GRUPOS},
        "dif": round(float(dif.mean()), 1), "ic95_dif": ic(dif[muestras].mean(1)), "linajes_que_mejoran": int((dif > 0).sum()),
    }
    for g in GRUPOS:
        todas = [v for x in cuentan[g] for v in x]
        lat = sum(v["latidos"] for v in todas)
        res[f"causas_{g}"] = dict(collections.Counter(v["causa"] for v in todas).most_common())
        res[f"s3_%_latidos_{g}"] = {k: round(100.0 * sum(v[k] for v in todas) / lat, 2) for k in ("s3_decide", "s3_pierde", "s3_cadena")}
        if cfg["mundo"] == "crafter":
            res[f"logros_%_{g}"] = {k: round(100 * n / len(todas)) for k, n in
                                    collections.Counter(x for v in todas for x in v["logros"]).most_common()}
    if cfg["mundo"] == "crafter":
        b = {g: np.array([score([v for k in m for v in cuentan[g][k]]) for m in muestras[:4000]]) for g in GRUPOS}
        s = {g: score([v for x in cuentan[g] for v in x]) for g in GRUPOS}
        res.update(score={g: round(s[g], 2) for g in GRUPOS}, ic95_score={g: ic(b[g]) for g in GRUPOS},
                   dif_score=round(s["S3"] - s["base"], 2), ic95_dif_score=ic(b["S3"] - b["base"]),
                   pasa=bool(s["S3"] - s["base"] >= -2.0))
    else:
        res["pasa"] = bool(res["ic95_dif"][0] > (0 if es_b else -100))
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerta", choices=sorted(PUERTAS), required=True)
    ap.add_argument("--salida")
    ap.add_argument("--resumir")
    ap.add_argument("--procesos", type=int, default=2)
    a = ap.parse_args()
    if a.salida:
        medir(a.puerta, a.salida, a.procesos)
    if a.resumir or a.salida:
        print(json.dumps(resumir(a.puerta, a.resumir or a.salida), ensure_ascii=False, indent=1))
