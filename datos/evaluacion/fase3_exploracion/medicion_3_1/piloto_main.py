"""Encargo 54, cola D: piloto de ``main`` (IdA sin cambios) en las celdas M y ARS del DISENO (C.2). Sin mecanismos nuevos.

Se ejecuta con la raíz de un árbol de ``main`` como directorio actual: usa su ``herramientas/laboratorio.py``
(``vida_ida``) y el ``Anotador`` de ``datos/evaluacion/fase3_paso1/lab_paso1.py``, como la celda B del paso 1.

Uso: python <ruta>/piloto_main.py <M|ARS> <condicion> <semilla> <k_desde> <k_hasta> <salida.jsonl>
    M: saciado (nivel 95), moderada (40), alta (8); 60 pasos de pausa; tamano 125, agente [62, 62], rumbo 3,
       comedero [62, 0], gasto 0.
    ARS: con_hallazgo (1 ensayo, ventana 5, alimenta, y 30 pasos de pausa) o sin_hallazgo (30 pasos de pausa);
       tamano 125, agente [62, 1], rumbo 3, comedero [62, 0], nivel 40, gasto 0, ración 10.

Medidas por vida. M (60 pasos): desplazamiento_max y final (Manhattan desde el inicio), rectitud = final / avances,
cobertura = casillas distintas / avances (avance: paso en que cambia la posición). ARS: en los 20 pasos que siguen al
hallazgo (primer paso en que sube el nivel; en sin_hallazgo, el primer paso), desplazamiento_20 (Manhattan máximo desde
la posición del hallazgo) y tasa de giros (pasos en que cambia el rumbo / 20).
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict

RAIZ = os.getcwd()
for p in (RAIZ, os.path.join(RAIZ, "herramientas"), os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1")):
    sys.path.insert(0, p)

import lab_paso1 as lp  # noqa: E402

BASE = {"tamano": 125, "comedero": [62, 0], "forma": "caja", "color": "purple", "rumbo": 3, "intervalo": 1, "gasto": 0.0}
MANUAL_ARS = {
    "hechos": [
        {"tipo": "proposicion", "sujeto": BASE["forma"], "relacion": "NUTRITIVO", "veredicto": "afirma", "necesidad": "hambre"}
    ]
}
lp.CELDAS["M"] = {"config": dict(BASE, agente=[62, 62], ventana=1, racion=0.32),
                  "fases": lambda nivel: [{"fase": "M", "pausa": 60, "nivel": nivel}],
                  "condiciones": {"saciado": 95.0, "moderada": 40.0, "alta": 8.0}}
# Encargo 58: intervalo=0 y ventana=2 colocan el comedero delante del agente desde t=0 (evitando el giro ciego en t=0)
# y devuelven nivel=40.0 en t=2 al empezar la pausa de 30 pasos; MANUAL_ARS (igual en con_hallazgo y sin_hallazgo) hace
# que el alimento sea conocido (ARS mide búsqueda tras hallazgo, no primer contacto), garantizando el hallazgo en todas las vidas.
lp.CELDAS["ARS"] = {"config": dict(BASE, agente=[62, 1], intervalo=0, ventana=2, racion=10.0),
                    "fases": lambda c: ([{"fase": "ARS", "ensayos": 1, "alimenta": True, "nivel": 40.0}] if c else [])
                    + [{"fase": "pausa", "pausa": 30, "nivel": 40.0}],
                    "condiciones": {"con_hallazgo": True, "sin_hallazgo": False}}


def resumen(filas: list, celda: str) -> Dict[str, Any]:
    pos = [(f[0], f[1]) for f in filas]
    avances = sum(a != b for a, b in zip(pos, pos[1:], strict=False))
    if celda == "M":
        x0, y0 = pos[0]
        final = abs(pos[-1][0] - x0) + abs(pos[-1][1] - y0)
        return {"pasos": len(filas) - 1, "avances": avances,
                "desplazamiento_max": max(abs(x - x0) + abs(y - y0) for x, y in pos), "desplazamiento_final": final,
                "rectitud": final / max(1, avances), "cobertura": len(set(pos)) / max(1, avances),
                "toca_pared": any(min(x, y, 124 - x, 124 - y) <= 1 for x, y in pos)}
    t0 = next((i for i in range(1, len(filas)) if filas[i][3] > filas[i - 1][3]), None) if celda == "ARS" else 0
    hallazgo = t0 is not None
    t0 = t0 if hallazgo else 0
    tramo = filas[t0:t0 + 21]
    x0, y0 = tramo[0][0], tramo[0][1]
    giros = sum(a[2] != b[2] for a, b in zip(tramo, tramo[1:], strict=False))
    return {"pasos": len(filas) - 1, "hallazgo_en": t0 if hallazgo else None, "pasos_tras": len(tramo) - 1,
            "desplazamiento_20": max(abs(f[0] - x0) + abs(f[1] - y0) for f in tramo),
            "tasa_giros": giros / max(1, len(tramo) - 1)}


def main() -> None:
    celda, cond, semilla, k0, k1, salida = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), sys.argv[6]
    if semilla not in (31, 32, 33):
        raise SystemExit("solo semillas de desarrollo (31-33)")
    orig = lp.Anotador.resumen
    lp.Anotador.resumen = lambda self, c: dict(orig(self, "B"), **resumen(self.filas + [self.fila()], c))  # type: ignore
    orig_vida_ida = lp.lab.vida_ida
    if celda == "ARS":
        lp.lab.vida_ida = lambda m, azar_k, espec, manual=None, **kw: orig_vida_ida(  # type: ignore[assignment]
            m, azar_k, espec, manual=MANUAL_ARS if manual is None else manual, **kw
        )
    for k in range(k0, k1 + 1):
        f = lp.vida_ida_celda(celda, cond, semilla, k)
        f.pop("acciones", None)
        f.update({"celda": celda, "condicion": cond, "semilla": semilla, "k": k})
        with open(salida, "a", encoding="utf-8") as fh:
            fh.write(json.dumps(f, ensure_ascii=False) + "\n")


if __name__ == "__main__":
    main()
