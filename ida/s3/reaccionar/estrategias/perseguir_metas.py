"""Estrategia PerseguirMetas para S3."""

from typing import Any, Dict, List, Optional, Tuple, cast

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import ConPropuestas
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s3.comun import (
    Paso,
    _cantidad,
    _cosas,
    acercarse_a_clase,
    delante,
    desplazamientos_a_clase,
    inventario,
    ir_por_el_mapa,
)
from ida.s3.comun import SABER
from ida.s3.interpretar.requisito import Requisitos, cargando, por_probar
from ida.sistemas.motivacion import calma
from ida.sistemas.piezas import al_alcance, lugares, mejor


class PerseguirMetas(ConPropuestas):
    """Estrategia general de S3 para la intención «progresar» (paso 5): encadena requisitos hacia atrás desde
    las metas que declara el manual del mundo. No sabe qué es nada: trabaja con (verbo, objetivo) →
    requisitos → efecto. Con ``memoria.metas`` vacía (un mundo sin manual) no es elegible.

    - Para cada meta pendiente busca la primera acción ejecutable que la acerca (``_resolver``) y propone la
      de menor coste: submetas pendientes más distancia a la instancia objetivo, más los fallos esperados de
      la acción, 1 / tasa − 1 (``Memoria.tasa_estimada``). Una acción cuyo efecto puede salir (manual o
      experiencia) no se bloquea por fallos seguidos: su coste crece con ellos.
    - No persigue metas de ATACAR (lo arbitra Seguridad) ni de DORMIR (no decide cuándo dormir): son metas
      del manual, pero se cumplen por otras vías.
    - G3-b, plan parcial: si lo que falta llevar tiene plan y solo algún sitio (``requiere_cerca``) no lo tiene, el primer
      paso es el de lo que se lleva; el sitio se deja para la exploración y suma el coste de buscarlo
      (``Escala.coste_sin_productor``). Si lo que falta llevar no tiene plan, ningún paso: ir antes al sitio obligaría a
      volver.
    - G3-a: si se lleva algo que estorba a la acción (``Requisitos.estorba``) y el cuerpo puede soltar, el primer paso es
      soltarlo, delante si no hay ninguna cosa; si la hay, antes se mueve a un lugar contiguo.
    - **M6b, balbuceo de curiosidad.** Sirve también a la intención «saber» (reducir la incertidumbre): en calma
      (``motivacion.calma``), balbuceo motor (5.2 c; G3-b, explorar manipulando), sin necesidad de metas (``_jugar``):
      cada ``CADA_EXPLORACION`` latidos elige una cosa a la vista (la de delante primero) y una acción cuyo efecto no conoce
      en esta vida, va hacia ella y la prueba, de ``VERBOS_PROBAR`` (COGER y USAR, las
      que aprende la sección «requisitos») y solo si el cuerpo tiene un acto propio para ella sobre una cosa
      (``Motor.actua_sobre_cosa``). Lo que aprende la sección del resultado (un requisito si tuvo efecto, un intento si no)
      es el freno: cada (verbo, clase, lo que se lleva) se prueba una vez (M6-1b). Su fuerza es la curiosidad del soma
      (``Soma.curiosidad``, M6-2): se prueba con más empuje mientras el mundo enseña. Inspirado en la manipulación
      exploratoria y el juego con objetos: se manipula lo que no se conoce sin que haga falta para nada (Berlyne, 1960;
      Power, 2000). Antes de M6b, este balbuceo solo ocurría con metas de «progresar» sin plan. **M6c, el juego cede
      ante la tarea** (``_tarea_en_marcha``): no es elegible mientras una necesidad o intención activa tenga un plan de S3
      o su balbuceo de G3-b sea elegible (explotar con camino conocido, explorar sin él; inspirado en Daw y colaboradores,
      2006). Sin manual no hay metas y no cambia nada.
    - Al servicio de una necesidad sin plan (G3-b), el balbuceo también es elegible y prueba sobre todas las cosas al
      alcance, la de delante primero: el animal hambriento encerrado manipula lo que le rodea hasta dar con lo que abre
      (Thorndike, 1898); aprender lo que cada cosa permite hacer (Gibson, 1979).

    **Al servicio de una necesidad de S1 (G3).** Sirve también al impulso de una necesidad con rasgo (el hambre, con
    ``nutritivo``), sin depender de «progresar», pero solo cuando esa necesidad no puede saciarse directamente: es
    elegible si no hay a la vista nada (cosa o lugar) con el rasgo de la necesidad (≥ ``COMESTIBLE``; si lo hay, se
    encarga S1: la necesidad se sacia directamente) y hay una meta pendiente que el manual dice que la sacia
    (``Meta.necesidad``) con un primer paso. Entonces solo persigue esas metas y su arousal sale de la urgencia de la necesidad
    (``urgencia``, como la de ``Alimentarse`` al acercarse), no del 0,5 fijo. Referente: la conducta dirigida a metas
    sirve a los impulsos y aparece cuando la respuesta directa no basta (Balleine y Dickinson, 1998).
    """

    nombre = "perseguir_metas"
    impulsos = ("progresar",)
    prioridad = 10
    agotable = False
    PROFUNDIDAD = 5
    AROUSAL = 0.5
    CADA_EXPLORACION = 5          # latidos entre pruebas de efectos
    VERBOS_PLAN = (Verbo.USAR, Verbo.COGER, Verbo.COMER)
    VERBOS_PROBAR = (Verbo.COGER, Verbo.USAR)   # G3-b: las acciones sobre una cosa cuyo efecto aprende S3 (requisitos)
    SIN_ACERCARSE = 8             # propuestas seguidas de MOVER al mismo destino sin que baje la distancia...
    APARCAR = 30                  # ...que lo dejan aparcado durante estos latidos
    COMESTIBLE = 0.3              # rasgo a partir del cual algo a la vista sacia directamente (el criterio de S3 · Impulso)

    def __init__(self) -> None:
        super().__init__()
        self._aparcados: Dict[str, int] = {}          # destino -> latido hasta el que no se elige
        self._prueba: Optional[Tuple[Verbo, str, Optional[str]]] = None   # M6b: la prueba de curiosidad en curso
        self._tarea_latido: Optional[Tuple[int, bool]] = None              # M6c: (latido, si hay tarea en marcha)
        self._seguimiento: Tuple[str, Optional[int], int] = ("", None, 0)   # destino, mejor distancia, propuestas sin bajar
        self._costes_unidad: Dict[Tuple[int, str], float] = {}           # (latido, objeto) -> pasos para una unidad
        self._lote_en_curso: Optional[Tuple[str, frozenset]] = None       # 14.2: (estación, metas) del lote elegido
        self._rutas_mapa: Dict[Tuple[int, str, frozenset], Optional[Paso]] = {}   # (latido, clase, aparcados) -> paso por el mapa

    def _excluir(self, ctx: Contexto) -> frozenset:
        return frozenset(d for d, hasta in self._aparcados.items() if ctx.latido < hasta)

    def _vigilar(self, ctx: Contexto, paso: Paso) -> None:
        """Antibloqueo general: si las últimas ``SIN_ACERCARSE`` propuestas fueron MOVER hacia el mismo destino y la
        distancia no ha bajado, ese destino queda aparcado ``APARCAR`` latidos."""
        if paso.verbo != Verbo.MOVER or not paso.destino:
            self._seguimiento = ("", None, 0)
            return
        destino, mejor_d, n = self._seguimiento
        if destino != paso.destino:
            self._seguimiento = (paso.destino, paso.distancia, 0)
            return
        if paso.distancia is not None and (mejor_d is None or paso.distancia < mejor_d):
            self._seguimiento = (destino, paso.distancia, 0)
            return
        n += 1
        if n >= self.SIN_ACERCARSE:
            self._aparcados[destino] = ctx.latido + self.APARCAR
            self._seguimiento = ("", None, 0)
        else:
            self._seguimiento = (destino, mejor_d, n)

    @staticmethod
    def _requisitos(ctx: Contexto) -> Optional[Requisitos]:
        if ctx.memoria.tiene_seccion("requisitos"):
            return cast(Requisitos, ctx.memoria.seccion("requisitos"))
        return None

    def sirve(self, impulso: str, rasgo: Optional[str]) -> bool:
        """«progresar»; desde G3, el impulso de cualquier necesidad con rasgo, y desde M6b, la intención «saber» (lo filtra
        ``elegible``)."""
        return impulso in self.impulsos or rasgo is not None or impulso == SABER

    @staticmethod
    def urgencia(ctx: Contexto, impulso: str) -> float:
        """Arousal al servicio de una necesidad: el de ``Alimentarse`` al acercarse a la comida, con la intensidad del
        impulso de origen (0,25 + 0,6 · ganas, ganas = 0,25 + 0,75 · intensidad)."""
        imp = ctx.onda.ef("Impulso").get(impulso)
        intensidad = float(imp.carga["intensidad"]) if imp is not None else 0.0
        return acotar(0.25 + 0.6 * (0.25 + 0.75 * intensidad))

    def _directo(self, ctx: Contexto, impulso: str) -> bool:
        """Si la necesidad puede saciarse directamente: algo a la vista (cosa o lugar) con su rasgo."""
        rasgo = next((n.rasgo for n in ctx.perfil.necesidades if n.nombre == impulso), None)
        if rasgo is None:
            return True                      # sin rasgo no se sabe qué la sacia: no es de este planificador
        return any(p.rasgo(rasgo) >= self.COMESTIBLE for p in ctx.onda.ev("Exterocepcion").values())

    def _metas_necesidad(self, ctx: Contexto, impulso: str) -> List[Tuple[Verbo, str]]:
        """Metas pendientes que sacian la necesidad ``impulso`` según el manual (``Meta.necesidad``)."""
        req = self._requisitos(ctx)
        if req is None:
            return []
        return [clave for clave, m in req.metas.items()
                if not m.conseguida and m.necesidad == impulso and (m.verbo in self.VERBOS_PLAN or m.emparejar)]

    def _plan_necesidad(self, ctx: Contexto, impulso: str) -> Optional[Tuple[Paso, str]]:
        """El primer paso más barato de las metas que sacian ``impulso`` (y su meta), o None."""
        req = self._requisitos(ctx)
        inv = inventario(ctx)
        mejor_paso: Optional[Tuple[Paso, str]] = None
        for clave in self._metas_necesidad(ctx, impulso):
            meta = req.metas.get(clave) if req is not None else None
            paso = self._resolver_emparejar(ctx) if (meta is not None and meta.emparejar) else self._resolver(ctx, clave, inv, frozenset(), 0)
            if paso is not None and (mejor_paso is None or paso.coste < mejor_paso[0].coste):
                mejor_paso = (paso, clave[1])
        return mejor_paso

    def _resolver_emparejar(self, ctx: Contexto) -> Optional[Paso]:
        """G4b (igualación demorada a la muestra, memoria de trabajo prefrontal): recuerda los objetos vistos en el mapa
        del cuerpo, inhibe acercarse a un par de elección (dos objetos de clases distintas próximos) mientras no se haya
        observado una coincidencia (dos instancias de la misma clase) y, en cuanto la hay, navega hacia la instancia de
        elección evitando el distractor."""
        req = self._requisitos(ctx)
        cuerpo = getattr(ctx, "cuerpo", None)
        if req is None or cuerpo is None or not req.claves_inventario:
            return None
        espacio = ctx.espacio
        vistos = espacio.recordados(ctx, set(req.claves_inventario))
        # Pares de elección: dos objetos de clases distintas próximos entre sí (distancia <= 4)
        eleccion = set()
        for i, (p1, c1) in enumerate(vistos):
            for p2, c2 in vistos[i + 1:]:
                if c1 != c2:
                    d = espacio.distancia(p1, p2)
                    if d is not None and d <= 4:
                        eleccion.add(p1)
                        eleccion.add(p2)
        por_clase: Dict[str, List[Any]] = {}
        for p, c in vistos:
            por_clase.setdefault(c, []).append(p)
        emparejada = next(((c, ps) for c, ps in sorted(por_clase.items()) if len(ps) >= 2), None)
        lugs = lugares(ctx)
        if emparejada is not None:
            clase_m, ps = emparejada
            p_meta = next((p for p in ps if p in eleccion), ps[-1])
            evitar = frozenset(v for p, c in vistos if p in eleccion and c != clase_m for v in espacio.contiguos(p))
            excluir = frozenset(f"{clase_m}@{p[0]}_{p[1]}" for p in ps if p != p_meta)
            ruta = cuerpo.ir_por_el_mapa(ctx, clase_m, 0.8, excluir, evitar=evitar)
            if ruta is not None:
                primero, d, destino = ruta
                puerta = next((l for l in lugs if tuple(l.carga.get("datos", {}).get("pos") or ()) == primero
                               and l.rasgo("peligro") < 0.5), None)
                if puerta is not None:
                    return Paso(Verbo.MOVER, puerta.id, puerta.clase, float(d), 0.8,
                                [f"emparejar {clase_m} (mapa, {d} pasos)"], destino=destino, distancia=d)
        # Sin coincidencia aún: inhibir acercarse al par de elección y explorar la frontera
        evitar = frozenset(v for p in eleccion for v in espacio.contiguos(p))
        frontera_id = espacio.ir_a_la_frontera(ctx, evitar=evitar)
        if frontera_id is not None:
            puerta = next((l for l in lugs if l.id == frontera_id and l.rasgo("peligro") < 0.5), None)
            if puerta is not None:
                return Paso(Verbo.MOVER, puerta.id, puerta.clase, 1.0, 0.7, ["emparejar: buscar muestra en frontera"],
                            destino=puerta.id)
        # Ya en la frontera (p. ej. al nacer de espaldas a la muestra): mirar lo por_ver o el vecino más nuevo seguro
        seguros = [l for l in lugs if l.rasgo("peligro") < 0.5
                   and tuple(l.carga.get("datos", {}).get("pos") or ()) not in evitar]
        if not seguros:
            return None
        por_ver = [l for l in seguros if (l.carga.get("datos") or {}).get("por_ver")]
        elegido = mejor(por_ver, lambda l: l.rasgo("novedad")) if por_ver else mejor(seguros, lambda l: l.rasgo("novedad"))
        if elegido is None:
            return None
        return Paso(Verbo.MOVER, elegido.id, elegido.clase, 1.0, 0.6, ["emparejar: buscar muestra"], destino=elegido.id)

    def _probar_por(self, ctx: Contexto, impulso: str) -> bool:
        """G3-b: sin plan para la necesidad pero con metas que la sacian, toca probar algo (``_explorar_efectos``)."""
        return (not ctx.latido % self.CADA_EXPLORACION and bool(self._metas_necesidad(ctx, impulso))
                and self._probar(ctx, alrededor=True) is not None)

    def _tiene_emparejar(self, ctx: Contexto) -> bool:
        req = self._requisitos(ctx)
        return req is not None and any(not m.conseguida and m.emparejar for m in req.metas.values())

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        if impulso == SABER:                  # M6b: el balbuceo de curiosidad, en calma y si hay algo que no se sabe usar
            if bool(ctx.con_experiencia) and self._tiene_emparejar(ctx) and self._resolver_emparejar(ctx) is not None:
                return True
            return (bool(ctx.con_experiencia) and calma(ctx) and (self._prueba_vigente(ctx) or bool(self._que_probar(ctx)))
                    and not self._tarea_en_marcha(ctx))
        if impulso not in self.impulsos:      # G3: al servicio de una necesidad de S1
            return bool(ctx.con_experiencia) and not self._directo(ctx, impulso) and (
                self._plan_necesidad(ctx, impulso) is not None or self._probar_por(ctx, impulso))
        req = self._requisitos(ctx)
        metas = req.metas if req is not None else {}
        return bool(ctx.con_experiencia) and (
            any(not m.conseguida and (m.verbo in self.VERBOS_PLAN or m.emparejar) for m in metas.values())
            or bool(self._peticiones(ctx, inventario(ctx))))

    @staticmethod
    def _peticiones(ctx: Contexto, inv: Dict[str, float]) -> List[Pieza]:
        """Metas instrumentales pendientes (piezas ``Peticion`` de este latido): lo pedido que aún no se tiene."""
        return [p for _, p in sorted(ctx.onda.ef("Peticion").items()) if inv.get(str(p.carga["objeto"]), 0.0) < float(p.carga["cantidad"])]

    def conseguir(self, ctx: Contexto, objeto: str, inv: Dict[str, float]) -> Optional[Paso]:
        """Primer paso del plan más barato para tener una unidad más de ``objeto``: la mejor de las acciones cuyo efecto
        lo da (requisitos), resuelta hacia atrás como cualquier carencia de inventario. None si nada lo da."""
        req = self._requisitos(ctx)
        reqs = req.requisitos if req is not None else {}
        productoras = sorted((k for k, q in reqs.items() if q.efecto.get(objeto, 0) > 0),
                             key=lambda k: (k[0].value, k[1]))
        pasos = [p for p in (self._resolver(ctx, k, inv, frozenset(), 0) for k in productoras) if p is not None]
        return min(pasos, key=lambda q: q.coste) if pasos else None

    def decidir(self, ctx: Contexto, estrategia: Optional[Pieza] = None) -> None:
        impulso = str(estrategia.carga.get("impulso", "")) if estrategia is not None else ""
        if impulso == SABER:                   # M6b: el balbuceo de curiosidad, sin metas, con la fuerza de la curiosidad
            if self._tiene_emparejar(ctx):
                paso_m = self._resolver_emparejar(ctx)
                if paso_m is not None:
                    self._vigilar(ctx, paso_m)
                    motivo = "metas (saber): " + " ← ".join(paso_m.motivo)
                    self.proponer(ctx, paso_m.verbo, paso_m.objetivo, self.AROUSAL, paso_m.confianza, motivo,
                                  clase=paso_m.clase, **paso_m.datos)
                    return
            if calma(ctx) and not self._tarea_en_marcha(ctx):
                self._jugar(ctx)
            else:
                self._prueba = None
            return
        if impulso and impulso not in self.impulsos:      # G3: al servicio de una necesidad de S1
            plan = self._plan_necesidad(ctx, impulso)
            if plan is not None:
                primero, meta_n = plan
                self._vigilar(ctx, primero)
                motivo = f"metas ({impulso}): " + meta_n + "".join(f" ← {m}" for m in primero.motivo)
                self.proponer(ctx, primero.verbo, primero.objetivo, self.urgencia(ctx, impulso), primero.confianza, motivo,
                              clase=primero.clase, **primero.datos)
            elif self._metas_necesidad(ctx, impulso):     # G3-b: sin plan, probar lo que no se sabe usar
                self._explorar_efectos(ctx, alrededor=True)
            return
        inv = inventario(ctx)
        mejor_paso: Optional[Paso] = None
        meta_mejor = ""
        resueltas: List[Tuple[Verbo, str]] = []
        req = self._requisitos(ctx)
        metas = req.metas if req is not None else {}
        for meta in metas.values():
            if meta.conseguida or (meta.verbo not in self.VERBOS_PLAN and not meta.emparejar):
                continue
            paso = self._resolver_emparejar(ctx) if meta.emparejar else self._resolver(ctx, (meta.verbo, meta.objetivo), inv, frozenset(), 0)
            if paso is None:
                continue
            resueltas.append((meta.verbo, meta.objetivo))
            if mejor_paso is None or paso.coste < mejor_paso.coste:
                mejor_paso, meta_mejor = paso, meta.objetivo
        if mejor_paso is not None:
            # Deuda 14.2: un lote en curso sigue hasta tener todo su material junto a la estación (o hasta dejar de valer);
            # uno nuevo se elige si su coste por meta es menor que el de la meta suelta más barata.
            lote = self._mejor_lote(ctx, resueltas, inv, self._lote_en_curso) if self._lote_en_curso else None
            if lote is None:
                self._lote_en_curso = None
                lote = self._mejor_lote(ctx, resueltas, inv)
                if lote is not None and lote[1] >= mejor_paso.coste:
                    lote = None
            if lote is not None:
                mejor_paso, meta_mejor = lote[0], lote[2]
                self._lote_en_curso = lote[3]
        if mejor_paso is not None:
            self._vigilar(ctx, mejor_paso)
            motivo = "metas: " + meta_mejor + "".join(f" ← {m}" for m in mejor_paso.motivo)
            self.proponer(ctx, mejor_paso.verbo, mejor_paso.objetivo, self.AROUSAL, mejor_paso.confianza, motivo,
                          clase=mejor_paso.clase, **mejor_paso.datos)
        self._atender_peticiones(ctx, inv)

    def _atender_peticiones(self, ctx: Contexto, inv: Dict[str, float]) -> None:
        """Metas instrumentales (``Peticion``): para cada objeto pedido que falta, el primer paso para conseguirlo, con el
        arousal de quien lo pide (la urgencia de su impulso). Compite en el Tribunal con lo demás."""
        for p in self._peticiones(ctx, inv):
            objeto = str(p.carga["objeto"])
            sin = {**inv, objeto: 0.0}        # una unidad más, aunque ya se tenga alguna
            paso = self.conseguir(ctx, objeto, sin)
            if paso is None:
                continue
            motivo = f"{p.carga['origen']}: pide {objeto}" + "".join(f" ← {m}" for m in paso.motivo)
            if p.carga.get("motivo"):
                motivo += f" · {p.carga['motivo']}"
            self.proponer(ctx, paso.verbo, paso.objetivo, float(p.carga["urgencia"]), paso.confianza, motivo,
                          clase=paso.clase, **paso.datos)

    def _resolver(self, ctx: Contexto, accion: Tuple[Verbo, str], inv: Dict[str, float], visitado: frozenset,
                  prof: int) -> Optional[Paso]:
        req = self._requisitos(ctx)
        bloqueada = req.bloqueada(*accion) if req is not None else False
        if prof > self.PROFUNDIDAD or accion in visitado or bloqueada:
            return None
        visitado = visitado | {accion}
        r = req.requisitos.get(accion) if req is not None else None
        faltan_inv = {k: (n or 1) - inv.get(k, 0.0) for k, n in (r.requiere_inventario if r else {}).items()
                      if inv.get(k, 0.0) < (n or 1)}
        faltan_cerca = []
        for c in sorted(r.requiere_cerca if r else ()):
            if r is None or not any(r.cerca_basta(c, d, ctx.espacio) for d in desplazamientos_a_clase(ctx, c)):
                faltan_cerca.append(c)
        estorba = req.estorba(*accion, inv) if req is not None and Verbo.SOLTAR in ctx.verbos else set()
        if not faltan_inv and not faltan_cerca and not estorba:
            return self._ejecutar(ctx, accion, r)
        # Cada carencia necesita su propio plan; si alguna no lo tiene, la acción no es alcanzable. Se ejecuta
        # primero la carencia más barata y el coste es la suma de todas. G3-b, plan parcial: si lo que falta llevar tiene
        # plan y solo algún sitio no lo tiene, se da el primer paso de lo que se lleva y el sitio se deja para la exploración,
        # con el coste de buscarlo (``Escala.coste_sin_productor``).
        planes: List[Paso] = []
        sin_plan: List[str] = []

        def mejor_de(opciones: List[Optional[Paso]], texto: str) -> Optional[Paso]:
            validas = [p for p in opciones if p is not None]
            if not validas:
                return None
            p = min(validas, key=lambda q: q.coste)
            p.coste += 1.0
            p.motivo.insert(0, texto)
            return p

        for item in sorted(faltan_inv):
            productoras = sorted((k for k, q in (req.requisitos if req else {}).items() if q.efecto.get(item, 0) > 0), key=lambda k: (k[0].value, k[1]))
            p = mejor_de([self._resolver(ctx, k, inv, visitado, prof + 1) for k in productoras], f"falta {item}")
            if p is None:
                return None
            planes.append(p)
        for clase in faltan_cerca:
            # Ir a una que se ve o se recuerda (mapa local, con el coste de la ruta) frente a producir otra, con el coste de
            # reponer lo que consume. Así no se coloca una nueva mientras ir a la conocida cueste menos.
            colocadoras = sorted((k for k, q in (req.requisitos if req else {}).items() if clase in q.aparece), key=lambda k: (k[0].value, k[1]))
            confianza = r.confianza if r else 0.5
            opciones = [acercarse_a_clase(ctx, clase, confianza, self._excluir(ctx)), self._por_el_mapa(ctx, clase, confianza)]
            opciones += [self._con_consumo(ctx, k, self._resolver(ctx, k, inv, visitado, prof + 1), inv, visitado, prof)
                         for k in colocadoras]
            p = mejor_de(opciones, f"falta cerca {clase}")
            if p is None:
                sin_plan.append(clase)
                continue
            planes.append(p)
        if sin_plan and not faltan_inv:       # sin nada que llevar, ningún primer paso sirve: lo busca la exploración
            return None
        buscar = ctx.perfil.escala.coste_sin_productor * len(sin_plan)
        if estorba:                       # G3-a: primero se suelta lo que estorba; el coste cuenta también las carencias
            soltar = self._soltar(ctx, sorted(estorba)[0], r.confianza if r else 0.5)
            if soltar is None:
                return None
            soltar.coste += 1.0 + sum(q.coste for q in planes) + buscar
            return soltar
        # Primero lo que se lleva (inventario) y después el sitio: ir junto a algo antes de tener lo que se usa allí obliga a
        # volver. El coste cuenta todas las carencias.
        primero = min(planes[:len(faltan_inv)] or planes, key=lambda q: q.coste)
        primero.coste = sum(q.coste for q in planes) + buscar
        primero.motivo += [f"sin plan cerca {c}" for c in sin_plan]
        return primero

    @staticmethod
    def _soltar(ctx: Contexto, objeto: str, confianza: float) -> Optional[Paso]:
        """G3-a: soltar ``objeto`` delante si ahí no hay ninguna cosa percibida; si la hay, moverse antes a un lugar contiguo
        sin peligro (el más nuevo). None si no hay adónde."""
        texto = f"estorba {objeto}"
        d = delante(ctx)
        if d is None or not any(p.id == d["id"] for p in _cosas(ctx)):
            return Paso(Verbo.SOLTAR, objeto, objeto, 0.0, confianza, [texto])
        sitio = mejor([lugar for lugar in lugares(ctx) if lugar.rasgo("peligro") < 0.5], lambda lugar: lugar.rasgo("novedad"))
        if sitio is None:
            return None
        return Paso(Verbo.MOVER, sitio.id, sitio.clase, 1.0, confianza, [texto, f"delante {d['clase']}"])

    def _con_consumo(self, ctx: Contexto, accion: Tuple[Verbo, str], paso: Optional[Paso], inv: Dict[str, float],
                     visitado: frozenset, prof: int) -> Optional[Paso]:
        """Producir algo cuesta también reponer lo que consume: lo que su efecto aprendido resta del inventario
        (``Requisito.efecto`` negativo), por el coste de conseguir cada unidad. Sin experiencia de su efecto, nada."""
        req = self._requisitos(ctx)
        r = req.requisitos.get(accion) if req is not None else None
        if paso is None or r is None:
            return paso
        for k, d in sorted(r.efecto.items()):
            if d < 0:
                paso.coste += -d * self._coste_unidad(ctx, k, inv, visitado | {accion}, prof + 1)
        return paso

    def _coste_unidad(self, ctx: Contexto, objeto: str, inv: Dict[str, float], visitado: frozenset, prof: int) -> float:
        """Pasos estimados para conseguir una unidad de ``objeto`` desde cero (el plan más barato de sus productoras)."""
        clave = (ctx.latido, objeto)
        if clave not in self._costes_unidad:
            if len(self._costes_unidad) > 200:
                self._costes_unidad.clear()
            sin = {**inv, objeto: 0.0}
            req = self._requisitos(ctx)
            reqs = req.requisitos if req is not None else {}
            productoras = sorted((k for k, q in reqs.items() if q.efecto.get(objeto, 0) > 0),
                                 key=lambda k: (k[0].value, k[1]))
            pasos = [q for q in (self._resolver(ctx, k, sin, visitado, prof) for k in productoras) if q is not None]
            self._costes_unidad[clave] = min(q.coste for q in pasos) + 1.0 if pasos else ctx.perfil.escala.coste_sin_productor
        return self._costes_unidad[clave]

    # --- deuda 14.2: metas que comparten una estación, planificadas en lote ---------------------------------------
    def _mejor_lote(self, ctx: Contexto, resueltas: List[Tuple[Verbo, str]], inv: Dict[str, float],
                    solo: Optional[Tuple[str, frozenset]] = None) -> Optional[Tuple[Paso, float, str, Tuple[str, frozenset]]]:
        """El lote más barato por meta (paso, coste por meta, nombre, (estación, metas)). Un lote son las metas resueltas
        que piden estar cerca de una misma clase X y de ninguna otra, y cuyo material se consigue sin estar cerca de nada.
        Su coste es conseguir todo el material del lote, más ir a X (o colocarla, con su material), más una acción por
        meta; se reparte entre las metas. El primer paso es el material («primero lo que se lleva»); con todo, ir a X o
        colocarla; con todo y junto a X, ninguno (lo hacen las metas sueltas). ``solo``: el lote en curso (su estación
        y, de sus metas, las que siguen valiendo)."""
        req = self._requisitos(ctx)
        reqs = req.requisitos if req is not None else {}
        estaciones = sorted({c for k in resueltas if (r := reqs.get(k)) is not None for c in r.requiere_cerca})
        if solo is not None:
            estaciones = [x for x in estaciones if x == solo[0]]
        mejor_lote: Optional[Tuple[Paso, float, str, Tuple[str, frozenset]]] = None
        for x in estaciones:
            lote = [k for k in resueltas if (r := reqs.get(k)) is not None and r.requiere_cerca == {x}
                    and (solo is None or k in solo[1])
                    and all(inv.get(i, 0.0) >= _cantidad(r, i) or self._de_campo(ctx, i, inv, 0) for i in r.requiere_inventario)]
            if len(lote) < 2:
                continue
            material: Dict[str, float] = {}
            for k in lote:
                r = reqs[k]
                for i in r.requiere_inventario:
                    material[i] = material.get(i, 0.0) + _cantidad(r, i)
            r0 = reqs[lote[0]]
            cerca_ya = any(r0.cerca_basta(x, d, ctx.espacio) for d in desplazamientos_a_clase(ctx, x))
            # Opciones para la estación: (paso si ya se tiene el material, coste, material propio).
            opciones: List[Tuple[Optional[Paso], float, Dict[str, float]]] = []
            if cerca_ya:
                opciones.append((None, 0.0, {}))
            else:
                excluir = self._excluir(ctx)
                for ir in (acercarse_a_clase(ctx, x, r0.confianza, excluir), ir_por_el_mapa(ctx, x, r0.confianza, excluir)):
                    if ir is not None:
                        opciones.append((ir, ir.coste, {}))
                for k in sorted((k for k, q in reqs.items() if x in q.aparece), key=lambda k: (k[0].value, k[1])):
                    rk = reqs[k]
                    if rk.requiere_cerca or (req.bloqueada(*k) if req else False):
                        continue
                    propio = {i: _cantidad(rk, i) for i in rk.requiere_inventario}
                    tasa = req.tasa_estimada(*k) if req else 1.0
                    opciones.append((self._colocar(ctx, k, inv, propio, material), 1.0 / max(tasa, 1e-6), propio))
            for paso_est, coste_est, propio in opciones:
                total = dict(material)
                for i, n in propio.items():
                    total[i] = total.get(i, 0.0) + n
                conseguir = self._coste_material(ctx, total, inv)
                if conseguir is None:
                    continue
                coste_mat, primero = conseguir
                paso = primero if primero is not None else paso_est
                if paso is None:              # todo a mano y junto a X: lo hace la meta suelta, que es más barata
                    continue
                por_meta = (coste_mat + coste_est + len(lote)) / len(lote)
                if mejor_lote is None or por_meta < mejor_lote[1]:
                    nombre = f"lote {x} ({', '.join(k[1] for k in lote)})"
                    mejor_lote = (Paso(paso.verbo, paso.objetivo, paso.clase, por_meta, paso.confianza, list(paso.motivo),
                                       dict(paso.datos), paso.destino, paso.distancia), por_meta, nombre, (x, frozenset(lote)))
        return mejor_lote

    def _colocar(self, ctx: Contexto, accion: Tuple[Verbo, str], inv: Dict[str, float], propio: Dict[str, float],
                 material: Dict[str, float]) -> Optional[Paso]:
        """El paso de colocar la estación, solo si ya se lleva su material y el del lote (si no, primero el material)."""
        if any(inv.get(i, 0.0) < propio.get(i, 0.0) + material.get(i, 0.0) for i in set(propio) | set(material)):
            return None
        return self._resolver(ctx, accion, inv, frozenset(), 0)

    def _coste_material(self, ctx: Contexto, total: Dict[str, float],
                        inv: Dict[str, float]) -> Optional[Tuple[float, Optional[Paso]]]:
        """Coste de reunir ``total`` (la primera unidad que falta de cada objeto por su mejor plan, el resto por el coste
        de una unidad) y el primer paso: el plan más barato de lo que falta. None si algo no se sabe conseguir."""
        coste, primero = 0.0, None
        for i in sorted(total):
            falta = total[i] - inv.get(i, 0.0)
            if falta <= 0:
                continue
            plan = self.conseguir(ctx, i, inv)
            if plan is None:
                return None
            coste += plan.coste + 1.0 + (falta - 1.0) * self._coste_unidad(ctx, i, inv, frozenset(), 0)
            if primero is None or plan.coste < primero.coste:
                primero = plan
                primero.motivo.insert(0, f"falta {i}")
        return coste, primero

    def _de_campo(self, ctx: Contexto, objeto: str, inv: Dict[str, float], prof: int) -> bool:
        """Si ``objeto`` se consigue sin estar cerca de nada: alguna acción que lo da no pide cercanía y lo que pide se lleva
        o es también de campo (hasta 3 niveles)."""
        if prof > 3:
            return False
        req = self._requisitos(ctx)
        if req is not None:
            for q in req.requisitos.values():
                if q.efecto.get(objeto, 0) > 0 and not q.requiere_cerca and not req.bloqueada(q.verbo, q.objetivo):
                    if all(inv.get(i, 0.0) >= _cantidad(q, i) or (i != objeto and self._de_campo(ctx, i, inv, prof + 1))
                           for i in q.requiere_inventario):
                        return True
        return False

    def _por_el_mapa(self, ctx: Contexto, clase: str, confianza: float) -> Optional[Paso]:
        """``ir_por_el_mapa`` con caché por latido (el planificador la pide muchas veces por latido). Devuelve una copia."""
        clave = (ctx.latido, clase, self._excluir(ctx))
        if clave not in self._rutas_mapa:
            if len(self._rutas_mapa) > 200:
                self._rutas_mapa.clear()
            self._rutas_mapa[clave] = ir_por_el_mapa(ctx, clase, 0.5, clave[2])
        q = self._rutas_mapa[clave]
        return None if q is None else Paso(q.verbo, q.objetivo, q.clase, q.coste, confianza, list(q.motivo), dict(q.datos), q.destino, q.distancia)

    def _ejecutar(self, ctx: Contexto, accion: Tuple[Verbo, str], r: Any) -> Optional[Paso]:
        verbo, objetivo = accion
        confianza = float(r.confianza) if r is not None else 0.5
        # Coste en intentos: 1 / tasa estimada. El primer intento ya cuenta como el paso (coste 0, como cualquier
        # acción que siempre funciona); se suman los fallos esperados antes del éxito, 1 / tasa − 1.
        req = self._requisitos(ctx)
        tasa = req.tasa_estimada(verbo, objetivo) if req is not None else 1.0
        penal = 1.0 / max(tasa, 1e-6) - 1.0
        texto = f"{verbo.value} {objetivo}"
        if verbo == Verbo.USAR and not self._es_cosa(ctx, objetivo):
            d = delante(ctx)
            if r is not None and d is not None and d["clase"] in r.delante_fallido and r.requiere_delante:
                sitio = mejor([lugar for lugar in lugares(ctx) if lugar.rasgo("peligro") < 0.5], lambda lugar: lugar.rasgo("novedad"))
                if sitio is None:
                    return None
                return Paso(Verbo.MOVER, sitio.id, sitio.clase, 2.0 + penal, confianza, [texto, f"no sirve delante {d['clase']}"])
            return Paso(Verbo.USAR, objetivo, objetivo, penal, confianza, [texto], {"receta": objetivo})
        d = delante(ctx)
        if d is not None and d["clase"] == objetivo:
            return Paso(verbo, str(d["id"]), objetivo, penal, confianza, [texto])
        # USAR sobre una cosa: como COGER y COMER, sobre la instancia al alcance o yendo hacia ella.
        instancias = [p for p in _cosas(ctx) if p.clase == objetivo]
        cerca = [p for p in instancias if al_alcance(p)]
        if cerca:
            p = max(cerca, key=lambda q: q.rasgo("proximidad"))
            return Paso(verbo, p.id, objetivo, penal, confianza, [texto])
        # Deuda 11c: ir a por ello a lo visible, a lo que recuerda la memoria topológica o a un sitio recordado del mapa del cuerpo
        # local de la que sale (p. ej. el material de un cierre o de un lote), la de menor coste.
        opciones = [q for q in (acercarse_a_clase(ctx, objetivo, confianza, self._excluir(ctx)),
                                self._por_el_mapa(ctx, objetivo, confianza)) if q is not None]
        ir = min(opciones, key=lambda q: q.coste) if opciones else None
        if ir is not None:
            ir.coste += penal
            ir.motivo.insert(0, texto)
        return ir

    def _es_cosa(self, ctx: Contexto, objetivo: str) -> bool:
        """Si el objetivo de USAR es la clase de una cosa (se ve o está en el mapa del cuerpo), se usa sobre una instancia
        suya, como COGER y COMER; si no, es una receta (fabricar o colocar algo), sin instancia."""
        return any(p.clase == objetivo for p in _cosas(ctx)) or self._por_el_mapa(ctx, objetivo, 0.5) is not None

    # --- G3-b: explorar manipulando (balbuceo motor, 5.2 c) ----------------------------------------------------
    def _probar(self, ctx: Contexto, alrededor: bool = False) -> Optional[Tuple[Verbo, str, str]]:
        """Qué probar (verbo, id, clase): con calma (nada peligroso a la vista), una de ``VERBOS_PROBAR`` que el mundo admita y
        el cuerpo sepa hacer sobre una cosa (``Motor.actua_sobre_cosa``) sobre lo que hay delante y, con ``alrededor``, sobre
        las cosas al alcance, cuyo uso no se conoce en esta vida: (verbo, clase) sin requisito (nunca ha tenido efecto ni lo
        declara el manual) y sin intentos fallidos. Lo que aprende la sección «requisitos» del resultado es el freno: con
        efecto o sin él, (verbo, clase) ya no se prueba.

        **M6-1b.** Lo que no se sabe lo dice la memoria (``Memoria.incertidumbre``, con lo que se lleva): un intento fallido
        con las manos vacías no impide probar llevando otra cosa, y una sorpresa reabre lo que se sabía."""
        cosas = _cosas(ctx)
        if any(p.rasgo("peligro") > 0.0 for p in cosas):
            return None
        contexto = cargando(ctx)
        motor = ctx.cuerpo.motor() if ctx.cuerpo is not None else None
        verbos = [v for v in self.VERBOS_PROBAR if v in ctx.verbos and (motor is None or motor.actua_sobre_cosa(v))]
        d = delante(ctx)
        if alrededor:     # las cosas al alcance, la de delante primero
            frente = str(d["id"]) if d is not None else ""
            candidatas = [(p.id, p.clase) for p in sorted(cosas, key=lambda q: (q.id != frente, q.id)) if al_alcance(p) or p.id == frente]
        else:             # lo que hay delante, sea lo que sea (como el balbuceo de 5.2 c)
            candidatas = [(str(d["id"]), str(d["clase"]))] if d is not None else []
        for pieza_id, clase in candidatas:     # M6-1b: lo que no se sabe, según la memoria (con lo que se lleva)
            for verbo in verbos:
                if ctx.memoria.incertidumbre(verbo, clase, contexto) > 0.0:
                    return verbo, pieza_id, clase
        return None

    # --- M6b: balbuceo de curiosidad (manipulación exploratoria) ---------------------------------------------------
    @staticmethod
    def _que_probar(ctx: Contexto) -> List[Tuple[Verbo, str]]:
        """Lo que se podría probar por curiosidad (``requisito.por_probar``: lo de delante primero, después por cercanía);
        nada si hay algo peligroso a la vista."""
        return [] if any(p.rasgo("peligro") > 0.0 for p in _cosas(ctx)) else por_probar(ctx)

    def _tarea_en_marcha(self, ctx: Contexto) -> bool:
        """M6c (A1), el juego cede ante la tarea: si alguna necesidad o intención activa (intensidad por encima de su
        objetivo) a la que sirve esta estrategia, salvo «saber», tiene un plan de S3 (un primer paso hacia una meta o una
        petición pendiente; para una necesidad, ``_plan_necesidad``) o, sin plan, su balbuceo de G3-b está disponible (metas que
        la sacian y algo que probar al alcance, ``_probar``; sin el reloj de ``CADA_EXPLORACION``, que solo marca cuándo se
        prueba). Explotar con camino conocido y explorar sin él (inspirado en Daw y colaboradores, 2006). Sin
        manual no hay metas: nunca hay tarea en marcha. Se calcula una vez por latido."""
        if self._tarea_latido is not None and self._tarea_latido[0] == ctx.latido:
            return self._tarea_latido[1]
        hay = False
        for nombre, imp in sorted({**ctx.onda.ef("Impulso"), **ctx.onda.ef("Intencion")}.items()):
            if nombre == SABER or float(imp.carga["intensidad"]) <= float(imp.carga["objetivo"]):
                continue
            if not self.sirve(nombre, imp.carga.get("rasgo")):
                continue
            if nombre in self.impulsos:
                hay = self._plan_progresar(ctx)
            else:
                # G3-b disponible: hay metas que la sacian y algo que probar al alcance; sin el reloj de
                # ``CADA_EXPLORACION``, que marca cuándo se prueba, no si la necesidad tiene su propia exploración
                hay = not self._directo(ctx, nombre) and (
                    self._plan_necesidad(ctx, nombre) is not None
                    or (bool(self._metas_necesidad(ctx, nombre)) and self._probar(ctx, alrededor=True) is not None))
            if hay:
                break
        self._tarea_latido = (ctx.latido, hay)
        return hay

    def _plan_progresar(self, ctx: Contexto) -> bool:
        """Si «progresar» tiene un primer paso: alguna meta pendiente que se resuelve (``_resolver``, en el orden de
        ``decidir``) o alguna petición pendiente que se sabe conseguir."""
        req = self._requisitos(ctx)
        inv = inventario(ctx)
        for meta in (req.metas.values() if req is not None else ()):
            if not meta.conseguida and (meta.verbo in self.VERBOS_PLAN or meta.emparejar):
                paso = self._resolver_emparejar(ctx) if meta.emparejar else self._resolver(ctx, (meta.verbo, meta.objetivo), inv, frozenset(), 0)
                if paso is not None:
                    return True
        return any(self.conseguir(ctx, str(p.carga["objeto"]), {**inv, str(p.carga["objeto"]): 0.0}) is not None
                   for p in self._peticiones(ctx, inv))

    def _prueba_vigente(self, ctx: Contexto) -> bool:
        """Si la prueba en curso sigue teniendo sentido: con lo mismo en la mano y aún sin saber su efecto."""
        if self._prueba is None:
            return False
        verbo, clase, contexto = self._prueba
        return cargando(ctx) == contexto and ctx.memoria.incertidumbre(verbo, clase, contexto) > 0.0

    def _jugar(self, ctx: Contexto) -> None:
        """M6b: el balbuceo de curiosidad. Una prueba es un acto que dura: cada ``CADA_EXPLORACION`` latidos, si no hay
        una en curso, se elige qué probar (``_que_probar``: lo de delante primero; si no, la cosa más cercana) y, mientras
        siga sin saberse su efecto con lo que se lleva, se va hacia ella y se prueba (``_ejecutar``, como el primer paso de
        una meta). La fuerza es 0,3 × la curiosidad del soma (M6-2). Inspirado en la manipulación exploratoria: el animal
        se acerca a lo que no conoce y lo manipula (Berlyne, 1960; Power, 2000)."""
        if not self._prueba_vigente(ctx):
            self._prueba = None
            if ctx.latido % self.CADA_EXPLORACION:
                return
            for verbo, clase in self._que_probar(ctx):
                q = self._ejecutar(ctx, (verbo, clase), None)
                if q is not None and "receta" not in q.datos:
                    self._prueba = (verbo, clase, cargando(ctx))
                    break
        if self._prueba is None:
            return
        verbo, clase, _ = self._prueba
        paso = self._ejecutar(ctx, (verbo, clase), None)
        if paso is None or "receta" in paso.datos:      # sobre una instancia, no como receta
            self._prueba = None
            return
        self._vigilar(ctx, paso)
        motivo = f"metas: probar a {verbo.value.lower()} {clase} (sin plan)" + "".join(
            f" ← {m}" for m in paso.motivo if paso.verbo == Verbo.MOVER)
        self.proponer(ctx, paso.verbo, paso.objetivo, acotar(0.3 * float(ctx.soma.curiosidad)), 0.5, motivo, clase=paso.clase,
                      **paso.datos)

    def _explorar_efectos(self, ctx: Contexto, alrededor: bool = False) -> None:
        """5.2 c y G3-b: balbuceo motor. Cada ``CADA_EXPLORACION`` latidos, prueba una acción cuyo efecto no conoce
        (``_probar``). El efecto (o su falta) lo aprende la sección «requisitos». Con ``alrededor``, sobre las cosas que
        tiene al alcance; si no, solo sobre lo que tiene delante."""
        if ctx.latido % self.CADA_EXPLORACION:
            return
        prueba = self._probar(ctx, alrededor)
        if prueba is None:
            return
        verbo, pieza_id, clase = prueba
        self.proponer(ctx, verbo, pieza_id, 0.3, 0.5, f"metas: probar a {verbo.value.lower()} {clase} (sin plan)", clase=clase)
