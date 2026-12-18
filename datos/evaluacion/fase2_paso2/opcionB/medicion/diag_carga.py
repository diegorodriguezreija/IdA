"""Diagnóstico de solo lectura (encargo 27, opción B, respuesta del director, punto 2): C_carga +0,284 medido frente a
+0,110 simulado. Por celda (k, d) del hito (``hito/rd_minigrid_ob_{31,32}``; ensayos de prueba con respuesta): la duración
de la muestra, la demora real, la edad de la primera recogida al abrir la respuesta, exp(−edad/150) y la activación de la
entrada más antigua que cabe (capacidad 4; a = (4 − rango)/4 · exp(−edad/150), con rango min(k, 4) − 1).

Uso (desde la raíz): diag_carga.py
"""
import math
import os
import statistics as st
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

por: dict = {}
for s in (31, 32):
    for f in leer_json(os.path.join(os.path.dirname(__file__), "hito", f"rd_minigrid_ob_{s}.json.gz"))["vidas_filas"]:
        for e in f["ensayos"]:
            if e["previo"] or e["anulado"] or e.get("inicio_respuesta") is None:
                continue
            rec = e["recogidas"]
            edad = e["inicio_respuesta"] - rec[0]["t"] if rec else None
            por.setdefault((int(e["k"]), int(e["d"])), []).append((e["dur_muestra"], e.get("demora_real"), edad))
for c in sorted(por):
    v, k = por[c], c[0]
    ed = st.mean(x[2] for x in v if x[2] is not None)
    print(f"celda {c}: n {len(v)}; duración de la muestra {st.mean(x[0] for x in v):.1f}; demora real "
          f"{st.mean(x[1] for x in v if x[1] is not None):.1f}; edad de la primera recogida {ed:.1f}; exp(-edad/150) "
          f"{math.exp(-ed / 150):.3f}; a de la más antigua que cabe {(4 - min(k, 4) + 1) / 4 * math.exp(-ed / 150):.3f}; "
          f"entradas que caben {min(k, 4)} de {k}")
