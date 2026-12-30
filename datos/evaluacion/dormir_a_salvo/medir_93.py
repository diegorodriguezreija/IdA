"""Encargo 93, puertas B y C: el núcleo actual con las cuatro mejoras de D24 («base») contra lo mismo con
``dormir_a_salvo`` («salvo», D26). Plazo lógico 40.

    python medir_93.py --puerta B --salida CARPETA_TEMPORAL [--procesos 2]
    python medir_93.py --puerta B --resumir CARPETA

Los dos grupos usan los mismos sorteos (mapa y azar de cada vida) y entre vidas de un linaje pasan solo las pistas. Cada linaje
se guarda al acabar: si se corta, se reanuda donde estaba. Un latido cortado para la medición. Un mordisco es «dormida» si el
cuerpo dormía en el momento de recibirlo. Puertas y predicciones: PREDICCIONES.md."""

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
PUERTAS: Dict[str, Dict[str, Any]] = {
    "B": {"mundo": "pradera2", "semilla": 7105, "linajes": 24, "vidas": 10, "desde": 6},
    "C": {"mundo": "crafter", "semilla": 7106, "linajes": 24, "vidas": 12, "desde": 7},
    "ensayo_B": {"mundo": "pradera2", "semilla": 31, "linajes": 8, "vidas": 4, "desde": 3},
    "ensayo_C": {"mundo": "crafter", "semilla": 31, "linajes": 6, "vidas": 4, "desde": 3},
}
GRUPOS = ("base", "salvo")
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
    crafter = cfg["mundo"] == "crafter"
    mundo: Any
    if crafter:
        from ida.mundos.crafter import MundoCrafter
        mundo = MundoCrafter(vista="oficial", longitud=10000)
    else:
        from ida.mundos.pradera2 import MundoPradera2
        mundo = MundoPradera2(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24, True), dormir_a_salvo=grupo == "salvo")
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
        n: collections.Counter[str] = collections.Counter()
        if not crafter:
            lobos = mundo.env._actualizar_lobos

            def morder(n: Any = n, env: Any = mundo.env, lobos: Any = lobos) -> bool:
                dormida, antes = env.dormido, env.registro["mordiscos_recibidos"]
                r = bool(lobos())
                nuevos = env.registro["mordiscos_recibidos"] - antes
                n["mordiscos_dormida"] += dormida and nuevos > 0      # el primero la despierta: los demás del paso, despierta
                n["mordiscos_despierta"] += nuevos - (dormida and nuevos > 0)
                return r
            mundo.env._actualizar_lobos = morder

        def contar(o: Any, onda: Any, n: Any = n) -> None:
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            motivo = str(accion.carga.get("motivo") or "") if accion is not None else ""
            n["latidos"] += 1
            n["dormida"] += bool(o.soma.dormido)
            n["aparta"] += motivo == "alejarse antes de dormir"
            n["se_acuesta"] += motivo.startswith("cansancio: dormir")
            n["agotada"] += motivo.startswith("agotamiento")
            n["en_vela"] += o.soma.sueño_ineludible and not o._ctx.sueño_ineludible

        org.vivir(10000 if crafter else 60000, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {puerta} {grupo} linaje {i} vida {g}")
        vidas.append({
            "vida": g, "cortados": 0, **n, "pasos": int(mundo.t), "logros": sorted(mundo.logros()) if crafter else [],
            "causa": str(org.causa_muerte or "") if crafter else str(mundo.env.causa_muerte or "final"),
            "vitales": {k: round(float(getattr(org.soma, k)), 1) for k in ("vitalidad", "alimentacion", "energia", "descanso")},
        })
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k == "pistas"}
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas}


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
    y = {g: np.array([np.mean([v["pasos"] for v in x]) for x in cuentan[g]]) for g in GRUPOS}
    dif = y["salvo"] - y["base"]
    muestras = np.random.default_rng(0).integers(0, len(dif), (REMUESTREOS, len(dif)))    # por linaje, pareado

    def ic(x: Any) -> List[float]:
        return [round(float(q), 2) for q in np.percentile(x, [2.5, 97.5])]

    res: Dict[str, Any] = {
        "puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in GRUPOS for x in r[g]}),
        "latidos_cortados": sum(v["cortados"] for g in GRUPOS for x in r[g] for v in x["vidas"]),
        "pasos": {g: round(float(y[g].mean()), 1) for g in GRUPOS}, "ic95_pasos": {g: ic(y[g][muestras].mean(1)) for g in GRUPOS},
        "dif": round(float(dif.mean()), 1), "ic95_dif": ic(dif[muestras].mean(1)), "linajes_que_mejoran": int((dif > 0).sum()),
    }
    cuentas = ("latidos", "dormida", "se_acuesta", "agotada", "aparta", "en_vela")
    for g in GRUPOS:
        todas = [v for x in cuentan[g] for v in x]
        res[f"mediana_pasos_{g}"] = float(np.median([v["pasos"] for v in todas]))
        res[f"causas_{g}"] = dict(collections.Counter(v["causa"] for v in todas).most_common())
        res[f"mueren_con_energia_0_{g}"] = sum(v["causa"] != "final" and v["vitales"]["energia"] <= 0 for v in todas)
        res[f"cuentas_{g}"] = {k: sum(v.get(k, 0) for v in todas) for k in cuentas}
    if cfg["mundo"] == "crafter":
        for g in GRUPOS:
            todas = [v for x in cuentan[g] for v in x]
            res[f"logros_%_{g}"] = {k: round(100 * n / len(todas)) for k, n in
                                    collections.Counter(x for v in todas for x in v["logros"]).most_common()}
        b = {g: np.array([score([v for k in m for v in cuentan[g][k]]) for m in muestras[:4000]]) for g in GRUPOS}
        s = {g: score([v for x in cuentan[g] for v in x]) for g in GRUPOS}
        res.update(score={g: round(s[g], 2) for g in GRUPOS}, ic95_score={g: ic(b[g]) for g in GRUPOS},
                   dif_score=round(s["salvo"] - s["base"], 2), ic95_dif_score=ic(b["salvo"] - b["base"]),
                   pasa=bool(s["salvo"] - s["base"] >= -2.0))
        return res
    m = {k: {g: np.array([sum(v.get(k, 0) for v in x) for x in cuentan[g]]) for g in GRUPOS} for k in ("mordiscos_dormida", "mordiscos_despierta")}
    for k, x in m.items():
        res[k] = {g: int(x[g].sum()) for g in GRUPOS}
        res[f"{k}_por_1000_pasos"] = {g: round(1000.0 * float(x[g].sum()) / sum(v["pasos"] for z in cuentan[g] for v in z), 2) for g in GRUPOS}
    d = m["mordiscos_dormida"]
    baja = 100.0 * (1.0 - d["salvo"].sum() / max(1, d["base"].sum()))
    res.update(baja_mordiscos_dormida=round(float(baja), 1),
               ic95_baja=ic(100.0 * (1.0 - d["salvo"][muestras].sum(1) / np.maximum(1, d["base"][muestras].sum(1)))),
               pasa_pasos=bool(res["ic95_dif"][0] > 0), pasa_mordiscos=bool(baja >= 40.0))
    res["pasa"] = res["pasa_pasos"] and res["pasa_mordiscos"]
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
