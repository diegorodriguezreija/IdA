"""Estrategia Alimentarse."""

from typing import List, Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.comun import (
    SATISFACE_MIN,
    Comestible,
    _aceptables_a_la_vista,
    _al_alcance,
    _destino_comida,
    _hacia,
    _lugares_permitidos,
    _nutritivo,
    _rechazado,
)
from ida.sistemas.motivacion import apetito
from ida.sistemas.piezas import al_alcance, mejor, objetos

BUSCAR, ACERCARSE, COMER, PROBAR = "buscar", "acercarse", "comer", "probar"


class Alimentarse(Definicion):
    """Necesidades que satisface lo nutritivo (decisión 2 del autor sobre C1): una sola estrategia con
    tres fases, buscar → acercarse → comer.

    - **comer**: hay algo aceptable al alcance (y el mundo deja comer): el mejor por nutritivo − peligro.
    - **acercarse**: hay comida aceptable a la vista o se huele comida en un lugar a la vista: ir
    hacia el lugar más nutritivo y menos peligroso. Si lo que hay al alcance se rechaza pero hay
    comida aceptable a la vista, ir hacia esa comida (por posición percibida, si el mundo la da):
    el olor del lugar también lleva a lo rechazado.
    - **buscar**: lo único al alcance se rechaza (se valora mal o se sabe dañino) y no hay nada
    aceptable a la vista: no se come y se va a otro sitio, el lugar más nuevo y menos peligroso.
    Elegible mientras haya algo de eso; si no hay nada a la vista, se cierra y exploran otros sistemas.
    - **probar** (fase 1, bloque 1: el primer contacto, parte de R11): no hay a la vista nada que se crea comestible y hay
    al alcance cosas cuyo efecto nutritivo esta vida no ha probado nunca (``Memoria.probada``): se prueba una con COMER, el
    acto que satisfaría la necesidad. Un animal hambriento prueba lo nuevo (forrajeo; Barnett, 1958; Rozin, 1976). Convive
    con la neofobia y con lo letal: con comida conocida a la vista no se prueba lo nuevo, y no se prueba lo que se sabe o
    se percibe peligroso, lo que se rechaza ni lo que se mueve por sí mismo (un agente: lo arbitra la seguridad). Lo
    probado ya no es nuevo: si nutrió, R11 lo hace creer nutritivo y se come por **comer**; si no, no se vuelve a probar.
    Sin cuerpo que pueda COMER sobre una cosa (``Motor.actua_sobre_cosa``), no se prueba. Su ablación,
    ``PRIMER_CONTACTO`` = False.

    **Por necesidad** (paso 0b; B6, D15): si en el latido hay piezas ``Apetencia``, cada impulso al que sirve solo
    considera comestible lo que satisface **su** necesidad (``Apetencia``: satisface ≥ ``SATISFACE_MIN``),
    elige entre ello por el deseo (aliestesia) y su arousal sale de la intensidad del impulso de origen,
    no del hambre global del cuerpo. El olor de los lugares solo guía si su rasgo no es ambiguo (una sola
    necesidad declarada se satisface con él); si no, se acerca por posición percibida. Sin piezas ``Apetencia`` en el
    latido (no hay ``Apetencia`` o no ha valorado nada), decide por el rasgo ``nutritivo`` de lo percibido: reacciona a
    lo que hay en la Onda, no a lo que hay montado.
    """

    nombre = "alimentarse"
    rasgo = "nutritivo"
    prioridad = 10
    PRIMER_CONTACTO = True   # fase 1, bloque 1, principio 0 (False: ablación)

    def rechaza(self, ctx: Contexto, o: Pieza) -> bool:
        """Criterio de elección del objeto. Un mundo puede ampliarlo con una estrategia propia."""
        return _rechazado(ctx, o)

    # --- paso 0b: por necesidad ---------------------------------------------------------------
    @staticmethod
    def _por_necesidad(ctx: Contexto) -> bool:
        """B6: si ``Apetencia`` ha emitido piezas en este latido (la aliestesia ha valorado algo a la vista)."""
        return bool(ctx.onda.ev("Apetencia"))

    @staticmethod
    def _apetencia(ctx: Contexto, o: Pieza) -> Optional[Pieza]:
        return ctx.onda.ev("Apetencia").get(o.id)

    def _comestible(self, ctx: Contexto, impulso: str) -> Comestible:
        def comestible(o: Pieza) -> bool:
            a = self._apetencia(ctx, o)
            return a is not None and float(a.carga["satisface"].get(impulso, 0.0)) >= SATISFACE_MIN
        return comestible

    def _deseo(self, ctx: Contexto, o: Pieza) -> float:
        a = self._apetencia(ctx, o)
        return float(a.carga["deseo"]) if a is not None else 0.0

    @staticmethod
    def _olor_sin_ambiguedad(ctx: Contexto, impulso: str) -> bool:
        """El rasgo de los lugares (su olor) lleva a lo que satisface ``impulso`` solo si ninguna otra necesidad
        declarada se satisface con ese mismo rasgo."""
        rasgos = {n.nombre: n.rasgo for n in ctx.perfil.necesidades}
        rasgo = rasgos.get(impulso)
        return rasgo is not None and sum(1 for r in rasgos.values() if r == rasgo) == 1

    def _destino_olor(self, ctx: Contexto, impulso: str) -> Optional[Pieza]:
        return _destino_comida(ctx) if self._olor_sin_ambiguedad(ctx, impulso) else None

    @staticmethod
    def _intensidad(ctx: Contexto, impulso: str) -> float:
        imp = ctx.onda.ef("Impulso").get(impulso)
        return float(imp.carga["intensidad"]) if imp is not None else 0.0

    # --- fase 1, bloque 1: el primer contacto ---------------------------------------------------
    def _por_probar(self, ctx: Contexto, comestible: Comestible) -> List[Pieza]:
        """Lo que se podría probar con COMER (el primer contacto): al alcance, sin que nada a la vista se crea comestible,
        no probado nunca en esta vida, que no se crea ya comida (para otra necesidad), ni peligroso, ni rechazado, ni un
        agente. En orden de id."""
        if not self.PRIMER_CONTACTO or not ctx.con_experiencia or not ctx.memoria.activa or Verbo.COMER not in ctx.verbos:
            return []
        motor = ctx.cuerpo.motor() if ctx.cuerpo is not None else None
        if motor is not None and not motor.actua_sobre_cosa(Verbo.COMER):
            return []
        aceptables, _ = _al_alcance(ctx, self.rechaza, comestible)
        if aceptables or _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return []                       # neofobia: con comida conocida a la vista, lo nuevo no se prueba
        return sorted((o for o in objetos(ctx) if al_alcance(o) and not comestible(o) and o.rasgo("agente") < 0.5
                       and o.rasgo("peligro") < 0.3 and not ctx.memoria.peligrosa(o.clase)
                       and not ctx.memoria.probada(o.clase, Relacion.NUTRITIVO) and not self._se_cree_comida(ctx, o)
                       and not self.rechaza(ctx, o)),
                      key=lambda o: o.id)

    @staticmethod
    def _se_cree_comida(ctx: Contexto, o: Pieza) -> bool:
        """Lo que ya se cree comida (por cualquier fuente, aunque sea para otra necesidad) no es nuevo: no se prueba."""
        p = ctx.memoria.proposicion(o.clase, Relacion.NUTRITIVO)
        return p is not None and p.confianza >= 0.5

    def _probar(self, ctx: Contexto, comestible: Comestible, ganas: float) -> Optional[Propuesta]:
        """Probar una de las cosas nuevas al alcance (una al azar si hay varias), con la urgencia de la necesidad."""
        candidatos = self._por_probar(ctx, comestible)
        if not candidatos:
            return None
        o = candidatos[0] if len(candidatos) == 1 else ctx.azar.eleccion(candidatos)
        return Propuesta(Verbo.COMER, o.id, acotar(0.2 + 0.3 * ganas), 0.5, f"probar {o.clase}", clase=o.clase)

    def _elegible_por_necesidad(self, ctx: Contexto, impulso: str) -> bool:
        comestible = self._comestible(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, comestible)
        return bool(aceptables or rechazados or _aceptables_a_la_vista(ctx, self.rechaza, comestible)) or \
            self._destino_olor(ctx, impulso) is not None or bool(self._por_probar(ctx, comestible))

    def _paso_por_necesidad(self, ctx: Contexto, impulso: str) -> str:
        comestible = self._comestible(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, comestible)
        if aceptables and Verbo.COMER in ctx.verbos and self._intensidad(ctx, impulso) > 0.0:
            return COMER
        if self._intensidad(ctx, impulso) > 0.0 and self._por_probar(ctx, comestible):
            return PROBAR
        if _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return ACERCARSE
        if rechazados and not aceptables:
            return BUSCAR
        return ACERCARSE if self._destino_olor(ctx, impulso) is not None else BUSCAR

    def _actuar_por_necesidad(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        impulso = str(estrategia.carga["impulso"])
        ganas = 0.25 + 0.75 * self._intensidad(ctx, impulso)     # como ``apetito``, con la intensidad del impulso de origen
        comestible = self._comestible(ctx, impulso)
        paso = estrategia.carga.get("paso")
        if paso == PROBAR:
            return self._probar(ctx, comestible, ganas)
        if paso == COMER:
            aceptables, _ = _al_alcance(ctx, self.rechaza, comestible)
            cerca = mejor(aceptables, lambda o: self._deseo(ctx, o) - o.rasgo("peligro"))
            if cerca is not None:
                return Propuesta(Verbo.COMER, cerca.id, acotar(0.35 + 0.6 * ganas), 0.7, f"comer {cerca.clase}", clase=cerca.clase)
        if paso == ACERCARSE:
            vista = mejor(_aceptables_a_la_vista(ctx, self.rechaza, comestible),
                          lambda o: self._deseo(ctx, o) * o.rasgo("proximidad") - o.rasgo("peligro"))
            if vista is not None:
                lugar = _hacia(ctx, vista)
                if lugar is not None:
                    a = self._apetencia(ctx, vista)
                    s = float(a.carga["satisface"].get(impulso, 0.0)) if a is not None else 0.0
                    return Propuesta(Verbo.MOVER, lugar.id, acotar(0.25 + 0.6 * ganas * s), 0.6, f"acercarse a {vista.clase}", clase=lugar.clase)
            destino = self._destino_olor(ctx, impulso)
            if destino is not None:
                ar = acotar(0.25 + 0.6 * ganas * destino.rasgo("nutritivo"))
                return Propuesta(Verbo.MOVER, destino.id, ar, 0.6, "acercarse a la comida", clase=destino.clase)
        if paso in (BUSCAR, ACERCARSE):
            otro = mejor([lugar for lugar in _lugares_permitidos(ctx) if lugar.rasgo("peligro") < 0.5],
                         lambda lugar: lugar.rasgo("novedad") - lugar.rasgo("peligro"))
            if otro is not None:
                return Propuesta(Verbo.MOVER, otro.id, acotar(0.2 + 0.3 * ganas), 0.5, "buscar comida en otro sitio", clase=otro.clase)
        return None

    # --- conducta -----------------------------------------------------------------------------
    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        if self._por_necesidad(ctx):
            return self._elegible_por_necesidad(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza)
        return bool(aceptables or rechazados) or _destino_comida(ctx) is not None or bool(self._por_probar(ctx, _nutritivo))

    def paso(self, ctx: Contexto, estrategia: Pieza) -> str:
        if self._por_necesidad(ctx):
            return self._paso_por_necesidad(ctx, str(estrategia.carga["impulso"]))
        aceptables, rechazados = _al_alcance(ctx, self.rechaza)
        if aceptables and Verbo.COMER in ctx.verbos and ctx.soma.alimentacion < 95.0:
            return COMER
        if ctx.soma.alimentacion < 95.0 and self._por_probar(ctx, _nutritivo):
            return PROBAR
        if rechazados and not aceptables:
            return ACERCARSE if _aceptables_a_la_vista(ctx, self.rechaza) else BUSCAR
        return ACERCARSE if _destino_comida(ctx) is not None else BUSCAR

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        if self._por_necesidad(ctx):
            return self._actuar_por_necesidad(ctx, estrategia)
        paso = estrategia.carga.get("paso")
        if paso == PROBAR:
            return self._probar(ctx, _nutritivo, apetito(ctx))
        if paso == COMER:
            aceptables, _ = _al_alcance(ctx, self.rechaza)
            cerca = mejor(aceptables, lambda o: o.rasgo("nutritivo") - o.rasgo("peligro"))
            if cerca is not None:
                return Propuesta(Verbo.COMER, cerca.id, acotar(0.35 + 0.6 * apetito(ctx)), 0.7, f"comer {cerca.clase}", clase=cerca.clase)
        if paso == ACERCARSE:
            _, rechazados = _al_alcance(ctx, self.rechaza)
            vista = mejor(_aceptables_a_la_vista(ctx, self.rechaza), lambda o: o.rasgo("nutritivo") * o.rasgo("proximidad") - o.rasgo("peligro"))
            if rechazados and vista is not None:
                lugar = _hacia(ctx, vista)
                if lugar is not None:
                    ar = acotar(0.25 + 0.6 * apetito(ctx) * vista.rasgo("nutritivo"))
                    return Propuesta(Verbo.MOVER, lugar.id, ar, 0.6, f"acercarse a {vista.clase}", clase=lugar.clase)
            destino = _destino_comida(ctx)
            if destino is not None:
                ar = acotar(0.25 + 0.6 * apetito(ctx) * destino.rasgo("nutritivo"))
                return Propuesta(Verbo.MOVER, destino.id, ar, 0.6, "acercarse a la comida", clase=destino.clase)
        if paso == BUSCAR:
            otro = mejor([lugar for lugar in _lugares_permitidos(ctx) if lugar.rasgo("peligro") < 0.5],
                         lambda lugar: lugar.rasgo("novedad") - lugar.rasgo("peligro"))
            if otro is not None:
                return Propuesta(Verbo.MOVER, otro.id, acotar(0.2 + 0.3 * apetito(ctx)), 0.5, "buscar comida en otro sitio", clase=otro.clase)
        return None
