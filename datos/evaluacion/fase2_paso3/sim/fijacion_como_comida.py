"""Encargo 30 (B.6): la fijación de la alimentación que cae en el paso del último error se percibe como comida.

Solo lee los datos del hito del paso 2 (laboratorio, semillas 31 y 32, 60 vidas cada una). Pasa las recogidas y elecciones
medidas por la ``Proposicion`` real y compara la confianza guardada con la que midió el laboratorio al empezar el ensayo
siguiente (``valor_W_muestra``), con tres lecturas del último error de cada respuesta: evidencia en contra, nada o efecto
valioso. Con la confianza cerca de 1, «nada» y «efecto valioso» casi no se distinguen: se cuentan juntas.
Uso (desde la raíz): python datos/evaluacion/fase2_paso3/sim/fijacion_como_comida.py
"""
import collections
import copy
import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
from ida.nucleo.memoria.proposiciones import Proposicion  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402

HITO = os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "opcionB", "medicion", "hito", "rd_minigrid_ob_{}.json.gz")
vidas = []
for s in (31, 32):
    with gzip.open(HITO.format(s), "rt", encoding="utf-8") as f:
        vidas += json.load(f)["vidas_filas"]
tabla, n, errores = collections.defaultdict(collections.Counter), 0, 0
for v in vidas:
    p, E = Proposicion("caja", Relacion.NUTRITIVO), v["ensayos"]
    for e, sig in zip(E, E[1:]):
        el = e["elecciones"]
        n += bool(el)
        final = bool(el) and not el[-1]["acierto"]
        sal = {}
        for modo in (("en contra", "nada", "valioso") if final else ("en contra",)):
            q = copy.copy(p)
            for r in e["recogidas"]:
                q.efecto_valioso(r["t"])
            for x in el:
                if x["acierto"] or (final and x is el[-1] and modo == "valioso"):
                    q.efecto_valioso(x["t"])
                elif not (final and x is el[-1] and modo == "nada"):
                    q.sin_efecto_valioso(x["t"])
            sal[modo] = q
        m = min(sal, key=lambda k: abs(sal[k].confianza - sig["valor_W_muestra"]))
        p = sal[m]
        if final:
            errores += 1
            f = sig["fijacion_ensayo"]
            sube = round(f["despues"] - f["antes"], 2)
            tramo = "baja, igual o sube 0,04" if sube < 0.06 else "sube 0,08" if sube < 0.1 else "sube 0,12 o más"
            bien = abs(p.confianza - sig["valor_W_muestra"]) < 0.03
            tabla[tramo]["sin explicar" if not bien else "en contra" if m == "en contra" else "nada o valioso"] += 1
print(f"respuestas con alguna elección: {n}; acaban en error: {errores}")
for k in sorted(tabla):
    print(f"  {k}: {dict(tabla[k])}")
