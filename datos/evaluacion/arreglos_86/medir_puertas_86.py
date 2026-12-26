"""Encargo 86, «si sobra noche»: diagnóstico del quinto hallazgo de la auditoría externa en KeyCorridorS3R2.

¿Cuántas veces por vida vuelve a cerrar una puerta que ya había abierto, y pasa más en las vidas que fracasan?
Sin cambiar código. Camino del arnés (``herramientas/arnes/medicion.py``: ``crear_mundo`` con ``contrato=2`` y sin manual,
``preparar_perfil(nucleo="v2")``, la vida de ``_ejecutar_vida_real`` con un ``al_latir`` que cuenta las puertas).
20 linajes x 40 vidas, semilla 7061, plazo lógico 40, 2 procesos.

Una puerta «vuelve a cerrarse» cuando estaba abierta antes de un latido y cerrada después (la cierra IdA: en MiniGrid nada
más cierra puertas). Se cuenta también si ese latido llevaba el acto ``usar:puerta``.

Uso: python medir_puertas_86.py RUTA_ARBOL SALIDA_JSON [--linajes N --vidas M]
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from typing import Any, Dict, List, Set, Tuple

TAREA = "MiniGrid-KeyCorridorS3R2-v0"
SEMILLA = 7061
PLAZO_LOGICO = 40.0


def _abiertas(mundo: Any) -> Set[Tuple[int, int]]:
    grid = mundo._base.grid
    return {(x, y) for x in range(grid.width) for y in range(grid.height)
            for o in [grid.get(x, y)] if o is not None and o.type == "door" and o.is_open}


def _linaje(arg: Tuple[int, str, int]) -> Dict[str, Any]:
    idx, ruta, n_vidas = arg
    if ruta not in sys.path:
        sys.path.insert(0, ruta)
    import ida
    if os.path.normcase(os.path.dirname(os.path.abspath(ida.__file__))) != os.path.normcase(os.path.join(ruta, "ida")):
        raise RuntimeError(f"PARA: ida importada desde {ida.__file__}")
    from herramientas.arnes.medicion import EQUILIBRADO, LATIDOS_POR_PASO, crear_mundo, preparar_perfil
    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo = crear_mundo(TAREA)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2")
    azar_base = Azar(SEMILLA)
    legado: Dict[str, Any] = {}
    vidas: List[Dict[str, Any]] = []
    try:
        for g in range(1, n_vidas + 1):
            azar_vida = azar_base.derivar(10000 * idx + g)
            mundo.reiniciar(azar_vida.semilla)
            memoria = Memoria(mundo.perfil.memoria)
            if legado:
                memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
            arquetipo = Arquetipo(linaje=mundo.nombre.capitalize(), **EQUILIBRADO)
            org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
            org.ops_por_ms = PLAZO_LOGICO
            cuenta = {"cierres": 0, "cierres_usar_puerta": 0, "aperturas": 0, "usar_puerta": 0}
            antes = [_abiertas(mundo)]

            def al_latir(_o: Any, onda: Any) -> None:
                ahora = _abiertas(mundo)
                cerradas = antes[0] - ahora
                acc = onda.ef("Accion").get("Accion")
                acto = (acc.carga.get("origen") or {}).get("acto") if acc is not None else None
                if acto == "usar:puerta":
                    cuenta["usar_puerta"] += 1
                if cerradas:
                    cuenta["cierres"] += len(cerradas)
                    if acto == "usar:puerta":
                        cuenta["cierres_usar_puerta"] += len(cerradas)
                cuenta["aperturas"] += len(ahora - antes[0])
                antes[0] = ahora

            diag0 = mundo.diagnostico()
            max_pasos = int(diag0.get("max_pasos") or getattr(mundo, "longitud", 3000) or 3000)
            vividos = int(org.vivir(LATIDOS_POR_PASO * max_pasos, al_latir=al_latir))
            diag = mundo.diagnostico()
            termino = bool(mundo.terminado())
            exito = bool(diag.get("exito")) and termino
            cortados = int(org.contadores["guillotinas"])
            if cortados:
                raise RuntimeError(f"LATIDOS CORTADOS: linaje {idx}, vida {g}: {cortados}")
            vidas.append({"vida": g, "exito": exito, "pasos": int(diag.get("pasos", 0)), "latidos": vividos,
                          "causa_fin": str(diag.get("causa_fin") if termino else "atasco"), "latidos_cortados": cortados,
                          **cuenta})
            legado = memoria.legado(org.ciclo)
    finally:
        mundo.cerrar()
    return {"linaje": idx, "vidas": vidas}


def main() -> None:
    p = argparse.ArgumentParser()
    p.add_argument("ruta")
    p.add_argument("salida")
    p.add_argument("--linajes", type=int, default=20)
    p.add_argument("--vidas", type=int, default=40)
    a = p.parse_args()
    ruta = os.path.abspath(a.ruta)
    t0 = time.perf_counter()
    linajes: List[Dict[str, Any]] = []
    with ProcessPoolExecutor(max_workers=2) as pool:
        for res in pool.map(_linaje, [(i, ruta, a.vidas) for i in range(1, a.linajes + 1)]):
            linajes.append(res)
            print(f"{len(linajes)}/{a.linajes} linajes ({time.perf_counter() - t0:.0f}s)", flush=True)
    datos = {"tarea": TAREA, "semilla": SEMILLA, "linajes_n": a.linajes, "vidas_n": a.vidas, "plazo_logico": PLAZO_LOGICO,
             "tiempo_s": round(time.perf_counter() - t0, 1), "linajes": linajes}
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    with open(a.salida, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print("guardado", a.salida, flush=True)


if __name__ == "__main__":
    main()
