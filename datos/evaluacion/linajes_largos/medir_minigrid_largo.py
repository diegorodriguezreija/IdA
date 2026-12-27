"""Linajes largos en una tarea de MiniGrid por el camino del arnés (``herramientas/arnes/medicion.py``): ``crear_mundo``
(``contrato=2``, sin manual), ``preparar_perfil`` y la vida de ``_ejecutar_vida_real``. Un proceso por llamada; cada vida
guarda éxito, pasos, latidos y latidos cortados, y cada 10 vidas el tamaño de lo heredado.

Uso: python medir_minigrid_largo.py TAREA CONDICION LINAJES VIDAS SEMILLA SALIDA_JSON
CONDICION: v2 | v2_sin_aprender
"""

from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

RAIZ = Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from herramientas.arnes.medicion import _ejecutar_vida_real, crear_mundo, preparar_perfil  # noqa: E402
from herramientas.mapa.medir import tamano_legado  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402

PLAZO_LOGICO = 40.0
ABLACIONES = {"v2": (), "v2_sin_aprender": ("aprender",)}


def main() -> None:
    tarea, cond, n_lin, n_vid, semilla, salida = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    mundo = crear_mundo(tarea)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=ABLACIONES[cond])
    azar_base = Azar(semilla)
    t0 = time.perf_counter()
    linajes: List[Dict[str, Any]] = []
    try:
        for idx in range(1, n_lin + 1):
            legado: Dict[str, Any] = {}
            vidas: List[Dict[str, Any]] = []
            for g in range(1, n_vid + 1):
                res, nuevo = _ejecutar_vida_real(mundo, azar_base.derivar(10000 * idx + g), legado, True, PLAZO_LOGICO)
                if res["latidos_cortados"]:
                    raise RuntimeError(f"LATIDOS CORTADOS: {tarea} {cond} linaje {idx} vida {g}: {res['latidos_cortados']}")
                fila = {"vida": g, "exito": bool(res["exito"]), "pasos": int(res["pasos"]), "latidos": int(res["latidos"]),
                        "causa_fin": res["causa_fin"], "latidos_cortados": int(res["latidos_cortados"])}
                if g % 10 == 0:
                    fila["legado"] = tamano_legado(nuevo)
                vidas.append(fila)
                legado = nuevo
            linajes.append({"linaje": idx, "vidas": vidas})
            print(f"[{tarea} | {cond}] {idx}/{n_lin} linajes ({time.perf_counter() - t0:.0f}s)", flush=True)
    finally:
        mundo.cerrar()
    datos = {"mundo": tarea, "condicion": cond, "semilla": semilla, "linajes_n": n_lin, "vidas_n": n_vid,
             "plazo_logico": PLAZO_LOGICO, "contrato": 2, "manual": False, "linajes": linajes}
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(datos, f, ensure_ascii=False, indent=1)
    print(f"[{tarea} | {cond}] guardado ({time.perf_counter() - t0:.0f}s)", flush=True)


if __name__ == "__main__":
    main()
