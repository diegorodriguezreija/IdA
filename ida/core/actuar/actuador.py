"""Actuador: materializa en el mundo la decisión del Tribunal para un verbo concreto."""

from typing import Any, Callable, Dict, List, Optional

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.mundo import CON_EFECTO, SIN_EFECTO, Efecto, Motor
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

SATISFACE_MIN_SACIADO = 0.3


class Actuador(Componente):
    """Materializa en el mundo la decisión del Tribunal para un verbo concreto.

    Si el mundo tiene primitivas y el cuerpo tiene Motor (D9), el Motor traduce la decisión a primitivas al ejecutarla;
    sin primitivas (precondición no cumplida) no se toca el mundo. El éxito lo juzga el Motor con lo medido en bruto.
    Si no, el mundo ejecuta el verbo."""

    tipo = "Accion"

    def __init__(self, verbo: Verbo, ejecutar: Callable[[Verbo, str, Dict[str, Any]], Efecto], motor: Optional[Motor] = None,
                 ejecutar_primitivas: Optional[Callable[[List[str]], Efecto]] = None,
                 disponibles: Optional[List[str]] = None):
        super().__init__(f"Actuador_{verbo.value}")
        self.verbo = verbo
        self._ejecutar = ejecutar
        self._motor = motor
        self._ejecutar_primitivas = ejecutar_primitivas
        self._disponibles = list(disponibles or [])

    def reactiva(self, ctx: Contexto) -> None:
        d = ctx.extra.get("decision")
        if d is None:
            return
        verbo = d.carga["verbo"]
        # ACECHAR y LEER no se ejecutan en el mundo: si el mundo admite ESPERAR, lo hace su actuador.
        if verbo in (Verbo.ACECHAR, Verbo.LEER) and self.verbo == Verbo.ESPERAR:
            verbo = Verbo.ESPERAR
        if verbo != self.verbo:
            return
        if self._motor is None or self._ejecutar_primitivas is None:
            efecto = self._ejecutar(verbo, d.carga["objetivo"], d.carga.get("datos", {}))
            aplicar_efecto(ctx, verbo, d, efecto)
            return
        primitivas = self._motor.primitivas(d, ctx, self._disponibles)
        efecto = self._ejecutar_primitivas(primitivas) if primitivas else Efecto(exito=False)
        self._motor.contar(primitivas)    # copia eferente
        efecto.exito = self._motor.juzgar(d, primitivas, efecto)
        efecto.juicio = self._motor.juicio(d, primitivas, efecto)
        if verbo == Verbo.COMER and efecto.juicio in (SIN_EFECTO, CON_EFECTO) and not efecto.exito:
            efecto.sin_evidencia = sin_evidencia_nutritiva(ctx, str(d.carga.get("objetivo", "")))
        aplicar_efecto(ctx, verbo, d, efecto, primitivas)


def sin_evidencia_nutritiva(ctx: Contexto, objetivo: str) -> Optional[str]:
    """Fase 1, paso 1 y paso 1c: por qué un COMER ejecutado sobre la cosa sin que suba la alimentación no es evidencia
    en contra de NUTRITIVO (ni confirma ni refuta), o None si lo es. Con lo que se percibía al decidir:

    - «saciado» (paso 1c, por necesidad): si todas las necesidades nutritivas del Perfil estaban llenas (≥ 100), o si
      la clase satisface una necesidad nutritiva (sección «satisface» ≥ 0,3) que estaba llena. Si la clase no satisface
      ninguna necesidad llena y hay otra necesidad nutritiva con déficit, SÍ es evidencia (salvo que sea un agente).
      Con ``APETITO_ESPECIFICO`` apagado (ablación), la regla anterior (basta con que alguna constante esté a 100).
    - «agente»: la cosa tiene el rasgo en bruto ``agente`` ≥ 0,5 (actúa por sí misma).
    """
    valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
    pieza = ctx.onda.ev("Exterocepcion").get(objetivo)
    nutritivas = [n for n in ctx.perfil.necesidades if n.rasgo == "nutritivo"]
    llenas = {n.nombre for n in nutritivas if any(valores.get(k, 0.0) >= 100.0 for k in n.constantes)}
    if llenas:
        memoria = getattr(ctx, "memoria", None)
        if (not Proposicion.APETITO_ESPECIFICO or len(llenas) == len(nutritivas)
                or memoria is None or not memoria.tiene_seccion("satisface")):
            return "saciado"
        if pieza is not None and pieza.clase:
            sec = memoria.seccion("satisface")
            sat = sec.satisfaccion(pieza.clase)
            if sat is not None and any(float(sat.get(n, 0.0)) >= SATISFACE_MIN_SACIADO for n in llenas):
                return "saciado"
    if pieza is not None and pieza.rasgo("agente") >= 0.5:
        return "agente"
    return None


def sobre_que(ctx: Contexto, objetivo: str) -> Optional[str]:
    """Paso del linaje: la clase de la cosa sobre la que se actúa, con lo que se percibía al decidir. Si el objetivo es una
    cosa (una pieza ``Exterocepcion`` que no es un lugar), su clase. Si es un lugar (``lugar`` ≥ 0,5), la clase de la cosa
    percibida en ese mismo sitio (``Cuerpo.ubicacion_de``), p. ej. lo que hay en la casilla a la que se entra; un lugar sin
    nada encima no es una cosa (None). Nunca el sitio donde ya se estaba (None). Sin pieza, None. Coste lineal en lo
    percibido, solo cuando el objetivo es un lugar."""
    pieza = ctx.onda.ev("Exterocepcion").get(objetivo)
    if pieza is None:
        return None
    ubicacion = ctx.ubicacion()
    donde = ctx.espacio.ubicacion_de(pieza, ubicacion) if ubicacion else None
    if donde is not None and donde == ubicacion:
        return None
    if pieza.rasgo("lugar") < 0.5:
        return pieza.clase or None
    if donde is None:
        return None
    for e in ctx.onda.ev("Exterocepcion").values():
        if e.rasgo("lugar") < 0.5 and e.clase and ctx.espacio.ubicacion_de(e, ubicacion) == donde:
            return e.clase
    return None


def aplicar_efecto(ctx: Contexto, verbo: Verbo, decision: Pieza, efecto: Efecto, primitivas: Optional[List[str]] = None) -> None:
    """Aplica el efecto al soma y registra la pieza ``Accion`` ejecutada (con sus primitivas, si las hubo: D9)."""
    soma = ctx.soma
    soma.aplicar(efecto.delta)
    if efecto.exito:
        if verbo == Verbo.DORMIR:
            soma.dormido = True
        elif verbo == Verbo.COGER:
            soma.cargando = efecto.obtenido or decision.carga.get("clase") or decision.carga["objetivo"]
        elif verbo == Verbo.SOLTAR:
            soma.cargando = None
    if efecto.muerte:
        soma.vitalidad = 0.0
    ctx.extra["efecto"] = efecto
    ej = Pieza(
        id="Accion",
        tipo="Accion",
        arousal=decision.arousal,
        confianza=decision.confianza,
        carga={
            "verbo": decision.carga["verbo"],
            "objetivo": decision.carga["objetivo"],
            "clase": decision.carga.get("clase", ""),
            "sistema": decision.carga.get("sistema", ""),
            "motivo": decision.carga.get("motivo", ""),
            "origen": dict(decision.carga.get("origen", {})),
            "exito": efecto.exito,
            "delta": dict(efecto.delta),
            "causa": efecto.causa,
            "obtenido": efecto.obtenido,
            "sobre": sobre_que(ctx, str(decision.carga.get("objetivo", ""))),
            "mensaje": efecto.mensaje,
            **({"primitivas": list(primitivas)} if primitivas is not None else {}),
            **({"juicio": efecto.juicio} if efecto.juicio is not None else {}),
            **({"sin_evidencia": efecto.sin_evidencia} if efecto.sin_evidencia is not None else {}),
        },
        entradas=["decision"],
        sistema="CORE",
        creada=ctx.latido,
        actualizada=ctx.latido,
    )
    ctx.onda.registrar("Accion", ej)
