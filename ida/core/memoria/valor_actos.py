"""El valor de los actos (D23, núcleo v2): ``ValorActos`` (CORE.Memoria) aprende de las consecuencias el valor de cada
acto del ``Repertorio`` del cuerpo y es dueño de la sección «valor_actos» de la Memoria.

**Valor.** ``Q(acto, rasgos)`` es la suma de un peso por cada par (acto, rasgo) presente; los rasgos son los del
``Repertorio`` (constante, percibidos o recordados, contiguos, debajo y lo que se lleva), nunca posiciones.

**Señal.** r = impulso antes − impulso después − esfuerzo. El impulso es la suma, sin pesos, de ``Necesidad.deficit`` de
las necesidades del Perfil (con los valores de la ``Interocepcion``), más la vitalidad perdida (``1 − vitalidad/100``)
si ninguna necesidad del Perfil usa la vitalidad: así morir cuesta la vitalidad que quedaba. Nunca la recompensa de una
tarea. El esfuerzo (``ESFUERZO_MOVER`` = 0,01 por paso del mundo al moverse o tocar y ``ESFUERZO_OTRO`` = 0,005 en los
demás actos; los pasos son las primitivas que el cuerpo ejecutó, al menos 1) solo se cobra si ninguna necesidad del
Perfil usa ``energia`` o ``descanso``: no es energía, no se agota ni se recupera.

**Aprendizaje** (diferencias temporales con traza de elegibilidad, TD(λ)): error = r + ``GAMMA`` · máx Q(siguiente) −
Q(actual); la traza del par (acto, rasgo) de lo que se hizo se pone a 1 y todas decaen con ``GAMMA`` · ``LAMBDA``; paso
``ALFA`` dividido entre el número de rasgos; pesos entre −``TOPE`` y ``TOPE``. El error es la dopamina fásica: va a
``soma.error_prediccion`` (Schultz, Dayan y Montague, 1997). El último acto de la vida también se aprende, sin valor
siguiente, al morir o al terminar (``aprender_ultimo``). El sueño es un solo acto (encargo 70): el acto que llevó a dormir
se aprende al despertar, con todo lo que bajó el impulso mientras el Core seguía el ciclo de sueño (o al final de la vida,
si acaba dormida).

**Cansancio de lo inútil.** Un acto que deja igual la posición, los rasgos percibidos y lo que se lleva (la ``firma`` del
``Repertorio``) suma 1 a su cuenta; uno que cambia algo la pone a 0 (como el prototipo del encargo 68). Aliviar una
necesidad también es un efecto (encargo 70-C): si el impulso bajó, el acto no suma, salvo que sea de desplazarse
(``ACTOS_DE_DESPLAZARSE``), para que chocar contra una pared mientras la salud se regenera sola siga siendo inútil. El
esfuerzo no cuenta para esto. Las demás cuentas
se multiplican por ``OLVIDO_CANSANCIO``. Lo lee S2 (``ValorLlevado``): resta ``CANSANCIO`` por unidad y deja la novedad a
la mitad.

**Novedad.** Cuántas veces se ha hecho en esta vida cada acto con lo contiguo y lo que se lleva (el ``contexto`` del
``Repertorio``). Lo lee S2. No se hereda ni entra en el error.

**Herencia.** Los pesos pasan al linaje aunque no estén demostrados (D23, excepción a la barrera del legado, solo para
esta sección), con ``tasa_herencia`` (los de mayor valor absoluto). Con «valores» en ``Perfil.nucleo_sin`` no se
heredan; con «aprender», no cambian.

Rasgo del arquetipo que lo modula: ninguno (la apertura modula la novedad, en S2).
"""

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.mundo import Perfil
from ida.nucleo.pieza import Pieza

SECCION = "valor_actos"
ACTOS_DE_MOVERSE = ("recorrer", "ir", "alejarse", "tocar")   # los que cobran el esfuerzo de moverse o tocar
ACTOS_DE_DESPLAZARSE = ("recorrer", "ir", "alejarse")   # los que aliviar no salva del cansancio (encargo 70-C)


def tipo_de_acto(clave: str) -> str:
    """«ir:llave» → «ir»."""
    return clave.split(":", 1)[0]


def impulso(perfil: Perfil, valores: Dict[str, float]) -> float:
    """La suma sin pesos de los déficits de las necesidades del Perfil, más la vitalidad perdida si ninguna la usa."""
    total = sum(d for n in perfil.necesidades for d in [n.deficit(valores)] if d is not None)
    if not any("vitalidad" in n.constantes for n in perfil.necesidades):
        total += max(0.0, min(1.0, 1.0 - float(valores.get("vitalidad", 100.0)) / 100.0))
    return float(total)


def con_esfuerzo(perfil: Perfil) -> bool:
    """El coste de esfuerzo solo se cobra si ninguna necesidad del Perfil usa ``energia`` o ``descanso``."""
    return not any(c in ("energia", "descanso") for n in perfil.necesidades for c in n.constantes)


class PesosActos(Seccion):
    """La sección «valor_actos»: los pesos (heredables) y lo de esta vida (traza, cansancio, novedad, el latido previo)."""

    def __init__(self, hereda: bool = True) -> None:
        self.pesos: Dict[str, float] = {}             # «acto|rasgo» -> peso
        self.hereda = hereda
        self.traza: Dict[str, float] = {}
        self.cansancio: Dict[str, float] = {}         # acto -> cuenta de lo inútil
        self.veces: Dict[Tuple[str, Tuple[str, ...]], int] = {}   # (acto, contexto) -> veces en esta vida
        self.previo: Optional[Tuple[List[str], float, Any]] = None   # (rasgos, impulso, firma) del latido anterior
        # El acto que llevó al sueño, con lo de cuando se eligió (acto, rasgos, impulso, pasos): se aprende al despertar
        self.dormido_desde: Optional[Tuple[str, List[str], float, int]] = None

    @staticmethod
    def par(acto: str, rasgo: str) -> str:
        return f"{acto}|{rasgo}"

    def peso(self, acto: str, rasgo: str) -> float:
        return self.pesos.get(self.par(acto, rasgo), 0.0)

    def q(self, acto: str, rasgos: Sequence[str]) -> float:
        return sum(self.pesos.get(self.par(acto, r), 0.0) for r in rasgos)

    def novedad(self, acto: str, contexto: Sequence[str]) -> int:
        """Cuántas veces se ha hecho ``acto`` en esta vida con ese contexto (lo contiguo y lo que se lleva)."""
        return self.veces.get((acto, tuple(contexto)), 0)

    def contar(self, acto: str, contexto: Sequence[str]) -> None:
        self.veces[(acto, tuple(contexto))] = self.novedad(acto, contexto) + 1

    def legado(self, ahora: int) -> Dict[str, Any]:
        return {SECCION: dict(self.pesos)} if self.pesos else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        if not self.activa or not self.hereda:
            return 0
        pesos = {str(k): float(v) for k, v in (legado.get(SECCION) or {}).items()}
        if tasa < 1.0:
            k = math.ceil(max(0.0, tasa) * len(pesos))
            pesos = dict(sorted(pesos.items(), key=lambda kv: (-abs(kv[1]), kv[0]))[:k])
        self.pesos.update(pesos)
        return len(pesos)


def contexto(rasgos: Sequence[str]) -> Tuple[str, ...]:
    """Con qué se cuenta la novedad de un acto: lo contiguo y lo que se lleva."""
    return tuple(r for r in rasgos if r.startswith(("junto:", "llevo:")))


class ValorActos(Componente):
    ALFA = 0.15
    GAMMA = 0.97
    LAMBDA = 0.8
    TOPE = 2.0
    TRAZA_MINIMA = 0.01
    ESFUERZO_MOVER = 0.01
    ESFUERZO_OTRO = 0.005
    OLVIDO_CANSANCIO = 0.9

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        return SECCION, PesosActos(hereda="valores" not in perfil.nucleo_sin)

    def _seccion(self, ctx: Contexto) -> Optional[PesosActos]:
        if not ctx.memoria.tiene_seccion(SECCION):
            return None
        return ctx.memoria.seccion_propia(SECCION, self.__class__.__name__)   # type: ignore[return-value]

    @staticmethod
    def _valores(ctx: Contexto) -> Dict[str, float]:
        return {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}

    def esfuerzo(self, perfil: Perfil, acto: str, pasos: int) -> float:
        if not con_esfuerzo(perfil):
            return 0.0
        coste = self.ESFUERZO_MOVER if tipo_de_acto(acto) in ACTOS_DE_MOVERSE else self.ESFUERZO_OTRO
        return coste * max(1, pasos)

    @staticmethod
    def _acto(accion: Optional[Pieza]) -> Optional[str]:
        if accion is None:
            return None
        acto = (accion.carga.get("origen") or {}).get("acto")
        return str(acto) if acto else None

    @staticmethod
    def _pasos(accion: Pieza) -> int:
        return len(accion.carga.get("primitivas") or [])

    def _td(self, ctx: Contexto, sec: PesosActos, acto: str, rasgos: List[str], r: float, siguiente: float) -> float:
        q = sec.q(acto, rasgos)
        for x in rasgos:
            sec.traza[sec.par(acto, x)] = 1.0
        error = r + self.GAMMA * siguiente - q
        ctx.soma.error_prediccion(error)   # la dopamina fásica
        if "aprender" not in ctx.perfil.nucleo_sin:
            k = self.ALFA * error / max(1, len(rasgos))
            for par in list(sec.traza):
                sec.pesos[par] = max(-self.TOPE, min(self.TOPE, sec.pesos.get(par, 0.0) + k * sec.traza[par]))
                sec.traza[par] *= self.GAMMA * self.LAMBDA
                if sec.traza[par] < self.TRAZA_MINIMA:
                    del sec.traza[par]
        ctx.onda.notas["error_v2"] = round(error, 4)
        return error

    def aprender(self, ctx: Contexto) -> None:
        """En cada latido, antes de que S1 y S2 valoren: aprende del acto del latido anterior con lo que ha llegado."""
        sec = self._seccion(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if sec is None or rep is None:
            return
        rasgos = list(rep.carga["rasgos"])
        ahora = impulso(ctx.perfil, self._valores(ctx))
        previa = ctx.onda.ei("Accion").get("Accion")
        acto = self._acto(previa)
        if ctx.soma.dormido or sec.dormido_desde is not None:
            if self._sueño(ctx, sec, previa, acto, rasgos, ahora, rep.carga["actos"]):
                sec.previo = (rasgos, ahora, rep.carga["firma"])
                return
        if sec.previo is not None and previa is not None and acto is not None:
            rasgos_antes, impulso_antes, firma_antes = sec.previo
            sec.contar(acto, contexto(rasgos_antes))
            alivia = impulso_antes - ahora > 1e-9 and tipo_de_acto(acto) not in ACTOS_DE_DESPLAZARSE
            sin_efecto = firma_antes == rep.carga["firma"] and not alivia
            sec.cansancio[acto] = sec.cansancio.get(acto, 0.0) + 1.0 if sin_efecto else 0.0
            for otro in list(sec.cansancio):
                if otro != acto:
                    sec.cansancio[otro] *= self.OLVIDO_CANSANCIO
            r = impulso_antes - ahora - self.esfuerzo(ctx.perfil, acto, self._pasos(previa))
            siguiente = max((sec.q(a["clave"], rasgos) for a in rep.carga["actos"]), default=0.0)
            self._td(ctx, sec, acto, rasgos_antes, r, siguiente)
        sec.previo = (rasgos, ahora, rep.carga["firma"])

    def _sueño(self, ctx: Contexto, sec: PesosActos, previa: Optional[Pieza], acto: Optional[str], rasgos: List[str],
               ahora: float, actos: List[Dict[str, Any]]) -> bool:
        """Encargo 70: el sueño es un solo acto. El que llevó a dormir (el primer latido dormido tras un acto del
        repertorio) se aparta y no se aprende mientras el Core sigue el ciclo de sueño; al despertar se aprende con todo
        lo que bajó el impulso durante el sueño. Devuelve si este latido ya está aprendido."""
        if ctx.soma.dormido:
            if sec.dormido_desde is None and sec.previo is not None and previa is not None and acto is not None:
                sec.dormido_desde = (acto, sec.previo[0], sec.previo[1], self._pasos(previa))
            return sec.dormido_desde is not None
        if sec.dormido_desde is None or acto is not None:   # despierto y ya con un acto propio: nada pendiente
            sec.dormido_desde = None
            return False
        acto_s, rasgos_s, impulso_s, pasos_s = sec.dormido_desde
        sec.dormido_desde = None
        r = impulso_s - ahora - self.esfuerzo(ctx.perfil, acto_s, pasos_s)
        siguiente = max((sec.q(a["clave"], rasgos) for a in actos), default=0.0)
        self._td(ctx, sec, acto_s, rasgos_s, r, siguiente)
        return True

    def aprender_ultimo(self, ctx: Contexto) -> None:
        """El último acto de la vida, sin valor siguiente: el impulso después es el de la ``Interocepcion`` del último
        latido con el efecto de su acción (``delta``); si el cuerpo murió, sin vitalidad."""
        sec = self._seccion(ctx)
        accion = ctx.onda.ef("Accion").get("Accion")
        acto = self._acto(accion)
        if sec is not None and sec.dormido_desde is not None and accion is not None and acto is None:
            acto, rasgos_s, impulso_s, _ = sec.dormido_desde   # la vida acaba dormida: se aprende el acto que llevó al sueño
            sec.previo, sec.dormido_desde = (rasgos_s, impulso_s, None), None
        if sec is None or sec.previo is None or accion is None or acto is None:
            return
        rasgos_antes, impulso_antes, _ = sec.previo
        valores = self._valores(ctx)
        for k, v in (accion.carga.get("delta") or {}).items():
            if k in valores:
                valores[k] = valores[k] + float(v)
        if not ctx.soma.esta_vivo:
            valores["vitalidad"] = 0.0
        r = impulso_antes - impulso(ctx.perfil, valores) - self.esfuerzo(ctx.perfil, acto, self._pasos(accion))
        self._td(ctx, sec, acto, rasgos_antes, r, 0.0)
        sec.previo = None
