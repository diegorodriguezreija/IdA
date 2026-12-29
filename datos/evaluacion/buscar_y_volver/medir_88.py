"""Encargo 88, puertas C y D: la v1 tal cual contra la v1 con los cuatro interruptores de D24. Con manual, plazo lógico 40.

    python medir_88.py --puerta C --salida CARPETA_TEMPORAL [--procesos 3]
    python medir_88.py --puerta C --resumir CARPETA

Los dos grupos usan los mismos sorteos (mapa y azar de cada vida). Entre vidas de un linaje solo pasa la sección «pistas»:
en la v1 no existe, así que no hereda nada. Cada linaje se guarda al acabar: si se corta, se reanuda donde estaba. Un latido
cortado para la medición. Las puertas y predicciones están en PREDICCIONES.md, escritas antes de medir."""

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
INTERRUPTORES = ("volver_a_lo_visto", "buscar_siempre", "no_acostarse_con_necesidad", "formas_de_buscar")
PUERTAS: Dict[str, Dict[str, Any]] = {
    "C": {"mundo": "pradera", "semilla": 7088, "linajes": 24, "vidas": 16, "desde": 9},
    "D": {"mundo": "crafter", "semilla": 7089, "linajes": 16, "vidas": 10, "desde": 6},
    "ensayo_C": {"mundo": "pradera", "semilla": 31, "linajes": 3, "vidas": 2, "desde": 2},
    "ensayo_D": {"mundo": "crafter", "semilla": 31, "linajes": 3, "vidas": 2, "desde": 2},
}
GRUPOS = ("v1", "mejoras")
PLAZO_LOGICO = 40.0
REMUESTREOS = 10000


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    puerta, grupo, i = arg
    sys.path.insert(0, RAIZ)
    import ida
    if os.path.normcase(os.path.dirname(os.path.dirname(os.path.abspath(ida.__file__)))) != os.path.normcase(RAIZ):
        raise RuntimeError(f"PARA: ida se importa de {ida.__file__}, no de {RAIZ}")
    from ida.core.latido import Organismo
    from ida.core.memoria.pistas import SECCION
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    cfg = PUERTAS[puerta]
    mundo: Any
    if cfg["mundo"] == "crafter":
        from ida.mundos.crafter import MundoCrafter
        mundo = MundoCrafter(vista="oficial", longitud=10000)
    else:
        from ida.mundos.pradera import MundoPradera
        mundo = MundoPradera(manual=True)
    if grupo == "mejoras":
        mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(INTERRUPTORES, True))
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    for g in range(1, cfg["vidas"] + 1):
        azar = Azar(cfg["semilla"]).derivar(i).derivar(g)
        mundo.reiniciar(azar.semilla % (2**31 - 1))
        memoria = Memoria(mundo.perfil.memoria)
        memoria.aplicar_manual(mundo.manual())
        if legado:
            memoria.heredar(legado)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), memoria, azar)
        org.ops_por_ms = PLAZO_LOGICO
        elegidas: collections.Counter[str] = collections.Counter()

        def contar(_o: Any, onda: Any, elegidas: Any = elegidas) -> None:
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            nombre = str((accion.carga.get("origen") or {}).get("estrategia") or "") if accion is not None else ""
            if nombre:
                elegidas[":".join(nombre.split(":")[:2])] += 1

        org.vivir(60000 if cfg["mundo"] == "pradera" else 10000, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {puerta} {grupo} linaje {i} vida {g}")
        s2 = next(c for c in org.montados() if c.tipo == "Estrategia" and c.sistema == "S2")
        vidas.append({
            "vida": g, "pasos": int(mundo.t), "cortados": 0, "estrategias": dict(elegidas),
            "logros": sorted(mundo.logros()) if cfg["mundo"] == "crafter" else [],
            "causa": str(mundo.env.causa_muerte) if cfg["mundo"] == "pradera" else "",
            "valor_buscar": {f"{n}|{e}": round(v, 3) for (n, e), v in s2.valor.items() if e.startswith("buscar_")},
        })
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k == SECCION}
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas, "pistas": legado.get(SECCION, {})}


def medir(puerta: str, salida: str, procesos: int) -> None:
    cfg = PUERTAS[puerta]
    os.makedirs(salida, exist_ok=True)
    commit, sucio = (subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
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
            print(f"{k}/{len(faltan)} {r['grupo']} linaje {r['linaje']} ({time.time() - t:.0f} s)", flush=True)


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
    pasos = {g: np.array([np.mean([v["pasos"] for v in x]) for x in cuentan[g]]) for g in GRUPOS}
    dif = pasos["mejoras"] - pasos["v1"]
    muestras = np.random.default_rng(0).integers(0, len(dif), (REMUESTREOS, len(dif)))    # por linaje, pareado

    def ic(x: Any) -> List[float]:
        return [round(float(q), 2) for q in np.percentile(x, [2.5, 97.5])]

    res: Dict[str, Any] = {
        "puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in GRUPOS for x in r[g]}),
        "latidos_cortados": sum(v["cortados"] for g in GRUPOS for x in r[g] for v in x["vidas"]),
        "pasos": {g: round(float(pasos[g].mean()), 1) for g in GRUPOS},
        "dif_pasos": round(float(dif.mean()), 1), "ic95_dif_pasos": ic(dif[muestras].mean(1)),
        "linajes_que_mejoran": int((dif > 0).sum()),
    }
    for g in GRUPOS:
        todas = [v for x in cuentan[g] for v in x]
        est: collections.Counter[str] = collections.Counter()
        for v in todas:
            est.update(v["estrategias"])
        total = sum(v["pasos"] for v in todas)
        res[f"estrategias_por_100_pasos_{g}"] = {k: round(100 * n / total, 1) for k, n in est.most_common(10)}
        if cfg["mundo"] == "pradera":
            res[f"causas_{g}"] = dict(collections.Counter(v["causa"] for v in todas).most_common())
        else:
            res[f"logros_%_{g}"] = {k: round(100 * n / len(todas)) for k, n in
                                    collections.Counter(x for v in todas for x in v["logros"]).most_common()}
    if cfg["mundo"] == "crafter":
        b = {g: np.array([score([v for k in m for v in cuentan[g][k]]) for m in muestras[:4000]]) for g in GRUPOS}
        s = {g: score([v for x in cuentan[g] for v in x]) for g in GRUPOS}
        res.update(score={g: round(s[g], 2) for g in GRUPOS}, ic95_score={g: ic(b[g]) for g in GRUPOS},
                   dif_score=round(s["mejoras"] - s["v1"], 2), ic95_dif_score=ic(b["mejoras"] - b["v1"]),
                   pasa=bool(s["mejoras"] - s["v1"] >= -2.0))
    else:
        res["pasa"] = bool(res["ic95_dif_pasos"][0] > 0)
    return res


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--puerta", choices=sorted(PUERTAS), required=True)
    ap.add_argument("--salida")
    ap.add_argument("--resumir")
    ap.add_argument("--procesos", type=int, default=3)
    a = ap.parse_args()
    if a.salida:
        medir(a.puerta, a.salida, a.procesos)
    if a.resumir or a.salida:
        print(json.dumps(resumir(a.puerta, a.resumir or a.salida), ensure_ascii=False, indent=1))
