"""Éxito vida a vida de linajes con herencia, para cualquier tarea del arnés (encargo 78). Solo diagnóstico.

Cada vida se ejecuta con ``herramientas.arnes.medicion._ejecutar_vida_real`` y las semillas del arnés
(``Azar(semilla).derivar(10000 · linaje + vida)``), como ``ejecutar_linaje``, pero se guarda cada vida (éxito, pasos,
causa y latidos cortados), en el formato de ``diagnostico_h3`` sin eslabones: una línea JSON por linaje en ``--dir``
(se reanuda saltando los hechos) que al final se copia a ``--destino`` con ``meta.json``.

Uso: ``python -u -m herramientas.exito_linajes --tarea MiniHack-Room-Monster-15x15-v0 --linajes 24 --vidas 100
--semilla 42 --dir <tmp> --destino datos/...``
"""

from __future__ import annotations

import argparse
import datetime
import json
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from herramientas.arnes.medicion import _ejecutar_vida_real, crear_mundo, preparar_perfil
from herramientas.metadatos_ejecucion import metadatos_ejecucion
from ida.nucleo.azar import Azar

RAIZ = Path(__file__).resolve().parents[1]


def linaje(tarea: str, semilla: int, idx: int, vidas: int, plazo: float, sin: List[str]) -> Dict[str, Any]:
    mundo = crear_mundo(tarea)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=tuple(sin))
    base, legado = Azar(semilla), {}   # type: Azar, Dict[str, Any]
    filas = []
    try:
        for g in range(1, vidas + 1):
            res, legado = _ejecutar_vida_real(mundo, base.derivar(10000 * idx + g), legado, "herencia" not in sin, plazo)
            filas.append({"exito": bool(res["exito"]), "pasos": int(res["pasos"]), "causa": res.get("causa_fin"),
                          "cortados": int(res["latidos_cortados"])})
    finally:
        mundo.cerrar()
    return {"tarea": tarea, "semilla": semilla, "linaje": idx, "sin": sin,
            "latidos_cortados": sum(f["cortados"] for f in filas), "vidas": filas}


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarea", required=True)
    ap.add_argument("--linajes", type=int, default=24)
    ap.add_argument("--vidas", type=int, default=100)
    ap.add_argument("--semilla", type=int, default=42)
    ap.add_argument("--plazo", type=float, default=40.0)
    ap.add_argument("--sin", default="")
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--destino", type=Path, required=True)
    a = ap.parse_args(argv)
    sin = [s for s in a.sin.split(",") if s]
    a.dir.mkdir(parents=True, exist_ok=True)
    meta = {"fecha": datetime.date.today().isoformat(), "tarea": a.tarea, "semilla": a.semilla, "linajes": a.linajes,
            "vidas": a.vidas, "plazo": a.plazo, "sin": sin,
            "comando": "python -m herramientas.exito_linajes " + " ".join(sys.argv[1:]),
            "ejecucion": metadatos_ejecucion(str(RAIZ), ("minihack", "nle", "minigrid", "gymnasium"))}
    salida = a.dir / "resultados.jsonl"
    hechos = {json.loads(x)["linaje"] for x in salida.read_text(encoding="utf-8").splitlines()} if salida.exists() else set()
    for idx in range(1, a.linajes + 1):
        if idx in hechos:
            continue
        r = linaje(a.tarea, a.semilla, idx, a.vidas, a.plazo, sin)
        with salida.open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{a.tarea} linaje {idx}: éxitos {sum(v['exito'] for v in r['vidas'])}/{a.vidas}, "
              f"latidos cortados {r['latidos_cortados']}", flush=True)
    (a.dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    a.destino.mkdir(parents=True, exist_ok=True)
    for f in (salida, a.dir / "meta.json"):
        shutil.copy2(f, a.destino / f.name)


if __name__ == "__main__":
    main()
