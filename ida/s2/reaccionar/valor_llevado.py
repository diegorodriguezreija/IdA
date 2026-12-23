"""ValorLlevado (D23, núcleo v2, S2 · Reaccionar): el valor de cada acto por lo que se lleva, más la novedad y menos el
cansancio de lo inútil.

- Los pesos aprendidos (``ValorActos``, CORE.Memoria) del acto con lo que se lleva («llevo:»).
- Novedad: ``0,5 · apertura / √(1 + veces)``, con las veces que se ha hecho el acto en esta vida con lo contiguo y lo que
  se lleva; a la mitad si el acto tiene cansancio. Influye al elegir y no entra en el valor ni en el error, ni se hereda.
  Con la apertura de 0,5, 0,25 (el del prototipo del encargo 68).
- Cansancio: ``CANSANCIO`` (0,15) por unidad de la cuenta de lo inútil (``ValorActos``).

Rasgo del arquetipo que lo modula: la apertura (la novedad).
"""

import math
from typing import Any, Dict, List

from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.arquitectura import Contexto
from ida.sistemas.valor_actos import ValoracionActos


class ValorLlevado(ValoracionActos):
    CURIOSIDAD = 0.5   # × apertura: la novedad de un acto nunca hecho
    CANSANCIO = 0.15   # por unidad de la cuenta de lo inútil

    def novedad(self, ctx: Contexto, sec: PesosActos, acto: str, contexto: List[str]) -> float:
        base = self.CURIOSIDAD * float(ctx.arquetipo.apertura) / math.sqrt(1 + sec.novedad(acto, contexto))
        return base * (0.5 if sec.cansancio.get(acto, 0.0) > 0.0 else 1.0)

    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        llevado = [r for r in rasgos if r.startswith("llevo:")]
        return {a["clave"]: sec.q(a["clave"], llevado) + self.novedad(ctx, sec, a["clave"], contexto)
                - self.CANSANCIO * sec.cansancio.get(a["clave"], 0.0) for a in actos}
