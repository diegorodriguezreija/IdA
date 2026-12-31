"""Encargo 96, diagnóstico de S3 (D25) en la pradera 2 con manual. Solo mide: no cambia nada de ``ida/``. Plazo lógico 40.

    python medir_96.py --parte efecto --salida CARPETA_TEMPORAL [--procesos 2]
    python medir_96.py --parte legado --salida CARPETA_TEMPORAL [--procesos 2]

- «efecto» (apartados 1 y 2): «base» (D24 y D26) contra «S3» (lo mismo más D25).
- «legado» (apartado 3): S3 con un legado envenenado en la primera vida (``esperar|sesgo`` = +1) y, de control, sin él.

Los grupos usan los mismos sorteos. Entre vidas pasan las pistas y, con S3, ``valor_actos`` y sus veces (como en el encargo 90).
Cada linaje se guarda al acabar: si se corta, se reanuda. Un latido cortado para la medición. Resumen: resumir_96.py."""

import argparse
import collections
import dataclasses
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
D24_D26 = ("volver_a_lo_visto", "buscar_siempre", "no_acostarse_con_necesidad", "formas_de_buscar", "dormir_a_salvo")
PARTES: Dict[str, Dict[str, Any]] = {
    "efecto": {"semilla": 7111, "linajes": 48, "vidas": 10, "grupos": ("base", "S3")},
    "legado": {"semilla": 7112, "linajes": 24, "vidas": 15, "grupos": ("limpio", "veneno")},
    "ensayo_efecto": {"semilla": 31, "linajes": 4, "vidas": 3, "grupos": ("base", "S3")},
    "ensayo_legado": {"semilla": 31, "linajes": 4, "vidas": 3, "grupos": ("limpio", "veneno")},
}
VENENO = {"valor_actos": {"esperar|sesgo": 1.0}}
HUYEN = ("huir", "quieto_o_huir", "sobresalto")   # las estrategias que proponen huir
VENTANA = 5                                       # pasos tras la decisión en los que se cuentan los mordiscos
PLAZO_LOGICO = 40.0


def _manhattan(a: Any, b: Any) -> int:
    return abs(int(a[0]) - int(b[0])) + abs(int(a[1]) - int(b[1]))


def _nombre(accion: Any) -> str:
    """Quién decidió: «S3|ir:lobo» si fue la hipótesis; si no, el nombre de la estrategia («explorar») o «core»."""
    origen = accion.carga.get("origen") or {}
    if accion.carga.get("motivo") == "hipotesis":
        return f"S3|{origen.get('acto')}"
    partes = str(origen.get("estrategia", "")).split(":")
    return (partes[1] if len(partes) > 1 else partes[0]) or "core"


def linaje(arg: Tuple[str, str, int]) -> Dict[str, Any]:
    parte, grupo, i = arg
    sys.path.insert(0, RAIZ)
    import ida
    if os.path.realpath(os.path.dirname(os.path.dirname(os.path.abspath(ida.__file__)))) != os.path.realpath(RAIZ):
        raise RuntimeError(f"PARA: ida se importa de {ida.__file__}, no de {RAIZ}")
    from ida.core.latido import Organismo
    from ida.mundos.pradera2 import MundoPradera2
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    cfg = PARTES[parte]
    con_s3 = grupo != "base"
    mundo: Any = MundoPradera2(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24_D26, True), probar_hipotesis=con_s3)
    hereda = ("pistas", "valor_actos", "valor_actos_veces") if con_s3 else ("pistas",)
    legado: Dict[str, Any] = dict(VENENO) if grupo == "veneno" else {}
    vidas: List[Dict[str, Any]] = []
    for g in range(1, cfg["vidas"] + 1):
        azar = Azar(cfg["semilla"]).derivar(i).derivar(g)
        mundo.reiniciar(azar.semilla % (2**31 - 1))
        env = mundo.env
        memoria = Memoria(mundo.perfil.memoria)
        memoria.aplicar_manual(mundo.manual())
        if legado:
            memoria.heredar(legado)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), memoria, azar)
        org.ops_por_ms = PLAZO_LOGICO
        peso = (lambda m=memoria: float(m.seccion("valor_actos").pesos.get("esperar|sesgo", 0.0))) if con_s3 else (lambda: 0.0)
        peso_al_nacer = peso()
        mordiscos: List[int] = []
        encuentros: List[int] = []      # pasos en los que empieza a percibir peligro
        lobos_env = env._actualizar_lobos

        def morder(env: Any = env, lobos_env: Any = lobos_env, mordiscos: Any = mordiscos) -> bool:
            antes = env.registro["mordiscos_recibidos"]
            r = bool(lobos_env())
            mordiscos.extend([env.paso] * (env.registro["mordiscos_recibidos"] - antes))
            return r
        env._actualizar_lobos = morder

        n: collections.Counter[str] = collections.Counter()
        # paso, quién, (distancia, propio, total) con peligro y sin huida, (tramo, propio) sin peligro y con un susto recordado
        decisiones: List[Tuple[int, str, Optional[Tuple[int, int, int]], Optional[Tuple[str, int]]]] = []
        clases: collections.Counter[str] = collections.Counter()
        previo: Dict[str, Any] = {"paso": env.paso, "pos": env.pos, "lobos": [x.pos for x in env.lobos], "peligro": False}

        def contar(o: Any, onda: Any, n: Any = n, env: Any = env, decisiones: Any = decisiones, clases: Any = clases,
                   previo: Any = previo, encuentros: Any = encuentros) -> None:
            antes = dict(previo)
            previo.update(paso=env.paso, pos=env.pos, lobos=[x.pos for x in env.lobos])
            n["latidos"] += 1
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            alarma = onda.ev("Supervivencia").get("alarma")
            if accion is None or alarma is None:       # dormida: nadie decide
                return
            quien = _nombre(accion)
            candidatos = onda.acc("Accion").values()
            huye = any(_nombre(c) in HUYEN for c in candidatos)
            peligro = float(alarma.carga["peligro"])
            n["con_peligro"] += peligro > 0.0
            n["con_huida"] += huye
            if peligro > 0.0 and not antes["peligro"]:
                encuentros.append(antes["paso"])
            previo["peligro"] = peligro > 0.0
            medida = recuerdo = None
            if peligro > 0.0 and not huye:
                cosas = [(tuple(e.carga["datos"]["pos"]), e.clase) for e in onda.ev("Exterocepcion").values()
                         if e.rasgo("lugar") < 0.5 and e.rasgo("peligro") > 0.0 and (e.carga.get("datos") or {}).get("pos")]
                aqui = o.mundo._marco(antes["pos"])
                if cosas:
                    p, clase = min(cosas, key=lambda c: _manhattan(c[0], aqui))
                    clases[clase] += 1
                    d = _manhattan(p, aqui)
                    propio = _manhattan(p, o.mundo._marco(env.pos)) - d
                    k = min(range(len(env.lobos)), key=lambda w: _manhattan(antes["lobos"][w], antes["pos"]))
                    n["sin_lobo"] += _manhattan(antes["lobos"][k], antes["pos"]) != d
                    medida = (d, propio, _manhattan(env.lobos[k].pos, env.pos) - _manhattan(antes["lobos"][k], antes["pos"]))
                else:
                    n["sin_posicion"] += 1
            susto = o.memoria.seccion("susto")
            if peligro == 0.0 and susto.lugar is not None:   # ya no lo ve, pero recuerda dónde lo vio
                edad = o.ciclo - susto.latido
                d = _manhattan(susto.lugar, o.mundo._marco(antes["pos"]))
                tramo = ("<20" if edad < 20 else "20-99" if edad < 100 else "100+") + ("|<=8" if d <= 8 else "|>8")
                recuerdo = (tramo, _manhattan(susto.lugar, o.mundo._marco(env.pos)) - d)
            decisiones.append((antes["paso"], quien, medida, recuerdo))
            hip = onda.notas.get("hipotesis")
            n["s3_pierde"] += hip is not None and not quien.startswith("S3|")
            n["s3_cadena"] += hip is not None and hip["cadena"]

        org.vivir(60000, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {parte} {grupo} linaje {i} vida {g}")
        # Por quien decide: [veces, mordiscos en los VENTANA pasos siguientes]; con peligro y sin huida, además por distancia:
        # [veces, suma del cambio por el paso propio, suma del cambio total, se acercan, se alejan, mordiscos después].
        # Sin peligro y con un susto recordado, por tramo: [veces, suma del cambio, se acercan, se alejan, seguidas de un encuentro, mordiscos]
        todas: Dict[str, List[int]] = {}
        cerca: Dict[str, Dict[str, List[int]]] = {}
        lejos: Dict[str, Dict[str, List[int]]] = {}
        for t, quien, medida, recuerdo in decisiones:
            m = sum(t < x <= t + VENTANA for x in mordiscos)
            a = todas.setdefault(quien, [0, 0])
            a[0] += 1
            a[1] += m
            if medida is not None:
                d, propio, total = medida
                b = cerca.setdefault(quien, {}).setdefault(str(d), [0] * 6)
                for j, v in enumerate((1, propio, total, propio < 0, propio > 0, m)):
                    b[j] += int(v)
            if recuerdo is not None:
                tramo, propio = recuerdo
                c = lejos.setdefault(quien, {}).setdefault(tramo, [0] * 6)
                e = any(t < x <= t + VENTANA for x in encuentros)
                for j, v in enumerate((1, propio, propio < 0, propio > 0, e, m)):
                    c[j] += int(v)
        pesos = memoria.seccion("valor_actos").pesos if con_s3 else {}
        vidas.append({
            "vida": g, "cortados": 0, "pasos": int(mundo.t), "causa": str(env.causa_muerte or "final"), "mordiscos": len(mordiscos),
            "encuentros": len(encuentros), "sesgo": {k.split("|")[0]: round(float(v), 3) for k, v in pesos.items() if k.endswith("|sesgo")},
            **n, "peso_esperar": [round(peso_al_nacer, 4), round(peso(), 4)], "clases": dict(clases), "todas": todas, "cerca": cerca, "lejos": lejos})
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k in hereda}
    return {"parte": parte, "grupo": grupo, "linaje": i, "vidas": vidas}


def medir(parte: str, salida: str, procesos: int) -> None:
    cfg = PARTES[parte]
    os.makedirs(salida, exist_ok=True)
    commit, sucio = (subprocess.run(["git", *a], cwd=RAIZ, capture_output=True, text=True, check=True).stdout.strip()
                     for a in (["rev-parse", "HEAD"], ["status", "--porcelain", "--", "ida"]))
    if sucio:
        sys.exit("PARA: ida/ tiene cambios sin confirmar")
    faltan = [(parte, g, i) for i in range(1, cfg["linajes"] + 1) for g in cfg["grupos"]
              if not os.path.exists(os.path.join(salida, f"{parte}_{g}_{i:02d}.json"))]
    t = time.time()
    with ProcessPoolExecutor(max_workers=procesos) as pool:
        for k, f in enumerate(as_completed([pool.submit(linaje, a) for a in faltan]), 1):
            r = {**f.result(), "commit": commit}
            with open(os.path.join(salida, f"{parte}_{r['grupo']}_{r['linaje']:02d}.json"), "w", encoding="utf-8") as fh:
                json.dump(r, fh, ensure_ascii=False)
            print(f"{parte} {k}/{len(faltan)} {r['grupo']} linaje {r['linaje']} ({time.time() - t:.0f} s)", flush=True)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--parte", choices=sorted(PARTES), required=True)
    ap.add_argument("--salida", required=True)
    ap.add_argument("--procesos", type=int, default=2)
    a = ap.parse_args()
    medir(a.parte, a.salida, a.procesos)
