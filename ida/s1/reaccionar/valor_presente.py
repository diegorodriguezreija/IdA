"""ValorPresente (D23, núcleo v2, S1 · Reaccionar): el valor de cada acto por lo que hay ahora.

La suma de los pesos aprendidos (``ValorActos``, CORE.Memoria) del acto con el rasgo constante, las clases percibidas o
recordadas, las contiguas y la de debajo: todos los rasgos del ``Repertorio`` menos lo que se lleva (eso es de S2).
Rasgo del arquetipo que lo modula: ninguno.
"""

from typing import Any, Dict, List

from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.arquitectura import Contexto
from ida.sistemas.valor_actos import ValoracionActos


class ValorPresente(ValoracionActos):
    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        presentes = [r for r in rasgos if not r.startswith("llevo:")]
        return {a["clave"]: sec.q(a["clave"], presentes) for a in actos}
