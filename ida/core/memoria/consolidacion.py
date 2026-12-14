"""Consolidación (D6, fase «descanso»): el olvido y la consolidación de la memoria fuera del latido.

Antes vivía en ``Organismo.vivir`` (fase 2, paso 0: se mueve sin cambiar la conducta). El Core recorre la fase
«descanso» en dos momentos, que deja en ``ctx.extra["descanso"]`` con el contexto del último latido:
- ``"dormir"``: tras el latido en que el soma pasa de despierto a dormido, antes de ``Organismo.al_dormir``. Con
  experiencia: ``Memoria.consolidar`` (olvido, registros, lugares, búfer y replay; con ``mecanismos.reduccion``, la
  reducción nocturna, E4) y, con ``mecanismos.consolidacion`` (E2), ``Memoria.consolidar_dia``.
- ``"final"``: al terminar la vida (muerte, fin del mundo o tope de latidos). En un mundo que no duerme, con experiencia y
  ``mecanismos.consolidacion``, ``Memoria.consolidar_dia``: el final de la partida hace de noche.

Biología: la consolidación de lo vivido durante el sueño (repetición hipocampal, Wilson y McNaughton, 1994) y la poda de
lo poco usado (homeostasis sináptica, Tononi y Cirelli, 2006). Rasgo del arquetipo que la modula: ninguno (paso sin cambio
de conducta).
"""

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.onda import Onda


class Consolidacion(Componente):
    tipo = "Consolidacion"
    fase_plasticidad = "descanso"   # D6: fuera del latido, al dormirse y al final de la vida

    def activo(self, onda: Onda) -> bool:
        return False   # sin barridos: solo su gancho ``aprender``

    def aprender(self, ctx: Contexto) -> None:
        if not ctx.con_experiencia:
            return
        momento = ctx.extra.get("descanso")
        mecanismos = ctx.perfil.mecanismos
        if momento == "dormir":
            ctx.memoria.consolidar(ctx.latido, reduccion=mecanismos.reduccion)
            if mecanismos.consolidacion:
                ctx.memoria.consolidar_dia(ctx.latido)
        elif momento == "final" and mecanismos.consolidacion and not ctx.perfil.duerme:
            ctx.memoria.consolidar_dia(ctx.latido)   # mundos sin sueño: al final de la vida o de la partida
