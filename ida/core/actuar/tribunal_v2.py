"""Tribunal v2 (D23, núcleo v2): suma las valoraciones de S1, S2 y S3 de cada acto del ``Repertorio`` y elige.

La suma de las tres valoraciones (piezas ``ValorActo``, una por sistema; la que falta vale 0) con el mismo peso es
exactamente Q + novedad − cansancio. Se elige al azar con probabilidad proporcional a ``exp(suma / TEMPERATURA)``
(selección de acción por softmax; Sutton y Barto, 2018, 2.3), con ``ctx.azar``. Sin prioridades, acecho ni plus de
continuidad. Deja en ``onda.notas["valoraciones"]`` las tres valoraciones de cada acto.

Sin ``Repertorio`` (o dormido) decide como el núcleo actual con lo que haya en ``acc`` (el Core propone dormir o seguir
dormido), o ESPERA si no hay nada.

La decisión lleva en ``origen["acto"]`` la clave del acto, que pasa a ``ef["Accion"]`` y de la que aprende ``ValorActos``.

**El cuerpo agotado se duerme (encargo 84).** Despierto, si el Core propone un acto marcado con ``"ineludible": True`` en
la carga (hoy, el sueño ineludible: energía o descanso en 5 o menos, ``Organismo.latir``), se decide ese acto sin sorteo
y sin mirar las valoraciones (que se anotan igual). Si el ``Repertorio`` ofrece un acto con el mismo verbo, la decisión
lleva su clave en ``origen["acto"]`` (``dormir``), y el sueño se aprende como cualquier otro. Se lee el campo, nunca el
texto del motivo, y el umbral no se repite aquí. *Principio:* un reflejo de protección del cuerpo manda sobre lo
aprendido cuando una necesidad llega al límite. Innato: se apaga con «ineludible» en ``Perfil.nucleo_sin``; «aprender» no
lo apaga.
"""

import math
from typing import Dict, List, Optional

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

SISTEMAS = ("S1", "S2", "S3")
INELUDIBLE = "ineludible"   # ablación: el tribunal no obedece al reflejo del cuerpo (encargo 84)


class TribunalV2(Componente):
    tipo = "Decision"
    TEMPERATURA = 0.03

    def __init__(self) -> None:
        super().__init__("Tribunal")

    def reactiva(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        actos = list(rep.carga["actos"]) if rep is not None and not ctx.soma.dormido else []
        reflejo = self._ineludible(ctx)
        if not actos:
            if reflejo is not None:
                self._obedecer(ctx, reflejo, None, 0.0)
                return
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
        if reflejo is not None:
            ctx.onda.notas["valoraciones"] = {k: [round(v, 4) for v in fila] for k, fila in valoraciones.items()}
            i = next((i for i, a in enumerate(actos) if a["verbo"] == reflejo.carga["verbo"]), None)
            self._obedecer(ctx, reflejo, actos[i] if i is not None else None, sumas[i] if i is not None else 0.0)
            return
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

    @staticmethod
    def _ineludible(ctx: Contexto) -> Optional[Pieza]:
        """El candidato del Core marcado ``"ineludible": True``, si está despierto y el reflejo no está apagado."""
        if ctx.soma.dormido or INELUDIBLE in ctx.perfil.nucleo_sin:
            return None
        return next((c for _, c in sorted(ctx.onda.acc("Accion").items()) if c.carga.get("ineludible") is True), None)

    def _obedecer(self, ctx: Contexto, reflejo: Pieza, acto: Optional[dict], valor: float) -> None:
        """El reflejo manda: se decide su verbo sin sorteo; con el acto del repertorio de ese verbo, si lo hay."""
        ctx.onda.notas["ineludible"] = True
        if acto is None:
            self._decidir(ctx, reflejo.carga["verbo"], reflejo.carga.get("objetivo", ""), reflejo.carga.get("clase", ""),
                          reflejo.carga.get("motivo", ""), dict(reflejo.carga.get("datos", {})), {}, valor)
            return
        ctx.onda.notas["elegido"] = acto["clave"]
        self._decidir(ctx, acto["verbo"], acto["objetivo"], acto.get("clase", ""), reflejo.carga.get("motivo", ""),
                      dict(acto.get("datos") or {}), {"acto": acto["clave"]}, valor)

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
