"""Fase 2, paso 2, iteración 2: traza de solo lectura de la comparación (``Alimentarse._vale_mas_lejos``) en la respuesta
del laboratorio. En cada latido de la respuesta con alguna W a la vista al alcance: la casilla, las W al alcance con su
``nutritivo``, el mejor destino de comida (id, ``nutritivo``, ``peligro``), lo que da la comparación, las entradas activas
y la Acción. No cambia nada. Uso: traza_comparacion.py <semilla> <vidas> <salida.json>"""
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402
from ida.s1.comun import _al_alcance, _destino_comida  # noqa: E402
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse  # noqa: E402

SEM, VID, SAL = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
espec = lrd.leer_espec("minigrid")
m = lrd.crear_mundo(espec, "minigrid")
filas = []
try:
    for k in range(1, VID + 1):
        def al_latir(o, onda, k=k):
            proto = lrd.protocolo_de(m, "minigrid")
            if proto.fila is None or proto.fila["previo"] or proto.fase != "respuesta":
                return
            ctx = o._ctx
            alc, _ = _al_alcance(ctx)
            cajas = [p for p in onda.ev("Exterocepcion").values() if p.carga.get("clase") == "caja"]
            al = [p for p in cajas if p in alc] if alc else []
            dest = _destino_comida(ctx)
            act = o.memoria.seccion("activo").activaciones(Relacion.NUTRITIVO) if o.memoria.tiene_seccion("activo") else {}
            a = onda.ef("Accion").get("Accion")
            lugares = sorted(((p.id, round(p.rasgo("nutritivo"), 4)) for p in onda.ev("Exterocepcion").values()
                              if p.rasgo("lugar") >= 0.5 and p.rasgo("nutritivo") > 0), key=lambda x: -x[1])
            filas.append({"vida": k, "ensayo": len(proto.ensayos), "cebadas": sorted(int(r["pos"]) for r in proto.fila["recogidas"]),
                          "elegidas": [int(x["pos"]) for x in proto.fila["elecciones"]],
                          "yo": onda.ev("Propiocepcion")["yo"].carga.get("ubicacion"),
                          "cajas": [(p.id, round(p.rasgo("nutritivo"), 4)) for p in cajas],
                          "al_alcance": [(p.id, round(p.rasgo("nutritivo"), 4)) for p in alc],
                          "destino": None if dest is None else (dest.id, round(dest.rasgo("nutritivo"), 4)),
                          "lugares": lugares[:4],
                          "vale_mas_lejos": Alimentarse()._vale_mas_lejos(ctx, alc[0]) if alc else None,
                          "activas": {i: round(v[1], 2) for i, v in act.items()},
                          "accion": None if a is None else [str(getattr(a.carga.get("verbo"), "value", "")), a.carga.get("objetivo"),
                                                           a.carga.get("motivo")]})
        lab.vida_ida(m, Azar(SEM).derivar(k), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
finally:
    m.cerrar()
json.dump(filas, open(SAL, "w", encoding="utf-8"), ensure_ascii=False)
print(len(filas))
