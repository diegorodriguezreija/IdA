"""La valoración de los actos de un sistema (D23, núcleo v2), común a S1, S2 y S3.

Cada sistema deja una sola pieza ``ValorActo`` (id ``valor_acto:<sistema>``) con su valoración de todos los actos del
``Repertorio`` del cuerpo (``carga["valores"]``: clave del acto → valor). El Tribunal v2 suma las tres con el mismo peso.
Con el sistema en ``Perfil.nucleo_sin`` («s1», «s2» o «s3»), su valoración vale 0 en todos los actos.

Lee la sección «valor_actos» de la Memoria (dueño: ``ValorActos``, CORE.Memoria); no escribe en ella.
"""

from typing import Any, Dict, List, Optional

from ida.core.memoria.valor_actos import SECCION, PesosActos
from ida.nucleo.arquitectura import Componente, Contexto


class ValoracionActos(Componente):
    tipo = "ValorActo"
    entradas = ("Repertorio",)

    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        """Clave del acto → valor de este sistema. Por defecto, 0 en todos."""
        return {a["clave"]: 0.0 for a in actos}

    def reactiva(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if rep is None:
            return
        actos = list(rep.carga["actos"])
        sec: Optional[PesosActos] = ctx.memoria.seccion(SECCION) if ctx.memoria.tiene_seccion(SECCION) else None   # type: ignore[assignment]
        if sec is None or self.sistema.lower() in ctx.perfil.nucleo_sin:
            valores = {a["clave"]: 0.0 for a in actos}
        else:
            valores = self.valorar(ctx, sec, actos, list(rep.carga["rasgos"]), list(rep.carga.get("contexto", [])))
        self.percibir(ctx, self.pieza(ctx, f"valor_acto:{self.sistema}", arousal=0.0, carga={"valores": valores},
                                      entradas=[rep.id]))
