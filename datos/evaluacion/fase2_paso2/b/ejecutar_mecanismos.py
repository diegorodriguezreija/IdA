"""Fase 2, paso 2 (encargo 27), parte B: ``laboratorio_rd.py ejecutar`` con interruptores de memoria encendidos.

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/ejecutar_mecanismos.py <mecanismos> <argumentos de laboratorio_rd.py>

- ``<mecanismos>``: ``ninguno`` o una lista separada por comas de campos de ``MecanismosMemoria``
  (``ida/nucleo/mundo.py:245-258``): ``buffer`` (E1), ``evocacion`` (E5), ``repaso`` (E6).
- No cambia código de ``ida/``: sustituye ``m.perfil`` en la instancia del mundo tras ``laboratorio_rd.crear_mundo``, con
  ``dataclasses.replace`` sobre los interruptores existentes. El ``Organismo`` toma ``mundo.perfil`` al nacer
  (``ida/core/latido.py:64``). Es el precedente de ``herramientas/benchmark.py:104`` y ``diagnostico_intensidad.py:45``.
- Diagnóstico de activación, de solo lectura, en cada fila de vida (``diag_mecanismos``; no entra en ``ensayos``): las
  piezas ``Recuerdo`` vistas en la Onda (evocadas y de repaso) y el tamaño final del búfer diurno y del día. No consume
  azar ni escribe en el organismo. Se aplica igual con ``ninguno`` (``main``), para que el camino sea el mismo.
"""
import dataclasses
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402

VALIDOS = ("buffer", "evocacion", "repaso")
mecs = [] if sys.argv[1] == "ninguno" else sys.argv[1].split(",")
if any(x not in VALIDOS for x in mecs):
    raise SystemExit(f"mecanismo desconocido en {mecs}; válidos: {VALIDOS}")

_crear = lrd.crear_mundo


def crear_mundo(espec, mundo):  # type: ignore[no-untyped-def]
    m = _crear(espec, mundo)
    m.perfil = dataclasses.replace(m.perfil, mecanismos=dataclasses.replace(m.perfil.mecanismos, **dict.fromkeys(mecs, True)))
    print("mecanismos:", m.perfil.mecanismos, file=sys.stderr, flush=True)
    return m


_vida = lab.vida_ida


def vida_ida(m, azar_k, espec, *a, **kw):  # type: ignore[no-untyped-def]
    cuenta = {"recuerdo_evocado": 0, "recuerdo_repaso": 0, "latidos_con_recuerdo": 0}
    previo = kw.get("al_latir")

    def al_latir(o, onda):  # type: ignore[no-untyped-def]
        rec = onda.ev("Recuerdo")
        if rec:
            cuenta["latidos_con_recuerdo"] += 1
            for p in rec.values():
                cuenta["recuerdo_repaso" if p.carga.get("repaso") else "recuerdo_evocado"] += 1
        if previo is not None:
            previo(o, onda)

    kw["al_latir"] = al_latir
    fila, otro, memoria = _vida(m, azar_k, espec, *a, **kw)
    fila["diag_mecanismos"] = {**cuenta, "mecanismos": mecs, "diurno": len(memoria.diurno), "dia": len(memoria.dia)}
    return fila, otro, memoria


lrd.crear_mundo = crear_mundo
lab.vida_ida = vida_ida
raise SystemExit(lrd.main(sys.argv[2:]))
