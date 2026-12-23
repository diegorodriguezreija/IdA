"""ValorPresente (D23, núcleo v2, S1 · Reaccionar): el valor de cada acto por lo que hay ahora, y el peligro.

**Valor.** La suma de los pesos aprendidos (``ValorActos``, CORE.Memoria) del acto con el rasgo constante, las clases
percibidas o recordadas, las contiguas y la de debajo: todos los rasgos del ``Repertorio`` menos lo que se lleva (eso es
de S2).

**Peligro (encargo 70, hito 2).** Se aprende de una sola experiencia (el condicionamiento del miedo de un solo ensayo;
LeDoux, 2000) y se hereda. Es dueño de la sección «peligro» de la Memoria: por clase, el mayor daño sufrido, como
fracción de la vitalidad.

- *Qué causó el daño* (cuando la vitalidad de la ``Interocepcion`` baja de un latido al siguiente): si el acto del latido
  anterior iba hacia una cosa que no es agente (``hacia`` del acto en el ``Repertorio``), o el cuerpo estaba encima de una
  (``bajo``), esa clase; si no, las clases con el rasgo ``agente`` a dos casillas o menos (``cerca``). Si no hay ninguna,
  no se aprende nada.
- *Cuánto:* lo que bajó la vitalidad, sobre 100. Morir (``aprender_ultimo``) cuenta como la vitalidad que quedaba; si fue
  un agente, como ``DANO_MINIMO_AGENTE`` como mínimo.
- *Efecto en el valor:* resta ese daño, por 2 · ``neuroticismo`` (1 en el Equilibrado), a ``ir`` y a los actos sobre esa
  clase (todos los que la llevan menos ``alejarse``). Los actos se siguen ofreciendo.
- *Efecto en el camino:* lo lee el ``Repertorio`` del cuerpo (ver su docstring).

Con «peligro» en ``Perfil.nucleo_sin`` la sección no se registra: ni se aprende, ni se hereda, ni cambia el valor ni el
camino.

Rasgo del arquetipo que lo modula: el neuroticismo (el peso del peligro en el valor).
"""

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.mundo import Perfil
from ida.sistemas.valor_actos import ValoracionActos

SECCION_PELIGRO = "peligro"
Previo = Tuple[float, Dict[str, Any], str, List[str]]   # vitalidad, acto -> [clase, agente] hacia la que iba, debajo, agentes cerca


class Peligro(Seccion):
    """La sección «peligro»: el mayor daño sufrido por clase (heredable) y lo del latido anterior (de esta vida)."""

    def __init__(self) -> None:
        self.dano: Dict[str, float] = {}
        self.previo: Optional[Previo] = None

    def anotar(self, clases: Sequence[str], dano: float) -> None:
        for c in clases:
            self.dano[c] = max(self.dano.get(c, 0.0), round(min(1.0, max(0.0, dano)), 6))

    def legado(self, ahora: int) -> Dict[str, Any]:
        return {SECCION_PELIGRO: dict(self.dano)} if self.dano else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        if not self.activa:
            return 0
        dano = {str(k): float(v) for k, v in (legado.get(SECCION_PELIGRO) or {}).items()}
        if tasa < 1.0:
            k = math.ceil(max(0.0, tasa) * len(dano))
            dano = dict(sorted(dano.items(), key=lambda kv: (-kv[1], kv[0]))[:k])
        for c, d in dano.items():
            self.dano[c] = max(self.dano.get(c, 0.0), d)
        return len(dano)


def culpables(previo: Previo, acto: Optional[str]) -> Tuple[List[str], bool]:
    """Qué causó el daño tras ``acto``, con lo del latido en que se eligió: (clases, si son agentes)."""
    _, hacia, bajo, cerca = previo
    destino = hacia.get(acto) if acto else None
    if destino and not destino[1]:
        return [str(destino[0])], False
    if bajo:
        return [bajo], False
    return list(cerca), True


def dano_de_muerte(previo: Previo, acto: Optional[str], minimo_agente: float) -> Tuple[List[str], float]:
    """Morir tras ``acto``: las clases que lo causaron y la vitalidad que quedaba (si fue un agente, al menos
    ``minimo_agente``)."""
    clases, agentes = culpables(previo, acto)
    dano = previo[0] / 100.0
    return clases, max(dano, minimo_agente) if agentes else dano


class ValorPresente(ValoracionActos):
    fase_plasticidad = "general"
    DANO_MINIMO_AGENTE = 0.2   # morir por un agente cuenta al menos esto (encargo 70)

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        return None if "peligro" in perfil.nucleo_sin else (SECCION_PELIGRO, Peligro())

    def _peligro(self, ctx: Contexto) -> Optional[Peligro]:
        if not ctx.memoria.tiene_seccion(SECCION_PELIGRO):
            return None
        return ctx.memoria.seccion_propia(SECCION_PELIGRO, self.__class__.__name__)   # type: ignore[return-value]

    @staticmethod
    def _vitalidad(ctx: Contexto) -> Optional[float]:
        p = ctx.onda.ev("Interocepcion").get("vitalidad")
        return float(p.carga.get("valor", 0.0)) if p is not None else None

    @staticmethod
    def _acto(accion: Any) -> Optional[str]:
        acto = (accion.carga.get("origen") or {}).get("acto") if accion is not None else None
        return str(acto) if acto else None

    def aprender(self, ctx: Contexto) -> None:
        """En cada latido, antes de valorar: si la vitalidad bajó desde el latido anterior, anota el daño a lo que lo
        causó; después guarda lo de este latido."""
        sec = self._peligro(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        vit = self._vitalidad(ctx)
        if sec is None or rep is None or vit is None:
            return
        if sec.previo is not None and vit < sec.previo[0] - 1e-9:
            clases, _ = culpables(sec.previo, self._acto(ctx.onda.ei("Accion").get("Accion")))
            sec.anotar(clases, (sec.previo[0] - vit) / 100.0)
        hacia = {a["clave"]: a["hacia"] for a in rep.carga["actos"] if a.get("hacia")}
        sec.previo = (vit, hacia, str(rep.carga.get("bajo") or ""), list(rep.carga.get("cerca") or []))

    def aprender_ultimo(self, ctx: Contexto) -> None:
        """Morir: la vitalidad que quedaba, a lo que causó la muerte (si fue un agente, al menos ``DANO_MINIMO_AGENTE``)."""
        sec = self._peligro(ctx)
        if sec is None or sec.previo is None or ctx.soma.esta_vivo:
            return
        sec.anotar(*dano_de_muerte(sec.previo, self._acto(ctx.onda.ef("Accion").get("Accion")), self.DANO_MINIMO_AGENTE))
        sec.previo = None

    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        presentes = [r for r in rasgos if not r.startswith("llevo:")]
        peligro = ctx.memoria.seccion(SECCION_PELIGRO) if ctx.memoria.tiene_seccion(SECCION_PELIGRO) else None
        dano: Dict[str, float] = getattr(peligro, "dano", {})
        miedo = 2.0 * float(ctx.arquetipo.neuroticismo)
        return {a["clave"]: sec.q(a["clave"], presentes)
                - (0.0 if a["clave"].startswith("alejarse:") else miedo * dano.get(a.get("clase", ""), 0.0))
                for a in actos}
