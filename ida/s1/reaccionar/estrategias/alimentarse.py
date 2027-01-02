"""Estrategia Alimentarse."""

from typing import Dict, FrozenSet, Hashable, List, Optional, Tuple, cast

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo
from ida.s1.interpretar.apetencia import Aliestesia, satisface_de
from ida.s1.comun import (
    SATISFACE_MIN,
    Comestible,
    _aceptables_a_la_vista,
    _al_alcance,
    _destino_comida,
    _hacia,
    _hacia_pos,
    _lugares_permitidos,
    _nutritivo,
    _posicion,
    _rechazado,
    _yo,
)
from ida.s1.sentir.valoracion import Valoracion
from ida.sistemas.motivacion import CALMA_PELIGRO, UMBRAL_NECESIDAD, anotar_cara, apetito, peligro_presente
from ida.sistemas.piezas import al_alcance, mejor, objetos

BUSCAR, ACERCARSE, COMER, PROBAR = "buscar", "acercarse", "comer", "probar"
PONERSE, ESTAR = "ponerse encima", "estar"   # D28


def probabilidad_de_probar(urgencia: float, disponible: float, minimo: float) -> float:
    """3c-b (iteración 2): con una fuente nutritiva conocida, la probabilidad de probar algo nuevo en un encuentro,
    ``max(minimo, 1 − u · (1 + d) / 2)``: baja con la urgencia ``u`` y con lo disponible que esté la fuente ``d`` (cerca ×
    segura; 0 si no se ve), y nunca es menor que ``minimo``. Sin urgencia, 1."""
    return max(minimo, 1.0 - acotar(urgencia) * (1.0 + acotar(disponible)) / 2.0)


class Alimentarse(Definicion):
    """Necesidades que satisface lo nutritivo (decisión 2 del autor sobre C1): una sola estrategia con
    tres fases, buscar → acercarse → comer.

    - **comer**: hay algo aceptable al alcance (y el mundo deja comer): el mejor por nutritivo − peligro.
    - **acercarse**: hay comida aceptable a la vista o se huele comida en un lugar a la vista: ir
    hacia el lugar más nutritivo y menos peligroso. Si lo que hay al alcance se rechaza pero hay
    comida aceptable a la vista, ir hacia esa comida (por posición percibida, si el mundo la da):
    el olor del lugar también lleva a lo rechazado.
    - **buscar**: lo único al alcance se rechaza (se valora mal o se sabe dañino) y no hay nada
    aceptable a la vista: no se come y se va a otro sitio, el lugar más nuevo y menos peligroso.
    Elegible mientras haya algo de eso; si no hay nada a la vista, se cierra y exploran otros sistemas.
    - **probar** (fase 1, bloque 1: el primer contacto, parte de R11): no hay a la vista nada que se crea comestible y hay
    al alcance cosas cuyo efecto nutritivo esta vida no ha probado nunca (``Memoria.probada``): se prueba una con COMER, el
    acto que satisfaría la necesidad. Un animal hambriento prueba lo nuevo (forrajeo; Barnett, 1958; Rozin, 1976). Convive
    con la neofobia y con lo letal: con comida conocida a la vista no se prueba lo nuevo, y no se prueba lo que se sabe o
    se percibe peligroso, lo que se rechaza ni lo que se mueve por sí mismo (un agente: lo arbitra la seguridad). Lo
    probado ya no es nuevo: si nutrió, R11 lo hace creer nutritivo y se come por **comer**; si no, no se vuelve a probar.
    Sin cuerpo que pueda COMER sobre una cosa (``Motor.actua_sobre_cosa``), no se prueba. Su ablación,
    ``PRIMER_CONTACTO`` = False.

    **Iteración 2 (fase 1, bloque 1).**
    - **3a, el hábito (R11 como valor de la acción).** Lo que sació tiene un valor de acción (``Memoria.valor_accion``, por
      verbo y clase). Con la necesidad activa, una cosa de esa clase cuenta como comestible en un encuentro (desde que
      entra a la vista hasta que sale) con probabilidad igual a su valor neto, aunque la creencia NUTRITIVO no llegue al
      umbral: se acerca y se come como lo que se cree comida (operador lineal de Bush y Mosteller, 1951; control habitual
      frente al dirigido a la meta, Dickinson, 1985; Daw, Niv y Dayan, 2005). Sin valor no hay sorteo.
    - **3c-b, explorar o explotar.** Con una fuente nutritiva conocida (creída, por la memoria o el manual, se vea o no),
      cada cosa nueva se prueba en un encuentro con probabilidad ``max(PRUEBA_MIN, 1 − u · (1 + cerca · segura) / 2)``:
      ``u``, la urgencia (la intensidad del impulso, o el hambre del soma); ``cerca``, la proximidad de la fuente más
      cercana a la vista (0 si no se ve) y ``segura``, 1 − su peligro. Sin fuente conocida, se prueba como antes.
    - **3c-c.** Lo intentado no se vuelve a probar (``Memoria.probada`` cuenta el intento).
    - **Iteración 3, etapa B (forrajeo solo con hambre real).** El primer contacto solo se activa con déficit
      homeostático real (``Soma.hambre() > 0`` sin ``Apetencia``, equivalente a alimentación < 70; con ``Apetencia``,
      intensidad > 0,3, el mismo umbral de saciedad), cede si ya se percibe comida conocida o su olor, y su arousal
      escala con la urgencia real (``0,15 + 0,35 · urgencia``, el mismo suelo que ``Explorar``) en lugar del apetito
      basal: un animal saciado o con hambre mínima no interrumpe la exploración ni la persecución de una meta (Barnett,
      1958; Rozin, 1976).

    **Por necesidad** (paso 0b; B6, D15): si en el latido hay piezas ``Apetencia``, cada impulso al que sirve solo
    considera comestible lo que satisface **su** necesidad (``Apetencia``: satisface ≥ ``SATISFACE_MIN``),
    elige entre ello por el deseo (aliestesia) y su arousal sale de la intensidad del impulso de origen,
    no del hambre global del cuerpo. El olor de los lugares solo guía si su rasgo no es ambiguo (una sola
    necesidad declarada se satisface con él); si no, se acerca por posición percibida. Sin piezas ``Apetencia`` en el
    latido (no hay ``Apetencia`` o no ha valorado nada), decide por el rasgo ``nutritivo`` de lo percibido: reacciona a
    lo que hay en la Onda, no a lo que hay montado.

    **Saciarse estando** (D28, ``Perfil.saciarse_estando``): hay clases que sacian por estar encima (``Memoria.sacian_estando``:
    el manual o lo vivido). Con ellas no propone COMER: si pisa una, se queda con ESPERAR mientras haya déficit (**estar**); si
    ve una, va a ponerse encima por el camino más corto que conoce (**ponerse**), salvo que haya a la vista algo que comer. Si
    el suelo deja de ser de esa clase, busca otro; la clase no pierde confianza. No lo hace con peligro presente
    (``CALMA_PELIGRO``) ni si otra necesidad aprieta más. Mientras está encima no se cansa (``rinde``): el alivio es lento.
    Biología: asolearse, la termorregulación por conducta de los reptiles (Cowles y Bogert, 1944). Rasgo del arquetipo que la
    modula: ninguno.
    """

    nombre = "alimentarse"
    rasgo = "nutritivo"
    prioridad = 10
    PRIMER_CONTACTO = True   # fase 1, bloque 1, principio 0 (False: ablación)
    # 3c-b: lo que nunca baja la prueba de lo nuevo. ε = 0,1, la exploración de referencia de una política ε-voraz (Sutton
    # y Barto, 2018, 2.3): explotar casi siempre sin dejar de muestrear. Fijado antes de medir.
    PRUEBA_MIN = 0.1
    # Fase 2, paso 0d (el «no» caduca; datos/evaluacion/fase2_paso0d/DISENO.md): dentro de un encuentro continuo, un «no»
    # dura τ = ``Perfil.latidos_por_episodio`` latidos y luego se vuelve a sortear (la propensión a responder se reparte
    # en el tiempo; Herrnstein, 1970). False: la ablación, una decisión por encuentro (la conducta anterior).
    TASA_POR_LATIDO = True
    # Fase 2, paso 2, iteración de diseño 2 (``datos/evaluacion/fase2_paso2/DISENO.md``, H.4 y H.11): la ganancia neta del
    # forrajeo (Stephens y Krebs, 1986). Se come lo que está al alcance solo si su valor neto no es menor que el del mejor
    # destino de comida. El descuento es el del gradiente de ``Valoracion`` (v·(1 − d/alcance), ``Valoracion._lugares``, con
    # ``alcance_gradiente`` del ``Perfil``): ningún número nuevo. False: la ablación (comer lo que está al alcance primero).
    GANANCIA_NETA = True
    # Fase 3, paso 1 (F2-15, cara i; ``datos/evaluacion/fase3_paso1/DISENO.md``, C.1): la neofobia baja con la privación.
    # En la fase PROBAR, si lo no probado está a la vista pero nada al alcance, acercarse a lo más cercano con probabilidad
    # igual a la urgencia u en cada latido (Berlyne, 1960; Barnett, 1958). Ningún número nuevo: el umbral y la fuerza son
    # los de ``_probar``. False: la ablación (solo se prueba lo que ya está al alcance).
    ACERCARSE_A_LO_NUEVO = True
    # Fase 3, paso 1b (``datos/evaluacion/fase3_paso1/DISENO.md``, «Paso 1b», B.1): la cara (i) respeta el peligro como la
    # (ii): con peligro presente (alarma ≥ ``CALMA_PELIGRO``) no se acerca a lo nuevo. Ningún número nuevo. False: la cara
    # (i) del paso 1 (se acerca también con peligro).
    LO_NUEVO_RESPETA_PELIGRO = True

    # --- iteración 2: decisiones por encuentro ---------------------------------------------------
    def _sorteo(self, ctx: Contexto, clave: Hashable, p: float) -> bool:
        """Una decisión por encuentro: se sortea con probabilidad ``p`` cuando ``clave`` aparece (no estaba en el latido
        anterior) y se mantiene mientras siga apareciendo latido a latido. Con p ≥ 1 o p ≤ 0, sin sorteo.

        Fase 2, paso 0d (``TASA_POR_LATIDO``): dentro del mismo encuentro, un «no» caduca a los τ =
        ``Perfil.latidos_por_episodio`` latidos de sortearse y se vuelve a sortear con el ``p`` de ese latido. Un «sí»
        compromete hasta consumar o perder la cosa de vista (el encuentro termina); si el Tribunal ejecuta otra estrategia
        (``_otra_estrategia``), queda soltado y se vuelve a sortear al cumplirse su plazo de τ latidos, no antes. Así, en
        los encuentros de τ latidos o menos, las extracciones de ``ctx.azar`` y las decisiones son las de antes (DISENO.md,
        2.5). Como mucho una extracción por clave y latido."""
        if p >= 1.0:
            return True
        if p <= 0.0:
            return False
        encuentros: Dict[Hashable, Tuple[int, bool, int, bool]] = self.__dict__.setdefault("_encuentros", {})
        previo = encuentros.get(clave)
        if previo is not None and ctx.latido - previo[0] <= 1:
            _, decision, t_sorteo, soltado = previo
            if self.TASA_POR_LATIDO:
                soltado = soltado or (decision and ctx.latido > t_sorteo and self._otra_estrategia(ctx))
                if (not decision or soltado) and ctx.latido - t_sorteo >= ctx.perfil.latidos_por_episodio:
                    decision, t_sorteo, soltado = ctx.azar.probabilidad(p), ctx.latido, False
        else:
            decision, t_sorteo, soltado = ctx.azar.probabilidad(p), ctx.latido, False
        encuentros[clave] = (ctx.latido, decision, t_sorteo, soltado)
        return decision

    def _otra_estrategia(self, ctx: Contexto) -> bool:
        """Paso 0d: si la acción ejecutada en el latido anterior la propuso otra estrategia (su ``origen.estrategia`` no
        está vacío y no es una pieza ``"{sistema}:{nombre}:{impulso}"`` de esta). Un ESPERAR sin candidatos no cuenta."""
        previa = ctx.onda.ei("Accion").get("Accion")
        if previa is None:
            return False
        origen = str(previa.carga.get("origen", {}).get("estrategia", ""))
        partes = origen.split(":")
        return bool(origen) and not (len(partes) >= 2 and partes[1] == self.nombre)

    # --- D28: saciarse estando ---------------------------------------------------------------------
    @staticmethod
    def _clases_estando(ctx: Contexto, impulso: Optional[str] = None) -> FrozenSet[str]:
        """Las clases que se cree que sacian ``impulso`` (sin él, cualquier necesidad nutritiva) por estar encima y no se creen
        peligrosas. Vacío con el interruptor apagado o si el mundo no deja esperar."""
        encendido = getattr(getattr(ctx, "perfil", None), "saciarse_estando", False)   # sin Perfil completo, apagado
        if not encendido or not ctx.con_experiencia or Verbo.ESPERAR not in ctx.verbos:
            return frozenset()
        clave = f"sacian_estando:{impulso}"
        if clave not in ctx.extra:
            necesidades = [n.nombre for n in ctx.perfil.necesidades if n.rasgo == Alimentarse.rasgo and impulso in (None, n.nombre)]
            ctx.extra[clave] = frozenset(
                c for n in necesidades for c in ctx.memoria.sacian_estando(n)
                if Valoracion.cree(ctx, c, Relacion.NUTRITIVO) and not ctx.memoria.peligrosa(c, ctx.latido))
        return cast(FrozenSet[str], ctx.extra[clave])

    def _comible(self, ctx: Contexto) -> Comestible:
        """``_nutritivo`` sin lo que sacia estando: eso no se come."""
        estando = self._clases_estando(ctx)
        return (lambda o: _nutritivo(o) and o.clase not in estando) if estando else _nutritivo

    def _fase_estando(self, ctx: Contexto, impulso: str) -> Optional[str]:
        """ESTAR si pisa algo que sacia ``impulso`` estando, PONERSE si lo ve, o None."""
        estando = self._clases_estando(ctx, impulso)
        if not estando:
            return None
        u = self._intensidad(ctx, impulso)
        if u <= 0.0 or peligro_presente(ctx) >= CALMA_PELIGRO:
            return None
        if any(self._intensidad(ctx, n.nombre) > u for n in ctx.perfil.necesidades if n.nombre != impulso):
            return None
        if ctx.espacio.entorno_visto(ctx, 0).get(_yo(ctx)) in estando:
            return ESTAR
        comestible = self._comestible(ctx, impulso) if self._por_necesidad(ctx) else self._con_habito(ctx, self._comible(ctx))
        if _al_alcance(ctx, self.rechaza, comestible)[0] or _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return None
        return PONERSE if any(o.clase in estando and not self.rechaza(ctx, o) for o in objetos(ctx)) else None

    def _actuar_estando(self, ctx: Contexto, impulso: str, paso: str) -> Optional[Propuesta]:
        estando = self._clases_estando(ctx, impulso)
        ganas = 0.25 + 0.75 * self._intensidad(ctx, impulso)
        if paso == ESTAR:       # la fuerza de comer
            clase = ctx.espacio.entorno_visto(ctx, 0).get(_yo(ctx))
            return Propuesta(Verbo.ESPERAR, "", acotar(0.35 + 0.6 * ganas), 0.7, f"quedarse en {clase}") if clase in estando else None
        ruta = ctx.espacio.ir_a_lo_visto(ctx, estando, entrar=True)
        lugar = next((x for x in _lugares_permitidos(ctx) if x.id == ruta[0] and x.rasgo("peligro") < 0.8), None) if ruta else None
        if lugar is None:       # sin camino conocido: el paso que más acerca a lo más próximo a la vista
            vista = mejor([o for o in objetos(ctx) if o.clase in estando], lambda o: o.rasgo("proximidad"))
            lugar = _hacia(ctx, vista) if vista is not None else None
        if lugar is None:
            return None
        clase = ruta[1] if ruta else next(iter(sorted(estando)))
        return Propuesta(Verbo.MOVER, lugar.id, acotar(0.25 + 0.6 * ganas), 0.6, f"ponerse en {clase}", clase=lugar.clase)

    def rinde(self, ctx: Contexto, estrategia: Pieza) -> bool:
        return estrategia.carga.get("paso") == ESTAR and self._fase_estando(ctx, str(estrategia.carga["impulso"])) == ESTAR

    def _habito(self, ctx: Contexto, o: Pieza, impulso: Optional[str] = None) -> bool:
        """3a / paso 1c: si en este encuentro la cosa cuenta como comestible por el valor de COMER sobre su clase
        (específico de ``impulso`` cuando se distinguen necesidades)."""
        if not ctx.con_experiencia or not ctx.memoria.activa or Verbo.COMER not in ctx.verbos:
            return False
        if o.clase in self._clases_estando(ctx, impulso):
            return False
        v = ctx.memoria.valor_accion(Verbo.COMER, o.clase, ctx.latido, necesidad=impulso)
        clave: Hashable = ("habito", impulso, o.clase) if impulso is not None else ("habito", o.clase)
        return v > 0.0 and self._sorteo(ctx, clave, v)

    def _con_habito(self, ctx: Contexto, comestible: Comestible, impulso: Optional[str] = None) -> Comestible:
        return lambda o: comestible(o) or self._habito(ctx, o, impulso)

    @staticmethod
    def _fuentes(ctx: Contexto, impulso: Optional[str]) -> List[str]:
        """3c-b / paso 1c: las clases que se creen nutritivas (``Valoracion.cree``: confianza ≥ 0,5, sin refutar) o tienen
        valor de hábito positivo para ``impulso``, no peligrosas y, si la memoria sabe a qué necesidad sirve cada clase
        (``satisface``), de la del impulso."""
        satisface = ctx.memoria.seccion("satisface") if impulso and ctx.memoria.tiene_seccion("satisface") else None
        fuentes: set[str] = set()
        for (clase, rel), p in ctx.memoria.saber.items():
            if (rel != Relacion.NUTRITIVO or p.confianza_en(ctx.latido) < 0.5
                    or p.estado(ctx.latido) == EstadoSaber.REFUTADA or ctx.memoria.peligrosa(clase, ctx.latido)):
                continue
            if satisface is not None and satisface.estimacion_satisface(clase, impulso) < SATISFACE_MIN:   # type: ignore[attr-defined]
                continue
            fuentes.add(clase)
        if impulso is not None and Proposicion.APETITO_ESPECIFICO:
            for (verbo, clase), _ in ctx.memoria.registros.items():
                if verbo == Verbo.COMER and not ctx.memoria.peligrosa(clase, ctx.latido):
                    if ctx.memoria.valor_accion(Verbo.COMER, clase, ctx.latido, necesidad=impulso) > 0.0:
                        fuentes.add(clase)
        return sorted(fuentes)

    def _prob_probar(self, ctx: Contexto, impulso: Optional[str]) -> float:
        """3c-b: la probabilidad de probar lo nuevo en un encuentro (1 sin fuente conocida)."""
        fuentes = self._fuentes(ctx, impulso)
        if not fuentes:
            return 1.0
        u = self._intensidad(ctx, impulso) if impulso and self._por_necesidad(ctx) else ctx.soma.hambre()
        a_la_vista = [o for o in objetos(ctx) if o.clase in fuentes]
        disponible = max([o.rasgo("proximidad") * (1.0 - o.rasgo("peligro")) for o in a_la_vista], default=0.0)
        return probabilidad_de_probar(u, disponible, self.PRUEBA_MIN)

    def rechaza(self, ctx: Contexto, o: Pieza) -> bool:
        """Criterio de elección del objeto. Un mundo puede ampliarlo con una estrategia propia."""
        return _rechazado(ctx, o)

    # --- paso 0b y paso 1c: por necesidad -----------------------------------------------------
    @staticmethod
    def _por_necesidad(ctx: Contexto) -> bool:
        """B6 / paso 1c: si el organismo distingue necesidades (``Apetencia`` emitió piezas, o su sección «satisface» está
        activa en memoria y varias necesidades del Perfil comparten el rasgo nutritivo). Con ``APETITO_ESPECIFICO`` apagado
        (ablación), False."""
        if not Proposicion.APETITO_ESPECIFICO:
            return False
        return bool(ctx.onda.ev("Apetencia")) or (
            ctx.memoria.tiene_seccion("satisface")
            and ctx.memoria.seccion("satisface").activa
            and sum(1 for n in ctx.perfil.necesidades if n.rasgo == Alimentarse.rasgo) > 1
        )

    @staticmethod
    def _apetencia(ctx: Contexto, o: Pieza) -> Optional[Pieza]:
        return ctx.onda.ev("Apetencia").get(o.id)

    def _comestible(self, ctx: Contexto, impulso: str) -> Comestible:
        estando = self._clases_estando(ctx, impulso)

        def comestible(o: Pieza) -> bool:
            if o.clase in estando:
                return False
            a = self._apetencia(ctx, o)
            if a is not None:
                return float(a.carga["satisface"].get(impulso, 0.0)) >= SATISFACE_MIN
            if _nutritivo(o) and ctx.memoria.tiene_seccion("satisface"):
                return float(satisface_de(ctx, o).get(impulso, 0.0)) >= SATISFACE_MIN
            return False
        return self._con_habito(ctx, comestible, impulso)

    def _deseo(self, ctx: Contexto, o: Pieza) -> float:
        a = self._apetencia(ctx, o)
        return float(a.carga["deseo"]) if a is not None else 0.0

    @staticmethod
    def _olor_sin_ambiguedad(ctx: Contexto, impulso: str) -> bool:
        """El rasgo de los lugares (su olor) lleva a lo que satisface ``impulso`` solo si ninguna otra necesidad
        declarada se satisface con ese mismo rasgo."""
        rasgos = {n.nombre: n.rasgo for n in ctx.perfil.necesidades}
        rasgo = rasgos.get(impulso)
        return rasgo is not None and sum(1 for r in rasgos.values() if r == rasgo) == 1

    def _destino_olor(self, ctx: Contexto, impulso: str) -> Optional[Pieza]:
        return _destino_comida(ctx) if self._olor_sin_ambiguedad(ctx, impulso) else None

    @staticmethod
    def _recordada(ctx: Contexto, impulso: str) -> Optional[Tuple[float, Tuple[float, ...], str, float]]:
        """El lector (``datos/evaluacion/fase2_paso2/DISENO.md``, H.13 y H.14, opción B), rama por necesidad: solo compite
        con lo que se ve; no crea un destino por sí solo (sin nada a la vista, decide ``RecordarComida``). De lo activo que
        no se ve y se ha vuelto a ver desde su último efecto (``Valoracion.recordadas``), lo que pasa los umbrales con su v,
        como lo visible: nutritivo (≥ 0,3, ``_nutritivo``) y que satisface ``impulso`` según la sección «satisface»
        (``SATISFACE_MIN``; F1-4: una comida recordada no atrae con sed). El mejor por su clave ordenada,
        (k + (1 − k)·a)·(1 − d/alcance), con k el valor de COMER de su clase para la necesidad (la decisión 2 del
        director). Devuelve (esa clave, la posición recordada, su clase, la satisfacción para la fuerza), o None. Sin
        espacio o sin la sección «satisface», None."""
        if not ctx.espacio.con_espacio or not ctx.memoria.tiene_seccion("satisface"):
            return None
        seccion = ctx.memoria.seccion("satisface")
        aqui = _yo(ctx)
        if not isinstance(seccion, Aliestesia) or aqui is None:
            return None
        alcance = ctx.perfil.escala.alcance_gradiente
        elegida: Optional[Tuple[float, Tuple[float, ...], str, float]] = None
        for _, clase, pos, v, a in Valoracion.recordadas(ctx, set(ctx.onda.ev("Exterocepcion"))):
            s = (seccion.satisfaccion(clase) or {}).get(impulso, 0.0)
            if v < 0.3 or s < SATISFACE_MIN:   # los umbrales de lo visible, con v (``_nutritivo``, ``_comestible``)
                continue
            d = ctx.espacio.distancia(aqui, pos)
            if d is None:
                continue
            k = ctx.memoria.valor_accion(Verbo.COMER, clase, ctx.latido, necesidad=impulso)
            clave = Valoracion.sesgada(k, a) * (1.0 - d / alcance)
            if elegida is None or clave > elegida[0]:
                fuerza = max(s, k)
                elegida = (clave, tuple(float(x) for x in pos), clase, fuerza)
        return elegida

    @staticmethod
    def _intensidad(ctx: Contexto, impulso: str) -> float:
        imp = ctx.onda.ef("Impulso").get(impulso)
        return float(imp.carga["intensidad"]) if imp is not None else 0.0

    # --- fase 1, bloque 1: el primer contacto ---------------------------------------------------
    def _por_probar(self, ctx: Contexto, comestible: Comestible, impulso: Optional[str] = None) -> List[Pieza]:
        """Lo que se podría probar con COMER (el primer contacto): al alcance, sin que nada a la vista se crea comestible,
        no probado nunca en esta vida, que no se crea ya comida (para otra necesidad), ni peligroso, ni rechazado, ni un
        agente. En orden de id."""
        if not self.PRIMER_CONTACTO or not ctx.con_experiencia or not ctx.memoria.activa or Verbo.COMER not in ctx.verbos:
            return []
        motor = ctx.cuerpo.motor() if ctx.cuerpo is not None else None
        if motor is not None and not motor.actua_sobre_cosa(Verbo.COMER):
            return []
        aceptables, _ = _al_alcance(ctx, self.rechaza, comestible)
        if aceptables or _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return []                       # neofobia: con comida conocida a la vista, lo nuevo no se prueba
        nuevas = sorted((o for o in objetos(ctx) if al_alcance(o) and not comestible(o) and o.rasgo("agente") < 0.5
                         and o.rasgo("peligro") < 0.3 and not ctx.memoria.peligrosa(o.clase)
                         and not self._se_cree_comida(ctx, o)
                         and not self.rechaza(ctx, o)
                         and self._nueva(ctx, o, impulso)),
                        key=lambda o: o.id)
        if not nuevas:
            return []
        p = self._prob_probar(ctx, impulso)          # 3c-b: explorar o explotar, una vez por encuentro con cada cosa
        return [o for o in nuevas if self._sorteo(ctx, ("probar", o.id), p)]

    def _nueva(self, ctx: Contexto, o: Pieza, impulso: Optional[str] = None) -> bool:
        """Si ``o`` cuenta como no probada en este encuentro. Lo no probado en esta vida, siempre. R10, iteración 2 (paso
        4): lo probado cuyo recuerdo se ha perdido vuelve a ser nuevo con la probabilidad de no recordarlo, un sorteo por
        encuentro: la recuperación espontánea de lo habituado (Thompson y Spencer, 1966; Rankin y colaboradores, 2009). Sin
        olvido, lo probado se recuerda entero y no se sortea (la conducta de antes)."""
        recordado = ctx.memoria.recuerdo_probada(o.clase, Relacion.NUTRITIVO, ctx.latido, necesidad=impulso)
        if recordado <= 0.0:
            return True
        clave: Hashable = ("olvidado", impulso, o.clase) if impulso is not None else ("olvidado", o.clase)
        return self._sorteo(ctx, clave, 1.0 - recordado)

    @staticmethod
    def _se_cree_comida(ctx: Contexto, o: Pieza) -> bool:
        """Lo que ya se cree comida (por cualquier fuente, aunque sea para otra necesidad) no es nuevo: no se prueba."""
        p = ctx.memoria.proposicion(o.clase, Relacion.NUTRITIVO)
        return p is not None and p.confianza_en(ctx.latido) >= 0.5

    def _probar(self, ctx: Contexto, comestible: Comestible, urgencia: float, impulso: Optional[str] = None) -> Optional[Propuesta]:
        """Probar una de las cosas nuevas al alcance (una al azar si hay varias), con la urgencia real de la necesidad."""
        candidatos = self._por_probar(ctx, comestible, impulso)
        if not candidatos:
            return None
        o = candidatos[0] if len(candidatos) == 1 else ctx.azar.eleccion(candidatos)
        return Propuesta(Verbo.COMER, o.id, acotar(0.15 + 0.35 * acotar(urgencia)), 0.5, f"probar {o.clase}", clase=o.clase,
                         prueba=True)

    def _nuevas_a_la_vista(self, ctx: Contexto, comestible: Comestible, impulso: Optional[str] = None) -> List[Pieza]:
        """Fase 3, paso 1 (cara i): lo no probado nunca en esta vida que está a la vista y fuera del alcance, con los mismos
        filtros que ``_por_probar`` (neofobia, ni agentes, ni peligro, ni rechazado, ni lo que ya se cree comida), sin
        sorteo. De la más cercana a la más lejana. Vacío con ``ACERCARSE_A_LO_NUEVO`` apagado, si algo está al alcance o (paso 1b,
        ``LO_NUEVO_RESPETA_PELIGRO``) con peligro presente."""
        if not self.ACERCARSE_A_LO_NUEVO or not self.PRIMER_CONTACTO or not ctx.con_experiencia or not ctx.memoria.activa \
                or Verbo.COMER not in ctx.verbos:
            return []
        if self.LO_NUEVO_RESPETA_PELIGRO and peligro_presente(ctx) >= CALMA_PELIGRO:
            return []                        # paso 1b, B.1: con peligro presente no se acerca a lo nuevo
        motor = ctx.cuerpo.motor() if ctx.cuerpo is not None else None
        if motor is not None and not motor.actua_sobre_cosa(Verbo.COMER):
            return []
        aceptables, _ = _al_alcance(ctx, self.rechaza, comestible)
        if aceptables or _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return []
        rel = Relacion.NUTRITIVO
        nuevas = [o for o in objetos(ctx) if not comestible(o) and o.rasgo("agente") < 0.5 and o.rasgo("peligro") < 0.3
                  and not ctx.memoria.peligrosa(o.clase) and not self._se_cree_comida(ctx, o) and not self.rechaza(ctx, o)
                  and ctx.memoria.recuerdo_probada(o.clase, rel, ctx.latido, necesidad=impulso) <= 0.0]
        if any(al_alcance(o) for o in nuevas):
            return []                        # al alcance decide el primer contacto de siempre (``_por_probar``)
        return sorted(nuevas, key=lambda o: (-o.rasgo("proximidad"), o.id))

    def _acercarse_a_lo_nuevo(self, ctx: Contexto, comestible: Comestible, urgencia: float,
                              impulso: Optional[str] = None) -> Optional[Propuesta]:
        """Fase 3, paso 1 (cara i): con probabilidad ``urgencia`` en este latido, ir hacia lo nuevo más cercano a la vista."""
        nuevas = self._nuevas_a_la_vista(ctx, comestible, impulso)
        if not nuevas:
            return None
        o = nuevas[0]
        lugar = _hacia(ctx, o)
        if lugar is None or not ctx.azar.probabilidad(acotar(urgencia)):
            return None
        anotar_cara(ctx, "i", impulso or "")
        return Propuesta(Verbo.MOVER, lugar.id, acotar(0.15 + 0.35 * acotar(urgencia)), 0.5, f"acercarse a lo nuevo: {o.clase}",
                         clase=lugar.clase, prueba=True)

    def _elegible_por_necesidad(self, ctx: Contexto, impulso: str) -> bool:
        comestible = self._comestible(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, comestible)
        return bool(aceptables or rechazados or _aceptables_a_la_vista(ctx, self.rechaza, comestible)) or \
            self._destino_olor(ctx, impulso) is not None or (
                self._intensidad(ctx, impulso) > 0.3 and bool(self._por_probar(ctx, comestible, impulso))) or (
                self._intensidad(ctx, impulso) > UMBRAL_NECESIDAD and bool(self._nuevas_a_la_vista(ctx, comestible, impulso)))

    def _paso_por_necesidad(self, ctx: Contexto, impulso: str) -> str:
        comestible = self._comestible(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, comestible)
        if aceptables and Verbo.COMER in ctx.verbos and self._intensidad(ctx, impulso) > 0.0:
            return COMER
        if _aceptables_a_la_vista(ctx, self.rechaza, comestible):
            return ACERCARSE
        if rechazados and not aceptables:
            return BUSCAR
        if self._destino_olor(ctx, impulso) is not None:
            return ACERCARSE
        if self._intensidad(ctx, impulso) > 0.3 and self._por_probar(ctx, comestible, impulso):
            return PROBAR
        if self._intensidad(ctx, impulso) > UMBRAL_NECESIDAD and self._nuevas_a_la_vista(ctx, comestible, impulso):
            return PROBAR
        return BUSCAR

    def _actuar_por_necesidad(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        impulso = str(estrategia.carga["impulso"])
        ganas = 0.25 + 0.75 * self._intensidad(ctx, impulso)     # como ``apetito``, con la intensidad del impulso de origen
        comestible = self._comestible(ctx, impulso)
        paso = estrategia.carga.get("paso")
        if paso == PROBAR:
            probar = self._probar(ctx, comestible, self._intensidad(ctx, impulso), impulso)
            if probar is not None or not self.ACERCARSE_A_LO_NUEVO:
                return probar
            return self._acercarse_a_lo_nuevo(ctx, comestible, self._intensidad(ctx, impulso), impulso)
        if paso == COMER:
            aceptables, _ = _al_alcance(ctx, self.rechaza, comestible)
            cerca = mejor(aceptables, lambda o: Valoracion.sesgada(max(   # orden: k + (1 − k)·a (H.14)
                self._deseo(ctx, o), ctx.memoria.valor_accion(Verbo.COMER, o.clase, ctx.latido, necesidad=impulso)
            ), Valoracion.activacion_de(ctx, o)) - o.rasgo("peligro"))
            if cerca is not None:
                return Propuesta(Verbo.COMER, cerca.id, acotar(0.35 + 0.6 * ganas), 0.7, f"comer {cerca.clase}", clase=cerca.clase)
        if paso == ACERCARSE:
            def clave_vista(o: Pieza) -> float:   # orden: (k + (1 − k)·a)·proximidad − peligro (H.14)
                k = max(self._deseo(ctx, o), ctx.memoria.valor_accion(Verbo.COMER, o.clase, ctx.latido, necesidad=impulso))
                return Valoracion.sesgada(k, Valoracion.activacion_de(ctx, o)) * o.rasgo("proximidad") - o.rasgo("peligro")

            vista = mejor(_aceptables_a_la_vista(ctx, self.rechaza, comestible), clave_vista)
            if vista is not None:
                # el lector (H.14): con algo a la vista que satisface el impulso, lo recordado compite con ello (orden)
                recordada = self._recordada(ctx, impulso)
                if recordada is not None and recordada[0] > clave_vista(vista):
                    _, meta, clase, s = recordada
                    lugar = _hacia_pos(ctx, meta)
                    if lugar is not None:
                        return Propuesta(Verbo.MOVER, lugar.id, acotar(0.25 + 0.6 * ganas * s), 0.6,
                                         f"acercarse a {clase} (recordada)", clase=lugar.clase)
                lugar = _hacia(ctx, vista)
                if lugar is not None:
                    a = self._apetencia(ctx, vista)
                    s_ap = float(a.carga["satisface"].get(impulso, 0.0)) if a is not None else 0.0
                    s = max(s_ap, ctx.memoria.valor_accion(Verbo.COMER, vista.clase, ctx.latido, necesidad=impulso))
                    return Propuesta(Verbo.MOVER, lugar.id, acotar(0.25 + 0.6 * ganas * s), 0.6, f"acercarse a {vista.clase}", clase=lugar.clase)
            destino = self._destino_olor(ctx, impulso)
            if destino is not None:
                ar = acotar(0.25 + 0.6 * ganas * destino.rasgo("nutritivo"))
                return Propuesta(Verbo.MOVER, destino.id, ar, 0.6, "acercarse a la comida", clase=destino.clase)
        if paso in (BUSCAR, ACERCARSE):
            otro = mejor([lugar for lugar in _lugares_permitidos(ctx) if lugar.rasgo("peligro") < 0.5],
                         lambda lugar: lugar.rasgo("novedad") - lugar.rasgo("peligro"))
            if otro is not None:
                return Propuesta(Verbo.MOVER, otro.id, acotar(0.2 + 0.3 * ganas), 0.5, "buscar comida en otro sitio", clase=otro.clase)
        return None

    # --- conducta -----------------------------------------------------------------------------
    def _habituales_a_la_vista(self, ctx: Contexto) -> List[Pieza]:
        """3a: lo que en este encuentro cuenta como comestible solo por el hábito (sin el rasgo ``nutritivo``), a la vista
        y fuera del alcance."""
        return [o for o in _aceptables_a_la_vista(ctx, self.rechaza, self._con_habito(ctx, self._comible(ctx))) if not _nutritivo(o)]

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        if self._fase_estando(ctx, impulso) is not None:
            return True
        if self._por_necesidad(ctx):
            return self._elegible_por_necesidad(ctx, impulso)
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, self._con_habito(ctx, self._comible(ctx)))
        return bool(aceptables or rechazados) or _destino_comida(ctx) is not None or bool(self._habituales_a_la_vista(ctx)) \
            or (ctx.soma.hambre() > 0.0 and bool(self._por_probar(ctx, self._comible(ctx)))) \
            or (ctx.soma.hambre() > 0.0 and bool(self._nuevas_a_la_vista(ctx, self._comible(ctx))))

    def _vale_mas_lejos(self, ctx: Contexto, cerca: Optional[Pieza]) -> bool:
        """La ganancia neta (``GANANCIA_NETA``): si el mejor destino de comida (``_destino_comida``, con su clave
        ``nutritivo − 1,5·peligro``) vale más que comer ``cerca`` ya, con la clave de COMER (``nutritivo − peligro``) y el
        ``nutritivo`` descontado por su distancia como en el gradiente de ``Valoracion``: nutritivo·(1 − d/alcance). Sin
        espacio, sin posiciones o sin destino, False (se come como siempre). Con un solo valor por clase nunca es True:
        un lugar no acerca a nada a menos de distancia 1, así que no vale más que lo que está al alcance. Es orden
        (opción B, H.14): los dos valores son los ordenados (``Valoracion.orden_cosa`` y ``Valoracion.orden_lugar``)."""
        if not self.GANANCIA_NETA or cerca is None or not ctx.espacio.con_espacio:
            return False
        destino = _destino_comida(ctx)
        if destino is None:
            return False
        aqui, pos = _yo(ctx), _posicion(ctx, cerca.id)   # la posición percibida (las piezas de ``objetos`` no la llevan)
        d = ctx.espacio.distancia(aqui, pos) if aqui is not None and pos is not None else None
        if d is None:
            return False
        neto = Valoracion.orden_cosa(ctx, cerca) * (1.0 - d / ctx.perfil.escala.alcance_gradiente) - cerca.rasgo("peligro")
        return Valoracion.orden_lugar(ctx, destino) - 1.5 * destino.rasgo("peligro") > neto

    def paso(self, ctx: Contexto, estrategia: Pieza) -> str:
        fase = self._fase_estando(ctx, str(estrategia.carga["impulso"]))
        if fase is not None:
            return fase
        if self._por_necesidad(ctx):
            return self._paso_por_necesidad(ctx, str(estrategia.carga["impulso"]))
        aceptables, rechazados = _al_alcance(ctx, self.rechaza, self._con_habito(ctx, self._comible(ctx)))
        if aceptables and Verbo.COMER in ctx.verbos and ctx.soma.alimentacion < 95.0 and not self._vale_mas_lejos(
                ctx, mejor(aceptables, lambda o: Valoracion.orden_cosa(ctx, o) - o.rasgo("peligro"))):
            return COMER
        if rechazados and not aceptables:
            return ACERCARSE if _aceptables_a_la_vista(ctx, self.rechaza, self._comible(ctx)) else BUSCAR
        if _destino_comida(ctx) is not None or self._habituales_a_la_vista(ctx):
            return ACERCARSE
        if ctx.soma.hambre() > 0.0 and self._por_probar(ctx, self._comible(ctx)):
            return PROBAR
        if ctx.soma.hambre() > 0.0 and self._nuevas_a_la_vista(ctx, self._comible(ctx)):
            return PROBAR
        return BUSCAR

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        if estrategia.carga.get("paso") in (PONERSE, ESTAR):
            return self._actuar_estando(ctx, str(estrategia.carga["impulso"]), str(estrategia.carga["paso"]))
        if self._por_necesidad(ctx):
            return self._actuar_por_necesidad(ctx, estrategia)
        paso = estrategia.carga.get("paso")
        if paso == PROBAR:
            probar = self._probar(ctx, self._comible(ctx), ctx.soma.hambre())
            if probar is not None or not self.ACERCARSE_A_LO_NUEVO:
                return probar
            return self._acercarse_a_lo_nuevo(ctx, self._comible(ctx), ctx.soma.hambre())
        if paso == COMER:
            aceptables, _ = _al_alcance(ctx, self.rechaza, self._con_habito(ctx, self._comible(ctx)))
            cerca = mejor(aceptables, lambda o: Valoracion.orden_cosa(ctx, o) - o.rasgo("peligro"))   # orden (H.14)
            if cerca is not None:
                motivo = f"comer {cerca.clase}" + ("" if _nutritivo(cerca) else " (hábito)")
                return Propuesta(Verbo.COMER, cerca.id, acotar(0.35 + 0.6 * apetito(ctx)), 0.7, motivo, clase=cerca.clase)
        if paso == ACERCARSE:
            _, rechazados = _al_alcance(ctx, self.rechaza, self._comible(ctx))
            vista = mejor(_aceptables_a_la_vista(ctx, self.rechaza, self._comible(ctx)),   # orden (H.14)
                          lambda o: Valoracion.orden_cosa(ctx, o) * o.rasgo("proximidad") - o.rasgo("peligro"))
            if rechazados and vista is not None:
                lugar = _hacia(ctx, vista)
                if lugar is not None:
                    ar = acotar(0.25 + 0.6 * apetito(ctx) * vista.rasgo("nutritivo"))
                    return Propuesta(Verbo.MOVER, lugar.id, ar, 0.6, f"acercarse a {vista.clase}", clase=lugar.clase)
            destino = _destino_comida(ctx)
            if destino is not None:
                ar = acotar(0.25 + 0.6 * apetito(ctx) * destino.rasgo("nutritivo"))
                return Propuesta(Verbo.MOVER, destino.id, ar, 0.6, "acercarse a la comida", clase=destino.clase)
            habitual = mejor(self._habituales_a_la_vista(ctx), lambda o: o.rasgo("proximidad") - o.rasgo("peligro"))
            if habitual is not None:        # 3a: hacia lo que el hábito toma por comida, con la fuerza de su valor
                lugar = _hacia(ctx, habitual)
                if lugar is not None:
                    v = ctx.memoria.valor_accion(Verbo.COMER, habitual.clase, ctx.latido)
                    ar = acotar(0.25 + 0.6 * apetito(ctx) * v)
                    return Propuesta(Verbo.MOVER, lugar.id, ar, 0.6, f"acercarse a {habitual.clase} (hábito)", clase=lugar.clase)
        if paso == BUSCAR:
            otro = mejor([lugar for lugar in _lugares_permitidos(ctx) if lugar.rasgo("peligro") < 0.5],
                         lambda lugar: lugar.rasgo("novedad") - lugar.rasgo("peligro"))
            if otro is not None:
                return Propuesta(Verbo.MOVER, otro.id, acotar(0.2 + 0.3 * apetito(ctx)), 0.5, "buscar comida en otro sitio", clase=otro.clase)
        return None
