"""Fase 2, paso 2 (encargo 27), parte C, D4: por dónde elige IdA de ``main`` entre las W visibles en la respuesta del
laboratorio. Traza de solo lectura (no consume azar ni escribe en el organismo).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/c/traza_eleccion.py <semilla> <vidas> <salida.json>

En cada latido de la fase de respuesta de los ensayos de prueba cuenta: la estrategia ganadora y su verbo
(``laboratorio_rd.ganadora``), el motivo de la Acción (que dice la rama de ``Alimentarse``: «acercarse a caja» es
``vista``; «acercarse a la comida», ``_destino_comida``/``_destino_olor``; «comer caja», ``cerca``; «(hábito)», el hábito)
y si había piezas ``Apetencia`` en la Onda (rama por necesidad, ``alimentarse.py`` ``_por_necesidad``). La vida se corre
con ``laboratorio_rd.ejecutar`` y debe dar los mismos registros que B1 (se comprueba aparte con ``b/identidad.py``).
"""
import json
import os
import sys
from collections import Counter

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402

SEMILLA, VIDAS, SALIDA = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
cuenta: Counter = Counter()
motivos: Counter = Counter()
mundo_ref = {}
_crear = lrd.crear_mundo


def crear(espec, mundo):  # type: ignore[no-untyped-def]
    m = _crear(espec, mundo)
    mundo_ref["m"] = m
    return m


_vida = lab.vida_ida


def vida(m, azar_k, espec, *a, **kw):  # type: ignore[no-untyped-def]
    previo = kw.get("al_latir")

    def al_latir(o, onda):  # type: ignore[no-untyped-def]
        if previo is not None:
            previo(o, onda)
        proto = lrd.protocolo_de(mundo_ref["m"], "minigrid")
        fila = proto.fila
        if fila is None or fila.get("previo") or proto.fase != "respuesta":
            return
        nombre, verbo = lrd.ganadora(onda)
        a = onda.ef("Accion").get("Accion")
        motivo = str(a.carga.get("motivo", "")) if a is not None else "sin acción"
        apet = bool(onda.ev("Apetencia"))
        cuenta[(nombre, verbo, "apetencia" if apet else "sin_apetencia")] += 1
        motivos[(motivo, "apetencia" if apet else "sin_apetencia")] += 1

    kw["al_latir"] = al_latir
    return _vida(m, azar_k, espec, *a, **kw)


lrd.crear_mundo = crear
lab.vida_ida = vida
espec = lrd.leer_espec("minigrid")
filas = lrd.ejecutar(espec, "minigrid", "ida", SEMILLA, VIDAS, 40.0, quiet=True)
salida = {"semilla": SEMILLA, "vidas": VIDAS, "cortados": sum(int(f.get("latidos_cortados", 0)) for f in filas),
          "ensayos": [f["ensayos"] for f in filas],
          "ganadora": [[*k, n] for k, n in cuenta.most_common()], "motivo": [[*k, n] for k, n in motivos.most_common()]}
with open(SALIDA, "w", encoding="utf-8") as fh:
    json.dump(salida, fh, ensure_ascii=False, indent=1, default=str)
print("cortados", salida["cortados"])
for k, n in motivos.most_common(15):
    print(n, k)
