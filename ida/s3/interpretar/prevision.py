"""Prevision (D29, encargo 103; S3 · Interpretar): qué provoca cada acto, y el plan o el experimento que sale de saberlo.

Solo se monta con ``Perfil.proactiva_s3``. Es dueño de la sección «efectos» de la Memoria (``efectos.py``) y deja como mucho
una pieza ``Plan`` por latido, antes de que ``Hipotesis`` decida. **El plan es un valor, no una orden:** ``ValorPlan`` se lo da
a su primer acto y ``Hipotesis`` lo suma a los demás.

**Reactiva.** Compara lo percibido antes y después de cada acto y anota el efecto: qué gana o pierde de lo que lleva, si lo
cerrado queda libre, si la cosa desaparece (no si el cuerpo la está pisando: entonces no la ve), si en su sitio aparece otra
y qué necesidad alivia. Dar un paso hacia una cosa es tocarla. Va en ``aprender``, el gancho de plasticidad (D6), para no
perder efectos si se corta un latido. Aprende también de lo que deciden las estrategias (``acto_equivalente``, D25).

**Activa.** Trae de la Memoria las necesidades que aprietan (``Hipotesis.URGENTE``) y el daño conocido de cada clase.

**Proactiva.** Para cada necesidad encadena hacia atrás, hasta ``SUCESOS`` sucesos: qué la alivia, qué hace falta para eso y qué
lo consigue. Valor = probabilidad × déficit × ``GAMMA`` ^ coste. Sin plan y sin un susto que quite el sueño, elige lo que
aún no ha probado ``PRUEBAS`` veces, con más promesa y menos coste; su valor es el de la novedad (``ValorLlevado``). Repetir
el mismo acto en el mismo sitio y con lo mismo en las manos baja el valor.

Lo imaginado vive solo en la pieza ``Plan``: nada de lo que aprende la lee. Se registra en ``ef``, sin coste de atención: es una
intención de acto, no algo percibido. Que S3 planee sin pagar amplitud ni potencia queda como deuda en D29.

Los caminos, las posiciones y los datos de las cosas los da el cuerpo (``Cuerpo.terreno``); sin terreno no planea ni anota.

Análogo: la acción dirigida a metas, que usa la relación aprendida entre un acto y su resultado (Balleine y Dickinson,
1998). Rasgo del arquetipo que lo modula: la apertura, en el valor de los experimentos.
"""

from collections import Counter
from dataclasses import dataclass
from typing import Any, Callable, Dict, FrozenSet, List, Optional, Set, Tuple

from ida.core.memoria.valor_actos import SECCION as SECCION_VALOR
from ida.core.memoria.valor_actos import PesosActos, ValorActos, acto_equivalente, tipo_de_acto
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.susto import susto_de
from ida.nucleo.mundo import Perfil, Terreno
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s3.actuar.hipotesis import Hipotesis
from ida.s3.interpretar.efectos import (
    ABIERTO,
    ALIVIA,
    APARECE,
    CERRADO,
    DESAPARECE,
    GANA,
    IGUAL,
    LLEVO,
    MANOS_LIBRES,
    PASO,
    PIERDE,
    SECCION,
    Acto,
    Efecto,
    Efectos,
)
from ida.sistemas.piezas import dano_aprendido

DESPLAZARSE = ("ir", "recorrer", "alejarse")
SIN_EFECTO_PROPIO = ("dormir", "esperar")
SOLTAR: Acto = ("soltar", "")
GAMMA = ValorActos.GAMMA
Llevado = FrozenSet[str]


def clave(acto: Acto) -> str:
    """La clave del acto en el ``Repertorio``."""
    return f"{acto[0]}:{acto[1]}" if acto[1] else acto[0]


def llevado(rep: Pieza) -> Llevado:
    return frozenset(r[len(LLEVO):] for r in rep.carga["rasgos"] if r.startswith(LLEVO))


def deficits(ctx: Contexto, delta: Optional[Dict[str, Any]] = None) -> Dict[str, float]:
    """El déficit de cada necesidad del Perfil; con ``delta``, tras ese efecto."""
    valores = {n: float(p.carga.get("valor", 0.0)) for n, p in ctx.onda.ev("Interocepcion").items()}
    for k, v in (delta or {}).items():
        if k in valores:
            valores[k] += float(v)
    return {n.nombre: n.deficit(valores) or 0.0 for n in ctx.perfil.necesidades}


def coincide(terreno: Terreno, p: Any, mano: Dict[str, Dict[str, Any]]) -> Optional[bool]:
    """Si los datos de lo que hay en ``p`` son los de algo que se lleva; None si no se sabe."""
    datos = terreno.datos(p)
    conocidos = [d for d in mano.values() if d]
    if not datos or not conocidos:
        return None
    return any(all(datos.get(k) == v for k, v in d.items()) for d in conocidos)


@dataclass(frozen=True)
class Jugada:
    """El primer paso de una cadena imaginada."""

    probabilidad: float
    coste: float
    acto: Acto
    sitio: Any                  # la posición de la cosa, o None
    cadena: Tuple[str, ...]

    @property
    def fuerza(self) -> float:
        return float(self.probabilidad * GAMMA ** self.coste)

    def tras(self, probabilidad: float, coste: float, *cadena: str) -> "Jugada":
        """La misma jugada como medio para algo más, con esa probabilidad y ese coste además."""
        return Jugada(self.probabilidad * probabilidad, self.coste + coste, self.acto, self.sitio, self.cadena + cadena)


def _mejor(a: Optional[Jugada], b: Optional[Jugada]) -> Optional[Jugada]:
    """La más fuerte; a igualdad, la primera."""
    return b if b is not None and (a is None or b.fuerza > a.fuerza) else a


class Imaginacion:
    """Lo que se puede hacer desde aquí con lo que se sabe. Vive un latido y no escribe nada."""

    P_BUSCAR = 0.5        # probabilidad de encontrar lo que se busca
    COSTE_BUSCAR = 20     # en pasos, buscar algo que no se ha visto
    COSTE_ABRIR = 10      # abrir paso antes de seguir
    COSTE_MEDIO = 3       # conseguir un medio (coger o soltar algo) antes de seguir
    COSTE_PRUEBA = 4      # conseguir un medio antes de un experimento
    PRUEBAS = 2           # veces que hay que probar algo para darlo por probado

    def __init__(self, efectos: Efectos, terreno: Terreno, llevo: Llevado, mano: Dict[str, Dict[str, Any]], dano: Dict[str, float]) -> None:
        self.efectos, self.terreno, self.llevo, self.mano, self.dano = efectos, terreno, llevo, mano, dano

    # --- encadenar hacia atrás --------------------------------------------------------------------------------------------
    def lograr(self, efecto: Efecto, sucesos: int, usados: FrozenSet[Acto] = frozenset(),
               vale: Optional[Callable[[Any], bool]] = None, buscar: bool = True) -> Optional[Jugada]:
        """La mejor jugada para provocar ``efecto``. ``vale``: qué posiciones sirven. ``usados``: actos ya en la cadena."""
        mejor: Optional[Jugada] = None
        for acto in self.efectos.actos:
            sabe = self.efectos.sabe(acto, efecto) if acto not in usados else None
            if sabe is not None:
                mejor = _mejor(mejor, self._hacer(acto, sabe[0], sabe[1], sucesos, usados | {acto}, vale, buscar))
        return mejor

    def _falta(self, conds: Tuple[str, ...]) -> Optional[str]:
        """Lo primero que las condiciones piden sobre lo que se lleva y no se cumple."""
        for k in conds:
            if k.startswith(LLEVO) and (bool(self.llevo) if k == LLEVO else k[len(LLEVO):] not in self.llevo):
                return k
        return None

    def _hacer(self, acto: Acto, prob: float, conds: Tuple[str, ...], sucesos: int, usados: FrozenSet[Acto],
               vale: Optional[Callable[[Any], bool]], buscar: bool) -> Optional[Jugada]:
        if sucesos <= 0:
            return None
        t, clase, nombre = self.terreno, acto[1], clave(acto)
        sitio: Any = None
        distancia = 0
        if clase:
            prob *= 1.0 - self.dano.get(clase, 0.0)
            sitios = [p for p, (c, _) in t.cosas.items() if c == clase and not (CERRADO in conds and t.pisable(p))
                      and not (ABIERTO in conds and not t.pisable(p)) and (vale is None or vale(p))]
            al_lado = [(n, p) for p in sitios for n in [t.pasos(p)] if n is not None]
            if al_lado:
                distancia, sitio = min(al_lado)
            elif sitios:
                return self._abrirse_paso(set(sitios), prob, nombre, clase, sucesos, usados)
            else:
                return self._encontrar(clase, prob, nombre, sucesos, usados, vale is None, buscar)
        falta = self._falta(conds)
        if IGUAL in conds and sitio is not None and coincide(t, sitio, self.mano) is not True:
            pide = next((k[len(LLEVO):] for k in conds if k.startswith(LLEVO) and k != LLEVO), None)
            if pide is None:
                return None
            if pide not in self.llevo:          # hace falta una como la cosa
                datos = t.datos(sitio)
                medio = self.lograr((GANA, pide), sucesos - 1, usados, lambda p: t.datos(p) == datos)
                return medio and medio.tras(prob, self.COSTE_MEDIO, nombre)
            falta = LLEVO                       # lleva otra: soltarla
        if falta == LLEVO and sitio is not None and distancia > 0:      # liberar las manos, lo último: ya junto a la cosa
            return Jugada(prob, distancia + 1 + self.COSTE_MEDIO, ("ir", clase), sitio, ("soltar", nombre))
        if falta is not None:
            medio = self.lograr(MANOS_LIBRES if falta == LLEVO else (GANA, falta[len(LLEVO):]), sucesos - 1, usados)
            return medio and medio.tras(prob, self.COSTE_MEDIO, nombre)
        if sitio is None:
            return Jugada(prob, 1, acto, None, (nombre,))
        return Jugada(prob, distancia + 1, acto if distancia == 0 else ("ir", clase), sitio, (nombre,))

    def _encontrar(self, clase: str, prob: float, nombre: str, sucesos: int, usados: FrozenSet[Acto], cualquiera: bool,
                   buscar: bool) -> Optional[Jugada]:
        """No se ve ninguna que sirva: hacerla aparecer, buscarla o abrir algo que esconda sitio sin ver."""
        origen = self.lograr((APARECE, clase), sucesos - 1, usados, None, False) if cualquiera else None
        if origen is not None:
            return origen.tras(prob, self.COSTE_MEDIO, nombre)
        if not buscar:
            return None
        if self.terreno.queda_por_ver():
            return Jugada(prob * self.P_BUSCAR, self.COSTE_BUSCAR, ("recorrer", ""), None, (f"buscar {clase}", nombre))
        abrir = self.lograr(PASO, sucesos - 1, usados, self.terreno.esconde, False)
        return abrir and abrir.tras(self.P_BUSCAR * prob, self.COSTE_ABRIR, "explorar", nombre)

    def _abrirse_paso(self, sitios: Set[Any], prob: float, nombre: str, clase: str, sucesos: int,
                      usados: FrozenSet[Acto]) -> Optional[Jugada]:
        """La ve y no llega: abrir solo lo primero que corta el mejor camino."""
        abribles = {a[1] for a in self.efectos.actos if a[1] and self.efectos.sabe(a, PASO) is not None}
        corta = self.terreno.estorbo(sitios, abribles)
        if corta is None:
            return None
        if corta[0] == "sin ver":
            return (Jugada(prob * self.P_BUSCAR, self.COSTE_BUSCAR, ("recorrer", ""), None, (f"buscar camino a {clase}", nombre))
                    if self.terreno.queda_por_ver() else None)
        abrir = self.lograr(PASO, sucesos - 1, usados, lambda p: bool(p == corta[1]), False)
        return abrir and abrir.tras(prob, self.COSTE_ABRIR, nombre)

    # --- averiguar --------------------------------------------------------------------------------------------------------
    def _probado(self, acto: Acto, llevo: Llevado, igual: Optional[bool] = None) -> bool:
        """Si ya se probó ``PRUEBAS`` veces llevando eso, o si ya se vio algún efecto."""
        cuentas = [c for (ll, _, ig), c in self.efectos.actos.get(acto, {}).items() if ll == llevo and (igual is None or ig == igual)]
        return any(sum(c.efectos.values()) > 0 for c in cuentas) or sum(c.pruebas() for c in cuentas) >= self.PRUEBAS

    def _promesa(self, tipo: str, llevo: Llevado, unica: bool) -> float:
        """Cuánto suele hacer algo ese tipo de acto con las manos así; con una cosa única, menos el riesgo de perderla."""
        pruebas = utiles = todas = perdidas = 0.0
        for (t, _), contextos in self.efectos.actos.items():
            if t != tipo:
                continue
            for (ll, _, _), c in contextos.items():
                n = c.pruebas()
                todas += n
                perdidas += c.efectos.get(DESAPARECE, 0.0)
                if bool(ll) == bool(llevo):
                    pruebas += n
                    utiles += min(n, max(c.efectos.values(), default=0.0))
        return (utiles + 1) / (pruebas + 2) * (1 - perdidas / (todas + 1) if unica else 1.0)

    def averiguar(self, tipos: List[str], puede_soltar: bool) -> Optional[Jugada]:
        """El mejor experimento: un tipo de acto sobre la cosa más cercana de cada clase, con lo que se lleva o con otra cosa."""
        t, mejor = self.terreno, None
        if puede_soltar and not self._probado(SOLTAR, self.llevo):
            mejor = Jugada(1.0, 0, SOLTAR, None, ("prueba soltar",))
        cercanas: Dict[Tuple[str, Optional[bool]], Tuple[int, Any]] = {}
        for p, (clase, agente) in t.cosas.items():
            n = t.pasos(p)
            if agente or n is None or t.peligrosa(p):
                continue
            k = (clase, coincide(t, p, self.mano))
            if k not in cercanas or n < cercanas[k][0]:
                cercanas[k] = (n, p)
        cuantas = Counter(clase for clase, _ in t.cosas.values())
        ganables = sorted({e[1] for cs in self.efectos.actos.values() for c in cs.values() for e in c.efectos if e[0] == GANA})
        nada: Llevado = frozenset()
        for (clase, igual), (n, p) in sorted(cercanas.items(), key=str):
            for tipo in tipos:
                acto, unica = (tipo, clase), cuantas[clase] == 1
                prueba = f"prueba {clave(acto)}"
                if not self._probado(acto, self.llevo, igual):
                    mejor = _mejor(mejor, Jugada(self._promesa(tipo, self.llevo, unica), n + 1, acto if n == 0 else ("ir", clase), p, (prueba,)))
                    continue
                medios: List[Tuple[Efecto, Llevado]] = ([(MANOS_LIBRES, nada)] if self.llevo
                                                        else [((GANA, k), frozenset([k])) for k in ganables if k != clase])
                for efecto, con in medios:
                    if not self._probado(acto, con):
                        medio = self.lograr(efecto, 2, buscar=False)
                        mejor = _mejor(mejor, medio and medio.tras(self._promesa(tipo, con, unica), n + self.COSTE_PRUEBA, prueba))
        if mejor is None and not t.queda_por_ver():
            mejor = self.lograr(PASO, 3, vale=t.esconde, buscar=False)
        return mejor


@dataclass
class Antes:
    """Lo que había justo antes de actuar."""

    llevo: Llevado
    terreno: Terreno
    deficits: Dict[str, float]
    mano: Dict[str, Dict[str, Any]]


class Prevision(Componente):
    tipo = "Plan"
    SUCESOS = 4            # lo más larga que puede ser una cadena
    ALIVIO = 0.02          # lo que tiene que bajar un déficit para contar como alivio
    PUEDE_ALIVIARSE = 0.05 # déficit previo desde el que un acto podía aliviar
    VUELTAS = 2            # veces que se repite un acto en el mismo sitio antes de que pierda valor

    def __init__(self) -> None:
        super().__init__()
        # De esta vida
        self._antes: Optional[Antes] = None
        self._terreno: Optional[Terreno] = None
        self._mano: Dict[str, Dict[str, Any]] = {}           # los datos de cada cosa que lleva, de cuando la cogió
        self._vueltas: Counter[Tuple[Any, Llevado, str]] = Counter()
        # De este latido
        self._urgen: Optional[Dict[str, float]] = None
        self._dano: Dict[str, float] = {}

    def seccion_memoria(self, perfil: Perfil) -> Optional[Tuple[str, Any]]:
        return SECCION, Efectos()

    # --- reactiva: qué ha provocado el acto ---------------------------------------------------------------------------------
    @staticmethod
    def _acto(ctx: Contexto, accion: Optional[Pieza]) -> Optional[Acto]:
        """El acto ejecutado, entre los que el cuerpo ofrecía al actuar (D25)."""
        if accion is None or not ctx.memoria.tiene_seccion(SECCION_VALOR):
            return None
        sec: PesosActos = ctx.memoria.seccion(SECCION_VALOR)   # type: ignore[assignment]
        hecho = (accion.carga.get("origen") or {}).get("acto") or acto_equivalente(accion, sec.ofrecidos)
        return next(((tipo_de_acto(hecho), str(a["clase"])) for a in sec.ofrecidos if a["clave"] == hecho), None)

    def _anotar(self, ctx: Contexto, accion: Optional[Pieza], ultimo: bool) -> None:
        antes, self._antes = self._antes, None
        acto = self._acto(ctx, accion)
        if antes is None or accion is None or acto is None or acto[0] in SIN_EFECTO_PROPIO or not ctx.memoria.activa:
            return
        p = antes.terreno.sitio(str(accion.carga.get("objetivo") or "")) if acto != SOLTAR else None
        if acto[0] in DESPLAZARSE:
            if p not in antes.terreno.cosas:
                return
            acto = ("tocar", antes.terreno.cosas[p][0])       # el último paso hacia una cosa es tocarla
        ahora = deficits(ctx, accion.carga.get("delta") if ultimo else None)
        cerrada = p is not None and antes.terreno.cerrada(p)
        efectos: List[Efecto] = [(ALIVIA, n) for n, d in antes.deficits.items() if d - ahora[n] > self.ALIVIO]
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if not ultimo and rep is not None and self._terreno is not None:
            efectos += self._cambios(antes, self._terreno, llevado(rep), p, cerrada)
        igual = coincide(antes.terreno, p, antes.mano) if p is not None else None
        sec: Efectos = ctx.memoria.seccion_propia(SECCION, type(self).__name__)   # type: ignore[assignment]
        sec.anotar(acto, (antes.llevo, cerrada, igual), efectos, [n for n, d in antes.deficits.items() if d > self.PUEDE_ALIVIARSE],
                   parcial=ultimo)

    def _cambios(self, antes: Antes, t: Terreno, llevo: Llevado, p: Any, cerrada: bool) -> List[Efecto]:
        """Los efectos que se ven: en las manos, en el paso y en el sitio de la cosa."""
        gana, pierde = sorted(llevo - antes.llevo), sorted(antes.llevo - llevo)
        efectos: List[Efecto] = [(GANA, k) for k in gana] + [(PIERDE, k) for k in pierde]
        if antes.llevo and not llevo:
            efectos.append(MANOS_LIBRES)
        if cerrada and not t.cerrada(p):
            efectos.append(PASO)
        if p in antes.terreno.cosas:
            if p in t.cosas:
                if t.cosas[p][0] != antes.terreno.cosas[p][0]:
                    efectos.append((APARECE, t.cosas[p][0]))
            elif not gana and t.aqui != p:
                efectos.append(DESAPARECE)
        for k in gana:
            self._mano[k] = dict(antes.terreno.datos(p))
        for k in pierde:
            self._mano.pop(k, None)
        return efectos

    def aprender(self, ctx: Contexto) -> None:
        self._terreno = ctx.espacio.terreno(ctx) if ctx.con_experiencia and not ctx.soma.dormido else None
        if self._terreno is not None:
            self._anotar(ctx, ctx.onda.ei("Accion").get("Accion"), ultimo=False)
        self._antes = None

    def aprender_ultimo(self, ctx: Contexto) -> None:
        self._anotar(ctx, ctx.onda.ef("Accion").get("Accion"), ultimo=True)

    def marcar_elegibilidad(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if rep is None or self._terreno is None or ctx.soma.dormido:
            return
        self._antes = Antes(llevado(rep), self._terreno, deficits(ctx), dict(self._mano))
        plan = ctx.onda.ef(self.tipo).get("plan")
        if plan is not None and any((c.carga.get("origen") or {}).get("acto") for c in ctx.onda.acc("Accion").values()):
            self._vueltas[self._vuelta(rep, plan.carga["acto"])] += 1     # ``Hipotesis`` ha decidido con este plan

    def _vuelta(self, rep: Pieza, acto: str) -> Tuple[Any, Llevado, str]:
        return self._terreno.aqui if self._terreno is not None else None, llevado(rep), acto

    # --- activa: qué hace falta ahora y qué hace daño -------------------------------------------------------------------------
    def _puede_decidir(self, ctx: Contexto) -> bool:
        """Si ``Hipotesis`` podría decidir en este latido: si no, el plan no serviría de nada."""
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if self._terreno is None or rep is None or not rep.carga["actos"] or not ctx.memoria.tiene_seccion(SECCION_VALOR):
            return False
        if Verbo.DORMIR in ctx.verbos and ctx.perfil.duerme and ctx.sueño_ineludible:
            return False
        return not (Hipotesis._metas_pendientes(ctx) and ctx.onda.acc("Accion"))

    def activa(self, ctx: Contexto) -> None:
        self._urgen = None
        if not self._puede_decidir(ctx) or self._terreno is None:
            return
        self._urgen = {n: d for n, d in deficits(ctx).items() if d >= Hipotesis.URGENTE}
        clases = {c for c, _ in self._terreno.cosas.values()} | {e.clase for e in ctx.onda.ev("Exterocepcion").values()}
        self._dano = dano_aprendido(ctx, clases)

    # --- proactiva: el plan o el experimento ------------------------------------------------------------------------------------
    def proactiva(self, ctx: Contexto) -> None:
        rep = ctx.onda.ev("Repertorio").get("repertorio")
        if self._urgen is None or self._terreno is None or rep is None:
            return
        sec: Efectos = ctx.memoria.seccion(SECCION)   # type: ignore[assignment]
        mente = Imaginacion(sec, self._terreno, llevado(rep), self._mano, self._dano)
        ofrecidos = {str(a["clave"]) for a in rep.carga["actos"]}
        jugada: Optional[Jugada] = None
        necesidad, valor = "", 0.0
        for n, d in self._urgen.items():
            j = mente.lograr((ALIVIA, n), self.SUCESOS)
            if j is not None and j.probabilidad * d * GAMMA ** j.coste > valor:
                jugada, necesidad, valor = j, n, j.probabilidad * d * GAMMA ** j.coste
        susto = susto_de(ctx.memoria)
        if jugada is None and not (susto is not None and susto.quita_el_sueño(ctx.latido, ctx.soma.vitalidad)):
            from ida.s2.reaccionar.valor_llevado import ValorLlevado   # aquí: S2 importa S3
            tipos = ["comer"] * (Verbo.COMER in ctx.verbos) + [nombre for nombre, v in self._terreno.actos if v in ctx.verbos]
            jugada = mente.averiguar(tipos, clave(SOLTAR) in ofrecidos)
            if jugada is not None:
                valor = ValorLlevado.CURIOSIDAD * ctx.arquetipo.apertura * jugada.probabilidad * GAMMA ** jugada.coste
        if jugada is None or clave(jugada.acto) not in ofrecidos:
            return
        acto = clave(jugada.acto)
        repetida = self._vueltas[self._vuelta(rep, acto)] + 1 - self.VUELTAS
        objetivo = ("" if jugada.sitio is None else self._terreno.hacia(jugada.sitio) if jugada.acto[0] == "ir"
                    else self._terreno.sobre(jugada.sitio))
        self.registrar(ctx, self.pieza(ctx, "plan", arousal=0.0, entradas=[rep.id], carga={
            "acto": acto, "objetivo": objetivo, "necesidad": necesidad, "probabilidad": jugada.probabilidad, "coste": jugada.coste,
            "valor": valor / (1 + max(0, repetida)), "cadena": list(jugada.cadena)}))
