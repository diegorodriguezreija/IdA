"""Barrido de hambre de los mundos vivos (``PUERTAS_CONDUCTA.md``, apartado 6.4): una vida por semilla (1 a 50) en mínimo y
archivos, con los valores por defecto del ejecutor (300 latidos, una generación, sin linaje previo) y plazo lógico, y la
causa de muerte de cada vida. La comparación entre dos versiones es pareada por semilla: muertes por hambre de cada una y
McNemar exacta sobre las discordantes. La puerta: 4 o más muertes por hambre que ``main`` en cualquiera de los dos mundos.

    python herramientas/barrido_hambre.py ejecutar --raiz <código> --mundo minimo --salida hambre_minimo_main.json
    python herramientas/barrido_hambre.py comparar hambre_minimo_main.json hambre_minimo_rama.json

``--raiz`` es la carpeta del código que se mide (por ejemplo, un ``git worktree`` de ``main``).
"""

import argparse
import math
import os
import sys
import tempfile
from typing import Any, Dict, List, Optional
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios, leer_json  # noqa: E402

SEMILLAS = range(1, 51)
LATIDOS = 300            # el valor por defecto del ejecutor (``ida/__main__.py``, ``--latidos``)
PLAZO_LOGICO = 40.0


def _causa(resumen: Dict[str, Any], final: Dict[str, Any]) -> str:
    """La causa de muerte que registra el organismo; si no la registra, la del último efecto; si no, hambre con la
    alimentación a 0 y, si no, desgaste (la misma regla que ``benchmark.py``). «vive» si acabó viva."""
    if resumen.get("vivo"):
        return "vive"
    if resumen.get("causa_muerte"):
        return str(resumen["causa_muerte"])
    if final.get("causa"):
        return str(final["causa"])
    return "hambre" if final.get("alimentacion", 1.0) <= 0.0 else "desgaste"


def ejecutar(raiz: str, mundo: str, salida: str, latidos: int = LATIDOS) -> None:
    sys.path.insert(0, os.path.abspath(raiz))
    import ida.ejecutor as ej
    from ida.ejecutor import ejecutar as vivir

    base = ej.Organismo

    class _ConPlazo(base):  # type: ignore[misc, valid-type]
        def __init__(self, *a: Any, **k: Any) -> None:
            super().__init__(*a, **k)
            self.ops_por_ms = PLAZO_LOGICO

    ej.Organismo = _ConPlazo   # type: ignore[misc]
    filas: List[Dict[str, Any]] = []
    for semilla in SEMILLAS:
        final: Dict[str, Any] = {}

        def al_latir(o: Any, _onda: Any, _r: Any) -> None:
            final["causa"] = getattr(o.ultimo_efecto, "causa", None) if o.ultimo_efecto else None   # noqa: B023
            final["alimentacion"] = float(o.soma.alimentacion)   # noqa: B023

        with tempfile.TemporaryDirectory(prefix=f"ida_hambre_{mundo}_") as datos:
            resumenes = vivir(mundo, latidos=latidos, semilla=semilla, generaciones=1, tabula_rasa=True, consola=False,
                              datos=datos, al_latir=al_latir)
        r = resumenes[0]
        filas.append({"semilla": semilla, "causa": _causa(r, final), "latidos": r.get("latidos")})
        print(f"{mundo} semilla {semilla}: {filas[-1]['causa']} ({filas[-1]['latidos']} latidos)", flush=True)
    escribir_episodios(salida, {"herramienta": "barrido_hambre.py", "mundo": mundo, "raiz": os.path.abspath(raiz),
                                "latidos": latidos, "plazo_logico": PLAZO_LOGICO, "filas": filas}, ensure_ascii=False, indent=1)


def _mcnemar_exacta(b: int, c: int) -> float:
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    p = sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n
    return min(1.0, 2 * p)


def comparar(ruta_base: str, ruta_nueva: str) -> int:
    base = {r["semilla"]: r for r in leer_json(ruta_base)["filas"]}
    d = leer_json(ruta_nueva)
    nueva = {r["semilla"]: r for r in d["filas"]}
    comunes = sorted(set(base) & set(nueva))
    hb = sum(1 for s in comunes if base[s]["causa"] == "hambre")
    hn = sum(1 for s in comunes if nueva[s]["causa"] == "hambre")
    solo_b = sum(1 for s in comunes if base[s]["causa"] == "hambre" and nueva[s]["causa"] != "hambre")
    solo_n = sum(1 for s in comunes if nueva[s]["causa"] == "hambre" and base[s]["causa"] != "hambre")
    iguales = sum(1 for s in comunes if base[s] == nueva[s])
    print(f"{d['mundo']}: {len(comunes)} semillas; muertes por hambre {hb} (base) → {hn} (nueva); discordantes "
          f"{solo_b} solo en la base y {solo_n} solo en la nueva (McNemar exacta p = {_mcnemar_exacta(solo_b, solo_n):.3f}); "
          f"vidas idénticas (causa y latidos) {iguales}; diferencia {hn - hb:+d} ({'NO CUMPLE' if hn - hb >= 4 else 'cumple'}: "
          f"el límite es 4 o más)")
    return 0


def main(argv: Optional[List[str]] = None) -> int:
    p = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    sub = p.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--raiz", required=True)
    e.add_argument("--mundo", required=True, choices=("minimo", "archivos"))
    e.add_argument("--salida", required=True)
    e.add_argument("--latidos", type=int, default=LATIDOS)
    c = sub.add_parser("comparar")
    c.add_argument("base")
    c.add_argument("nueva")
    args = p.parse_args(argv)
    if args.orden == "ejecutar":
        ejecutar(args.raiz, args.mundo, args.salida, args.latidos)
        return 0
    return comparar(args.base, args.nueva)


if __name__ == "__main__":
    raise SystemExit(main())
