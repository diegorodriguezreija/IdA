"""Paso 3 de la fase 1 (iteración 4, criterio 3c separado): de cada proposición de la memoria al morir, el peso de linaje
que llegó al nacer (``w_her`` del previo más ``w_previas`` de lo heredado demostrado) y la evidencia propia de esta vida
(confirmaciones vividas, sin las ``previas`` de la herencia, más refutaciones). Solo lee la memoria: no cambia la vida.
Lo usan ``evaluar_minigrid.py`` (en el linaje, por generación) y ``evaluar_crafter.py`` (con ``--legado-salida``)."""

from typing import Any, Dict, List


def evidencia(memoria: Any) -> List[Dict[str, Any]]:
    salida = []
    for p in sorted(memoria.saber.values(), key=lambda q: (q.sujeto, q.relacion.name)):
        salida.append({"sujeto": p.sujeto, "relacion": p.relacion.name,
                       "recibido": round(float(p.w_her) + float(p.w_previas), 3),
                       "evidencia_propia": int(max(0, p.confirmaciones - p.previas) + p.refutaciones),
                       "heredada": bool(p.heredada)})
    return salida
