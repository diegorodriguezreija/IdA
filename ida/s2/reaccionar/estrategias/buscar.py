"""Formas de buscar para S2 (D24, encargo 88; idea del autor): tres estrategias que compiten por la misma necesidad."""

from typing import Any, Dict, List, Optional, cast

from ida.core.memoria.pistas import SECCION, Pistas
from ida.nucleo import estrategia as est
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.estrategia import Definicion, Propuesta
from ida.nucleo.pieza import Pieza, acotar
from ida.nucleo.vocabulario import Verbo
from ida.s2.reaccionar.estrategias.explorar import Explorar
from ida.sistemas.motivacion import algo_que_sacia_a_la_vista, anotar_cara, cautela, necesidad_urgente
from ida.sistemas.piezas import lugares


class Buscar(Definicion):
    """Buscar lo que sacia una necesidad cuando aprieta y no hay nada a la vista ni recordado a donde ir (las condiciones
    de ``Explorar`` por necesidad, ``urgencia_de_buscar``). Cada forma dice hacia dónde (``_lugar``). Solo se montan con
    ``Perfil.formas_de_buscar``.

    Sin plazos propios: la que no progresa se agota con el agotamiento de siempre (``est.avanzar``) y cede a otra; la que
    encuentra gana valor en esta vida (no se hereda: se probó y no ayudó). Lo que enseña al cerrarse (``merito``): 1 si
    termina viendo lo que sacia esa necesidad, 0 si se agota, nada si la interrumpe otra cosa (un peligro, un recuerdo, algo
    sin probar). Biología: el forrajeo alterna modos de búsqueda y abandona el que no rinde (Charnov, 1976)."""

    prioridad = 10

    def sirve(self, impulso: str, rasgo: Optional[str]) -> bool:
        return rasgo is not None

    def elegible(self, ctx: Contexto, impulso: str, intensidad: float) -> bool:
        return Explorar.urgencia_de_buscar(ctx, impulso) is not None and self._hay_paso(ctx, impulso)

    def _hay_paso(self, ctx: Contexto, impulso: str) -> bool:
        return self._lugar(ctx, impulso, None) is not None

    def _lugar(self, ctx: Contexto, impulso: str, estrategia: Optional[Pieza]) -> Optional[Pieza]:
        """El lugar al que ir en este latido, o None."""
        raise NotImplementedError

    @staticmethod
    def _permitidos(ctx: Contexto) -> List[Pieza]:
        evitar = cautela(ctx)[1]
        return [x for x in lugares(ctx) if x.id not in evitar and x.rasgo("peligro") < 0.5]

    def actuar(self, ctx: Contexto, estrategia: Pieza) -> List[Propuesta]:
        impulso = str(estrategia.carga["impulso"])
        urgente = necesidad_urgente(ctx, impulso)
        lugar = self._lugar(ctx, impulso, estrategia) if urgente is not None else None
        if urgente is None or lugar is None or not (ctx.perfil.buscar_siempre or ctx.azar.probabilidad(urgente[1])):
            return []
        anotar_cara(ctx, "ii_a", impulso, recordado=False, forma=self.nombre)
        ganas = 0.25 + 0.75 * urgente[1]
        return [Propuesta(Verbo.MOVER, lugar.id, acotar(0.2 + 0.3 * ganas), 0.5, f"buscar por necesidad: {self.nombre}",
                          clase=lugar.clase)]

    def merito(self, ctx: Contexto, estrategia: Pieza, estado: str) -> Optional[float]:
        impulso = str(estrategia.carga["impulso"])
        rasgo = next((n.rasgo for n in ctx.perfil.necesidades if n.nombre == impulso), None)
        if rasgo is not None and algo_que_sacia_a_la_vista(ctx, impulso, rasgo):
            return 1.0
        return 0.0 if estado == est.AGOTADA else None


class BuscarFrontera(Buscar):
    """Hacia la frontera de lo visto más cercana (el destino de ``Explorar``)."""

    nombre = "buscar_frontera"

    def _lugar(self, ctx: Contexto, impulso: str, estrategia: Optional[Pieza]) -> Optional[Pieza]:
        return Explorar._nuevo(ctx)


class BuscarRecto(Buscar):
    """En línea recta: mantiene el rumbo y rodea los obstáculos; si no puede, elige otro (``Cuerpo.seguir_rumbo``). El
    rumbo es la fase de la estrategia (``paso``, decisión 17). Al volver a empezar no repite los últimos rumbos."""

    nombre = "buscar_recto"

    def __init__(self) -> None:
        self._usados: Dict[str, List[Any]] = {}   # impulso -> últimos rumbos, de una activación a la siguiente

    def _hay_paso(self, ctx: Contexto, impulso: str) -> bool:
        ubicacion = ctx.ubicacion()
        aqui = ctx.espacio.posicion(ubicacion)
        contiguos = ctx.espacio.contiguos(aqui) if aqui is not None else []
        return any(ctx.espacio.posicion(ctx.espacio.ubicacion_de(x, ubicacion)) in contiguos for x in self._permitidos(ctx))

    def paso(self, ctx: Contexto, estrategia: Pieza) -> Any:
        impulso, previo = str(estrategia.carga["impulso"]), estrategia.carga.get("paso")
        if not isinstance(previo, dict):   # recién activada
            previo = {"usados": self._usados.get(impulso, [])}
        estado = ctx.espacio.seguir_rumbo(ctx, previo, self._permitidos(ctx))
        if estado is None:
            return {k: v for k, v in previo.items() if k != "lugar"}
        self._usados[impulso] = estado["usados"]
        return estado

    def _lugar(self, ctx: Contexto, impulso: str, estrategia: Optional[Pieza]) -> Optional[Pieza]:
        paso = estrategia.carga.get("paso") if estrategia is not None else None
        destino = paso.get("lugar") if isinstance(paso, dict) else None
        return next((x for x in self._permitidos(ctx) if x.id == destino), None)


class BuscarPista(Buscar):
    """Hacia el terreno que suele estar cerca de lo que sacia (sección «pistas»), donde aún linda con lo no visto."""

    nombre = "buscar_pista"

    def _lugar(self, ctx: Contexto, impulso: str, estrategia: Optional[Pieza]) -> Optional[Pieza]:
        clave = f"{self.nombre}:{ctx.latido}:{impulso}"   # una ruta por latido: la piden la elección y la acción
        if clave not in ctx.extra:
            buenas = cast(Pistas, ctx.memoria.seccion(SECCION)).buenas(impulso) if ctx.memoria.tiene_seccion(SECCION) else set()
            ruta = ctx.espacio.ir_a_lo_visto(ctx, buenas, borde=True) if buenas else None
            ctx.extra[clave] = ruta[0] if ruta is not None else None
        destino = ctx.extra[clave]
        return next((x for x in self._permitidos(ctx) if x.id == destino), None)
