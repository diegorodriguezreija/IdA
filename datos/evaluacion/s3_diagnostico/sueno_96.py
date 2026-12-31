"""Encargo 96, medida añadida DESPUÉS de ver las tablas: ¿los mordiscos de más con S3 le llegan dormida, y quién la acostó?
Semilla de desarrollo 31 (las reservadas se usan una vez): da una pista, no una confirmación.

    python sueno_96.py --salida FICHERO.json [--linajes 24] [--vidas 10] [--procesos 3]

Escrito antes de lanzarla: si la causa es el ``dormir`` de S3, con S3 suben los mordiscos dormida y no los de despierta, y la
mayoría de los de dormida siguen a un sueño que empezó ``S3|dormir``. Cada sueño se apunta a quien decidió en el latido en que
se durmió, y se marca si la regla de D26 (``Susto.quita_el_sueño``) lo habría retrasado o si el susto fue cerca."""

import argparse
import collections
import dataclasses
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Tuple

from medir_96 import D24_D26, PLAZO_LOGICO, RAIZ, _nombre


def linaje(arg: Tuple[str, int, int]) -> Tuple[str, int, List[Dict[str, Any]]]:
    grupo, i, cuantas = arg
    sys.path.insert(0, RAIZ)
    from ida.core.latido import Organismo
    from ida.mundos.pradera2 import MundoPradera2
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    con_s3 = grupo == "S3"
    mundo: Any = MundoPradera2(manual=True)
    mundo.perfil = dataclasses.replace(mundo.perfil, **dict.fromkeys(D24_D26, True), probar_hipotesis=con_s3)
    hereda = ("pistas", "valor_actos", "valor_actos_veces") if con_s3 else ("pistas",)
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    for g in range(1, cuantas + 1):
        azar = Azar(31).derivar(i).derivar(g)
        mundo.reiniciar(azar.semilla % (2**31 - 1))
        env = mundo.env
        memoria = Memoria(mundo.perfil.memoria)
        memoria.aplicar_manual(mundo.manual())
        if legado:
            memoria.heredar(legado)
        org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), memoria, azar)
        org.ops_por_ms = PLAZO_LOGICO
        n: collections.Counter[str] = collections.Counter()
        sueño = {"quien": "", "dormida": False}
        lobos_env = env._actualizar_lobos

        def morder(env: Any = env, lobos_env: Any = lobos_env, n: Any = n, sueño: Any = sueño) -> bool:
            antes, dormida = env.registro["mordiscos_recibidos"], env.dormido
            r = bool(lobos_env())
            m = env.registro["mordiscos_recibidos"] - antes
            n["dormida" if dormida else "despierta"] += m
            if dormida and m:
                n[f"mordisco|{sueño['quien'] or 'mismo_latido'}"] += m
            return r
        env._actualizar_lobos = morder

        def contar(o: Any, onda: Any, n: Any = n, env: Any = env, sueño: Any = sueño) -> None:
            accion = onda.reactiva.ef.get("Accion", {}).get("Accion")
            if env.dormido and not sueño["dormida"]:
                s = o.memoria.seccion("susto")
                regla = "retrasaria" if s.quita_el_sueño(o.ciclo, o.soma.vitalidad) else (
                    "cerca" if s.cerca(o.cuerpo, o.mundo._marco(env.pos)) else "a_salvo")
                sueño["quien"] = f"{_nombre(accion) if accion is not None else 'nadie'}|{regla}"
                n[f"sueño|{sueño['quien']}"] += 1
            if not env.dormido:
                sueño["quien"] = ""
            sueño["dormida"] = env.dormido
            n["latidos_dormida"] += env.dormido

        org.vivir(60000, contar)
        if org.contadores["guillotinas"]:
            raise RuntimeError(f"PARA: latidos cortados en {grupo} linaje {i} vida {g}")
        vidas.append({"vida": g, "pasos": int(mundo.t), "causa": str(env.causa_muerte or "final"), "cortados": 0, **n})
        legado = {k: v for k, v in memoria.legado(org.ciclo).items() if k in hereda}
    return grupo, i, vidas


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--salida", required=True)
    ap.add_argument("--linajes", type=int, default=24)
    ap.add_argument("--vidas", type=int, default=10)
    ap.add_argument("--procesos", type=int, default=3)
    a = ap.parse_args()
    r: Dict[str, Dict[int, Any]] = {"base": {}, "S3": {}}
    with ProcessPoolExecutor(a.procesos) as ej:
        for g, i, v in ej.map(linaje, [(g, i, a.vidas) for i in range(1, a.linajes + 1) for g in r]):
            r[g][i] = v
            print(g, i, [x["pasos"] for x in v], flush=True)
    with open(a.salida, "w", encoding="utf-8") as f:
        json.dump(r, f, ensure_ascii=False, indent=0)
