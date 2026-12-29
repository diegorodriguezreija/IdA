"""Estrategia RecordarComida para S2."""

from typing import Any, Dict, List, Optional, Tuple, cast

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.core.memoria.pistas import clases_que_sacian
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Plan, Propuesta, estado_plan, paso_actual
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.comun import SATISFACE_MIN, _hacia_pos, _posicion
from ida.s1.interpretar.apetencia import Aliestesia, intensidades, satisface_de
from ida.s1.sentir.valoracion import DESEABLE, Valoracion
from ida.s2.comun import _peligro
from ida.sistemas.piezas import lugares, objetos


class RecordarComida(Plan):
    """Necesidades que satisface lo nutritivo (antes ``Orientacion``): con hambre (≥ 0,35), sin peligro
    (< 0,4) y sin comida a la vista, ir por la ruta del hipocampo hacia donde se vio una clase que se
    cree nutritiva (confianza ≥ 0,55) y no se sabe peligrosa. Si llega y no está, la olvida.

    Con el interruptor de plan (bloque F, F2) es un ``Plan``: al activarse elige destino (confianza y,
    a igualdad, fuerza del nodo en el grafo semántico) y fija la ruta completa del mapa más un paso
    final, encontrar la clase. Sorpresa (el paso falla): estar fuera de la ruta, no ver la puerta
    esperada o llegar y no encontrar la comida (entonces la olvida).

    Memoria de trabajo (fase 2, paso 2, iteración 3, opción B; ``datos/evaluacion/fase2_paso2/DISENO.md``, H.14): si
    decide ir (sus condiciones, sin cambios) y no hay en la percepción nada deseable (el lector de ``Valoracion`` está
    inactivo), su destino compite con las entradas recordadas de la sección «activo» (lectura libre, D7): él, con
    v·(1 − d/alcance); ellas, con (v + (1 − v)·a)·(1 − d/alcance). Si gana una entrada, propone el lugar que más acerca a
    su posición recordada. Es la única propuesta sin nada a la vista: el lector no crea destinos por sí solo. La fuerza
    no cambia (es umbral). Con el plan del bloque F no ordena.

    D24 (``Perfil.volver_a_lo_visto``): antes de lo anterior, con la necesidad de ``impulso`` ≥ 0,35 y sin peligro, vuelve
    al sitio visto más cercano de una clase que satisface ESA necesidad, por todo el mapa local del cuerpo
    (``Cuerpo.ir_a_lo_visto``); sin ruta conocida, al lugar que más acerca al más próximo. Una clase, muchos sitios: ``donde``
    solo guarda el último. Con el plan del bloque F no actúa."""

    nombre = "recordar_comida"
    rasgo = "nutritivo"
    prioridad = 10

    @staticmethod
    def _por_necesidad(ctx: Contexto, impulso: str) -> bool:
        """True si el mundo tiene 2+ necesidades nutritivas, ``impulso`` es una de ellas y el interruptor está activo."""
        return (
            MemoriaEpisodica.MEMORIA_POR_NECESIDAD
            and bool(impulso)
            and not Valoracion._nutritivo_sin_ambiguedad(ctx)
            and any(n.nombre == impulso and n.rasgo == "nutritivo" for n in ctx.perfil.necesidades)
        )

    @staticmethod
    def _ordenar(ctx: Contexto, puerta: Pieza, clase: str, destino: str, impulso: str) -> Pieza:
        """La competición entre su destino y lo recordado (H.14): devuelve ``puerta`` o el lugar hacia la entrada que
        gana. Sin espacio, con ``nutritivo`` hecho por el mundo, con algo deseable en la percepción o sin entradas que
        pasen el umbral con su v, ``puerta``. En un mundo con «nutritivo» ambiguo solo cuentan las entradas que
        satisfacen ``impulso`` (sección «satisface»)."""
        espacio = ctx.espacio
        if not espacio.con_espacio or "nutritivo" in ctx.perfil.rasgos_declarados:
            return puerta
        percibidas = ctx.onda.ev("Exterocepcion")
        por_nec = RecordarComida._por_necesidad(ctx, impulso)
        if por_nec:
            if any(o.rasgo("lugar") < 0.5 and satisface_de(ctx, o).get(impulso, 0.0) >= SATISFACE_MIN for o in percibidas.values()):
                return puerta
            recordadas = [r for r in Valoracion.recordadas(ctx, set(percibidas), necesidad=impulso) if r[3] > DESEABLE]
        else:
            if any(o.rasgo("lugar") < 0.5 and o.rasgo("nutritivo") > DESEABLE for o in percibidas.values()):
                return puerta   # con algo a la vista, lo recordado entra por el gradiente (``Alimentarse``)
            recordadas = [r for r in Valoracion.recordadas(ctx, set(percibidas)) if r[3] > DESEABLE]
            if recordadas and not Valoracion._nutritivo_sin_ambiguedad(ctx):
                seccion = ctx.memoria.seccion("satisface") if ctx.memoria.tiene_seccion("satisface") else None
                recordadas = [r for r in recordadas if isinstance(seccion, Aliestesia)
                              and (seccion.satisfaccion(r[1]) or {}).get(impulso, 0.0) >= SATISFACE_MIN]
        aqui = espacio.posicion(ctx.ubicacion())
        meta = espacio.posicion(destino)
        d_propio = espacio.distancia(aqui, meta) if aqui is not None and meta is not None else None
        if not recordadas or d_propio is None:
            return puerta
        alcance = ctx.perfil.escala.alcance_gradiente
        v = Valoracion.VALOR_NUTRITIVO if Valoracion.cree(ctx, clase, Relacion.NUTRITIVO) else 0.0
        mejor_valor, mejor_pos = v * (1.0 - d_propio / alcance), None
        for _, _, pos, v_r, a in recordadas:
            d = espacio.distancia(aqui, pos)
            if d is not None and (valor := Valoracion.sesgada(v_r, a) * (1.0 - d / alcance)) > mejor_valor:
                mejor_valor, mejor_pos = valor, pos
        if mejor_pos is None:
            return puerta
        lugar = _hacia_pos(ctx, tuple(float(x) for x in mejor_pos))
        return lugar if lugar is not None and lugar.rasgo("peligro") < 0.6 else puerta

    @staticmethod
    def _volver(ctx: Contexto, impulso: str) -> Optional[Tuple[Pieza, float, str]]:
        """D24: (lugar, arousal, clase) hacia lo visto que satisface la necesidad de ``impulso``, o None. Se calcula una vez
        por latido e impulso: lo preguntan varias estrategias."""
        clave = f"volver_a_lo_visto:{ctx.latido}:{impulso}"
        if clave not in ctx.extra:
            ctx.extra[clave] = RecordarComida._calcular_vuelta(ctx, impulso)
        return cast(Optional[Tuple[Pieza, float, str]], ctx.extra[clave])

    @staticmethod
    def _calcular_vuelta(ctx: Contexto, impulso: str) -> Optional[Tuple[Pieza, float, str]]:
        if not any(n.nombre == impulso and n.rasgo == RecordarComida.rasgo for n in ctx.perfil.necesidades):
            return None
        u = intensidades(ctx).get(impulso, 0.0)
        if u < 0.35 or _peligro(ctx) >= 0.4:
            return None
        sacian = clases_que_sacian(ctx, impulso)
        if not sacian or any(o.clase in sacian for o in objetos(ctx)):
            return None
        ruta = ctx.espacio.ir_a_lo_visto(ctx, sacian)
        if ruta is not None:
            lugar = next((x for x in lugares(ctx) if x.id == ruta[0] and x.rasgo("peligro") < 0.6), None)
            if lugar is not None:
                return lugar, acotar(0.25 + 0.45 * u * sacian[ruta[1]]), ruta[1]
        cerca = ctx.espacio.lo_visto_mas_cerca(ctx, sacian)   # sin ruta conocida: el lugar que más acerque
        if cerca is None:
            return None
        meta, clase = cerca
        lugar = _hacia_pos(ctx, meta)
        if lugar is None or lugar.rasgo("peligro") >= 0.6:
            return None
        antes = ctx.espacio.distancia(ctx.espacio.posicion(ctx.ubicacion()), meta)
        despues = ctx.espacio.distancia(_posicion(ctx, lugar.id), meta)
        if antes is None or despues is None or despues >= antes:
            return None
        return lugar, acotar(0.25 + 0.45 * u * sacian[clase]), clase

    @staticmethod
    def _plan(ctx: Contexto, impulso: str = "") -> Optional[Tuple[Pieza, float, str]]:
        if not ctx.con_experiencia or not ctx.memoria.activa:
            return None
        if ctx.perfil.volver_a_lo_visto and (vuelta := RecordarComida._volver(ctx, impulso)) is not None:
            return vuelta
        por_nec = RecordarComida._por_necesidad(ctx, impulso)
        hambre = intensidades(ctx).get(impulso, ctx.soma.hambre()) if por_nec else ctx.soma.hambre()
        hay_vista = (
            any(satisface_de(ctx, o).get(impulso, 0.0) >= SATISFACE_MIN for o in objetos(ctx))
            if por_nec
            else any(o.rasgo("nutritivo") >= 0.3 for o in objetos(ctx))
        )
        if _peligro(ctx) >= 0.4 or hambre < 0.35 or hay_vista:
            return None
        aqui = ctx.ubicacion()
        if not aqui:
            return None
        if ctx.perfil.mecanismos.evocacion:   # bloque E, E5: lo recuperado (piezas Recuerdo), no la memoria
            candidatos = sorted(((r.carga["clase"], r.confianza, r.carga["donde"]) for r in ctx.onda.ev("Recuerdo").values()
                                 if r.carga.get("relacion") == Relacion.NUTRITIVO), key=lambda item: -item[1])
        else:
            candidatos = sorted(
                ((clase, prop.confianza_en(ctx.latido), ctx.memoria.donde_esta(clase)) for (clase, rel), prop in ctx.memoria.saber.items()
                 if rel == Relacion.NUTRITIVO and prop.confianza_en(ctx.latido) >= 0.55 and not ctx.memoria.demostrada(clase, Relacion.PELIGROSO, ctx.latido)),
                key=lambda item: -item[1],
            )
        if por_nec:
            candidatos = [c for c in candidatos if Valoracion._clase_satisface(ctx, c[0], impulso)]
        for clase, confianza, destino in candidatos:
            if destino == aqui and not any(o.clase == clase for o in objetos(ctx)):
                ctx.memoria.olvidar_donde(clase, autor="RecordarComida")
                continue
            if destino and destino != aqui:
                salto = ctx.memoria.ruta(aqui, destino)
                puerta = next((lugar for lugar in lugares(ctx) if lugar.id == salto and lugar.rasgo("peligro") < 0.6), None) if salto else None
                if puerta is not None:
                    puerta = RecordarComida._ordenar(ctx, puerta, clase, destino, impulso)   # orden (H.14)
                    return puerta, acotar(0.25 + 0.45 * hambre * confianza), clase
        return None

    @staticmethod
    def _candidatos_plan(ctx: Contexto, impulso: str = "") -> List[Tuple[str, float, Optional[str]]]:
        """Con plan: los mismos candidatos, con la fuerza del nodo del grafo como desempate."""
        if not ctx.con_experiencia or not ctx.memoria.activa:
            return []
        por_nec = RecordarComida._por_necesidad(ctx, impulso)
        hambre = intensidades(ctx).get(impulso, ctx.soma.hambre()) if por_nec else ctx.soma.hambre()
        hay_vista = (
            any(satisface_de(ctx, o).get(impulso, 0.0) >= SATISFACE_MIN for o in objetos(ctx))
            if por_nec
            else any(o.rasgo("nutritivo") >= 0.3 for o in objetos(ctx))
        )
        if _peligro(ctx) >= 0.4 or hambre < 0.35 or hay_vista:
            return []
        if ctx.perfil.mecanismos.evocacion:
            crudos = [(r.carga["clase"], r.confianza, r.carga["donde"]) for r in ctx.onda.ev("Recuerdo").values()
                      if r.carga.get("relacion") == Relacion.NUTRITIVO]
        else:
            crudos = [
                (clase, prop.confianza_en(ctx.latido), ctx.memoria.donde_esta(clase))
                for (clase, rel), prop in ctx.memoria.saber.items()
                if rel == Relacion.NUTRITIVO and prop.confianza_en(ctx.latido) >= 0.55
                and not ctx.memoria.demostrada(clase, Relacion.PELIGROSO, ctx.latido)
            ]
        if por_nec:
            crudos = [c for c in crudos if Valoracion._clase_satisface(ctx, c[0], impulso)]
        grafo = ctx.memoria.grafo
        return sorted(crudos, key=lambda c: (-c[1], -float(grafo.get(f"Objeto:{c[0]}", {}).get("fuerza", 0.0)), c[0]))

    def construir(self, ctx: Contexto, estrategia: Pieza) -> Optional[List[Dict[str, Any]]]:
        aqui = ctx.ubicacion()
        if not aqui:
            return None
        impulso = str(estrategia.carga.get("impulso", ""))
        for clase, confianza, destino in self._candidatos_plan(ctx, impulso):
            if destino and destino != aqui:
                camino = ctx.memoria.camino(aqui, destino)
                if camino:
                    return [{"meta": n} for n in camino] + [{"meta": "encontrar", "clase": clase, "en": destino, "confianza": confianza}]
        return None

    def cumplido(self, ctx: Contexto, paso: Dict[str, Any], estado: Dict[str, Any]) -> bool:
        if paso["meta"] == "encontrar":
            return any(o.clase == paso["clase"] for o in objetos(ctx))
        return ctx.ubicacion() == paso["meta"]

    def fallido(self, ctx: Contexto, paso: Dict[str, Any], estado: Dict[str, Any]) -> bool:
        aqui = ctx.ubicacion()
        if paso["meta"] == "encontrar":
            if aqui == paso["en"]:
                ctx.memoria.olvidar_donde(paso["clase"], autor=type(self).__name__)    # llegó y no está
            return True                                     # llegó y no está, o se alejó del destino
        i = int(estado["i"])
        previo = estado["pasos"][i - 1]["meta"] if i > 0 else None
        if aqui == previo:   # donde esperaba estar: ¿está la puerta esperada?
            return not any(lugar.id == paso["meta"] and lugar.rasgo("peligro") < 0.6 for lugar in lugares(ctx))
        return True          # fuera de la ruta

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        if ctx.perfil.mecanismos.plan:
            aqui = ctx.ubicacion()
            return bool(aqui) and any(d and d != aqui for _, _, d in self._candidatos_plan(ctx, impulso))
        return self._plan(ctx, impulso) is not None

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> Optional[Propuesta]:
        if ctx.perfil.mecanismos.plan:
            paso = paso_actual(estrategia)
            if paso is None or paso["meta"] == "encontrar":
                return None
            final = estado_plan(estrategia)["pasos"][-1]   # type: ignore[index]
            puerta = next((lugar for lugar in lugares(ctx) if lugar.id == paso["meta"] and lugar.rasgo("peligro") < 0.6), None)
            if puerta is None:
                return None
            ar = acotar(0.25 + 0.45 * ctx.soma.hambre() * float(final.get("confianza", 0.55)))
            return Propuesta(Verbo.MOVER, puerta.id, ar, 0.65, f"plan: recordar {final.get('clase', '')}", clase=puerta.clase)
        plan = self._plan(ctx, str(estrategia.carga.get("impulso", "")))
        if plan is None:
            return None
        puerta, ar, clase = plan
        return Propuesta(Verbo.MOVER, puerta.id, ar, 0.65, f"orientación: recordar {clase}", clase=puerta.clase)
