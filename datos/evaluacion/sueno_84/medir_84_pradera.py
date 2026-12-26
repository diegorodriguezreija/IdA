"""Medición del encargo 84 en la pradera, a partir de ``datos/evaluacion/sueno_82/medir_82.py``.

Tres condiciones en el mismo árbol y con los mismos sorteos (``Azar(7039).derivar(10000 * linaje + vida)``):
  con_reflejo   núcleo v2, todo encendido (el tribunal obedece al sueño ineludible)
  sin_reflejo   núcleo v2 con ``nucleo_sin=("ineludible",)``
  anterior_sh   IdA anterior (``nucleo="actual"``) sin herencia
Sin manual. 40 linajes x 50 vidas, cuentan las 31-50, plazo lógico 40, 2 procesos.

Uso:
  python medir_84_pradera.py --trabajador COND RUTA_ARBOL SALIDA_JSON [--linajes N --vidas M]
  python medir_84_pradera.py --analizar SALIDA_DIR RUTA_ARBOL
"""

from __future__ import annotations

import argparse
import collections
import dataclasses
import hashlib
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

SEMILLA = 7039
LINAJES = 40
VIDAS = 50
VENTANA = (31, 50)
PLAZO_LOGICO = 40.0
LATIDOS_POR_PASO = 20
MAX_WORKERS = 2

CONDICIONES = {
    "con_reflejo": ("v2", (), True),
    "sin_reflejo": ("v2", ("ineludible",), True),
    "anterior_sh": ("actual", (), False),
}

EQUILIBRADO = {
    "apertura": 0.50,
    "responsabilidad": 0.50,
    "neuroticismo": 0.50,
    "extraversion": 0.50,
    "umbral_miedo": 0.60,
}


def _correr_linaje(arg: Tuple[int, str, str, int]) -> Dict[str, Any]:
    idx_linaje, ruta_abs, cond, n_vidas = arg
    nucleo, nucleo_sin, con_herencia = CONDICIONES[cond]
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
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo=nucleo, nucleo_sin=tuple(nucleo_sin))
    legado: Dict[str, Any] = {}
    vidas_res: List[Dict[str, Any]] = []

    for g in range(1, n_vidas + 1):
        azar_vida = azar_base.derivar(10000 * idx_linaje + g)
        mundo.reiniciar(azar_vida.semilla)
        env = mundo.env
        huella = hashlib.sha256(
            repr((env.terreno, env.pos, [tuple(lb.pos) for lb in env.lobos])).encode("utf-8")
        ).hexdigest()[:16]
        memoria = Memoria(mundo.perfil.memoria)
        if legado and con_herencia:
            memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
        arquetipo = Arquetipo(linaje="Pradera", **EQUILIBRADO)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
        org.ops_por_ms = PLAZO_LOGICO

        dormido_mundo = 0
        cuenta = {"peticiones": 0, "obedecido": 0, "mordiscos_dormida": 0}
        previo = {"dormida": False, "mordiscos": 0}

        def contar_sueno(_o: Any, onda: Any) -> None:
            nonlocal dormido_mundo
            if getattr(mundo.env, "dormido", False):
                dormido_mundo += 1
            if any(c.carga.get("ineludible") is True for c in onda.acc("Accion").values()):
                cuenta["peticiones"] += 1
            if onda.notas.get("ineludible"):
                cuenta["obedecido"] += 1
            mord = int(mundo.env.registro["mordiscos_recibidos"])
            if mord > previo["mordiscos"] and previo["dormida"]:
                cuenta["mordiscos_dormida"] += mord - previo["mordiscos"]
            previo["mordiscos"] = mord
            if mundo.env.causa_muerte is None:
                previo["dormida"] = bool(mundo.env.dormido)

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
            "huella_mapa": huella,
            "peticiones_ineludible": cuenta["peticiones"],
            "ineludible_obedecido": cuenta["obedecido"],
            "mordiscos_dormida": cuenta["mordiscos_dormida"],
            "muerte_lobo_dormida": bool(causa == "lobo" and previo["dormida"]),
        })
        legado = memoria.legado(org.ciclo)

    return {"linaje": idx_linaje, "vidas": vidas_res}


def ejecutar_condicion(cond: str, ruta_arbol: str, salida_json: str, n_linajes: int = LINAJES,
                       n_vidas: int = VIDAS) -> None:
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
        args = [(i, ruta_abs, cond, n_vidas) for i in range(1, n_linajes + 1)]
        for res in pool.map(_correr_linaje, args):
            linajes.append(res)
            if len(linajes) % 8 == 0 or len(linajes) == n_linajes:
                dt = time.perf_counter() - t0
                print(f"[{cond} ({commit})] {len(linajes)}/{n_linajes} linajes ({dt:.1f}s)", flush=True)

    datos = {
        "condicion": cond,
        "commit": commit,
        "semilla": SEMILLA,
        "nucleo": CONDICIONES[cond][0],
        "nucleo_sin": list(CONDICIONES[cond][1]),
        "con_herencia": CONDICIONES[cond][2],
        "linajes_n": n_linajes,
        "vidas_n": n_vidas,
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
    primera: List[float] = []
    causas: collections.Counter[str] = collections.Counter()
    topes = total_v = latidos_tot = dc_tot = dm_tot = cortados_tot = 0
    pet = obe = mord_dorm = muerte_lobo_dorm = 0
    for lin in datos["linajes"]:
        tramo = [v for v in lin["vidas"] if ini <= v["vida"] <= fin]
        medias_linaje.append(sum(v["pasos"] for v in tramo) / len(tramo))
        primera.append(float(lin["vidas"][0]["pasos"]))
        cortados_tot += sum(v["latidos_cortados"] for v in lin["vidas"])
        for v in tramo:
            total_v += 1
            causas[v["causa"]] += 1
            topes += int(v["tope"])
            latidos_tot += v["latidos"]
            dc_tot += v["dormido_core"]
            dm_tot += v["dormido_mundo"]
            pet += v["peticiones_ineludible"]
            obe += v["ineludible_obedecido"]
            mord_dorm += v["mordiscos_dormida"]
            muerte_lobo_dorm += int(v["muerte_lobo_dormida"])
    return {
        "condicion": datos["condicion"], "commit": datos["commit"], "medias_linaje": medias_linaje,
        "primera_vida": primera, "linajes_bajo_400": sum(1 for m in medias_linaje if m < 400.0),
        "vidas_tope": topes, "total_vidas_ventana": total_v, "causas": dict(causas.most_common()),
        "pct_dormido_core": 100.0 * dc_tot / max(1, latidos_tot),
        "pct_dormido_mundo": 100.0 * dm_tot / max(1, latidos_tot), "latidos_cortados": cortados_tot,
        "peticiones_ineludible": pet, "ineludible_obedecido": obe, "mordiscos_dormida": mord_dorm,
        "muertes_lobo_dormida": muerte_lobo_dorm,
    }


def analizar(salida_dir: str, ruta_est: str) -> None:
    sys.path.insert(0, os.path.abspath(ruta_est))
    from herramientas.arnes.estadistica import ic95_emparejado, ic95_t

    res: Dict[str, Dict[str, Any]] = {}
    for n in CONDICIONES:
        ruta = os.path.join(salida_dir, f"{n}.json")
        if os.path.exists(ruta):
            with open(ruta, encoding="utf-8") as f:
                res[n] = _resumir_cond(json.load(f))
    print("\n=== PRADERA (semilla 7039, plazo 40) ===")
    for n, r in res.items():
        med, li, ls = ic95_t(r["medias_linaje"])
        p1, p1i, p1s = ic95_t(r["primera_vida"])
        print(f"{n:12s} ({r['commit']}): media={med:.1f} [{li:.1f}; {ls:.1f}] | primera={p1:.1f} [{p1i:.1f}; {p1s:.1f}] | "
              f"tope={r['vidas_tope']}/{r['total_vidas_ventana']} | <400={r['linajes_bajo_400']}/{len(r['medias_linaje'])} | "
              f"dormido core/mundo={r['pct_dormido_core']:.2f}/{r['pct_dormido_mundo']:.2f} % | cortados={r['latidos_cortados']}")
        print(f"   causas: {r['causas']}")
        print(f"   peticiones={r['peticiones_ineludible']} obedecido={r['ineludible_obedecido']} "
              f"mordiscos_dormida={r['mordiscos_dormida']} muertes_lobo_dormida={r['muertes_lobo_dormida']}")
    print("\n=== DIFERENCIAS EMPAREJADAS POR LINAJE (IC 95 % t) ===")
    for a, b in [("con_reflejo", "sin_reflejo"), ("con_reflejo", "anterior_sh"), ("sin_reflejo", "anterior_sh")]:
        if a in res and b in res:
            d, li, ls = ic95_emparejado(res[a]["medias_linaje"], res[b]["medias_linaje"])
            d1, l1, s1 = ic95_emparejado(res[a]["primera_vida"], res[b]["primera_vida"])
            print(f"{a} - {b}: {d:+.1f} [{li:+.1f}; {ls:+.1f}] pasos | primera vida {d1:+.1f} [{l1:+.1f}; {s1:+.1f}]")
    with open(os.path.join(salida_dir, "resumen.json"), "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=2)


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("--trabajador", nargs=3, metavar=("COND", "RUTA", "SALIDA_JSON"))
    p.add_argument("--analizar", nargs=2, metavar=("SALIDA_DIR", "RUTA_EST"))
    p.add_argument("--linajes", type=int, default=LINAJES)
    p.add_argument("--vidas", type=int, default=VIDAS)
    a = p.parse_args()
    if a.trabajador:
        ejecutar_condicion(*a.trabajador, n_linajes=a.linajes, n_vidas=a.vidas)
    elif a.analizar:
        analizar(*a.analizar)


if __name__ == "__main__":
    main()
