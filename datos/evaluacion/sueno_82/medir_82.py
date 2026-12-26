"""Medición del encargo 82: Pradera (3 condiciones, 40 linajes x 50 vidas, vidas 31-50, semilla 7033).

Uso:
  python medir_82.py --trabajador COND RUTA_ARBOL SALIDA_JSON
  python medir_82.py --todo SALIDA_DIR RUTA_CONGELADO RUTA_124 RUTA_1234
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

SEMILLA = 7033
LINAJES = 40
VIDAS = 50
VENTANA = (31, 50)
PLAZO_LOGICO = 40.0
LATIDOS_POR_PASO = 20
MAX_WORKERS = 2

EQUILIBRADO = {
    "apertura": 0.50,
    "responsabilidad": 0.50,
    "neuroticismo": 0.50,
    "extraversion": 0.50,
    "umbral_miedo": 0.60,
}


def _correr_linaje(arg: Tuple[int, str]) -> Dict[str, Any]:
    idx_linaje, ruta_abs = arg
    if ruta_abs not in sys.path:
        sys.path.insert(0, ruta_abs)
    import ida

    esperada = os.path.join(ruta_abs, "ida")
    real = os.path.dirname(os.path.abspath(ida.__file__))
    if os.path.normcase(real) != os.path.normcase(esperada):
        raise RuntimeError(f"PARA: worker importó ida desde {real}, no desde {esperada}")

    from ida.core.latido import Organismo
    from ida.mundos.pradera import MundoPradera
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    azar_base = Azar(SEMILLA)
    mundo = MundoPradera(manual=False)
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo="v2", nucleo_sin=())
    legado: Dict[str, Any] = {}
    vidas_res: List[Dict[str, Any]] = []

    for g in range(1, VIDAS + 1):
        azar_vida = azar_base.derivar(10000 * idx_linaje + g)
        mundo.reiniciar(azar_vida.semilla)
        memoria = Memoria(mundo.perfil.memoria)
        if legado:
            memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
        arquetipo = Arquetipo(linaje="Pradera", **EQUILIBRADO)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
        org.ops_por_ms = PLAZO_LOGICO

        dormido_mundo = 0

        def contar_sueno(_o: Any, _onda: Any) -> None:
            nonlocal dormido_mundo
            if getattr(mundo.env, "dormido", False):
                dormido_mundo += 1

        max_pasos = int(getattr(mundo, "longitud", 3000) or 3000)
        vividos = int(org.vivir(LATIDOS_POR_PASO * max_pasos, al_latir=contar_sueno))
        pasos = int(getattr(mundo.env, "paso", getattr(mundo, "t", 0)))
        causa = getattr(mundo.env, "causa_muerte", None)
        vivo = bool(org.soma.esta_vivo) and causa is None
        cortados = int(org.contadores["guillotinas"])
        dormido_core = int(org.contadores["dormido"])

        if cortados > 0:
            raise RuntimeError(f"LATIDOS CORTADOS > 0: linaje={idx_linaje}, vida={g}, cortados={cortados}")

        vidas_res.append({
            "vida": g,
            "pasos": pasos,
            "vivo": vivo,
            "tope": pasos >= max_pasos and vivo,
            "causa": causa or ("vivo" if vivo else "atasco"),
            "latidos": vividos,
            "dormido_core": dormido_core,
            "dormido_mundo": dormido_mundo,
            "latidos_cortados": cortados,
        })
        legado = memoria.legado(org.ciclo)

    return {"linaje": idx_linaje, "vidas": vidas_res}


def ejecutar_condicion(cond: str, ruta_arbol: str, salida_json: str) -> None:
    ruta_abs = os.path.abspath(ruta_arbol)
    sys.path.insert(0, ruta_abs)
    import ida

    esperada = os.path.join(ruta_abs, "ida")
    real = os.path.dirname(os.path.abspath(ida.__file__))
    if os.path.normcase(real) != os.path.normcase(esperada):
        sys.exit(f"PARA: ida importada desde {real}, no desde {esperada}")

    commit = subprocess.run(
        ["git", "rev-parse", "--short", "HEAD"], cwd=ruta_abs, capture_output=True, text=True, check=True
    ).stdout.strip()

    t0 = time.perf_counter()
    linajes: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=MAX_WORKERS) as pool:
        for res in pool.map(_correr_linaje, [(i, ruta_abs) for i in range(1, LINAJES + 1)]):
            linajes.append(res)
            if len(linajes) % 8 == 0 or len(linajes) == LINAJES:
                dt = time.perf_counter() - t0
                print(f"[{cond} ({commit})] {len(linajes)}/{LINAJES} linajes ({dt:.1f}s)", flush=True)

    datos = {
        "condicion": cond,
        "commit": commit,
        "semilla": SEMILLA,
        "linajes_n": LINAJES,
        "vidas_n": VIDAS,
        "ventana": list(VENTANA),
        "plazo_logico": PLAZO_LOGICO,
        "tiempo_s": round(time.perf_counter() - t0, 2),
        "linajes": linajes,
    }
    os.makedirs(os.path.dirname(os.path.abspath(salida_json)), exist_ok=True)
    with open(salida_json, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=2)
    print(f"[{cond}] guardado en {salida_json} ({datos['tiempo_s']}s)", flush=True)


def _resumir_cond(datos: Dict[str, Any]) -> Dict[str, Any]:
    ini, fin = datos["ventana"]
    medias_linaje: List[float] = []
    causas: collections.Counter[str] = collections.Counter()
    topes = 0
    total_vidas_v = 0
    latidos_tot = 0
    dormido_core_tot = 0
    dormido_mundo_tot = 0
    cortados_tot = 0

    for lin in datos["linajes"]:
        tramo = [v for v in lin["vidas"] if ini <= v["vida"] <= fin]
        medias_linaje.append(sum(v["pasos"] for v in tramo) / len(tramo))
        for v in lin["vidas"]:
            cortados_tot += v["latidos_cortados"]
        for v in tramo:
            total_vidas_v += 1
            causas[v["causa"]] += 1
            if v["tope"]:
                topes += 1
            latidos_tot += v["latidos"]
            dormido_core_tot += v["dormido_core"]
            dormido_mundo_tot += v["dormido_mundo"]

    return {
        "condicion": datos["condicion"],
        "commit": datos["commit"],
        "medias_linaje": medias_linaje,
        "linajes_bajo_400": sum(1 for m in medias_linaje if m < 400.0),
        "vidas_tope": topes,
        "total_vidas_ventana": total_vidas_v,
        "causas": dict(causas.most_common()),
        "pct_dormido_core": 100.0 * dormido_core_tot / max(1, latidos_tot),
        "pct_dormido_mundo": 100.0 * dormido_mundo_tot / max(1, latidos_tot),
        "latidos_cortados": cortados_tot,
    }


def analizar(salida_dir: str, ruta_est: str) -> None:
    sys.path.insert(0, os.path.abspath(ruta_est))
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t

    nombres = ["congelado", "sin_cansancio_124", "completo_1234"]
    res: Dict[str, Dict[str, Any]] = {}
    for n in nombres:
        with open(os.path.join(salida_dir, f"{n}.json"), encoding="utf-8") as f:
            res[n] = _resumir_cond(json.load(f))

    print("\n=== RESUMEN PRADERA (40 linajes x 50 vidas, vidas 31-50, semilla 7033, plazo 40) ===")
    for n in nombres:
        r = res[n]
        med, li, ls = ic95_t(r["medias_linaje"])
        print(
            f"{n:18s} ({r['commit']}): media={med:.1f} [{li:.1f}; {ls:.1f}] | "
            f"tope={r['vidas_tope']}/{r['total_vidas_ventana']} ({100*r['vidas_tope']/r['total_vidas_ventana']:.1f}%) | "
            f"<400={r['linajes_bajo_400']}/40 | dormido_core={r['pct_dormido_core']:.2f}% | "
            f"dormido_mundo={r['pct_dormido_mundo']:.2f}% | cortados={r['latidos_cortados']}"
        )
        print(f"   causas: {r['causas']}")

    print("\n=== DIFERENCIAS EMPAREJADAS (IC 95 % t de Student, N=40 linajes) ===")
    for a, b in [
        ("sin_cansancio_124", "congelado"),
        ("completo_1234", "congelado"),
        ("completo_1234", "sin_cansancio_124"),
    ]:
        d, li, ls = ic95_emparejado(res[a]["medias_linaje"], res[b]["medias_linaje"])
        print(f"{a} - {b}: {d:+.1f} [{li:+.1f}; {ls:+.1f}] pasos")


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--trabajador", nargs=3, metavar=("COND", "RUTA", "SALIDA_JSON"))
    p.add_argument("--todo", nargs=4, metavar=("SALIDA_DIR", "RUTA_C", "RUTA_124", "RUTA_1234"))
    p.add_argument("--analizar", nargs=2, metavar=("SALIDA_DIR", "RUTA_EST"))
    a = p.parse_args()
    if a.trabajador:
        ejecutar_condicion(*a.trabajador)
    elif a.analizar:
        analizar(*a.analizar)
    elif a.todo:
        salida_dir, rc, r124, r1234 = a.todo
        os.makedirs(salida_dir, exist_ok=True)
        for cond, ruta in [("congelado", rc), ("sin_cansancio_124", r124), ("completo_1234", r1234)]:
            cmd = [sys.executable, os.path.abspath(__file__), "--trabajador", cond, ruta,
                   os.path.join(salida_dir, f"{cond}.json")]
            env = dict(os.environ, PYTHONPATH=os.path.abspath(ruta))
            subprocess.run(cmd, check=True, env=env)
        analizar(salida_dir, r1234)


if __name__ == "__main__":
    main()
