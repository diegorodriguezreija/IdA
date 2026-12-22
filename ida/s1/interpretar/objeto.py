"""Objeto: distingue los cuerpos dentro de la Imagen."""

from typing import List

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.pieza import Pieza
from ida.s1.sentir.imagen import _cosas
from ida.sistemas.piezas import MAX_OBJETOS


def atendidas(cosas: List[Pieza], uno_por_clase: bool) -> List[Pieza]:
    """Las cosas que pasan a la atención, de ``cosas`` ordenadas de más a menos saliente: las ``MAX_OBJETOS`` primeras.

    **Fase 3, paso 1b (``datos/evaluacion/fase3_paso1/DISENO.md``, «Paso 1b», B.4), ``uno_por_clase``:** con más de
    ``MAX_OBJETOS`` cosas, primero la más saliente de cada clase, en orden de saliencia, y con los huecos que sobren el
    resto por saliencia; el resultado, en el orden de saliencia de siempre. Así muchos ejemplares cercanos de una clase
    (las casillas de un río) no dejan fuera una cosa distinta algo más lejos: lo distinto entre distractores iguales
    destaca (Treisman y Gelade, 1980; Duncan y Humphreys, 1989). Con ``MAX_OBJETOS`` cosas o menos, el resultado es el
    de siempre (las mismas, en el mismo orden). Si el latido agota su amplitud, la Onda conserva las piezas de más
    arousal, como siempre: eso no lo cambia. Ningún número nuevo."""
    if not uno_por_clase or len(cosas) <= MAX_OBJETOS:
        return cosas[:MAX_OBJETOS]
    elegidas: List[int] = []
    clases = set()
    for i, p in enumerate(cosas):
        if p.clase not in clases:
            clases.add(p.clase)
            elegidas.append(i)
            if len(elegidas) == MAX_OBJETOS:
                break
    if len(elegidas) < MAX_OBJETOS:
        tomadas = set(elegidas)
        elegidas += [i for i in range(len(cosas)) if i not in tomadas][:MAX_OBJETOS - len(elegidas)]
    return [cosas[i] for i in sorted(elegidas)]


class Objeto(Componente):
    """Distingue los cuerpos dentro de la Imagen: solo los más salientes (7 ± 2) pasan a la atención
    como piezas ``Objeto``, cada una con coste 1. Paso 1b (B.4): con ``UNO_POR_CLASE``, primero uno de cada clase
    (``atendidas``)."""

    tipo = "Objeto"
    entradas = ("Imagen",)
    UNO_POR_CLASE = True   # fase 3, paso 1b, B.4 (False: los más salientes, como antes)

    def reactiva(self, ctx: Contexto) -> None:
        conceptos = ctx.perfil.mecanismos.conceptos and ctx.con_experiencia and ctx.memoria.activa
        for p in atendidas(_cosas(ctx), self.UNO_POR_CLASE):
            self.percibir(ctx, self.pieza(ctx, p.id, arousal=p.arousal, confianza=p.confianza,
                                          carga={"clase": p.clase, "rasgos": dict(p.carga["rasgos"])},
                                          entradas=[p.id]))
            if conceptos:   # bloque E, E3: la instancia actualiza el concepto de su clase (decisión 20)
                ctx.memoria.instancia(p.id, p.clase, p.carga["rasgos"], ctx.latido)
