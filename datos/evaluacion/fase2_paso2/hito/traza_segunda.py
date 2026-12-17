"""Fase 2, paso 2 (encargo 27), diagnóstico de solo lectura tras el fallo de (b) en el laboratorio: qué W ve IdA y qué
guarda la memoria de trabajo justo antes de la segunda elección de la respuesta (cargas 2 a 6).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/hito/traza_segunda.py <semilla> <vidas> <salida.json>

Para cada ensayo de prueba con al menos dos elecciones, en los latidos de la respuesta entre la primera y la segunda
elección: las W a la vista (id, ``nutritivo``), las entradas de la sección «activo» (id, activación), las W cebadas que
quedan y cuáles se ven, y la Acción del latido (motivo y objetivo). No cambia nada: solo lee la Onda y la Memoria.
"""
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
from ida.nucleo.vocabulario import Relacion  # noqa: E402

SEMILLA, VIDAS, SALIDA = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3]
espec = lrd.leer_espec("minigrid")
clase = str(espec["mundo"]["clase_w"])
m = lrd.crear_mundo(espec, "minigrid")
registros: List[Dict[str, Any]] = []
try:
    for k in range(1, VIDAS + 1):
        def al_latir(o: Any, onda: Any) -> None:
            proto = lrd.protocolo_de(m, "minigrid")
            fila = proto.fila
            if fila is None or fila["previo"] or proto.fase != "respuesta" or int(fila["k"]) < 2:
                return
            if len(fila["elecciones"]) != 1:
                return
            activas = o.memoria.seccion("activo").activaciones(Relacion.NUTRITIVO)
            vistas = {p.id: round(p.rasgo("nutritivo"), 3) for p in onda.ev("Exterocepcion").values()
                      if p.carga.get("clase") == clase}
            a = onda.ef("Accion").get("Accion")
            cebadas = sorted(int(r["pos"]) for r in fila["recogidas"])
            elegidas = [int(x["pos"]) for x in fila["elecciones"]]
            registros.append({"vida": k, "ensayo": fila.get("n", len(proto.ensayos)), "k": int(fila["k"]),
                              "cebadas": cebadas, "elegidas": elegidas, "vistas": vistas,
                              "activas": {i: round(x[1], 3) for i, x in activas.items()},
                              "accion": None if a is None else {"motivo": a.carga.get("motivo"),
                                                                "objetivo": a.carga.get("objetivo")}})
        lab.vida_ida(m, Azar(SEMILLA).derivar(k), espec, plazo=40, al_latir=al_latir, linaje="MiniGrid")
finally:
    m.cerrar()

# Resumen: en el primer latido tras la primera elección de cada ensayo, cuántas W con entrada se ven
primeros: Dict[tuple, Dict[str, Any]] = {}
for r in registros:
    primeros.setdefault((r["vida"], r["ensayo"]), r)
n = len(primeros)
con_entrada_restante = sum(1 for r in primeros.values() if any(i not in [] for i in r["activas"]))
vistas_con_entrada = sum(1 for r in primeros.values() if any(i in r["vistas"] for i in r["activas"]))
n_vistas = [len(r["vistas"]) for r in primeros.values()]
res = {"semilla": SEMILLA, "vidas": VIDAS, "ensayos": n,
       "ensayos_con_alguna_W_con_entrada_a_la_vista": vistas_con_entrada,
       "W_a_la_vista_media": round(sum(n_vistas) / n, 2) if n else None,
       "W_a_la_vista_distribucion": {str(x): n_vistas.count(x) for x in sorted(set(n_vistas))},
       "ejemplos": list(primeros.values())[:12], "latidos": len(registros)}
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "ejemplos"}, ensure_ascii=False))
for r in res["ejemplos"][:8]:
    print(r)
