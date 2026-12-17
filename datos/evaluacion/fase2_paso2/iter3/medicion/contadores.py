"""Fase 2, paso 2 (encargo 27), el lector (DISENO, H.13, punto 6): contadores de solo lectura de los latidos en que actúa
cada regla nueva. Envuelve los métodos en este proceso, sin cambiar lo que devuelven, y ejecuta una herramienta:

- la comparación: latidos en que ``Alimentarse._vale_mas_lejos`` da True (no se come lo de al alcance);
- el lector en el gradiente (rama sin necesidades): latidos en que ``Valoracion._lugares`` añade a ``deseables`` alguna
  entrada recordada (con hambre, sin ambigüedad y con ``nutritivo`` > DESEABLE);
- el lector en la rama por necesidad: latidos en que ``Alimentarse._recordada`` da un destino, y propuestas
  «acercarse a … (recordada)»;
- el borrado reaferente: latidos en que ``MemoriaTrabajo._reaferente`` borra alguna entrada, y entradas borradas.

Uso (desde la raíz): contadores.py <salida.json> herramientas/<herramienta>.py <argumentos>
"""
import atexit
import json
import os
import runpy
import sys
from typing import Any, Dict, Set

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import DESEABLE, Valoracion  # noqa: E402

SALIDA = sys.argv[1]
latidos: Dict[str, Set[Any]] = {k: set() for k in ("comparacion", "lector_gradiente", "lector_necesidad", "reaferente")}
cuentas: Dict[str, int] = {"propuestas_recordada": 0, "entradas_borradas_reaferente": 0}
vida = [0]
_ultimo: Dict[str, Any] = {"recordadas": []}
_activo: Set[Any] = set()


def _clave(ctx: Any) -> Any:
    return (vida[0], id(ctx.memoria), ctx.latido)


_vale = Alimentarse._vale_mas_lejos


def vale_mas_lejos(self: Any, ctx: Any, cerca: Any) -> bool:
    r = _vale(self, ctx, cerca)
    if r:
        latidos["comparacion"].add(_clave(ctx))
    return r


_recordadas = Valoracion.recordadas


def recordadas(cls: Any, ctx: Any, vistas: Any) -> Any:
    r = _recordadas(ctx, vistas)
    _ultimo["recordadas"] = r
    if r:
        _activo.add(_clave(ctx))
    return r


_sin_amb = Valoracion._nutritivo_sin_ambiguedad


def sin_ambiguedad(ctx: Any) -> bool:
    r = _sin_amb(ctx)
    # solo se llama desde ``_lugares`` justo después de ``recordadas``, con lo recordado no vacío y hambre
    if r and any(v > DESEABLE for _, _, _, v in _ultimo["recordadas"]):
        latidos["lector_gradiente"].add(_clave(ctx))
    return r


_rec = Alimentarse._recordada


def recordada(ctx: Any, impulso: str) -> Any:
    r = _rec(ctx, impulso)
    if r is not None:
        latidos["lector_necesidad"].add(_clave(ctx))
    return r


_actuar = Alimentarse._actuar_por_necesidad


def actuar_por_necesidad(self: Any, ctx: Any, estrategia: Any) -> Any:
    r = _actuar(self, ctx, estrategia)
    if r is not None and str(getattr(r, "motivo", "")).endswith("(recordada)"):
        cuentas["propuestas_recordada"] += 1
    return r


_reaf = MemoriaTrabajo._reaferente


def reaferente(ctx: Any, almacen: Any, percibidas: Any) -> None:
    antes = len(almacen)
    _reaf(ctx, almacen, percibidas)
    if len(almacen) < antes:
        latidos["reaferente"].add(_clave(ctx))
        cuentas["entradas_borradas_reaferente"] += antes - len(almacen)


Alimentarse._vale_mas_lejos = vale_mas_lejos  # type: ignore[method-assign]
Valoracion.recordadas = classmethod(recordadas)  # type: ignore[method-assign,assignment]
Valoracion._nutritivo_sin_ambiguedad = staticmethod(sin_ambiguedad)  # type: ignore[method-assign,assignment]
Alimentarse._recordada = staticmethod(recordada)  # type: ignore[method-assign,assignment]
Alimentarse._actuar_por_necesidad = actuar_por_necesidad  # type: ignore[method-assign]
MemoriaTrabajo._reaferente = staticmethod(reaferente)  # type: ignore[method-assign,assignment]


def _volcar() -> None:
    res = {k: len(v) for k, v in latidos.items()}
    res.update(cuentas)
    res["latidos_con_recordadas"] = len(_activo)
    res["argumentos"] = sys.argv[1:]
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("[contadores]", json.dumps(res, ensure_ascii=False), file=sys.stderr)


atexit.register(_volcar)
herramienta = os.path.abspath(sys.argv[2])
sys.argv = [herramienta] + sys.argv[3:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
