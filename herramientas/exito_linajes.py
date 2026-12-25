"""Éxito vida a vida de linajes con herencia, para cualquier tarea del arnés (encargo 78). Solo diagnóstico.

Cada vida se ejecuta con ``herramientas.arnes.medicion._ejecutar_vida_real`` y las semillas del arnés
(``Azar(semilla).derivar(10000 · linaje + vida)``), como ``ejecutar_linaje``, pero se guarda cada vida (éxito, pasos,
causa y latidos cortados), en el formato de ``diagnostico_h3`` sin eslabones: una línea JSON por linaje en ``--dir``
(se reanuda saltando los hechos) que al final se copia a ``--destino`` con ``meta.json``.

Políticas (``--politica``), para comparar con el azar (sin cambiar ``ida/``):

- ``nucleo`` (por defecto): IdA con el núcleo v2 y las ablaciones de ``--sin``;
- ``azar_actos``: el cuerpo de IdA percibe y actúa, pero el Tribunal elige uniformemente entre los actos que ofrece el
  repertorio (con ``ctx.azar``). Se sustituye ``TribunalV2.reactiva`` solo en el proceso de esta herramienta. Dormido o
  sin repertorio, como siempre. Úsese con ``--sin aprender,herencia``: no aprende ni hereda;
- ``azar_primitivas``: sin organismo; en cada paso, una primitiva al azar uniforme de las que el mundo ofrece a IdA
  (``mundo.primitivas()``), con ``random.Random(semilla de la vida)``, hasta que acaba el episodio. No aprende ni hereda.

Cada vida guarda además si murió (``causa`` = «muerte»).

Uso: ``python -u -m herramientas.exito_linajes --tarea MiniHack-Room-Monster-15x15-v0 --linajes 24 --vidas 100
--semilla 42 --dir <tmp> --destino datos/...``
"""

from __future__ import annotations

import argparse
import datetime
import json
import random
import shutil
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

from herramientas.arnes.medicion import _ejecutar_vida_real, crear_mundo, preparar_perfil
from herramientas.metadatos_ejecucion import metadatos_ejecucion
from ida.nucleo.azar import Azar

RAIZ = Path(__file__).resolve().parents[1]


POLITICAS = ("nucleo", "azar_actos", "azar_primitivas")


def elegir_al_azar() -> None:
    """``azar_actos``: el Tribunal v2 elige uniformemente entre los actos del repertorio (solo en este proceso)."""
    from ida.core.actuar.tribunal_v2 import TribunalV2

    original = TribunalV2.reactiva

    def reactiva(self: Any, ctx: Any) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        actos = list(rep.carga["actos"]) if rep is not None and not ctx.soma.dormido else []
        if not actos:
            original(self, ctx)
            return
        a = ctx.azar.eleccion(actos)
        ctx.onda.notas["elegido"] = a["clave"]
        self._decidir(ctx, a["verbo"], a["objetivo"], a.get("clase", ""), a["clave"], dict(a.get("datos") or {}),
                      {"acto": a["clave"]}, 0.0)

    TribunalV2.reactiva = reactiva   # type: ignore[method-assign]


def vida_primitivas(mundo: Any, azar_vida: Azar) -> Dict[str, Any]:
    """``azar_primitivas``: primitivas del mundo al azar uniforme hasta el final del episodio."""
    mundo.reiniciar(azar_vida.semilla)
    rng = random.Random(int(azar_vida.semilla or 0))
    prims = list(mundo.primitivas())
    while not mundo.terminado():
        mundo.ejecutar_primitivas([rng.choice(prims)])
    diag = mundo.diagnostico()
    return {"exito": bool(diag.get("exito")), "pasos": int(diag.get("pasos", 0)), "causa_fin": diag.get("causa_fin"),
            "latidos_cortados": 0}


def linaje(tarea: str, semilla: int, idx: int, vidas: int, plazo: float, sin: List[str],
           politica: str = "nucleo") -> Dict[str, Any]:
    mundo = crear_mundo(tarea)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=tuple(sin))
    base, legado = Azar(semilla), {}   # type: Azar, Dict[str, Any]
    filas = []
    try:
        for g in range(1, vidas + 1):
            azar_vida = base.derivar(10000 * idx + g)
            if politica == "azar_primitivas":
                res = vida_primitivas(mundo, azar_vida)
            else:
                res, legado = _ejecutar_vida_real(mundo, azar_vida, legado, "herencia" not in sin, plazo)
            filas.append({"exito": bool(res["exito"]), "pasos": int(res["pasos"]), "causa": res.get("causa_fin"),
                          "muerte": res.get("causa_fin") == "muerte", "cortados": int(res["latidos_cortados"])})
    finally:
        mundo.cerrar()
    return {"tarea": tarea, "semilla": semilla, "linaje": idx, "sin": sin, "politica": politica,
            "latidos_cortados": sum(f["cortados"] for f in filas), "vidas": filas}


def main(argv: Optional[List[str]] = None) -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tarea", required=True)
    ap.add_argument("--linajes", type=int, default=24)
    ap.add_argument("--vidas", type=int, default=100)
    ap.add_argument("--semilla", type=int, default=42)
    ap.add_argument("--plazo", type=float, default=40.0)
    ap.add_argument("--sin", default="")
    ap.add_argument("--politica", choices=POLITICAS, default="nucleo")
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--destino", type=Path, required=True)
    a = ap.parse_args(argv)
    sin = [s for s in a.sin.split(",") if s]
    if a.politica == "azar_actos":
        elegir_al_azar()
    a.dir.mkdir(parents=True, exist_ok=True)
    meta = {"fecha": datetime.date.today().isoformat(), "tarea": a.tarea, "semilla": a.semilla, "linajes": a.linajes,
            "vidas": a.vidas, "plazo": a.plazo, "sin": sin, "politica": a.politica,
            "comando": "python -m herramientas.exito_linajes " + " ".join(sys.argv[1:]),
            "ejecucion": metadatos_ejecucion(str(RAIZ), ("minihack", "nle", "minigrid", "gymnasium"))}
    salida = a.dir / "resultados.jsonl"
    hechos = {json.loads(x)["linaje"] for x in salida.read_text(encoding="utf-8").splitlines()} if salida.exists() else set()
    for idx in range(1, a.linajes + 1):
        if idx in hechos:
            continue
        r = linaje(a.tarea, a.semilla, idx, a.vidas, a.plazo, sin, a.politica)
        with salida.open("a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"{a.tarea} {a.politica} linaje {idx}: muertes {sum(v['muerte'] for v in r['vidas'])}, éxitos {sum(v['exito'] for v in r['vidas'])}/{a.vidas}, "
              f"latidos cortados {r['latidos_cortados']}", flush=True)
    (a.dir / "meta.json").write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding="utf-8")
    a.destino.mkdir(parents=True, exist_ok=True)
    for f in (salida, a.dir / "meta.json"):
        shutil.copy2(f, a.destino / f.name)


if __name__ == "__main__":
    main()
