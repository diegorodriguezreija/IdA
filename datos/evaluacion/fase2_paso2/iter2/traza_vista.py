"""Fase 2, paso 2 (encargo 27), iteración de diseño 2: traza de solo lectura de la vista parcial en la respuesta del
laboratorio, para la simulación (D5 rehecha). Código de la iteración 1 (``MemoriaTrabajo`` encendida), sin cambiar nada.

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/iter2/traza_vista.py <semilla> <vidas> <salida.json.gz>

En cada latido de los ensayos de prueba (no previos), con su fase (muestra, demora, traslados, respuesta...), registra: el número de elecciones
hechas, las posiciones de las elecciones, las W a la vista (índice en el semidiamante: x + 4, con la posición de la pieza
en el marco de la odometría), las posiciones del semidiamante dentro de la vista (``espacio.percibidas``, haya W o no), la
posición propia, la confianza neta de NUTRITIVO de W (``valor_w``) y la Acción del latido.
Al empezar la muestra y al abrir la respuesta, la confianza de W. No cambia nada: solo lee la Onda y la Memoria.
"""
import gzip
import json
import os
import sys
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402

SEMILLA, VIDAS, SALIDA = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
espec = lrd.leer_espec("minigrid")
clase = str(espec["mundo"]["clase_w"])
m = lrd.crear_mundo(espec, "minigrid")
POS = [(i - 4, -(4 - abs(i - 4))) for i in range(9)]   # el semidiamante en el marco de la odometría (ids caja_x_y)
vidas: List[Dict[str, Any]] = []
try:
    for k in range(1, VIDAS + 1):
        latidos: List[Dict[str, Any]] = []

        def al_latir(o: Any, onda: Any, latidos: List[Dict[str, Any]] = latidos) -> None:
            proto = lrd.protocolo_de(m, "minigrid")
            fila = proto.fila
            if fila is None or fila["previo"]:
                return
            vistas = sorted(int(p.carga["datos"]["pos"][0]) + 4 for p in onda.ev("Exterocepcion").values()
                            if p.carga.get("clase") == clase and isinstance(p.carga.get("datos", {}).get("pos"), (list, tuple)))
            yo = onda.ev("Propiocepcion").get("yo")
            percibidas = o._ctx.espacio.percibidas(yo.carga.get("cuerpo")) if yo is not None else None
            en_vista = None if percibidas is None else sorted(i for i, q in enumerate(POS) if q in percibidas)
            a = onda.ef("Accion").get("Accion")
            latidos.append({"ensayo": len(proto.ensayos), "fase": proto.fase, "k": int(fila["k"]), "d": int(fila["d"]),
                            "cebadas": sorted(int(r["pos"]) for r in fila["recogidas"]),
                            "elegidas": [int(x["pos"]) for x in fila["elecciones"]], "vistas": vistas, "en_vista": en_vista,
                            "ubicacion": None if yo is None else yo.carga.get("ubicacion"),
                            "conf": round(lrd.valor_w(o.memoria, clase), 4),
                            "accion": None if a is None else [str(getattr(a.carga.get("verbo"), "value", "")),
                                                              a.carga.get("objetivo"), a.carga.get("motivo")]})
        fila_v, _, _ = lab.vida_ida(m, Azar(SEMILLA).derivar(k), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
        ensayos = [{kk: e.get(kk) for kk in ("k", "d", "previo", "anulado", "valor_W", "valor_W_muestra", "recogidas", "elecciones")}
                   for e in lrd.protocolo_de(m, "minigrid").ensayos]
        vidas.append({"vida": k, "latidos": latidos, "ensayos": ensayos, "cortados": fila_v["latidos_cortados"]})
        print(f"vida {k}: {len(latidos)} latidos, cortados {fila_v['latidos_cortados']}")
finally:
    m.cerrar()
with gzip.open(SALIDA, "wt", encoding="utf-8") as f:
    json.dump({"semilla": SEMILLA, "vidas": vidas}, f, ensure_ascii=False)
