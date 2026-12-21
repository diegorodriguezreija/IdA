"""Valoracion (D4, D5; B12): preatención general de S1 · Sentir.

El mundo entrega lo que se ve en bruto; la interpretación es del organismo. Este Componente escribe, en los rasgos de
cada pieza ``Exterocepcion``, lo que el organismo valora de ella, salvo los rasgos que el mundo entrega hechos
(``Perfil.rasgos_declarados``, D4):

- **cosas** (valoración rápida del estímulo; hipotálamo lateral y corteza orbitofrontal): ``nutritivo`` =
  ``VALOR_NUTRITIVO`` si la memoria cree que su clase es NUTRITIVO, y ``recurso`` = ``VALOR_RECURSO`` si cree que es
  UTIL. «Creer» es lo mismo que para el peligro (``Memoria.peligrosa``): la proposición existe, no está refutada y su
  confianza es ≥ 0,5. La memoria junta lo que declara el manual (al nacer, por ``Memoria.aplicar_manual``) y lo que
  enseña la experiencia (comer con éxito confirma NUTRITIVO; coger o usar con éxito, UTIL). Sin memoria, nada.
  El rasgo es el umbral: decide si se responde, y la memoria de trabajo no lo toca (ver «Lo activo»).
- **lugares**, solo si el cuerpo da espacio (``Cuerpo.con_espacio``, D10); sin espacio no se tocan:
  - ``nutritivo``: el gradiente de aproximación a lo nutritivo a la vista. El máximo, entre las cosas con
    ``nutritivo`` > 0,1 de las que el lugar acerca, de ``nutritivo · (1 − distancia / Escala.alcance_gradiente)``;
  - ``novedad`` (células de lugar del hipocampo; la novedad espacial, Lisman y Grace, 2005): 1 si nunca se ha
    llegado a ese lugar moviéndose, o ``min(1, (cuenta − visita) / OLVIDO_NOVEDAD)``. La memoria de visitas es suya:
    tras un MOVER que ejecutó primitivas, apunta la posición propia con la cuenta de primitivas ejecutadas del Motor
    del cuerpo (copia eferente, ``Motor.ejecutadas``).

**Lo activo** (memoria de trabajo; fase 2, paso 2, iteración 3, «opción B»; ``datos/evaluacion/fase2_paso2/DISENO.md``,
H.14): la memoria sesga la competición entre candidatos y no el umbral (competición sesgada, Desimone y Duncan, 1995).
Una entrada de NUTRITIVO de la sección «activo» de la Memoria (su dueño es ``MemoriaTrabajo``) sobre una pieza de su
misma clase ordena con v + (1 − v)·a (``orden_cosa``, ``orden_lugares``), con v el valor sin la memoria y a la
activación de la entrada (``Activo``: recencia y decaimiento). Los rasgos se quedan con v, así que todo lo que decide si
se responde (umbrales, sorteos, elegibilidad, fuerza en el Tribunal) es lo de ``main``. El lector (H.13): las entradas
cuya pieza no se ve entran en el gradiente solo si hay algo deseable a la vista, con su v; sin nada a la vista, decide
``RecordarComida``. Solo NUTRITIVO en este paso (no ``recurso``).

**Los episodios** (memoria episódica; fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.3 y D3): la sección
«episodios» (su dueño es ``MemoriaEpisodica``) entra por los mismos sitios y con las mismas condiciones. La a de una pieza
es el máximo de la de trabajo y la episódica. Ordena y no toca el umbral.

Las distancias y las posiciones las da el cuerpo (``Contexto.espacio``): la propia, de la ubicación; las de lo visto,
de ``datos["pos"]``. Corre antes de ``Saliencia`` (que es integradora). Coste lineal en lo percibido (más lo nutritivo a
la vista por cada lugar contiguo).

Parámetros (D18), con dueño en este Componente salvo el alcance, que es escala del mundo:
- ``VALOR_NUTRITIVO`` = ``VALOR_RECURSO`` = 0,6: lo que vale lo que se cree nutritivo o útil. Por encima de
  ``SATISFACE_MIN`` (0,3, lo que se toma por comestible) y por debajo de 1, para que la proximidad y el deseo lo
  modulen. Es el valor que daba el adaptador desde el paso 0b.
- ``OLVIDO_NOVEDAD`` = 50 primitivas: lo que tarda en volver a ser nuevo un lugar visitado. Tiempo propio del
  organismo (su copia eferente), no escala del mundo, como ``VENTANA_TENDENCIA`` (D15).
- ``Escala.alcance_gradiente`` (16 por defecto; cada mundo lo fija en su ``Perfil``): distancia a la que el gradiente
  se apaga.
"""

from typing import Any, Collection, Dict, List, Optional, Tuple

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.memoria.episodios import Episodios
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo
from ida.s1.interpretar.apetencia import SATISFACE_MIN, Aliestesia, intensidades

ORDEN_COSA = ("proximidad", "nutritivo", "recurso", "agente")
ORDEN_LUGAR = ("lugar", "proximidad", "nutritivo", "novedad")
DESEABLE = 0.1   # lo nutritivo que orienta el gradiente


def _ordenados(rasgos: Dict[str, float], nuevos: Dict[str, float], orden: Tuple[str, ...]) -> Dict[str, float]:
    """Los rasgos con los nuevos, en ``orden`` y después los demás (p. ej. ``peligro``) en el orden en que estaban."""
    salida = {k: nuevos[k] if k in nuevos else rasgos[k] for k in orden if k in nuevos or k in rasgos}
    salida.update({k: v for k, v in nuevos.items() if k not in salida})
    salida.update({k: v for k, v in rasgos.items() if k not in salida})
    return salida


def _pos(pieza: Pieza) -> Any:
    pos = pieza.carga.get("datos", {}).get("pos")
    return tuple(pos) if isinstance(pos, (list, tuple)) else None


class Valoracion(Componente):
    tipo = "Exterocepcion"
    preatentivo = True

    VALOR_NUTRITIVO = 0.6
    VALOR_RECURSO = 0.6
    PELIGRO_LUGAR = 0.8
    OLVIDO_NOVEDAD = 50.0

    def __init__(self) -> None:
        super().__init__()
        self.visitas: Dict[Any, int] = {}

    @staticmethod
    def cree(ctx: Contexto, clase: str, relacion: Relacion) -> bool:
        """Si la memoria cree que ``clase`` tiene ``relacion`` (manual o experiencia), con el criterio de
        ``Memoria.peligrosa``."""
        p = ctx.memoria.proposicion(clase, relacion)
        ahora = ctx.latido   # el tiempo interno del organismo (D8 lo permite; es ``onda.ciclo``)
        return p is not None and p.estado(ahora) != EstadoSaber.REFUTADA and p.confianza_en(ahora) >= 0.5

    @staticmethod
    def cuenta(ctx: Contexto) -> int:
        """Primitivas ejecutadas en esta vida (copia eferente del Motor del cuerpo), o 0 sin Motor."""
        motor = ctx.cuerpo.motor() if ctx.cuerpo is not None else None
        return sum(motor.ejecutadas.values()) if motor is not None else 0

    @staticmethod
    def _almacen(ctx: Contexto) -> Optional[Activo]:
        """La sección «activo» (lectura libre, D7), o None si no está o está vacía."""
        if not ctx.memoria.tiene_seccion("activo"):
            return None
        almacen = ctx.memoria.seccion("activo")
        return almacen if isinstance(almacen, Activo) and len(almacen) else None

    @classmethod
    def _episodicas(cls, ctx: Contexto, necesidad: Optional[str] = None) -> Dict[str, Tuple[str, float, Any]]:
        """Los episodios de NUTRITIVO que compiten en este latido (lectura libre, D7; ``Episodios.activaciones``):
        id -> (clase, activación, posición recordada); vacío sin la sección o sin sucesos."""
        if not ctx.memoria.tiene_seccion("episodios"):
            return {}
        almacen = ctx.memoria.seccion("episodios")
        if not isinstance(almacen, Episodios) or not len(almacen):
            return {}
        vistas = {p.id: str(p.carga.get("clase", "")) for p in ctx.onda.ev("Exterocepcion").values()}
        nec = necesidad if MemoriaEpisodica.MEMORIA_POR_NECESIDAD else None
        return almacen.activaciones(Relacion.NUTRITIVO, vistas, ctx.latido, lambda c: cls.cree(ctx, c, Relacion.NUTRITIVO), necesidad=nec)

    @classmethod
    def _necesidad_nutritiva_activa(cls, ctx: Contexto) -> Optional[str]:
        """Con varias necesidades nutritivas y ``MEMORIA_POR_NECESIDAD``, devuelve la de mayor déficit > 0."""
        if not MemoriaEpisodica.MEMORIA_POR_NECESIDAD:
            return None
        necs_nut = [n.nombre for n in ctx.perfil.necesidades if n.rasgo == "nutritivo"]
        if len(necs_nut) <= 1:
            return None
        defs = intensidades(ctx)
        candidatas = [(defs.get(n, 0.0), n) for n in necs_nut if defs.get(n, 0.0) > 0.0]
        if not candidatas:
            return None
        candidatas.sort(key=lambda x: (-x[0], x[1]))
        return candidatas[0][1]

    @staticmethod
    def _clase_satisface(ctx: Contexto, clase: str, necesidad: str) -> bool:
        if not ctx.memoria.tiene_seccion("satisface"):
            return False
        seccion = ctx.memoria.seccion("satisface")
        return isinstance(seccion, Aliestesia) and (seccion.satisfaccion(clase) or {}).get(necesidad, 0.0) >= SATISFACE_MIN

    @classmethod
    def activas(cls, ctx: Contexto) -> Dict[str, Tuple[str, float]]:
        """Lo recordado de NUTRITIVO, de trabajo o episódico: id -> (clase, la mayor activación en este latido); vacío sin
        las secciones."""
        almacen = cls._almacen(ctx)
        activas = almacen.activaciones(Relacion.NUTRITIVO, ctx.latido) if almacen is not None else {}
        for id, (clase, a, _) in cls._episodicas(ctx).items():
            if id not in activas or activas[id][0] != clase or activas[id][1] < a:
                activas[id] = (clase, a)
        return activas

    @classmethod
    def recordadas(cls, ctx: Contexto, vistas: Collection[str],
                   necesidad: Optional[str] = None) -> List[Tuple[str, str, Any, float, float]]:
        """El lector del índice por relación (``datos/evaluacion/fase2_paso2/DISENO.md``, H.13 y H.14): lo activo de
        NUTRITIVO cuya pieza no está entre ``vistas`` y se ha vuelto a ver desde su último efecto (la marca reaferente),
        como (id, clase, posición recordada, v, a): v, el valor sin la memoria (el umbral), y a, la activación (el orden).
        Suma los episodios con la misma marca (fase 2, paso 3), con la mayor de las dos activaciones. Si se indica
        ``necesidad`` con ``MEMORIA_POR_NECESIDAD``, filtra a las piezas que satisfacen esa necesidad."""
        almacen = cls._almacen(ctx)
        todas = almacen.recordadas(Relacion.NUTRITIVO, vistas, ctx.latido) if almacen is not None else {}
        for id, (clase, a, pos) in cls._episodicas(ctx, necesidad=necesidad).items():
            if id not in vistas and pos is not None and (id not in todas or todas[id][1] < a):
                todas[id] = (clase, a, pos)
        fuera = []
        for id, (clase, a, pos) in todas.items():
            if necesidad is not None and MemoriaEpisodica.MEMORIA_POR_NECESIDAD and not cls._clase_satisface(ctx, clase, necesidad):
                continue
            v = cls.VALOR_NUTRITIVO if cls.cree(ctx, clase, Relacion.NUTRITIVO) else 0.0
            fuera.append((id, clase, tuple(pos), v, a))
        return fuera

    @staticmethod
    def sesgada(v: float, a: float) -> float:
        """El valor con el que lo recordado compite (orden, no umbral): v + (1 − v)·a. Con a = 0, v."""
        return v + (1.0 - v) * a if a > 0.0 else v

    @classmethod
    def activacion_de(cls, ctx: Contexto, o: Pieza) -> float:
        """La activación de la entrada de lo activo de la cosa ``o`` (de su misma clase), o 0 si no la tiene o si el mundo
        entrega ``nutritivo`` hecho."""
        entrada = cls.activas(ctx).get(o.id)
        if entrada is None or entrada[0] != str(o.carga.get("clase", "")) or "nutritivo" in ctx.perfil.rasgos_declarados:
            return 0.0
        return entrada[1]

    @classmethod
    def orden_cosa(cls, ctx: Contexto, o: Pieza) -> float:
        """El valor con el que la cosa ``o`` compite con otras cosas (H.14): v + (1 − v)·a si tiene una entrada de su
        misma clase en lo activo; si no, su ``nutritivo`` (v). En un mundo que entrega ``nutritivo`` hecho, el rasgo."""
        return cls.sesgada(o.rasgo("nutritivo"), cls.activacion_de(ctx, o))

    @classmethod
    def _fuentes(cls, ctx: Contexto) -> Optional[List[Tuple[Any, float]]]:
        """Las fuentes del gradiente que compiten, con su valor ordenado (posición, v + (1 − v)·a): lo deseable a la vista
        (v > ``DESEABLE``) y, si hay algo a la vista, lo recordado que pasa el mismo umbral con su v (el lector, con sus
        condiciones). None si no hay competición sesgada: menos de dos fuentes, ninguna entrada activa entre ellas, un
        mundo sin espacio o un mundo que entrega ``nutritivo`` hecho; entonces manda el rasgo, como en ``main``."""
        activas = cls.activas(ctx)
        if not activas or "nutritivo" in ctx.perfil.rasgos_declarados or not ctx.espacio.con_espacio:
            return None
        piezas = list(ctx.onda.ev("Exterocepcion").values())
        fuentes: List[Tuple[Any, float]] = []
        sesgo = False
        for o in piezas:
            if o.rasgo("lugar") >= 0.5 or (q := _pos(o)) is None or (v := o.rasgo("nutritivo")) <= DESEABLE:
                continue
            entrada = activas.get(o.id)
            a = entrada[1] if entrada is not None and entrada[0] == str(o.carga.get("clase", "")) else 0.0
            sesgo = sesgo or a > 0.0
            fuentes.append((q, cls.sesgada(v, a)))
        if fuentes and ctx.soma.hambre() > 0.0:
            if cls._nutritivo_sin_ambiguedad(ctx):
                for _, _, q, v, a in cls.recordadas(ctx, {o.id for o in piezas}):
                    if v > DESEABLE:
                        sesgo = sesgo or a > 0.0
                        fuentes.append((q, cls.sesgada(v, a)))
            elif (nec := cls._necesidad_nutritiva_activa(ctx)) is not None:
                for _, _, q, v, a in cls.recordadas(ctx, {o.id for o in piezas}, necesidad=nec):
                    if v > DESEABLE:
                        sesgo = sesgo or a > 0.0
                        fuentes.append((q, cls.sesgada(v, a)))
        return fuentes if len(fuentes) >= 2 and sesgo else None

    @classmethod
    def orden_lugares(cls, ctx: Contexto, lugares: List[Pieza]) -> Dict[str, float]:
        """El valor con el que cada lugar compite con los demás (H.14): con competición sesgada (``_fuentes``), el máximo,
        sobre las fuentes a las que el lugar acerca, de (v + (1 − v)·a)·(1 − d/alcance); si no, su ``nutritivo`` (el de
        ``main``). Que un lugar valga más que 0 (el umbral) se sigue leyendo en el rasgo.

        La casilla de la propia pieza no acerca a ella, es ella: su distancia es la del cuerpo a la pieza, la misma con la
        que ``Alimentarse._vale_mas_lejos`` la valora como cosa cuando se ve. Y si la pieza no se ve, su casilla se recuerda
        ocupada: vale lo que la pieza, no lo que haya detrás. Así una pieza vale lo mismo de espaldas (recordada, como
        lugar) que de frente, y girarse no cambia la decisión (F2-19; ``datos/evaluacion/fase2_giro/DISENO.md``)."""
        fuentes = cls._fuentes(ctx)
        if fuentes is None:
            return {lugar.id: lugar.rasgo("nutritivo") for lugar in lugares}
        espacio = ctx.espacio
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = espacio.posicion(yo.carga.get("ubicacion")) if yo is not None else None
        alcance = ctx.perfil.escala.alcance_gradiente
        ocupadas = {dpos for dpos, _ in fuentes} - {_pos(o) for o in ctx.onda.ev("Exterocepcion").values() if o.rasgo("lugar") < 0.5}
        orden: Dict[str, float] = {}
        for lugar in lugares:
            c = _pos(lugar)
            if aqui is None or c is None:
                orden[lugar.id] = lugar.rasgo("nutritivo")
                continue
            valor = 0.0
            for dpos, v in fuentes:
                d = espacio.distancia(c, dpos)
                d_aqui = espacio.distancia(aqui, dpos)
                if d is not None and d_aqui is not None and d < d_aqui and (d == 0 or c not in ocupadas):
                    valor = max(valor, v * (1.0 - (d or d_aqui) / alcance))   # con d = 0, el lugar es la propia pieza
            orden[lugar.id] = valor
        return orden

    @classmethod
    def orden_lugar(cls, ctx: Contexto, lugar: Pieza) -> float:
        """``orden_lugares`` de un solo lugar."""
        return cls.orden_lugares(ctx, [lugar])[lugar.id]

    @staticmethod
    def _nutritivo_sin_ambiguedad(ctx: Contexto) -> bool:
        """Si el rasgo «nutritivo» lleva a una sola necesidad declarada (el criterio de ``Alimentarse._olor_sin_ambiguedad``):
        un lugar que huele a «nutritivo» no dice qué necesidad satisface si lo comparten varias."""
        return sum(1 for n in ctx.perfil.necesidades if n.rasgo == "nutritivo") == 1

    def reactiva(self, ctx: Contexto) -> None:
        declarados = set(ctx.perfil.rasgos_declarados)
        piezas = list(ctx.onda.ev("Exterocepcion").values())
        lugares: List[Pieza] = []
        valorar = [r for r in ("nutritivo", "recurso") if r not in declarados]
        creencias: Dict[str, Dict[str, float]] = {}
        for p in piezas:
            rasgos = p.carga.get("rasgos", {})
            if rasgos.get("lugar", 0.0) >= 0.5:
                lugares.append(p)
                continue
            if not valorar:
                continue
            clase = str(p.carga.get("clase", ""))
            valores = creencias.get(clase)
            if valores is None:
                valores = {}
                if "nutritivo" in valorar:
                    valores["nutritivo"] = self.VALOR_NUTRITIVO if self.cree(ctx, clase, Relacion.NUTRITIVO) else 0.0
                if "recurso" in valorar:
                    valores["recurso"] = self.VALOR_RECURSO if self.cree(ctx, clase, Relacion.UTIL) else 0.0
                creencias[clase] = valores
            self.modificar(ctx, p, carga={"rasgos": _ordenados(rasgos, valores, ORDEN_COSA)})
        if ctx.espacio.con_espacio:
            self._lugares(ctx, piezas, lugares, declarados)

    def _lugares(self, ctx: Contexto, piezas: List[Pieza], lugares: List[Pieza], declarados: set) -> None:
        espacio = ctx.espacio
        yo = ctx.onda.ev("Propiocepcion").get("yo")
        aqui = espacio.posicion(yo.carga.get("ubicacion")) if yo is not None else None
        t = self.cuenta(ctx)
        previa = ctx.onda.ei("Accion").get("Accion")
        if previa is not None and aqui is not None and previa.carga.get("verbo") == Verbo.MOVER and previa.carga.get("primitivas"):
            self.visitas[aqui] = t
        if aqui is None or not lugares:
            return
        gradiente, novedad, peligro = "nutritivo" not in declarados, "novedad" not in declarados, "peligro" not in declarados
        if not (gradiente or novedad or peligro):
            return
        deseables: Optional[List[Tuple[Any, float]]] = None
        peligrosas = (
            {q for o in piezas if o.rasgo("lugar") < 0.5 and (q := _pos(o)) is not None
             and ctx.memoria.peligrosa(str(o.carga.get("clase", "")))}
            if peligro else set()
        )
        alcance = ctx.perfil.escala.alcance_gradiente
        for p in lugares:
            c = _pos(p)
            if c is None:
                continue
            nuevos: Dict[str, float] = {}
            if gradiente:
                if deseables is None:
                    deseables = [(q, v) for o in piezas if o.rasgo("lugar") < 0.5
                                 and (q := _pos(o)) is not None and (v := o.rasgo("nutritivo")) > DESEABLE]
                    # el lector (H.13, H.14): lo activo que no se ve, con la posición recordada y su v (el umbral), con
                    # hambre y solo si hay algo deseable a la vista (sin nada, decide ``RecordarComida``)
                    if deseables and ctx.soma.hambre() > 0.0:
                        if self._nutritivo_sin_ambiguedad(ctx):
                            recordadas = self.recordadas(ctx, {o.id for o in piezas})
                            deseables += [(q, v) for _, _, q, v, _ in recordadas if v > DESEABLE]
                        elif (nec := self._necesidad_nutritiva_activa(ctx)) is not None:
                            recordadas = self.recordadas(ctx, {o.id for o in piezas}, necesidad=nec)
                            deseables += [(q, v) for _, _, q, v, _ in recordadas if v > DESEABLE]
                valor = 0.0
                for dpos, v in deseables:
                    d = espacio.distancia(c, dpos)
                    d_aqui = espacio.distancia(aqui, dpos)
                    if d is not None and d_aqui is not None and d < d_aqui:
                        valor = max(valor, v * (1.0 - d / alcance))
                nuevos["nutritivo"] = valor
            if novedad:
                ultima = self.visitas.get(c)
                nuevos["novedad"] = 1.0 if ultima is None else min(1.0, (t - ultima) / self.OLVIDO_NOVEDAD)
            if c in peligrosas:
                nuevos["peligro"] = max(p.rasgo("peligro"), self.PELIGRO_LUGAR)
            self.modificar(ctx, p, carga={"rasgos": _ordenados(p.carga.get("rasgos", {}), nuevos, ORDEN_LUGAR)})
