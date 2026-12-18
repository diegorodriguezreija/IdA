"""Traza de solo lectura (encargo 27, opción B, respuesta del director, punto 1): ¿algún punto de UMBRAL lee el valor con
la memoria de trabajo? Envuelve, sin cambiar lo que devuelven, y ejecuta ``laboratorio_rd.py``:

1. ``Valoracion.reactiva``: tras valorar, cada cosa debe llevar ``nutritivo`` = v (``VALOR_NUTRITIVO`` si
   ``Valoracion.cree`` su clase, si no 0), tenga o no entrada en lo activo. Cuenta las cosas comprobadas y las que no.
2. ``Valoracion.activas`` y ``Valoracion.recordadas`` (las dos únicas lecturas de la sección «activo»): la función que las
   llama fuera de ``valoracion.py``. Debe ser solo un punto de orden de la tabla H.14.3.
3. ``Alimentarse._sorteo`` (el hábito, el primer contacto y el olvido): la probabilidad, por tipo de clave, y si alguna
   función de la pila de llamadas lee lo activo (la marca de 2 activa dentro del sorteo).
4. ``laboratorio_rd.ganadora`` (solo en la fase de muestra): el motivo de cada COMER, para saber por qué camino se recoge.

Uso (desde la raíz): traza_umbral.py <salida.json> ejecutar --mundo camara ... (los argumentos de ``laboratorio_rd.py``)
"""
import atexit
import collections
import json
import os
import sys
from typing import Any, Dict

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402

SALIDA = sys.argv[1]
res: Dict[str, Any] = {"cosas_comprobadas": 0, "cosas_con_entrada": 0, "nutritivo_distinto_de_v": 0, "ejemplos_distintos": [],
                       "lectores_de_activo": collections.Counter(), "sorteos": collections.Counter(),
                       "p_sorteo": collections.defaultdict(list), "sorteos_que_leen_activo": 0,
                       "comer_en_muestra": collections.Counter()}
_dentro_sorteo = [0]

_reactiva = Valoracion.reactiva


def reactiva(self: Any, ctx: Any) -> None:
    _reactiva(self, ctx)
    if "nutritivo" in ctx.perfil.rasgos_declarados:
        return
    activas = Valoracion.activas(ctx)
    for p in ctx.onda.ev("Exterocepcion").values():
        if p.rasgo("lugar") >= 0.5:
            continue
        clase = str(p.carga.get("clase", ""))
        v = Valoracion.VALOR_NUTRITIVO if Valoracion.cree(ctx, clase, Relacion.NUTRITIVO) else 0.0
        res["cosas_comprobadas"] += 1
        res["cosas_con_entrada"] += int(p.id in activas)
        if p.rasgo("nutritivo") != v:
            res["nutritivo_distinto_de_v"] += 1
            if len(res["ejemplos_distintos"]) < 5:
                res["ejemplos_distintos"].append([p.id, clase, p.rasgo("nutritivo"), v])


def _llamador() -> str:
    f = sys._getframe(2)
    while f is not None and f.f_code.co_filename.endswith(("valoracion.py", "traza_umbral.py")):
        f = f.f_back
    return f"{os.path.basename(f.f_code.co_filename)}:{f.f_lineno}:{f.f_code.co_name}" if f is not None else "?"


_activas = Valoracion.activas.__func__  # type: ignore[attr-defined]
_recordadas = Valoracion.recordadas.__func__  # type: ignore[attr-defined]


def activas(cls: Any, ctx: Any) -> Any:
    if _dentro_sorteo[0] == 0:
        res["lectores_de_activo"][_llamador()] += 1
    else:
        res["sorteos_que_leen_activo"] += 1
    return _activas(cls, ctx)


def recordadas(cls: Any, ctx: Any, vistas: Any) -> Any:
    if _dentro_sorteo[0] == 0:
        res["lectores_de_activo"]["recordadas<-" + _llamador()] += 1
    else:
        res["sorteos_que_leen_activo"] += 1
    return _recordadas(cls, ctx, vistas)


_sorteo = Alimentarse._sorteo


def sorteo(self: Any, ctx: Any, clave: Any, p: float) -> bool:
    tipo = str(clave[0]) if isinstance(clave, tuple) else str(clave)
    res["sorteos"][tipo] += 1
    if len(res["p_sorteo"][tipo]) < 5000:
        res["p_sorteo"][tipo].append(round(float(p), 4))
    _dentro_sorteo[0] += 1
    try:
        return _sorteo(self, ctx, clave, p)
    finally:
        _dentro_sorteo[0] -= 1


_ganadora = lrd.ganadora


def ganadora(onda: Any) -> Any:
    r = _ganadora(onda)
    a = onda.ef("Accion").get("Accion")
    if a is not None and str(getattr(a.carga.get("verbo"), "value", a.carga.get("verbo"))).upper().startswith("COMER"):
        res["comer_en_muestra"][str(a.carga.get("motivo", ""))] += 1
    return r


Valoracion.reactiva = reactiva  # type: ignore[method-assign]
Valoracion.activas = classmethod(activas)  # type: ignore[method-assign,assignment]
Valoracion.recordadas = classmethod(recordadas)  # type: ignore[method-assign,assignment]
Alimentarse._sorteo = sorteo  # type: ignore[method-assign]
lrd.ganadora = ganadora


def _volcar() -> None:
    p = {t: {"n": len(v), "media": round(sum(v) / len(v), 4) if v else None, "min": min(v) if v else None,
             "max": max(v) if v else None} for t, v in res["p_sorteo"].items()}
    salida = {**res, "p_sorteo": p, "lectores_de_activo": dict(res["lectores_de_activo"]),
              "sorteos": dict(res["sorteos"]), "comer_en_muestra": dict(res["comer_en_muestra"]),
              "argumentos": sys.argv[1:]}
    with open(SALIDA, "w", encoding="utf-8") as f:
        json.dump(salida, f, ensure_ascii=False, indent=1)
    print("[traza]", json.dumps(salida, ensure_ascii=False), file=sys.stderr)


atexit.register(_volcar)
sys.exit(lrd.main(sys.argv[2:]))
