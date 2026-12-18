"""Fase 2, paso 2 (encargo 27), iteración 3, opción B (DISENO, H.14): contadores de solo lectura de los latidos en que
actúa cada regla. Envuelve los métodos en este proceso, sin cambiar lo que devuelven, y ejecuta una herramienta:

- comparacion: latidos en que ``Alimentarse._vale_mas_lejos`` da True (no se come lo de al alcance);
- orden_lugares: latidos con competición sesgada entre lugares (``Valoracion._fuentes`` no es None), y
  destino_cambiado: latidos en que ``_destino_comida`` elige otro lugar que con la clave de ``main`` (el rasgo);
- orden_cosa: latidos en que ``Valoracion.orden_cosa`` da otro valor que el rasgo (una cosa con entrada compite);
- lector_gradiente: latidos en que ``Valoracion._lugares`` añade a ``deseables`` alguna entrada recordada;
- lector_necesidad: latidos en que ``Alimentarse._recordada`` da un candidato, y propuestas «(recordada)» (gana);
- rc_ordena: latidos en que ``RecordarComida._ordenar`` cambia la puerta;
- reaferente: latidos en que ``MemoriaTrabajo._reaferente`` borra alguna entrada, y entradas borradas.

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
import ida.s1.comun as comun  # noqa: E402
from ida.core.memoria.memoria_trabajo import MemoriaTrabajo  # noqa: E402
from ida.s1.reaccionar.estrategias import alimentarse as mod_alimentarse  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import DESEABLE, Valoracion  # noqa: E402
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida  # noqa: E402
from ida.sistemas.piezas import mejor  # noqa: E402

SALIDA = sys.argv[1]
CLAVES = ("comparacion", "orden_lugares", "destino_cambiado", "orden_cosa", "lector_gradiente", "lector_necesidad",
          "rc_ordena", "reaferente")
latidos: Dict[str, Set[Any]] = {k: set() for k in CLAVES}
cuentas: Dict[str, int] = {"propuestas_recordada": 0, "entradas_borradas_reaferente": 0}
_ultimo: Dict[str, Any] = {"recordadas": []}


def _clave(ctx: Any) -> Any:
    return (id(ctx.memoria), ctx.latido)


_vale = Alimentarse._vale_mas_lejos


def vale_mas_lejos(self: Any, ctx: Any, cerca: Any) -> bool:
    r = _vale(self, ctx, cerca)
    if r:
        latidos["comparacion"].add(_clave(ctx))
    return r


_fuentes = Valoracion._fuentes.__func__  # type: ignore[attr-defined]


def fuentes(cls: Any, ctx: Any) -> Any:
    r = _fuentes(cls, ctx)
    if r is not None:
        latidos["orden_lugares"].add(_clave(ctx))
    return r


_orden_cosa = Valoracion.orden_cosa.__func__  # type: ignore[attr-defined]


def orden_cosa(cls: Any, ctx: Any, o: Any) -> float:
    r = _orden_cosa(cls, ctx, o)
    if r != o.rasgo("nutritivo"):
        latidos["orden_cosa"].add(_clave(ctx))
    return r


_destino = comun._destino_comida


def destino_comida(ctx: Any) -> Any:
    r = _destino(ctx)
    candidatos = comun._lugares_permitidos(ctx)
    m = mejor(candidatos, lambda lugar: lugar.rasgo("nutritivo") - 1.5 * lugar.rasgo("peligro"))
    m = m if m is not None and m.rasgo("nutritivo") > 0.0 and m.rasgo("peligro") < 0.8 else None
    if (r.id if r is not None else None) != (m.id if m is not None else None):
        latidos["destino_cambiado"].add(_clave(ctx))
    return r


_recordadas = Valoracion.recordadas.__func__  # type: ignore[attr-defined]


def recordadas(cls: Any, ctx: Any, vistas: Any) -> Any:
    r = _recordadas(cls, ctx, vistas)
    _ultimo["recordadas"] = r
    return r


_sin_amb = Valoracion._nutritivo_sin_ambiguedad


def sin_ambiguedad(ctx: Any) -> bool:
    r = _sin_amb(ctx)
    # en ``_lugares`` se llama justo después de ``recordadas`` (con algo deseable visto, lo recordado no vacío y hambre)
    if r and any(v > DESEABLE for _, _, _, v, _ in _ultimo["recordadas"]):
        latidos["lector_gradiente"].add(_clave(ctx))
    _ultimo["recordadas"] = []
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


_ordenar = RecordarComida._ordenar


def ordenar(ctx: Any, puerta: Any, clase: str, destino: str, impulso: str) -> Any:
    r = _ordenar(ctx, puerta, clase, destino, impulso)
    if r is not puerta:
        latidos["rc_ordena"].add(_clave(ctx))
    return r


_reaf = MemoriaTrabajo._reaferente


def reaferente(ctx: Any, almacen: Any, percibidas: Any) -> None:
    antes = len(almacen)
    _reaf(ctx, almacen, percibidas)
    if len(almacen) < antes:
        latidos["reaferente"].add(_clave(ctx))
        cuentas["entradas_borradas_reaferente"] += antes - len(almacen)


Alimentarse._vale_mas_lejos = vale_mas_lejos  # type: ignore[method-assign]
Valoracion._fuentes = classmethod(fuentes)  # type: ignore[method-assign,assignment]
Valoracion.orden_cosa = classmethod(orden_cosa)  # type: ignore[method-assign,assignment]
Valoracion.recordadas = classmethod(recordadas)  # type: ignore[method-assign,assignment]
Valoracion._nutritivo_sin_ambiguedad = staticmethod(sin_ambiguedad)  # type: ignore[method-assign,assignment]
comun._destino_comida = destino_comida
mod_alimentarse._destino_comida = destino_comida  # type: ignore[attr-defined]
Alimentarse._recordada = staticmethod(recordada)  # type: ignore[method-assign,assignment]
Alimentarse._actuar_por_necesidad = actuar_por_necesidad  # type: ignore[method-assign]
RecordarComida._ordenar = staticmethod(ordenar)  # type: ignore[method-assign,assignment]
MemoriaTrabajo._reaferente = staticmethod(reaferente)  # type: ignore[method-assign,assignment]


def _volcar() -> None:
    res: Dict[str, Any] = {k: len(v) for k, v in latidos.items()}
    res.update(cuentas)
    res["argumentos"] = sys.argv[1:]
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print("[contadores]", json.dumps(res, ensure_ascii=False), file=sys.stderr)


atexit.register(_volcar)
herramienta = os.path.abspath(sys.argv[2])
sys.argv = [herramienta] + sys.argv[3:]
sys.path.insert(0, os.path.dirname(herramienta))
runpy.run_path(herramienta, run_name="__main__")
