"""ValorPresente (D23, núcleo v2, S1 · Reaccionar): el valor de cada acto por lo que hay ahora, y el peligro.

**Valor.** La suma de los pesos aprendidos (``ValorActos``, CORE.Memoria) del acto con el rasgo constante, las clases
percibidas o recordadas, las contiguas y la de debajo: todos los rasgos del ``Repertorio`` menos lo que se lleva (eso es
de S2).

**Peligro (encargo 70, hito 2; regla del encargo 70-C).** Se aprende de la experiencia y se hereda. Es dueño de la
sección «peligro» de la Memoria: por clase, el daño esperado por contacto ``d`` (fracción de la vitalidad) y las veces en
contacto ``n``.

- *Dormida* (encargo 86, arreglo 2): el registro de antes de dormirse no se pisa; el daño recibido al dormirse o
  dormida se atribuye a lo que estaba en contacto antes (sin daño, dormida no se aprende nada).
- *En contacto* (``presentes``), en cada paso despierto: la cosa de
  la casilla contigua hacia la que dio el paso (``hacia`` del acto en el ``Repertorio``, recordada antes del paso; nunca
  el objetivo lejano de ``ir``), la cosa de la casilla en la que está después (``bajo``) y las clases con el rasgo
  ``agente`` a distancia de alcance del cuerpo más un paso de agente (``cerca``, de antes del paso).
- *El propio cuerpo* (encargo 70-B, a): si tras el paso alguna necesidad del Perfil que no mide la vitalidad está
  agotada, no se aprende nada.
- *Cuánto:* tras cada paso, con daño o sin él, error = daño sufrido (lo que bajó la vitalidad, sobre 100) − suma de ``d``
  de las clases en contacto; para cada una, a = 1 / (n + 1), ``d`` cambia en error · a · (a / suma de las a), entre 0 y
  1, y ``n`` suma 1. Morir (``aprender_ultimo``) cuenta como la vitalidad que quedaba. Es la regla de Rescorla y Wagner
  (1972) con ganancia 1/n: ``d`` es la media del daño por contacto, sin constantes; se aprende de una vez ante algo
  nuevo, cuesta temer lo que siempre fue inofensivo y el miedo injustificado se extingue.
- *Límite conocido:* algo inofensivo muchas veces que se vuelve peligroso casi no se aprende a temer (en los animales la
  sorpresa devuelve la capacidad de aprender: Pearce y Hall, 1980). Queda para después del hito 2.
- *Herencia:* ``d`` y ``n`` juntos; con ``tasa_herencia`` menor que 1 pasan las clases de mayor ``d``, cada una con su
  ``n``.
- *Efecto en el valor:* resta ``d``, por 2 · ``neuroticismo`` (1 en el Equilibrado), a ``ir`` y a los actos sobre esa
  clase (todos los que la llevan menos ``alejarse``). Los actos se siguen ofreciendo.
- *Efecto en el camino:* lo lee el ``Repertorio`` del cuerpo (ver su docstring).

Con «peligro» en ``Perfil.nucleo_sin`` la sección no se registra: ni se aprende, ni se hereda, ni cambia el valor ni el
camino. «aprender» no lo apaga: esa ablación es de los pesos de ``ValorActos``; el peligro tiene la suya.

**Defensa innata (B, encargo 76).** Si el mundo tiene el verbo ``ATACAR``, S1 suma ``empuje_defensa()`` al acto
``tocar:<clase>`` cuando la cosa contigua hacia la que va (``hacia`` del acto) es un agente y su clase tiene ``d`` mayor
que 0. Es el empuje de la novedad máxima: ``ValorLlevado.CURIOSIDAD`` por la apertura de partida (la del ``Arquetipo``
por defecto, el Equilibrado), no la del individuo: lo innato es igual para todos. Es innata, no aprendida: no cambia con
la experiencia ni se hereda, solo se dispara con el daño aprendido; así que mejora «supera al azar», no «es porque
aprende». Por eso «aprender» no la apaga (la comparación «sin aprender» se hace con lo mismo innato). Se apaga con
«defensa» (y con «s1» o «peligro», que la dejan sin efecto). Referente: la agresión defensiva ante un agente que daña y
está al alcance (Blanchard y Blanchard, 1988). Si se pierde contra un rival más fuerte, los valores aprendidos deben
poder anularla: el empuje es menor que el tope de los pesos (``ValorActos.TOPE``) y el miedo ya resta 2 ·
``neuroticismo`` · ``d`` al mismo acto.

Rasgo del arquetipo que lo modula: el neuroticismo (el peso del peligro en el valor). La defensa innata, ninguno.
"""

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ida.core.memoria.valor_actos import PesosActos
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.mundo import Perfil
from ida.nucleo.vocabulario import Verbo
from ida.s2.reaccionar.valor_llevado import ValorLlevado
from ida.sistemas.valor_actos import ValoracionActos

SECCION_PELIGRO = "peligro"
SECCION_PELIGRO_VECES = "peligro_n"   # clave del legado con las veces en contacto
Previo = Tuple[float, Dict[str, Any], str, List[str]]   # vitalidad, acto -> [clase, agente] hacia la que iba, debajo, agentes cerca


class Peligro(Seccion):
    """La sección «peligro»: por clase, el daño esperado por contacto y las veces en contacto (heredables), y lo del latido
    anterior (de esta vida)."""

    def __init__(self) -> None:
        self.dano: Dict[str, float] = {}
        self.n: Dict[str, float] = {}
        self.previo: Optional[Previo] = None

    def contacto(self, clases: Sequence[str], dano: float) -> None:
        """Rescorla y Wagner con ganancia 1/n (encargo 70-C): reparte el error entre las clases en contacto."""
        if not clases:
            return
        error = dano - sum(self.dano.get(c, 0.0) for c in clases)
        a = {c: 1.0 / (self.n.get(c, 0.0) + 1.0) for c in clases}
        total = sum(a.values())
        for c in clases:
            self.dano[c] = min(1.0, max(0.0, self.dano.get(c, 0.0) + error * a[c] * a[c] / total))
            self.n[c] = self.n.get(c, 0.0) + 1.0

    def legado(self, ahora: int) -> Dict[str, Any]:
        return {SECCION_PELIGRO: dict(self.dano), SECCION_PELIGRO_VECES: dict(self.n)} if self.dano else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        if not self.activa:
            return 0
        dano = {str(k): float(v) for k, v in (legado.get(SECCION_PELIGRO) or {}).items()}
        if tasa < 1.0:
            k = math.ceil(max(0.0, tasa) * len(dano))
            dano = dict(sorted(dano.items(), key=lambda kv: (-kv[1], kv[0]))[:k])
        self.n.update({str(c): float(v) for c, v in (legado.get(SECCION_PELIGRO_VECES) or {}).items() if str(c) in dano})
        for c, d in dano.items():
            self.dano[c] = max(self.dano.get(c, 0.0), d)
        return len(dano)


def presentes(previo: Previo, acto: Optional[str], bajo_ahora: str = "") -> List[str]:
    """Lo que estuvo en contacto en el paso de ``acto`` (encargo 70-C): la cosa de la casilla contigua hacia la que dio el
    paso (recordada antes), la de debajo después del paso y los agentes cercanos de antes del paso."""
    _, hacia, _, cerca = previo
    destino = hacia.get(acto) if acto else None
    return sorted(({str(destino[0])} if destino else set()) | ({bajo_ahora} if bajo_ahora else set()) | set(cerca))


def empuje_defensa() -> float:
    """B (encargo 76): el empuje de la novedad máxima con la apertura de partida, igual para todos."""
    return ValorLlevado.CURIOSIDAD * Arquetipo().apertura


def defiende(acto: Dict[str, Any], dano: Dict[str, float]) -> bool:
    """B: si ``acto`` es tocar una cosa contigua que es un agente de una clase con daño aprendido."""
    hacia = acto.get("hacia")
    if not str(acto["clave"]).startswith("tocar:") or not hacia or not hacia[1]:
        return False
    return dano.get(str(hacia[0]), 0.0) > 0.0


class ValorPresente(ValoracionActos):
    fase_plasticidad = "general"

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
    def _agotada(ctx: Contexto, delta: Optional[Dict[str, Any]] = None) -> bool:
        """Encargo 70-B, a (el propio cuerpo): si tras el paso alguna necesidad del Perfil está agotada (déficit 1), la
        vitalidad que se pierde es del propio cuerpo y no se culpa a nada de fuera. No cuenta la que mide la vitalidad
        (al morir siempre está agotada). ``delta``: el efecto del último paso, si la Interocepcion es de antes."""
        valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
        for k, v in (delta or {}).items():
            if k in valores:
                valores[k] += float(v)
        return any(d is not None and d >= 1.0 for n in ctx.perfil.necesidades if "vitalidad" not in n.constantes
                   for d in [n.deficit(valores)])

    @staticmethod
    def _acto(accion: Any) -> Optional[str]:
        acto = (accion.carga.get("origen") or {}).get("acto") if accion is not None else None
        return str(acto) if acto else None

    def aprender(self, ctx: Contexto) -> None:
        """En cada latido, antes de valorar: aprende del paso anterior lo que hizo (o no) lo que estuvo en contacto;
        después guarda lo de este latido."""
        sec = self._peligro(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        vit = self._vitalidad(ctx)
        if sec is None or rep is None or vit is None:
            return
        dormido = ctx.soma.dormido
        if sec.previo is not None and not self._agotada(ctx):
            dano = max(0.0, (sec.previo[0] - vit) / 100.0)
            if not dormido or dano > 0.0:   # encargo 86 (arreglo 2): el daño al dormirse o dormida también se aprende
                acto = self._acto(ctx.onda.ei("Accion").get("Accion"))
                sec.contacto(presentes(sec.previo, acto, str(rep.carga.get("bajo") or "")), dano)
        if dormido and sec.previo is not None:
            # Dormida no se pisa lo que estaba en contacto antes de dormirse: solo se anota la vitalidad, para que cada
            # daño se cuente una vez y se atribuya a lo de antes.
            sec.previo = (vit, sec.previo[1], sec.previo[2], sec.previo[3])
            return
        hacia = {a["clave"]: a["hacia"] for a in rep.carga["actos"] if a.get("hacia")}
        sec.previo = (vit, hacia, str(rep.carga.get("bajo") or ""), list(rep.carga.get("cerca") or []))

    def aprender_ultimo(self, ctx: Contexto) -> None:
        """Morir: la vitalidad que quedaba, a lo que estuvo en contacto. La observación final ya no muestra lo de debajo."""
        sec = self._peligro(ctx)
        accion = ctx.onda.ef("Accion").get("Accion")
        if sec is None or sec.previo is None or ctx.soma.esta_vivo:
            return
        if not self._agotada(ctx, (accion.carga.get("delta") or {}) if accion is not None else None):
            sec.contacto(presentes(sec.previo, self._acto(accion)), sec.previo[0] / 100.0)
        sec.previo = None

    def valorar(self, ctx: Contexto, sec: PesosActos, actos: List[Dict[str, Any]], rasgos: List[str],
                contexto: List[str]) -> Dict[str, float]:
        presentes = [r for r in rasgos if not r.startswith("llevo:")]
        peligro = ctx.memoria.seccion(SECCION_PELIGRO) if ctx.memoria.tiene_seccion(SECCION_PELIGRO) else None
        dano: Dict[str, float] = getattr(peligro, "dano", {})
        miedo = 2.0 * float(ctx.arquetipo.neuroticismo)
        defensa = empuje_defensa() if "defensa" not in ctx.perfil.nucleo_sin and Verbo.ATACAR in ctx.verbos else 0.0
        return {a["clave"]: sec.q(a["clave"], presentes)
                - (0.0 if a["clave"].startswith("alejarse:") else miedo * dano.get(a.get("clase", ""), 0.0))
                + (defensa if defensa and defiende(a, dano) else 0.0)
                for a in actos}
