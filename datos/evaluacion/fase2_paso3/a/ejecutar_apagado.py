"""Fase 2, pasos 3 y 4 (encargo 30), parte A: ``laboratorio_rd.py ejecutar`` con E1, E2, E4 o E5 encendidos por configuración.

Uso (desde la raíz):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso3/a/ejecutar_apagado.py <ninguno|campo[,campo...]> <argumentos de laboratorio_rd.py>

Como ``fase2_paso2/b/ejecutar_mecanismos.py``: no cambia código de ``ida/``; sustituye ``m.perfil`` en la instancia del
mundo. Añade a cada vida un diagnóstico de solo lectura (``diag``, fuera de ``ensayos``; no consume azar ni escribe):
- tamaño final del búfer, del día, del grafo y del almacén de días;
- los Feedback por sistema en los latidos en que el Core juzga valioso un efecto (los «votos» de la idea i);
- cuántos latidos sin W a la vista cumplen la condición de E6 (calma y potencia libre ≥ 50 %, ``recuerdo.py:36-40``).
"""
import dataclasses
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.vocabulario import Afecto  # noqa: E402

VALIDOS = ("buffer", "consolidacion", "reduccion", "evocacion")
mecs = [] if sys.argv[1] == "ninguno" else sys.argv[1].split(",")
if any(x not in VALIDOS for x in mecs):
    raise SystemExit(f"mecanismo desconocido en {mecs}; válidos: {VALIDOS}")
_crear, _vida = lrd.crear_mundo, lab.vida_ida


def crear_mundo(espec, mundo):  # type: ignore[no-untyped-def]
    m = _crear(espec, mundo)
    m.perfil = dataclasses.replace(m.perfil, mecanismos=dataclasses.replace(m.perfil.mecanismos, **dict.fromkeys(mecs, True)))
    return m


def vida_ida(m, azar_k, espec, *a, **kw):  # type: ignore[no-untyped-def]
    votos = {}
    cuenta = {"valiosos": 0, "latidos_sin_w": 0, "calma_sin_w": 0, "repaso_posible_sin_w": 0}
    previo = kw.get("al_latir")
    clase = str(espec["mundo"]["clase_w"])
    antes = {"conf": 0}

    def al_latir(o, onda):  # type: ignore[no-untyped-def]
        conf = sum(p.confirmaciones for (c, r), p in o.memoria.saber.items() if c == clase and r.name == "NUTRITIVO")
        if conf > antes["conf"]:
            cuenta["valiosos"] += 1
            clave = " ".join(f"{p.sistema}:{float(p.carga.get('valor', 0.0)):+.1f}"
                             for p in sorted(onda.ef("Feedback").values(), key=lambda q: q.sistema)) or "ninguno"
            votos[clave] = votos.get(clave, 0) + 1
        antes["conf"] = conf
        if not any(p.carga.get("clase") == clase for p in onda.ev("Exterocepcion").values()):
            cuenta["latidos_sin_w"] += 1
            calma = o.soma.afecto == Afecto.CALMA
            cuenta["calma_sin_w"] += calma
            cuenta["repaso_posible_sin_w"] += bool(calma and onda.potencia_max > 0
                                                   and onda.potencia_restante() >= 0.5 * onda.potencia_max)
        if previo is not None:
            previo(o, onda)

    kw["al_latir"] = al_latir
    fila, otro, memoria = _vida(m, azar_k, espec, *a, **kw)
    fila["diag"] = {**cuenta, "votos": votos, "mecanismos": mecs, "diurno": len(memoria.diurno), "dia": len(memoria.dia),
                    "grafo": len(memoria.grafo), "dias": len(memoria.dias)}
    return fila, otro, memoria


lrd.crear_mundo = crear_mundo
lab.vida_ida = vida_ida
raise SystemExit(lrd.main(sys.argv[2:]))
