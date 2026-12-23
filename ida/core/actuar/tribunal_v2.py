"""Tribunal v2 (D23, núcleo v2): suma las valoraciones de S1, S2 y S3 de cada acto del ``Repertorio`` y elige.

La suma de las tres valoraciones (piezas ``ValorActo``, una por sistema; la que falta vale 0) con el mismo peso es
exactamente Q + novedad − cansancio. Se elige al azar con probabilidad proporcional a ``exp(suma / TEMPERATURA)``
(selección de acción por softmax; Sutton y Barto, 2018, 2.3), con ``ctx.azar``. Sin prioridades, acecho ni plus de
continuidad. Deja en ``onda.notas["valoraciones"]`` las tres valoraciones de cada acto.

Sin ``Repertorio`` (o dormido) decide como el núcleo actual con lo que haya en ``acc`` (el Core propone dormir o seguir
dormido), o ESPERA si no hay nada.

La decisión lleva en ``origen["acto"]`` la clave del acto, que pasa a ``ef["Accion"]`` y de la que aprende ``ValorActos``.
"""

import math
from typing import Dict, List

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

SISTEMAS = ("S1", "S2", "S3")


class TribunalV2(Componente):
    tipo = "Decision"
    TEMPERATURA = 0.03

    def __init__(self) -> None:
        super().__init__("Tribunal")

    def reactiva(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        actos = list(rep.carga["actos"]) if rep is not None and not ctx.soma.dormido else []
        if not actos:
            self._sin_repertorio(ctx)
            return
        piezas = ctx.onda.ev("ValorActo")
        valoraciones: Dict[str, List[float]] = {}
        for a in actos:
            fila = []
            for s in SISTEMAS:
                p = piezas.get(f"valor_acto:{s}")
                fila.append(float((p.carga.get("valores") or {}).get(a["clave"], 0.0)) if p is not None else 0.0)
            valoraciones[a["clave"]] = fila
        sumas = [sum(valoraciones[a["clave"]]) for a in actos]
        tope = max(sumas)
        pesos = [math.exp((s - tope) / self.TEMPERATURA) for s in sumas]
        umbral = ctx.azar.uniforme(0.0, sum(pesos))
        elegido = len(actos) - 1
        acumulado = 0.0
        for i, w in enumerate(pesos):
            acumulado += w
            if umbral < acumulado:
                elegido = i
                break
        a = actos[elegido]
        ctx.onda.notas["valoraciones"] = {k: [round(v, 4) for v in fila] for k, fila in valoraciones.items()}
        ctx.onda.notas["elegido"] = a["clave"]
        self._decidir(ctx, a["verbo"], a["objetivo"], a.get("clase", ""), a["clave"], dict(a.get("datos") or {}),
                      {"acto": a["clave"]}, sumas[elegido])

    def _sin_repertorio(self, ctx: Contexto) -> None:
        candidatos: List[Pieza] = sorted(ctx.onda.acc("Accion").values(), key=lambda c: (-c.arousal, c.id))
        if candidatos:
            c = candidatos[0]
            self._decidir(ctx, c.carga["verbo"], c.carga["objetivo"], c.carga.get("clase", ""), c.carga.get("motivo", ""),
                          dict(c.carga.get("datos", {})), dict(c.carga.get("origen", {})), c.arousal)
        else:
            self._decidir(ctx, Verbo.ESPERAR, "", "", "sin repertorio", {}, {}, 0.0)

    def _decidir(self, ctx: Contexto, verbo: Verbo, objetivo: str, clase: str, motivo: str, datos: dict, origen: dict,
                 valor: float) -> None:
        d = self.pieza(ctx, "decision", arousal=0.0, confianza=1.0,
                       carga={"verbo": verbo, "objetivo": objetivo, "clase": clase, "motivo": motivo, "datos": datos,
                              "sistema": "CORE", "origen": origen, "valor": round(valor, 4)})
        self.registrar(ctx, d)
        ctx.extra["decision"] = d
