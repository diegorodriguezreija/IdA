"""Señales motivacionales comunes a los sistemas: el apetito (del soma), la calma y la cautela que deja S3."""

from typing import Any, Dict, List, Optional, Tuple

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.sistemas.piezas import alarma, objetos

# Umbrales de calma de la exploración (antes, solo en ``Explorar`` de S2): sin peligro (alarma < 0,3) ni mucha hambre (< 0,6).
CALMA_PELIGRO = 0.3
CALMA_HAMBRE = 0.6
# Fase 3, paso 1 (F2-15): la urgencia a partir de la cual una necesidad busca y se acerca a lo nuevo. Es el umbral de la
# saciedad que ya abre el primer contacto (``Alimentarse``, intensidad > 0,3): ningún número nuevo.
UMBRAL_NECESIDAD = 0.3


def apetito(ctx: Contexto) -> float:
    """Ganas de comer: un apetito basal más el hambre del cuerpo."""
    return 0.25 + 0.75 * ctx.soma.hambre()


def calma(ctx: Contexto) -> bool:
    """Calma para explorar: el peligro de la alarma (``Supervivencia``) por debajo de ``CALMA_PELIGRO`` y el hambre del
    soma por debajo de ``CALMA_HAMBRE``. M6-2c: solo en calma pesa la curiosidad."""
    a = alarma(ctx)
    peligro = float(a.carga["peligro"]) if a else 0.0
    return peligro < CALMA_PELIGRO and ctx.soma.hambre() < CALMA_HAMBRE


def cautela(ctx: Contexto) -> Tuple[set, set]:
    """Clases y lugares que S3 desaconseja (piezas ``Cautela`` del latido anterior: S3 corre después).
    Las emite el criterio de S3 de cada mundo (p. ej. una prudencia alimentaria)."""
    clases, sitios = set(), set()
    for c in ctx.onda.ei("Cautela").values():
        if c.carga.get("clase"):
            clases.add(c.carga["clase"])
        if c.carga.get("lugar"):
            sitios.add(c.carga["lugar"])
    return clases, sitios


# --- fase 3, paso 1 (F2-15): la necesidad dirige la búsqueda ---------------------------------------------------------
def peligro_presente(ctx: Contexto) -> float:
    """El peligro de la alarma (``Supervivencia``) en este latido, 0 sin alarma: el mismo que usa la calma."""
    a = alarma(ctx)
    return float(a.carga["peligro"]) if a else 0.0


def necesidad_urgente(ctx: Contexto, impulso: str) -> Optional[Tuple[str, float]]:
    """(rasgo, u) si ``impulso`` es el de una necesidad que algo del mundo satisface (un impulso con ``rasgo``) y su
    intensidad cruda u supera ``UMBRAL_NECESIDAD``; si no, None. En un mundo sin necesidades con rasgo, siempre None."""
    imp = ctx.onda.ef("Impulso").get(impulso)
    if imp is None or not imp.carga.get("rasgo"):
        return None
    u = float(imp.carga.get("intensidad", 0.0))
    return (str(imp.carga["rasgo"]), u) if u > UMBRAL_NECESIDAD else None


def valor_para(ctx: Contexto, o: Any, impulso: str, rasgo: str) -> float:
    """Cuánto satisface la cosa ``o`` la necesidad de ``impulso``, como lo decide ``Alimentarse`` (``_comestible``): la
    pieza ``Apetencia`` de ``o`` si la hay; si no, lo que sabe la memoria de su clase por necesidad (sección «satisface»);
    sin ella, su ``rasgo`` perceptivo. Así, con dos necesidades que comparten rasgo (comer y beber), lo que sacia una no
    cuenta como valor para la otra."""
    from ida.s1.interpretar.apetencia import satisface_de   # S1 importa este módulo: import tardío, sin ciclo

    a = ctx.onda.ev("Apetencia").get(o.id)
    if a is not None:
        return float(a.carga["satisface"].get(impulso, 0.0))
    if ctx.memoria.tiene_seccion("satisface"):
        return float(satisface_de(ctx, o).get(impulso, 0.0))
    return o.rasgo(rasgo)


def algo_con_valor_a_la_vista(ctx: Contexto, impulso: str, rasgo: str) -> bool:
    """Si se percibe algo con valor para la necesidad de ``impulso``: una cosa (no un lugar, no un agente, peligro < 0,3)
    que la satisface (``valor_para`` ≥ 0,3, el ``SATISFACE_MIN`` de S1), o, si el organismo puede probar con COMER, una
    que aún no ha probado para esa necesidad (lo nuevo es valor posible: lo trata la cara (i), el acercamiento a lo nuevo
    de ``Alimentarse``)."""
    probar = (rasgo == "nutritivo" and ctx.con_experiencia and ctx.memoria.activa and Verbo.COMER in ctx.verbos)
    for o in objetos(ctx):
        if o.rasgo("agente") >= 0.5 or o.rasgo("peligro") >= 0.3:
            continue
        if valor_para(ctx, o, impulso, rasgo) >= 0.3:
            return True
        if probar and not ctx.memoria.peligrosa(o.clase) and \
                ctx.memoria.recuerdo_probada(o.clase, Relacion.NUTRITIVO, ctx.latido, necesidad=impulso) <= 0.0:
            return True
    return False


def algo_que_sacia_a_la_vista(ctx: Contexto, impulso: str, rasgo: str) -> bool:
    """D24: si se percibe algo que se sabe que satisface la necesidad de ``impulso`` (``valor_para`` ≥ 0,3, peligro < 0,3).
    A diferencia de ``algo_con_valor_a_la_vista``, lo no probado no cuenta (no se sabe si sacia) y lo que se mueve sí."""
    return any(o.rasgo("peligro") < 0.3 and valor_para(ctx, o, impulso, rasgo) >= 0.3 for o in objetos(ctx))


def anotar_cara(ctx: Contexto, cara: str, impulso: str, **datos: Any) -> None:
    """Contador de la fase 3, paso 1: qué cara propuso en este latido, para qué impulso, con qué peligro presente y lo que
    añada quien llama (``recordado``). Lo leen los lanzadores en ``onda.notas["caras"]``; no cambia la conducta."""
    caras: List[Dict[str, Any]] = ctx.onda.notas.setdefault("caras", [])  # type: ignore[assignment]
    caras.append({"cara": cara, "impulso": impulso, "peligro": round(peligro_presente(ctx), 4), **datos})
