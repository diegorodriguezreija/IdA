"""Objeto: distingue los cuerpos dentro de la Imagen."""

from ida.nucleo.arquitectura import Componente, Contexto
from ida.s1.sentir.imagen import _cosas
from ida.sistemas.piezas import MAX_OBJETOS, al_alcance


class Objeto(Componente):
    """Distingue los cuerpos dentro de la Imagen: pasan a la atención como piezas ``Objeto`` (7 ± 2, cada una con coste
    1) primero lo que está al alcance y después lo más saliente. B5: como el espacio peripersonal, lo que está al alcance
    tiene prioridad sobre lo lejano poco saliente, ahora que el mundo entrega todo lo que se ve."""

    tipo = "Objeto"
    entradas = ("Imagen",)

    def reactiva(self, ctx: Contexto) -> None:
        conceptos = ctx.perfil.mecanismos.conceptos and ctx.con_experiencia and ctx.memoria.activa
        cosas = sorted(_cosas(ctx), key=lambda p: not al_alcance(p))   # estable: dentro de cada grupo, por saliencia
        for p in cosas[:MAX_OBJETOS]:
            self.percibir(ctx, self.pieza(ctx, p.id, arousal=p.arousal, confianza=p.confianza,
                                          carga={"clase": p.clase, "rasgos": dict(p.carga["rasgos"])},
                                          entradas=[p.id]))
            if conceptos:   # bloque E, E3: la instancia actualiza el concepto de su clase (decisión 20)
                ctx.memoria.instancia(p.id, p.clase, p.carga["rasgos"], ctx.latido)
