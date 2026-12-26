"""Encargo 80 (repertorio general de actos): dos órdenes de comprobación, sin medir.

- ``probar``: una vida de `minimo` con el núcleo v2 y el repertorio general; cuenta los actos elegidos (para ver que elige
  actos distintos de ESPERAR). No interpreta nada.
- ``huella``: la huella de la cuadrícula con el núcleo v2 (SHA-256 de los actos de cada vida y del legado), en
  KeyCorridorS3R2, UnlockPickup, la pradera y Room-Monster-15x15, semilla 42, 2 linajes × 3 vidas, plazo lógico 40. Con
  ``--escribir`` la guarda como referencia (``tests/referencias/huella_cuadricula.json``); se escribe con el código de
  la base de la rama (``nucleo/sueno``) y el test ``tests/test_repertorio_general.py`` la compara con la de la rama.
  Las tareas que no se pueden crear en esta máquina (MiniHack fuera de WSL) se saltan y se dice.

Uso, desde la raíz del repositorio:
    python herramientas/repertorio_general.py probar [--semilla 33] [--latidos 1000]
    python herramientas/repertorio_general.py huella [--tareas ...] [--escribir]
"""

import argparse
import collections
import dataclasses
import hashlib
import json
import os
import sys
from typing import Any, Dict, List, Optional, Sequence

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if RAIZ not in sys.path:
    sys.path.insert(0, RAIZ)
if os.getcwd() not in sys.path:   # para escribir la referencia con el código de otra carpeta (la base de la rama)
    sys.path.insert(0, os.getcwd())

TAREAS = ("MiniGrid-KeyCorridorS3R2-v0", "MiniGrid-UnlockPickup-v0", "pradera", "MiniHack-Room-Monster-15x15-v0")
SEMILLA, LINAJES, VIDAS, PLAZO = 42, 2, 3, 40.0
REFERENCIA = os.path.join(RAIZ, "tests", "referencias", "huella_cuadricula.json")


def probar(semilla: int, latidos: int) -> Dict[str, Any]:
    from ida.core.latido import Organismo
    from ida.mundos.minimo import MundoMinimo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo = MundoMinimo()
    mundo.perfil = dataclasses.replace(mundo.perfil, nucleo="v2")
    mundo.reiniciar(semilla)
    org = Organismo(mundo, crear_sistemas(mundo.perfil), Arquetipo(), Memoria(mundo.perfil.memoria), Azar(semilla))
    org.ops_por_ms = PLAZO
    elegidos: collections.Counter = collections.Counter()

    def anotar(_o: Any, onda: Any) -> None:
        accion = onda.ef("Accion").get("Accion")
        acto = (accion.carga.get("origen") or {}).get("acto") if accion is not None else None
        elegidos[acto or "(sin repertorio)"] += 1

    vividos = org.vivir(latidos, anotar)
    return {"semilla": semilla, "latidos": vividos, "causa": org.causa_muerte, "puntuacion": mundo.puntuacion(),
            "cortados": int(org.contadores["guillotinas"]), "elegidos": dict(elegidos.most_common())}


def _sha(objeto: Any) -> str:
    return hashlib.sha256(json.dumps(objeto, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")).hexdigest()


def huella_tarea(tarea: str, ablaciones: Sequence[str] = ()) -> Dict[str, Any]:
    from herramientas.arnes.medicion import _ejecutar_vida_real, crear_mundo, preparar_perfil
    from ida.nucleo.azar import Azar

    mundo = crear_mundo(tarea)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=ablaciones)
    vidas: List[Dict[str, Any]] = []
    cortados = 0
    for linaje in range(1, LINAJES + 1):
        legado: Dict[str, Any] = {}
        for g in range(1, VIDAS + 1):
            resultado, legado = _ejecutar_vida_real(mundo, Azar(SEMILLA).derivar(10000 * linaje + g), legado, True, PLAZO,
                                                    grabar_actos=True)
            cortados += int(resultado["latidos_cortados"])
            vidas.append({"linaje": linaje, "vida": g, "latidos": resultado["latidos"], "actos": _sha(resultado["actos"]),
                          "legado": _sha(legado)})
    cerrar = getattr(mundo, "cerrar", None)
    if callable(cerrar):
        cerrar()
    return {"vidas": vidas, "cortados": cortados}


def huella(tareas: Sequence[str]) -> Dict[str, Any]:
    salida: Dict[str, Any] = {}
    for tarea in tareas:
        try:
            salida[tarea] = huella_tarea(tarea)
        except ImportError as e:   # MiniHack solo está en WSL
            print(f"{tarea}: no se puede crear aquí ({e}); se salta", file=sys.stderr)
    return salida


def main(argv: Optional[Sequence[str]] = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="orden", required=True)
    p = sub.add_parser("probar")
    p.add_argument("--semilla", type=int, default=33)
    p.add_argument("--latidos", type=int, default=1000)
    h = sub.add_parser("huella")
    h.add_argument("--tareas", nargs="+", default=list(TAREAS))
    h.add_argument("--escribir", action="store_true")
    a = ap.parse_args(argv)
    if a.orden == "probar":
        print(json.dumps(probar(a.semilla, a.latidos), ensure_ascii=False, indent=1))
        return 0
    datos = huella(a.tareas)
    if a.escribir:
        previa: Dict[str, Any] = {}
        if os.path.exists(REFERENCIA):
            with open(REFERENCIA, encoding="utf-8") as f:
                previa = json.load(f)
        previa.update(datos)   # Room-Monster se añade desde WSL sin borrar lo de Windows
        os.makedirs(os.path.dirname(REFERENCIA), exist_ok=True)
        with open(REFERENCIA, "w", encoding="utf-8") as f:
            json.dump(previa, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
        print(f"escrita {REFERENCIA}: {sorted(previa)}")
    else:
        print(json.dumps(datos, ensure_ascii=False, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
