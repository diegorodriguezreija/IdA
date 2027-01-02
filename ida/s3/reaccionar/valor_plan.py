"""ValorPlan (D23 y D29, S3 · Reaccionar): el valor del plan de ``Prevision`` (pieza ``Plan``) para su primer acto y 0 para los
demás. Sin plan, 0 en todos: es lo que pasa con el núcleo v2 y sin ``Perfil.proactiva_s3``. Rasgo del arquetipo que lo
modula: ninguno aquí (la apertura ya está en el valor de los experimentos)."""

from typing import Any, Dict, List

from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.arquitectura import Contexto
from ida.sistemas.valor_actos import ValoracionActos


class ValorPlan(ValoracionActos):
    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        plan = ctx.onda.ef("Plan").get("plan")
        return {a["clave"]: float(plan.carga["valor"]) if plan is not None and plan.carga["acto"] == a["clave"] else 0.0
                for a in actos}
