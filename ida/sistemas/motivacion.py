"""Señales motivacionales comunes a los sistemas: el apetito (del soma), la calma y la cautela que deja S3."""

from typing import Tuple

from ida.nucleo.arquitectura import Contexto
from ida.sistemas.piezas import alarma

# Umbrales de calma de la exploración (antes, solo en ``Explorar`` de S2): sin peligro (alarma < 0,3) ni mucha hambre (< 0,6).
CALMA_PELIGRO = 0.3
CALMA_HAMBRE = 0.6
# Fase de una estrategia con un plan en marcha hacia algo localizado (paso 5b; la fija ``PerseguirMetas.paso``).
CAMINO_CONOCIDO = "camino_conocido"


def apetito(ctx: Contexto) -> float:
    """Ganas de comer: un apetito basal más el hambre del cuerpo."""
    return 0.25 + 0.75 * ctx.soma.hambre()


def calma(ctx: Contexto) -> bool:
    """Calma para explorar: el peligro de la alarma (``Supervivencia``) por debajo de ``CALMA_PELIGRO`` y el hambre del
    soma por debajo de ``CALMA_HAMBRE``. M6-2c: solo en calma pesa la curiosidad."""
    a = alarma(ctx)
    peligro = float(a.carga["peligro"]) if a else 0.0
    return peligro < CALMA_PELIGRO and ctx.soma.hambre() < CALMA_HAMBRE


def camino_conocido(ctx: Contexto) -> bool:
    """Paso 5b, la frontera cede ante un plan: si alguna estrategia activa (pieza ``Estrategia`` que se conserva entre
    latidos) está en la fase ``CAMINO_CONOCIDO``, la que fija el planificador de S3 cuando la necesidad o intención a la
    que sirve tiene un primer paso de plan hacia algo localizado (a la vista, al alcance o en la memoria). S3 corre
    después, así que es lo que dejó en el latido anterior, como ``cautela``. Explotar con camino conocido y explorar sin
    él (inspirado en Daw y colaboradores, 2006)."""
    return any(p.carga.get("paso") == CAMINO_CONOCIDO for p in ctx.onda.estrategias.values())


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
