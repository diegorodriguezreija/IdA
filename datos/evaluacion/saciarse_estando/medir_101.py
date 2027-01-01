"""Encargo 101, puerta B: el prado solar con manual y D24, S3 apagado: «base» contra lo mismo con ``saciarse_estando``
(«estando», D28). Los dos con el adaptador nuevo. Plazo lógico 40.

    python medir_101.py --puerta B --salida CARPETA_TEMPORAL [--procesos 3]
    python medir_101.py --puerta B --resumir CARPETA

Los dos grupos usan los mismos sorteos (mapa y azar de cada vida) y entre vidas de un linaje pasan solo las pistas. Cada linaje
se guarda al acabar: si se corta, se reanuda donde estaba. Un latido cortado para la medición. Puertas y predicciones:
PREDICCIONES.md."""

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
PUERTAS: Dict[str, Dict[str, int]] = {
    "B": {"semilla": 7125, "linajes": 24, "vidas": 10, "desde": 6},
    "ensayo": {"semilla": 31, "linajes": 6, "vidas": 4, "desde": 3},
}
GRUPOS = ("base", "estando")
PLAZO_LOGICO = 40.0
REMUESTREOS = 10000
MEDIA_MINIMA = 850.0     # la mediana del control reactivo
BATERIA_BAJA = 50.0


def sol_en_el_mapa(env: Any, pd: int) -> Tuple[float, float]:
    """(parte de las casillas pisables, parte de todo el mapa) al sol en el paso ``pd`` del día: las reglas de
    ``EntornoPradoSolar.esta_al_sol_en`` sobre el mapa entero."""
    import numpy as np
    from ida.mundos.prado_solar.entorno import ABIERTO, ARBOL, PASOS_LUZ, ROCA
    if pd >= PASOS_LUZ:
        return 0.0, 0.0
    lado, mapa = env.lado, np.array(env.obstaculos)
    arbol, roca, abierto = mapa == ARBOL, mapa == ROCA, mapa == ABIERTO
    sombra = np.zeros((lado, lado), dtype=bool)
    for ox, oy, solo_arbol in env._rayos[pd]:
        tapa = arbol if solo_arbol else arbol | roca
        x0, x1, y0, y1 = max(0, -ox), min(lado, lado - ox), max(0, -oy), min(lado, lado - oy)
        if x0 < x1 and y0 < y1:
            sombra[x0:x1, y0:y1] |= tapa[x0 + ox:x1 + ox, y0 + oy:y1 + oy]
    sol = int((abierto & ~sombra).sum())
    return sol / int(abierto.sum()), sol / lado ** 2


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    puerta, grupo, i = arg
    sys.path.insert(0, RAIZ)
    import ida
    if os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(ida.__file__)))) != os.path.realpath(RAIZ):
        raise RuntimeError(f"PARA: ida se importa de {ida.__file__}, no de {RAIZ}")
    from ida.core.latido import Organismo
    from ida.mundos.prado_solar import MundoPradoSolar
    from ida.mundos.prado_solar.entorno import DURACION_DIA, PASOS_LUZ
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    cfg = PUERTAS[puerta]
    mundo: Any = MundoPradoSolar(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24, True), saciarse_estando=grupo == "estando")
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    paso_real = mundo.env.step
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
        suma: collections.Counter[str] = collections.Counter()
        cache: Dict[int, Tuple[float, float]] = {}

        def step(accion: str, n: Any = n, suma: Any = suma, cache: Any = cache, env: Any = mundo.env) -> Any:
            baja, pd = env.bateria < BATERIA_BAJA, env.paso % DURACION_DIA
            r = paso_real(accion)
            luz = pd < PASOS_LUZ
            n["al_sol"] += r["al_sol"]
            n["anda_de_noche"] += r["avance"] and not luz
            if baja:
                if pd not in cache:
                    cache[pd] = sol_en_el_mapa(env, pd)
                n["baja"] += 1
                n["baja_al_sol"] += r["al_sol"]
                suma["mapa_pisable"] += cache[pd][0]
                suma["mapa_todo"] += cache[pd][1]
                n["baja_de_dia"] += luz
            return r
        mundo.env.step = step

        def contar(o: Any, onda: Any, n: Any = n) -> None:
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            motivo = str(accion.carga.get("motivo") or "") if accion is not None else ""
            n["latidos"] += 1
            n[f"verbo_{accion.carga['verbo'].name}" if accion is not None else "verbo_ninguno"] += 1
            for clave, inicio in (("se_queda", "quedarse en"), ("se_pone", "ponerse en"), ("come", "comer "), ("busca", "buscar"),
                                  ("recuerda", "orientación")):
                n[clave] += motivo.startswith(inicio)

        org.vivir(60000, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {puerta} {grupo} linaje {i} vida {g}")
        reg = mundo.env.registro
        vidas.append({"vida": g, "cortados": 0, "pasos": int(mundo.t), "causa": str(mundo.env.causa_muerte or "final"), **n,
                      **{k: round(v, 3) for k, v in suma.items()}, "andando": reg["pasos_mov"], "parada": reg["pasos_parada"],
                      "suspendida": reg["pasos_suspendida"], "carga": round(reg["carga_solar_total"], 1)})
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k == "pistas"}
    return {"puerta": puerta, "grupo": grupo, "linaje": i, "vidas": vidas}


def medir(puerta: str, salida: str, procesos: int) -> None:
    cfg = PUERTAS[puerta]
    os.makedirs(salida, exist_ok=True)
    commit, sucio = (subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
                     for a in (["rev-parse", "HEAD"], ["status", "--porcelain", "--", "ida"]))
    if sucio and puerta != "ensayo":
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
    dif = y["estando"] - y["base"]
    muestras = np.random.default_rng(0).integers(0, len(dif), (REMUESTREOS, len(dif)))    # por linaje, pareado

    def ic(x: Any) -> List[float]:
        return [round(float(q), 2) for q in np.percentile(x, [2.5, 97.5])]

    res: Dict[str, Any] = {
        "puerta": puerta, **cfg, "commits": sorted({x["commit"] for g in GRUPOS for x in r[g]}),
        "latidos_cortados": sum(v["cortados"] for g in GRUPOS for x in r[g] for v in x["vidas"]),
        "pasos": {g: round(float(y[g].mean()), 1) for g in GRUPOS}, "ic95_pasos": {g: ic(y[g][muestras].mean(1)) for g in GRUPOS},
        "dif": round(float(dif.mean()), 1), "ic95_dif": ic(dif[muestras].mean(1)), "linajes_que_mejoran": int((dif > 0).sum()),
    }
    for g in GRUPOS:
        todas = [v for x in cuentan[g] for v in x]
        total = {k: sum(v.get(k, 0) for v in todas) for k in sorted({k for v in todas for k in v} - {"vida", "causa"})}
        baja = max(1, total["baja"])
        res[g] = {
            "mediana_pasos": float(np.median([v["pasos"] for v in todas])), "maximo_pasos": max(v["pasos"] for v in todas),
            "causas": dict(collections.Counter(v["causa"] for v in todas).most_common()),
            "bateria_baja_%": {"al_sol": round(100 * total["baja_al_sol"] / baja, 1),
                               "mapa_pisable": round(100 * total["mapa_pisable"] / baja, 1),
                               "mapa_todo": round(100 * total["mapa_todo"] / baja, 1)},
            "bateria_baja_de_dia_%": {k: round(100 * total[t] / max(1, total["baja_de_dia"]), 1) for k, t in (
                ("al_sol", "baja_al_sol"), ("mapa_pisable", "mapa_pisable"), ("mapa_todo", "mapa_todo"))},
            "totales": {k: round(v, 1) for k, v in total.items()},
        }
    res.update(pasa_pasos=bool(res["ic95_dif"][0] > 0), pasa_media=bool(res["pasos"]["estando"] > MEDIA_MINIMA))
    res["pasa"] = res["pasa_pasos"] and res["pasa_media"]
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
