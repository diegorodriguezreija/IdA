"""Error de posición de la integración de trayectoria en Crafter (G2).

Vidas sin herencia, con la configuración de la medición oficial (vista oficial, manual estricto, arquetipo Equilibrado,
plazo lógico 40), hasta acumular ``--pasos`` pasos del entorno. En cada latido compara la posición integrada por el
cuerpo con la real contada desde el nacimiento (``MundoCrafter.error_posicion``, solo para medir) y cuenta las
correcciones de deriva. En MiniGrid lo mide ``evaluar_minigrid.py``.

    python herramientas/error_posicion.py --pasos 20000 --semilla 31
"""

import argparse
import json
import os
import sys
import time
from typing import Any, Dict, List

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from ida.core.latido import Organismo  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

EQUILIBRADO = {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60}


def medir(pasos: int, semilla: int) -> Dict[str, Any]:
    from ida.mundos.crafter import MundoCrafter

    m = MundoCrafter(vista="oficial", longitud=10000, manual="estricto")
    base = Azar(semilla)
    vidas: List[Dict[str, Any]] = []
    total, k = 0, 0
    while total < pasos:
        k += 1
        azar = base.derivar(k)
        m.reiniciar(azar.semilla, longitud=min(10000, pasos - total))
        memoria = Memoria(m.perfil.memoria)
        memoria.aplicar_manual(m.manual())
        org = Organismo(m, crear_sistemas(), Arquetipo(linaje="Crafter", **EQUILIBRADO), memoria, azar, con_experiencia=True)
        org.ops_por_ms = 40.0
        maximo = [0, 0]

        def anotar(o: Any, onda: Any, maximo: List[int] = maximo) -> None:
            maximo[0] = max(maximo[0], m.error_posicion())
            maximo[1] += 1

        org.vivir(min(10000, pasos - total), al_latir=anotar)
        total += m.t
        vidas.append({"vida": k, "semilla": azar.semilla, "pasos": m.t, "latidos": maximo[1], "error_max": maximo[0],
                      "correcciones": len(m.correcciones)})
    m.cerrar()
    return {"herramienta": "error_posicion.py", "fecha": time.strftime("%Y-%m-%d %H:%M"), "semilla": semilla, "pasos": total,
            "vidas": len(vidas), "latidos": sum(v["latidos"] for v in vidas),
            "error_max": max(v["error_max"] for v in vidas), "correcciones": sum(v["correcciones"] for v in vidas),
            "por_vida": vidas}


def main() -> int:
    parser = argparse.ArgumentParser(description="Error de posición de la integración de trayectoria en Crafter (G2)")
    parser.add_argument("--pasos", type=int, default=20000)
    parser.add_argument("--semilla", type=int, default=31)
    parser.add_argument("--salida", default=None)
    args = parser.parse_args()
    if 1000 <= args.semilla <= 1009:
        parser.error("las semillas 1000 a 1009 están reservadas")
    res = medir(args.pasos, args.semilla)
    print(f"Crafter, semilla {res['semilla']}: {res['pasos']} pasos del entorno, {res['vidas']} vidas, {res['latidos']} latidos;"
          f" error de posición máximo {res['error_max']}, correcciones {res['correcciones']}")
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
