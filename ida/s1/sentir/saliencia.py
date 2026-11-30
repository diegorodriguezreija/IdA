"""Saliencia (D5): preatención general de S1 · Sentir.

``Exterocepcion`` (Core · Sentir) emite cada entidad en bruto, con arousal 0. La saliencia ascendente se calcula
aquí, antes del cuello de botella de la atención y sin pagarla (como el colículo superior): a cada pieza
``Exterocepcion`` le pone de arousal lo más saliente de sus rasgos:

    saliencia = max(peligro · max(proximidad, 0,3), nutritivo · proximidad, 0,4 · novedad, 0,3 · proximidad²)

El último término (B5c) es el espacio peripersonal: lo que está cerca es saliente por sí mismo, sea lo que sea (neuronas
del espacio peripersonal, Graziano y Gross; Rizzolatti; lo accionable compite por la acción, Cisek). Es graduado y
compite por arousal como los demás: al alcance vale 0,3, la misma constante que el suelo de lo peligroso lejano, así que
lo que se cree peligroso del todo no queda por debajo de lo neutro a ninguna distancia, y lo nutritivo cercano tampoco
(``nutritivo · proximidad``). Cae con el cuadrado de la proximidad: a media distancia pesa poco. Solo cuenta si el cuerpo
da espacio (``Cuerpo.con_espacio``): sin espacio la proximidad no es una distancia del cuerpo y la saliencia es la de antes.
Vale para los objetos, no para los lugares (rasgo ``lugar``).

Corre siempre la última de la preatención (``integrador``, D5): integra los rasgos que ponen los demás preatentivos,
generales (``Amenaza``, el ``peligro`` aprendido) o del mundo. Coste lineal en lo percibido.
"""

from ida.nucleo.arquitectura import Componente, Contexto

SUELO = 0.3   # suelo de proximidad de lo peligroso y peso de lo cercano (peripersonal)


class Saliencia(Componente):
    tipo = "Exterocepcion"
    preatentivo = True
    integrador = True

    def reactiva(self, ctx: Contexto) -> None:
        peripersonal = bool(ctx.espacio.con_espacio)
        for p in ctx.onda.ev("Exterocepcion").values():
            r = p.carga.get("rasgos", {})
            cerca = r.get("proximidad", 0.0)
            saliencia = max(r.get("peligro", 0.0) * max(cerca, SUELO), r.get("nutritivo", 0.0) * cerca, 0.4 * r.get("novedad", 0.0))
            if peripersonal and r.get("lugar", 0.0) < 0.5:     # los objetos, no los lugares
                saliencia = max(saliencia, SUELO * cerca * cerca)
            self.modificar(ctx, p, arousal=saliencia)
