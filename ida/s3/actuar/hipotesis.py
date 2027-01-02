"""Hipotesis (D25, encargo 90; S3 · Actuar): cuando no hay nada sabido que hacer, S3 prueba una cadena de actos.

Solo se monta con ``Perfil.probar_hipotesis``. Corre la última: cuando S1, S2 y las estrategias de S3 ya han propuesto.

**Cuándo decide.** Despierto, sin el sueño ineludible del Core y sin candidatos **sabidos**. Explorar, estudiar y seguir en
movimiento (``NO_SABEN``) no lo son: se hacen cuando no se sabe qué hacer. Buscar lo que falta, sí.

**Qué decide.** Uno de los actos del ``Repertorio`` del cuerpo, al azar con probabilidad proporcional a
``exp(valor / TEMPERATURA)`` (la del Tribunal v2). El valor es la suma de las tres valoraciones de D23 (``ValorPresente``,
``ValorLlevado`` con la novedad y el cansancio, y ``ValorPlan``) con los pesos que aprende ``ValorActos``. Es la hipótesis:
«este acto es parte de una cadena que lleva a algo bueno».

**No soltar.** Si algún acto tiene valor aprendido positivo, la cadena queda activa y S3 sigue decidiendo aunque otros
propongan. Progresar es que suba el mejor valor. Se agota con las constantes de las estrategias (``gracia_estrategia``,
``SUBIDA_AGOTAMIENTO``, ``BAJADA_AGOTAMIENTO`` y ``enfriamiento_estrategia``). La cortan (``_corta``): el sueño ineludible, la
seguridad, lo que no viene de una estrategia, una acción de S1 hacia una clase que cree nutritiva y una estrategia de S2 o S3
que sirve a una necesidad con déficit de ``URGENTE`` o más.

**El sueño (D26).** No elige dormir mientras un susto reciente quite el sueño (``Susto.quita_el_sueño``; encargo 99).

**Metas.** Con metas conocidas pendientes (sección «requisitos»), S3 ya tiene un plan: solo prueba si nadie propone nada, y
no retiene cadenas.

**El plan (D29).** Con ``Perfil.proactiva_s3``, ``ValorPlan`` suma el valor del plan de ``Prevision`` a su primer acto, como
un valor más. Si ese acto sale elegido, se dirige a la cosa del plan y no a la que sorteó el cuerpo.

**La voz del plan (D29, encargo 106).** Con un plan para una necesidad (no un experimento), no la callan los candidatos que
solo están probando (``_solo_prueba``): los que lleven la marca ``prueba`` en su origen. Son el primer contacto de S1 con una
clase que no sabe si alimenta y las pruebas sin plan de ``PerseguirMetas``. Lo demás la calla o la corta como siempre.

**Cómo manda.** No toca el Tribunal: inhibe a los demás candidatos (arousal y confianza a 0, como puede hacer un Componente
``Accion`` con las piezas de su tipo) y propone el suyo. El Tribunal arbitra como siempre. Es control de arriba abajo: la
corteza prefrontal mantiene una meta inhibiendo las respuestas que compiten (Miller y Cohen, 2001).

Rasgo del arquetipo que lo modula: la apertura (la novedad, en ``ValorLlevado``).
"""

import math
from typing import Any, Dict, List, Optional, Sequence, Set

from ida.core.memoria.pistas import CONFIANZA_SACIA
from ida.core.memoria.valor_actos import SECCION, PesosActos
from ida.nucleo import estrategia as est
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.susto import susto_de
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.sistemas.valor_actos import ValoracionActos

NO_SABEN = ("explorar", "estudiar", "seguir_en_movimiento")   # estrategias de cuando no se sabe qué hacer
SECCION_METAS = "requisitos"
SEGURIDAD = "seguridad"


def _estrategia(c: Pieza) -> str:
    """El nombre de la estrategia que propone ``c`` («S2:explorar:exploracion» → «explorar»), o "" si no es de ninguna."""
    partes = str((c.carga.get("origen") or {}).get("estrategia", "")).split(":")
    return partes[1] if len(partes) > 1 else partes[0]


class Hipotesis(Componente):
    tipo = "Accion"
    TEMPERATURA = 0.03      # la de TribunalV2
    URGENTE = 0.35          # déficit desde el que una necesidad interrumpe: el que ya usa ``RecordarComida``
    PROGRESO_MINIMO = 1e-3  # lo que tiene que subir el mejor valor para contar como progreso
    AROUSAL = 0.5           # la hipótesis no es urgente; su confianza es 1

    def __init__(self, valoradores: Sequence[ValoracionActos]) -> None:
        super().__init__()
        self.valoradores = tuple(valoradores)   # los de S1, S2 y S3 (D23), sin montar: aquí solo valoran
        # La cadena en curso (de esta vida)
        self.activa_desde: Optional[int] = None
        self.mejor = 0.0
        self.agotamiento = 0.0
        self.enfria_hasta = -1

    # --- la cadena -------------------------------------------------------------------------------------------------------
    def _soltar(self) -> None:
        self.activa_desde = None

    def _avanzar(self, ctx: Contexto, mejor: float) -> None:
        """Progreso y agotamiento de la cadena activa, con las constantes de las estrategias."""
        if self.activa_desde is None:
            return
        en_gracia = ctx.latido - self.activa_desde < ctx.perfil.gracia_estrategia
        if mejor > self.mejor + self.PROGRESO_MINIMO:
            self.mejor = mejor
            self.agotamiento = acotar(self.agotamiento - est.BAJADA_AGOTAMIENTO)
        elif not en_gracia:
            self.agotamiento = acotar(self.agotamiento + est.SUBIDA_AGOTAMIENTO)
        if mejor <= 0.0 or (self.agotamiento >= 1.0 and not en_gracia):
            self._soltar()
            self.enfria_hasta = ctx.latido + ctx.perfil.enfriamiento_estrategia

    def _empezar(self, ctx: Contexto, mejor: float) -> None:
        if self.activa_desde is None and mejor > 0.0 and ctx.latido >= self.enfria_hasta:
            self.activa_desde, self.mejor, self.agotamiento = ctx.latido, mejor, 0.0

    def _urgentes(self, ctx: Contexto) -> Set[str]:
        valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
        return {n.nombre for n in ctx.perfil.necesidades if (n.deficit(valores) or 0.0) >= self.URGENTE}

    @staticmethod
    def _corta(ctx: Contexto, c: Pieza, urgentes: Set[str]) -> bool:
        """Si el candidato sabido ``c`` interrumpe la cadena."""
        impulso = str((c.carga.get("origen") or {}).get("impulso", ""))
        if impulso == SEGURIDAD or not _estrategia(c):
            return True
        if c.sistema == "S1":   # lo que S1 prueba sin saber si alimenta no interrumpe (decidido por el autor, 30/12/2026)
            return Hipotesis._cree_que_alimenta(ctx, c)
        return impulso in urgentes

    @staticmethod
    def _cree_que_alimenta(ctx: Contexto, c: Pieza) -> bool:
        p = ctx.memoria.saber.get((c.carga.get("clase", ""), Relacion.NUTRITIVO))
        return p is not None and p.confianza_en(ctx.latido) >= CONFIANZA_SACIA

    @staticmethod
    def _plan_de_necesidad(ctx: Contexto) -> bool:
        plan = ctx.onda.ef("Plan").get("plan")
        return plan is not None and bool(plan.carga["necesidad"])

    @staticmethod
    def _solo_prueba(ctx: Contexto, c: Pieza) -> bool:
        """Si ``c`` solo está probando, sin saber si sirve: no calla a un plan. Nunca lo de seguridad."""
        origen = c.carga.get("origen") or {}
        if not origen.get("prueba") or origen.get("impulso") == SEGURIDAD:
            return False
        return c.sistema != "S1" or not Hipotesis._cree_que_alimenta(ctx, c)

    @staticmethod
    def _metas_pendientes(ctx: Contexto) -> bool:
        if not ctx.memoria.tiene_seccion(SECCION_METAS):
            return False
        metas: Dict[Any, Any] = getattr(ctx.memoria.seccion(SECCION_METAS), "metas", {})
        return any(not m.conseguida for m in metas.values())

    def _decide(self, ctx: Contexto, candidatos: List[Pieza], mejor: float) -> bool:
        """Si en este latido decide S3. Actualiza la cadena."""
        if self._metas_pendientes(ctx):
            self._soltar()
            return not candidatos
        self._avanzar(ctx, mejor)
        sabidos = [c for c in candidatos if _estrategia(c) not in NO_SABEN]
        if sabidos and self._plan_de_necesidad(ctx):
            sabidos = [c for c in sabidos if not self._solo_prueba(ctx, c)]
        if self.activa_desde is not None and sabidos:
            urgentes = self._urgentes(ctx)
            if any(self._corta(ctx, c, urgentes) for c in sabidos):
                self._soltar()
                return False
            return True
        if sabidos:
            return False
        self._empezar(ctx, mejor)
        return True

    # --- el acto ---------------------------------------------------------------------------------------------------------
    def _elegir(self, ctx: Contexto, sec: PesosActos, rep: Pieza) -> Dict[str, Any]:
        actos, rasgos = list(rep.carga["actos"]), list(rep.carga["rasgos"])
        susto = susto_de(ctx.memoria)
        if susto is not None and susto.quita_el_sueño(ctx.latido, ctx.soma.vitalidad):   # D26 (arreglo del encargo 96)
            actos = [a for a in actos if a["verbo"] != Verbo.DORMIR] or actos
        cx = list(rep.carga.get("contexto", []))
        valores = [v.valorar(ctx, sec, actos, rasgos, cx) for v in self.valoradores]
        sumas = [sum(v[a["clave"]] for v in valores) for a in actos]
        tope = max(sumas)
        pesos = [math.exp((s - tope) / self.TEMPERATURA) for s in sumas]
        umbral, acumulado = ctx.azar.uniforme(0.0, sum(pesos)), 0.0
        for a, w in zip(actos, pesos, strict=True):
            acumulado += w
            if umbral < acumulado:
                return dict(a)
        return dict(actos[-1])

    def reactiva(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if rep is None or not rep.carga["actos"] or not ctx.con_experiencia or ctx.soma.dormido or not ctx.memoria.tiene_seccion(SECCION):
            return
        if Verbo.DORMIR in ctx.verbos and ctx.perfil.duerme and ctx.sueño_ineludible:
            self._soltar()
            return
        sec: PesosActos = ctx.memoria.seccion(SECCION)   # type: ignore[assignment]
        candidatos = list(ctx.onda.acc("Accion").values())
        mejor = max(sec.q(a["clave"], rep.carga["rasgos"]) for a in rep.carga["actos"])
        if not self._decide(ctx, candidatos, mejor):
            return
        a = self._elegir(ctx, sec, rep)
        plan = ctx.onda.ef("Plan").get("plan")   # D29: si sale el acto del plan, va a la cosa del plan
        if plan is not None and plan.carga["acto"] == a["clave"] and plan.carga["objetivo"]:
            a["objetivo"] = plan.carga["objetivo"]
        for c in candidatos:
            self.modificar(ctx, c, arousal=0.0, confianza=0.0)
        self.proponer(ctx, a["verbo"], a["objetivo"], self.AROUSAL, 1.0, "hipotesis", clase=a.get("clase", ""),
                      origen={"acto": a["clave"]}, **(a.get("datos") or {}))
        ctx.onda.notas["hipotesis"] = {"acto": a["clave"], "cadena": self.activa_desde is not None, "inhibe": len(candidatos)}
