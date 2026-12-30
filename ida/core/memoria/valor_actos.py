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
siguiente, al morir o al terminar (``aprender_ultimo``). El sueño es un solo acto (encargo 70, arreglado en el 82): el
acto que llevó a dormir cuenta para la novedad una vez al empezar y se aprende siempre al despertar —también si despierta
y actúa en el mismo latido—, con todo lo que bajó el impulso mientras el Core seguía el ciclo de sueño (o al final de la
vida, si acaba dormida).

**Cansancio de lo inútil.** Un acto que deja igual la posición, los rasgos percibidos y lo que se lleva (la ``firma`` del
``Repertorio``) suma 1 a su cuenta; uno que cambia algo la pone a 0 (como el prototipo del encargo 68). Aliviar una
necesidad también es un efecto (encargo 70-C): si el impulso bajó, el acto no suma, salvo que sea de desplazarse
(``ACTOS_DE_DESPLAZARSE``), para que chocar contra una pared mientras la salud se regenera sola siga siendo inútil. El
esfuerzo no cuenta para esto. Las demás cuentas
se multiplican por ``OLVIDO_CANSANCIO``. Lo lee S2 (``ValorLlevado``): resta ``CANSANCIO`` por unidad y deja la novedad a
la mitad.

**Trazas cortadas (W, encargo 76; Watkins, 1989).** Si el acto elegido no era el de mayor Q entre los que se ofrecían
al elegirlo (con los rasgos y los pesos de ese momento), la traza anterior se borra antes de añadir la suya: lo que se
hizo por curiosidad no se carga a la cadena de actos que llevó hasta ahí. Vale también para el acto que llevó al sueño
(se juzga al dormirse y se corta al despertar) y para el último de la vida. Se juzga siempre con los pesos de cuando
se eligió: si en el mismo latido se cierra un sueño, antes de cerrarlo (encargo 86, arreglo 4). Se apaga con «trazas» o con «aprender» en
``Perfil.nucleo_sin``.

**Novedad.** Cuántas veces se ha hecho cada acto con lo contiguo y lo que se lleva (el ``contexto`` del ``Repertorio``).
Lo lee S2. No entra en el error. Referente: la habituación dentro de la vida (lo repetido deja de atraer; Thompson y
Spencer, 1966).

**Familiaridad heredada (F, encargo 76).** Las ``veces`` pasan en el legado (``SECCION_VECES``) y el hijo las suma a las
suyas: lo que el linaje ya ha hecho mucho no le parece nuevo. Con ``tasa_herencia`` menor que 1 pasan las de más veces.
Sigue a los pesos: con «valores» en ``Perfil.nucleo_sin`` tampoco se heredan. Se apaga con «familiaridad» o con
«aprender». Debilidad conocida: los recuentos se suman sin límite entre generaciones, así que la curiosidad por lo
conocido no se recupera aunque el mundo cambie; no se corrige ahora. Un legado sin ``SECCION_VECES`` (anterior al
encargo 76) se hereda igual, sin veces. Referente: es una aproximación técnica a la transmisión social de lo que el grupo
ya ha explorado (Galef y Laland, 2005, BioScience 55(6), 489–499), no una habituación heredada.

**Herencia.** Los pesos pasan al linaje aunque no estén demostrados (D23, excepción a la barrera del legado, solo para
esta sección), con ``tasa_herencia`` (los de mayor valor absoluto). Con «valores» en ``Perfil.nucleo_sin`` no se
heredan; con «aprender», no cambian, y se apagan también F y W, que son experiencia. «aprender» no apaga el aprendizaje
del peligro de S1, que tiene su propia ablación, «peligro», ni la defensa innata de S1 (B), que no se aprende.

**En el núcleo actual (D25, encargo 90).** Con ``Perfil.probar_hipotesis`` aprende igual, pero la mayoría de los actos los
deciden estrategias, no el ``Repertorio``: la acción ejecutada se traduce al acto que la describe (``acto_equivalente``)
entre los que el cuerpo ofrecía al actuar (``marcar_elegibilidad``). Dormido no hay acto: el sueño es uno solo. El error no
va a la dopamina, que en ese núcleo ya mueve ``Organismo._aprender``: no se cuenta dos veces.

Rasgo del arquetipo que lo modula: ninguno (la apertura modula la novedad, en S2).
"""

import math
from typing import Any, Dict, List, Optional, Sequence, Tuple

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.secciones import Seccion
from ida.nucleo.mundo import Perfil
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo

SECCION = "valor_actos"
SECCION_VECES = "valor_actos_veces"   # clave del legado con las veces (F, encargo 76)
# «mover» es del repertorio general (encargo 80); las claves de la cuadrícula no empiezan así
ACTOS_DE_MOVERSE = ("recorrer", "ir", "alejarse", "tocar", "mover")   # los que cobran el esfuerzo de moverse o tocar
ACTOS_DE_DESPLAZARSE = ("recorrer", "ir", "alejarse", "mover")   # los que aliviar no salva del cansancio (encargo 70-C)

ESTRATEGIAS_DE_HUIDA = ("huir", "quieto_o_huir")   # D25: las de S1 que se mueven para alejarse


def tipo_de_acto(clave: str) -> str:
    """«ir:llave» → «ir»."""
    return clave.split(":", 1)[0]


def acto_equivalente(accion: Pieza, actos: Sequence[Dict[str, Any]]) -> Optional[str]:
    """D25: la clave del acto del ``Repertorio`` que describe lo que hizo una estrategia, o None si ninguno lo describe.
    Moverse es alejarse si la estrategia huye; si no, ir hacia la clase a la que se movía y, sin ella, recorrer. Lo demás, el
    mismo verbo sobre el mismo objetivo o la misma clase; dormir y esperar no tienen objetivo."""
    c = accion.carga
    verbo, objetivo, clase = c["verbo"], c.get("objetivo", ""), c.get("clase", "")
    claves = [str(a["clave"]) for a in actos]
    if verbo == Verbo.MOVER:
        partes = str((c.get("origen") or {}).get("estrategia", "")).split(":")
        if len(partes) > 1 and partes[1] in ESTRATEGIAS_DE_HUIDA:
            huida = next((k for k in claves if tipo_de_acto(k) == "alejarse"), None)
            if huida is not None:
                return huida
        for k in (f"ir:{clase}", "recorrer"):
            if k in claves:
                return k
    if verbo in (Verbo.DORMIR, Verbo.ESPERAR):
        return next((str(a["clave"]) for a in actos if a["verbo"] == verbo), None)
    return next((str(a["clave"]) for a in actos if a["verbo"] == verbo
                 and (a["objetivo"] == objetivo or (clase and a.get("clase") == clase))), None)


def impulso(perfil: Perfil, valores: Dict[str, float]) -> float:
    """La suma sin pesos de los déficits de las necesidades del Perfil, más la vitalidad perdida si ninguna la usa."""
    total = sum(d for n in perfil.necesidades for d in [n.deficit(valores)] if d is not None)
    if not any("vitalidad" in n.constantes for n in perfil.necesidades):
        total += max(0.0, min(1.0, 1.0 - float(valores.get("vitalidad", 100.0)) / 100.0))
    return float(total)


def con_familiaridad(perfil: Perfil) -> bool:
    """F (encargo 76): si las veces pasan al linaje. La apagan «familiaridad» y «aprender»."""
    return not {"familiaridad", "aprender"} & set(perfil.nucleo_sin)


def con_trazas_cortadas(perfil: Perfil) -> bool:
    """W (encargo 76): si se corta la traza tras un acto que no era el de mayor Q. La apagan «trazas» y «aprender»."""
    return not {"trazas", "aprender"} & set(perfil.nucleo_sin)


def con_esfuerzo(perfil: Perfil) -> bool:
    """El coste de esfuerzo solo se cobra si ninguna necesidad del Perfil usa ``energia`` o ``descanso``."""
    return not any(c in ("energia", "descanso") for n in perfil.necesidades for c in n.constantes)


class PesosActos(Seccion):
    """La sección «valor_actos»: los pesos (heredables) y lo de esta vida (traza, cansancio, novedad, el latido previo)."""

    def __init__(self, hereda: bool = True, familiaridad: bool = False) -> None:
        self.pesos: Dict[str, float] = {}             # «acto|rasgo» -> peso
        self.hereda = hereda
        self.familiaridad = familiaridad              # F: las veces pasan al linaje (encargo 76)
        self.traza: Dict[str, float] = {}
        self.cansancio: Dict[str, float] = {}         # acto -> cuenta de lo inútil
        self.veces: Dict[Tuple[str, Tuple[str, ...]], int] = {}   # (acto, contexto) -> veces en esta vida
        self.previo: Optional[Tuple[List[str], float, Any]] = None   # (rasgos, impulso, firma) del latido anterior
        # El acto que llevó al sueño, con lo de cuando se eligió (acto, rasgos, impulso, pasos, firma): se aprende al despertar
        self.dormido_desde: Optional[Tuple[str, List[str], float, int, Any]] = None
        # W (encargo 76): los actos que se ofrecían en el latido anterior (para saber si el elegido era el de mayor Q) y
        # si el acto que llevó al sueño no lo era
        self.actos_previos: Optional[List[str]] = None
        self.cortar_al_despertar = False
        self.ofrecidos: List[Dict[str, Any]] = []     # D25: los actos que el cuerpo ofrecía al actuar (vacío, dormido)

    @staticmethod
    def par(acto: str, rasgo: str) -> str:
        return f"{acto}|{rasgo}"

    def peso(self, acto: str, rasgo: str) -> float:
        return self.pesos.get(self.par(acto, rasgo), 0.0)

    def q(self, acto: str, rasgos: Sequence[str]) -> float:
        return sum(self.pesos.get(self.par(acto, r), 0.0) for r in rasgos)

    def mayor_q(self, acto: str, rasgos: Sequence[str], actos: Sequence[str]) -> bool:
        """W: si ``acto`` alcanza (salvo error numérico) el mayor Q entre ``actos``. Sin actos, sí."""
        if not actos:
            return True
        return self.q(acto, rasgos) >= max(self.q(a, rasgos) for a in actos) - 1e-12

    def novedad(self, acto: str, contexto: Sequence[str]) -> int:
        """Cuántas veces se ha hecho ``acto`` con ese contexto (lo contiguo y lo que se lleva): en esta vida y, con F, las
        que heredó del linaje."""
        return self.veces.get((acto, tuple(contexto)), 0)

    def contar(self, acto: str, contexto: Sequence[str]) -> None:
        self.veces[(acto, tuple(contexto))] = self.novedad(acto, contexto) + 1

    def legado(self, ahora: int) -> Dict[str, Any]:
        salida: Dict[str, Any] = {SECCION: dict(self.pesos)} if self.pesos else {}
        if self.familiaridad and self.veces:
            salida[SECCION_VECES] = [[acto, list(ctx), int(n)] for (acto, ctx), n in sorted(self.veces.items()) if int(n) > 0]
        return salida

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        if not self.activa or not self.hereda:
            return 0
        pesos = {str(k): float(v) for k, v in (legado.get(SECCION) or {}).items()}
        if tasa < 1.0:
            k = math.ceil(max(0.0, tasa) * len(pesos))
            pesos = dict(sorted(pesos.items(), key=lambda kv: (-abs(kv[1]), kv[0]))[:k])
        self.pesos.update(pesos)
        if self.familiaridad:
            self._heredar_veces(legado.get(SECCION_VECES) or [], tasa)
        return len(pesos)

    def _heredar_veces(self, brutos: Sequence[Any], tasa: float) -> None:
        """F: suma a las suyas las veces del linaje; con ``tasa`` menor que 1, las de más veces."""
        entradas = [((str(e[0]), tuple(str(x) for x in e[1])), int(e[2])) for e in brutos if int(e[2]) > 0]
        if tasa < 1.0 and entradas:
            k = math.ceil(max(0.0, tasa) * len(entradas))
            entradas = sorted(entradas, key=lambda kv: (-kv[1], kv[0]))[:k]
        for clave, cuenta in entradas:
            self.veces[clave] = self.veces.get(clave, 0) + cuenta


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
        return SECCION, PesosActos(hereda="valores" not in perfil.nucleo_sin, familiaridad=con_familiaridad(perfil))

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

    def _hecho(self, ctx: Contexto, sec: PesosActos, accion: Optional[Pieza]) -> Optional[str]:
        """El acto del que se aprende: el que eligió el ``Repertorio``; en el núcleo actual (D25), si lo decidió una
        estrategia, el que la describe."""
        acto = self._acto(accion)
        if acto is None and accion is not None and ctx.perfil.nucleo == "actual":
            return acto_equivalente(accion, sec.ofrecidos)
        return acto

    def marcar_elegibilidad(self, ctx: Contexto) -> None:
        """D25: justo antes de actuar, los actos que ofrece el cuerpo, para saber después cuál describe lo hecho."""
        if ctx.perfil.nucleo != "actual":
            return
        sec = self._seccion(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if sec is not None:
            sec.ofrecidos = list(rep.carga["actos"]) if rep is not None and not ctx.soma.dormido else []

    @staticmethod
    def _pasos(accion: Pieza) -> int:
        return len(accion.carga.get("primitivas") or [])

    @staticmethod
    def _fuera_de_politica(ctx: Contexto, sec: PesosActos, acto: str, rasgos: List[str]) -> bool:
        """W: si hay que cortar la traza antes de aprender ``acto``: no era el de mayor Q entre los que se ofrecían al
        elegirlo (los pesos no cambian entre la elección y el aprendizaje)."""
        return con_trazas_cortadas(ctx.perfil) and not sec.mayor_q(acto, rasgos, sec.actos_previos or [])

    def _td(self, ctx: Contexto, sec: PesosActos, acto: str, rasgos: List[str], r: float, siguiente: float,
            cortar: bool = False) -> float:
        if cortar:
            sec.traza.clear()   # W: la traza anterior no se carga con lo hecho fuera de política
        q = sec.q(acto, rasgos)
        for x in rasgos:
            sec.traza[sec.par(acto, x)] = 1.0
        error = r + self.GAMMA * siguiente - q
        if ctx.perfil.nucleo == "v2":   # en el actual la dopamina ya la mueve el Core (D25): no se cuenta dos veces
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

    def _cansancio(self, sec: PesosActos, acto: str, impulso_antes: float, impulso_despues: float,
                   firma_antes: Any, firma_despues: Any) -> None:
        alivia = impulso_antes - impulso_despues > 1e-9 and tipo_de_acto(acto) not in ACTOS_DE_DESPLAZARSE
        sin_efecto = firma_antes == firma_despues and not alivia
        sec.cansancio[acto] = sec.cansancio.get(acto, 0.0) + 1.0 if sin_efecto else 0.0
        for otro in list(sec.cansancio):
            if otro != acto:
                sec.cansancio[otro] *= self.OLVIDO_CANSANCIO

    def _cerrar_sueño(self, ctx: Contexto, sec: PesosActos, rasgos_fin: List[str], impulso_fin: float,
                      firma_fin: Any, actos_fin: Sequence[str]) -> None:
        if sec.dormido_desde is None:
            return
        acto_s, rasgos_s, impulso_s, pasos_s, _ = sec.dormido_desde
        sec.dormido_desde = None
        cortar, sec.cortar_al_despertar = sec.cortar_al_despertar, False
        r = impulso_s - impulso_fin - self.esfuerzo(ctx.perfil, acto_s, pasos_s)
        siguiente = max((sec.q(a, rasgos_fin) for a in actos_fin), default=0.0)
        self._td(ctx, sec, acto_s, rasgos_s, r, siguiente, cortar)

    def aprender(self, ctx: Contexto) -> None:
        """En cada latido, antes de que S1 y S2 valoren: aprende del acto del latido anterior con lo que ha llegado."""
        sec = self._seccion(ctx)
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if sec is None or rep is None:
            return
        rasgos = list(rep.carga["rasgos"])
        ahora = impulso(ctx.perfil, self._valores(ctx))
        firma = rep.carga["firma"]
        previa = ctx.onda.ei("Accion").get("Accion")
        acto = self._hecho(ctx, sec, previa)
        # Encargo 86 (arreglo 4): si el acto era el de mayor Q se juzga con los pesos de cuando se eligió, antes de que
        # cerrar un sueño en este mismo latido los cambie.
        fuera = self._fuera_de_politica(ctx, sec, acto, sec.previo[0]) if sec.previo is not None and acto is not None else False
        if ctx.soma.dormido or sec.dormido_desde is not None:
            if self._sueño(ctx, sec, previa, acto, rasgos, ahora, firma, rep.carga["actos"], fuera):
                sec.previo = (rasgos, ahora, firma)
                sec.actos_previos = [str(a["clave"]) for a in rep.carga["actos"]]
                return
        if sec.previo is not None and previa is not None and acto is not None:
            cortar = fuera
            rasgos_antes, impulso_antes, firma_antes = sec.previo
            sec.contar(acto, contexto(rasgos_antes))
            self._cansancio(sec, acto, impulso_antes, ahora, firma_antes, firma)
            r = impulso_antes - ahora - self.esfuerzo(ctx.perfil, acto, self._pasos(previa))
            siguiente = max((sec.q(a["clave"], rasgos) for a in rep.carga["actos"]), default=0.0)
            self._td(ctx, sec, acto, rasgos_antes, r, siguiente, cortar)
        sec.previo = (rasgos, ahora, firma)
        sec.actos_previos = [str(a["clave"]) for a in rep.carga["actos"]]

    def _sueño(self, ctx: Contexto, sec: PesosActos, previa: Optional[Pieza], acto: Optional[str], rasgos: List[str],
               ahora: float, firma: Any, actos: List[Dict[str, Any]], fuera: bool = False) -> bool:
        """El sueño es un solo acto (encargo 70, arreglado en el 82): el acto que llevó a dormir cuenta para la novedad
        una vez al empezar y se aprende siempre al despertar —también si despierta y actúa en el mismo latido—.
        Devuelve si este latido ya está aprendido."""
        if sec.dormido_desde is not None and acto is not None and sec.previo is not None:
            rasgos_p, impulso_p, firma_p = sec.previo
            self._cerrar_sueño(ctx, sec, rasgos_p, impulso_p, firma_p, sec.actos_previos or [])
        if ctx.soma.dormido:
            if sec.dormido_desde is None and sec.previo is not None and previa is not None and acto is not None:
                rasgos_p, impulso_p, firma_p = sec.previo
                sec.dormido_desde = (acto, rasgos_p, impulso_p, self._pasos(previa), firma_p)
                sec.cortar_al_despertar = fuera   # juzgado antes de cerrar el sueño anterior (encargo 86, arreglo 4)
                sec.contar(acto, contexto(rasgos_p))
            return sec.dormido_desde is not None
        if sec.dormido_desde is None:
            return False
        self._cerrar_sueño(ctx, sec, rasgos, ahora, firma, [str(a["clave"]) for a in actos])
        return True

    def aprender_ultimo(self, ctx: Contexto) -> None:
        """El último acto de la vida, sin valor siguiente: el impulso después es el de la ``Interocepcion`` del último
        latido con el efecto de su acción (``delta``); si el cuerpo murió, sin vitalidad."""
        sec = self._seccion(ctx)
        accion = ctx.onda.ef("Accion").get("Accion")
        acto = self._hecho(ctx, sec, accion) if sec is not None else None
        cortar = False
        pasos = self._pasos(accion) if accion is not None else 0
        if sec is not None and sec.dormido_desde is not None and accion is not None:
            if acto is None:
                acto, rasgos_s, impulso_s, pasos, _ = sec.dormido_desde   # la vida acaba dormida: se aprende el sueño
                sec.previo, sec.dormido_desde = (rasgos_s, impulso_s, None), None
                cortar, sec.cortar_al_despertar = sec.cortar_al_despertar, False
            elif sec.previo is not None:
                rasgos_p, impulso_p, firma_p = sec.previo
                cortar = self._fuera_de_politica(ctx, sec, acto, rasgos_p)   # antes de cerrar el sueño (encargo 86, arreglo 4)
                self._cerrar_sueño(ctx, sec, rasgos_p, impulso_p, firma_p, sec.actos_previos or [])
        elif sec is not None and sec.previo is not None and accion is not None and acto is not None:
            cortar = self._fuera_de_politica(ctx, sec, acto, sec.previo[0])
        if sec is None or sec.previo is None or accion is None or acto is None:
            return
        rasgos_antes, impulso_antes, _ = sec.previo
        valores = self._valores(ctx)
        for k, v in (accion.carga.get("delta") or {}).items():
            if k in valores:
                valores[k] = valores[k] + float(v)
        if not ctx.soma.esta_vivo:
            valores["vitalidad"] = 0.0
        r = impulso_antes - impulso(ctx.perfil, valores) - self.esfuerzo(ctx.perfil, acto, pasos)
        self._td(ctx, sec, acto, rasgos_antes, r, 0.0, cortar)
        sec.previo = None
