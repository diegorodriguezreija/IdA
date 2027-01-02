"""Lecturas comunes de la Onda para los Componentes de los sistemas: lo percibido, lo que está al alcance y la alarma.
Solo usan el vocabulario común (rasgos)."""

from typing import Any, Dict, Iterable, List, Optional

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.pieza import Pieza

ALCANCE = 0.9          # proximidad a partir de la cual algo está al alcance
MAX_OBJETOS = 7        # atención limitada: 7 ± 2 objetos por latido


def exterocepcion(ctx: Contexto) -> List[Pieza]:
    return list(ctx.onda.ev("Exterocepcion").values())


def lugares(ctx: Contexto) -> List[Pieza]:
    """Los lugares a la vista, en el orden de la percepción, que es el que desempata (``mejor``, ``max`` y ``min`` se
    quedan con el primero). Fase 2, paso 0c: si el cuerpo pide mantener el paso elegido en el latido anterior
    (``Cuerpo.paso_que_persiste``), ese lugar va el primero: gana mientras empate con el mejor y pierde en cuanto otro lo
    supera. Ningún valor cambia."""
    ls = [p for p in exterocepcion(ctx) if p.rasgo("lugar") >= 0.5]
    espacio = getattr(ctx, "espacio", None)
    persiste = espacio.paso_que_persiste(ctx) if espacio is not None and len(ls) > 1 else None
    if persiste is not None:
        ls.sort(key=lambda p: p.id != persiste)   # orden estable: el resto, como se percibió
    return ls


def objetos(ctx: Contexto) -> List[Pieza]:
    return list(ctx.onda.ev("Objeto").values())


def al_alcance(p: Pieza) -> bool:
    return p.rasgo("proximidad") >= ALCANCE



def mejor(piezas: Iterable[Pieza], clave) -> Optional[Pieza]:
    piezas = list(piezas)
    return max(piezas, key=clave) if piezas else None


def alarma(ctx: Contexto) -> Optional[Pieza]:
    return ctx.onda.ev("Supervivencia").get("alarma")


def dano_aprendido(ctx: Contexto, clases: Iterable[str]) -> Dict[str, float]:
    """D29: el daño esperado de cada clase que hace alguno, como fracción de la vitalidad (como mucho 1). Es lo que aprende
    ``Amenaza`` (sección «peligros»); se lee, no se escribe. Sin esa sección, nada."""
    if not ctx.memoria.tiene_seccion("peligros"):
        return {}
    peligros: Any = ctx.memoria.seccion("peligros")
    danos = {c: min(1.0, peligros.dano_esperado(c, ctx.memoria.peligrosa) / 100.0) for c in sorted(set(clases)) if c}
    return {c: d for c, d in danos.items() if d > 0.0}
