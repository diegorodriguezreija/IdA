"""Valoracion (D4, D5; B12): preatención general de S1 · Sentir.

El mundo entrega lo que se ve en bruto; la interpretación es del organismo. Este Componente escribe, en los rasgos de
cada pieza ``Exterocepcion``, lo que el organismo valora de ella, salvo los rasgos que el mundo entrega hechos
(``Perfil.rasgos_declarados``, D4):

- **cosas** (valoración rápida del estímulo; hipotálamo lateral y corteza orbitofrontal): ``nutritivo`` =
  ``VALOR_NUTRITIVO`` si la memoria cree que su clase es NUTRITIVO, y ``recurso`` = ``VALOR_RECURSO`` si cree que es
  UTIL. «Creer» es lo mismo que para el peligro (``Memoria.peligrosa``): la proposición existe, no está refutada y su
  confianza es ≥ 0,5. La memoria junta lo que declara el manual (al nacer, por ``Memoria.aplicar_manual``) y lo que
  enseña la experiencia (comer con éxito confirma NUTRITIVO; coger o usar con éxito, UTIL). Sin memoria, nada.
  **Lo activo** (memoria de trabajo; fase 2, paso 2): si la pieza tiene una entrada de NUTRITIVO en la sección «activo»
  de la Memoria (su dueño es ``MemoriaTrabajo``), de su misma clase, ``nutritivo`` = v + (1 − v)·a, con v el valor por
  clase de arriba y a la activación de la entrada (por recencia). Lo que acaba de alimentar vale más que lo igual que no;
  con v = 0, vale a. Una entrada de otra clase no se aplica. Solo NUTRITIVO en este paso (no ``recurso``).
- **lugares**, solo si el cuerpo da espacio (``Cuerpo.con_espacio``, D10); sin espacio no se tocan:
  - ``nutritivo``: el gradiente de aproximación a lo nutritivo a la vista. El máximo, entre las cosas con
    ``nutritivo`` > 0,1 de las que el lugar acerca, de ``nutritivo · (1 − distancia / Escala.alcance_gradiente)``;
  - ``novedad`` (células de lugar del hipocampo; la novedad espacial, Lisman y Grace, 2005): 1 si nunca se ha
    llegado a ese lugar moviéndose, o ``min(1, (cuenta − visita) / OLVIDO_NOVEDAD)``. La memoria de visitas es suya:
    tras un MOVER que ejecutó primitivas, apunta la posición propia con la cuenta de primitivas ejecutadas del Motor
    del cuerpo (copia eferente, ``Motor.ejecutadas``).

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

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.memoria.activo import Activo
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo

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
    def activas(ctx: Contexto) -> Dict[str, Tuple[str, float]]:
        """Lo activo de NUTRITIVO (sección «activo», lectura libre, D7): id -> (clase, activación); vacío sin la sección."""
        if not ctx.memoria.tiene_seccion("activo"):
            return {}
        almacen = ctx.memoria.seccion("activo")
        return almacen.activaciones(Relacion.NUTRITIVO) if isinstance(almacen, Activo) and len(almacen) else {}

    @classmethod
    def recordadas(cls, ctx: Contexto, vistas: Collection[str]) -> List[Tuple[str, str, Any, float]]:
        """El lector del índice por relación (``datos/evaluacion/fase2_paso2/DISENO.md``, H.13): lo activo de NUTRITIVO
        cuya pieza no está entre ``vistas`` y se ha vuelto a ver desde su último efecto (la marca reaferente), como
        (id, clase, posición recordada, nutritivo), con el ``nutritivo`` de la iteración 1: v + (1 − v)·a. Vacío sin la
        sección o con ``MemoriaTrabajo.ACTIVA`` apagado (el dueño no registra nada)."""
        if not ctx.memoria.tiene_seccion("activo"):
            return []
        almacen = ctx.memoria.seccion("activo")
        if not isinstance(almacen, Activo) or not len(almacen):
            return []
        fuera = []
        for id, (clase, a, pos) in almacen.recordadas(Relacion.NUTRITIVO, vistas).items():
            v = cls.VALOR_NUTRITIVO if cls.cree(ctx, clase, Relacion.NUTRITIVO) else 0.0
            fuera.append((id, clase, tuple(pos), v + (1.0 - v) * a))
        return fuera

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
        activas = self.activas(ctx) if "nutritivo" in valorar else {}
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
            if activas:
                entrada = activas.get(p.id)
                if entrada is not None and entrada[0] == clase:   # regla b): solo sobre una pieza de la misma clase
                    v = valores["nutritivo"]
                    valores = {**valores, "nutritivo": v + (1.0 - v) * entrada[1]}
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
                    # el lector (H.13), rama sin necesidades: lo activo que no se ve, con la posición recordada, con hambre
                    recordadas = self.recordadas(ctx, {o.id for o in piezas})
                    if recordadas and ctx.soma.hambre() > 0.0 and self._nutritivo_sin_ambiguedad(ctx):
                        deseables += [(q, v) for _, _, q, v in recordadas if v > DESEABLE]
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
