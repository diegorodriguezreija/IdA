"""Tests de reproducción e integración para el paso «memoria por necesidad» (fase 3).

Reproducen los tres defectos encontrados en el encargo 51 y deben fallar en ``main`` (y con el
interruptor ``MEMORIA_POR_NECESIDAD = False``):
(a) Con dos necesidades nutritivas, una pieza recordada fuera de vista no entra en ``Valoracion``
    (``_nutritivo_sin_ambiguedad``, ``ida/s1/sentir/valoracion.py:238``).
(b) ``RecordarComida`` se bloquea por cualquier cosa nutritiva a la vista, aunque no sirva para la
    necesidad activa (``ida/s2/reaccionar/estrategias/recordar_comida.py:76``).
(c) ``MemoriaEpisodica`` / ``Episodio`` no distingue para qué necesidad concreta sirvió cada suceso
    (``ida/core/memoria/memoria_episodica.py:84``).
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.episodios import VALIOSO, Episodio, Episodios
from ida.nucleo.mundo import Escala, Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.interpretar.apetencia import Aliestesia
from ida.s1.sentir.valoracion import Valoracion
from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida


class _EspacioSimple:
    """Espacio mínimo de cuadrícula para aislar Valoracion y RecordarComida."""

    con_espacio = True

    def posicion(self, ubicacion: Optional[str]) -> Optional[Tuple[float, float]]:
        if not ubicacion or not ubicacion.startswith("celda_"):
            return None
        _, x, y = ubicacion.split("_")
        return (float(x), float(y))

    def distancia(self, a: Any, b: Any) -> Optional[float]:
        if a is None or b is None:
            return None
        return float(abs(a[0] - b[0]) + abs(a[1] - b[1]))

    def percibidas(self, cuerpo: Any) -> List[Tuple[int, int]]:
        return []


def _perfil_dos_necesidades() -> Perfil:
    return Perfil(
        vitales_propios=True,
        escala=Escala(alcance_gradiente=16.0),
        necesidades=(
            Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
            Necesidad("sed", ("agua",), 95.0, "nutritivo"),
        ),
        rasgos_declarados=(),
    )


def _ctx_dos_necesidades(
    *,
    comida: float = 95.0,
    agua: float = 20.0,
    objetos_vistos: Optional[List[Pieza]] = None,
    lugares_vistos: Optional[List[Pieza]] = None,
    accion_previa: Optional[Pieza] = None,
    latido: int = 20,
) -> Contexto:
    perfil = _perfil_dos_necesidades()
    mem = Memoria(perfil.memoria)
    mem.registrar_seccion("satisface", "Apetencia", Aliestesia())
    mem.registrar_seccion("episodios", "MemoriaEpisodica", Episodios())
    mem.aplicar_manual(
        {
            "hechos": [
                {"tipo": "proposicion", "sujeto": "baya", "relacion": "NUTRITIVO", "necesidad": "hambre"},
                {"tipo": "proposicion", "sujeto": "fuente", "relacion": "NUTRITIVO", "necesidad": "sed"},
            ]
        }
    )
    ef_ant = {"Accion": {"Accion": accion_previa}} if accion_previa is not None else None
    onda = Onda(ciclo=latido, amplitud_max=10, frecuencia_ms=1000.0, ef_anterior=ef_ant)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": "celda_5_5"}))
    onda.percibir("Interocepcion", Pieza(id="comida", tipo="Interocepcion", carga={"valor": comida}))
    onda.percibir("Interocepcion", Pieza(id="agua", tipo="Interocepcion", carga={"valor": agua}))
    onda.percibir("Interocepcion", Pieza(id="alimentacion", tipo="Interocepcion", carga={"valor": min(comida, agua)}))
    for p in objetos_vistos or []:
        onda.percibir("Exterocepcion", p)
        onda.percibir("Objeto", p)
    for p in lugares_vistos or []:
        onda.percibir("Exterocepcion", p)
    soma = Soma(vitalidad=100.0, alimentacion=min(comida, agua), energia=100.0)
    ctx = Contexto(
        onda=onda,
        soma=soma,
        arquetipo=Arquetipo(),
        memoria=mem,
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COMER, Verbo.ESPERAR},
        cuerpo=Cuadricula(),
    )
    return ctx


def test_defecto_a_valoracion_usa_recordada_de_necesidad_activa_con_dos_necesidades() -> None:
    """Defecto (a): con dos necesidades nutritivas (hambre y sed), estando saciado de comida pero
    con sed, una fuente recordada fuera de vista al oeste debe entrar en ``Valoracion.orden_lugares``
    y preferir el paso hacia el oeste frente al este (donde solo hay una baya visible)."""
    baya_este = Pieza(
        id="baya_7_5",
        tipo="Exterocepcion",
        carga={"clase": "baya", "rasgos": {"nutritivo": 0.6, "proximidad": 0.8}, "datos": {"pos": (7, 5)}},
    )
    oeste = Pieza(
        id="celda_4_5",
        tipo="Exterocepcion",
        carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "nutritivo": 0.0}, "datos": {"pos": (4, 5)}},
    )
    este = Pieza(
        id="celda_6_5",
        tipo="Exterocepcion",
        carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "nutritivo": 0.5}, "datos": {"pos": (6, 5)}},
    )
    ctx = _ctx_dos_necesidades(comida=95.0, agua=15.0, objetos_vistos=[baya_este], lugares_vistos=[oeste, este], latido=25)
    ep_almacen: Episodios = ctx.memoria.seccion("episodios")  # type: ignore[assignment]
    ep_almacen.registrar(Episodio("fuente_2_5", "fuente", Verbo.COMER, Relacion.NUTRITIVO, (2, 5), 10, VALIOSO))
    ep_almacen.vistas["fuente_2_5"] = (2, 5)

    orden = Valoracion.orden_lugares(ctx, [oeste, este])
    # Con el arreglo, la fuente recordada al oeste (que satisface sed) entra en el gradiente hacia oeste.
    assert orden["celda_4_5"] > 0.0


def test_defecto_b_recordar_comida_no_se_bloquea_por_recurso_de_otra_necesidad() -> None:
    """Defecto (b): con sed y una baya (hambre) a la vista, ``RecordarComida`` para el impulso ``sed``
    NO debe quedar bloqueada por la baya y debe proponer avanzar hacia la fuente recordada."""
    baya_vista = Pieza(
        id="baya_6_5",
        tipo="Exterocepcion",
        carga={"clase": "baya", "rasgos": {"nutritivo": 0.6, "proximidad": 1.0}, "datos": {"pos": (6, 5)}},
    )
    oeste = Pieza(
        id="celda_4_5",
        tipo="Exterocepcion",
        carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "peligro": 0.0}, "datos": {"pos": (4, 5)}},
    )
    ctx = _ctx_dos_necesidades(comida=95.0, agua=15.0, objetos_vistos=[baya_vista], lugares_vistos=[oeste], latido=30)
    ctx.memoria.registrar_transicion("celda_5_5", "celda_4_5", 5)
    ctx.memoria.registrar_donde("fuente", "celda_4_5", 5)

    rc = RecordarComida()
    assert rc.elegible(ctx, "sed", 0.84) is True
    plan = RecordarComida._plan(ctx, "sed")
    assert plan is not None
    puerta, _, clase = plan
    assert puerta.id == "celda_4_5"
    assert clase == "fuente"


def test_defecto_c_memoria_episodica_guarda_necesidad_satisfecha() -> None:
    """Defecto (c): tras consumir algo que sube ``sed`` (y no ``hambre``), ``MemoriaEpisodica`` debe
    registrar en el episodio qué necesidad concreta satisfizo y poder filtrarlo por necesidad."""
    previa = Pieza(
        id="Accion",
        tipo="Accion",
        carga={"verbo": Verbo.COMER, "objetivo": "fuente_4_5", "clase": "fuente", "exito": True},
    )
    ctx = _ctx_dos_necesidades(comida=95.0, agua=40.0, accion_previa=previa, latido=12)
    comp = MemoriaEpisodica()
    ctx.onda.percibir(
        "Exterocepcion",
        Pieza(id="fuente_4_5", tipo="Exterocepcion", carga={"clase": "fuente", "datos": {"pos": (4, 5)}}),
    )
    ap = ctx.memoria.aprender(
        Verbo.COMER,
        "fuente",
        {"agua": 25.0, "alimentacion": 25.0},
        None,
        None,
        True,
        12,
        subieron=("sed",),
    )
    ctx.extra["aprendizaje"] = ap
    comp.aprender(ctx)

    ep_almacen: Episodios = ctx.memoria.seccion("episodios")  # type: ignore[assignment]
    ep = ep_almacen.ultimo.get("fuente_4_5")
    assert ep is not None
    assert getattr(ep, "necesidades", ()) == ("sed",)
    # Filtrado por necesidad: aparece para "sed" y NO para "hambre"
    vistas: Dict[str, str] = {"fuente_4_5": "fuente"}
    act_sed = ep_almacen.activaciones(Relacion.NUTRITIVO, vistas, 13, lambda _: True, necesidad="sed")
    act_hambre = ep_almacen.activaciones(Relacion.NUTRITIVO, vistas, 13, lambda _: True, necesidad="hambre")
    assert "fuente_4_5" in act_sed
    assert "fuente_4_5" not in act_hambre


def test_interruptor_apagado_reproduce_main() -> None:
    """Con ``MEMORIA_POR_NECESIDAD = False``, se restaura el comportamiento de ``main``."""
    previo = MemoriaEpisodica.MEMORIA_POR_NECESIDAD
    MemoriaEpisodica.MEMORIA_POR_NECESIDAD = False
    try:
        baya_vista = Pieza(
            id="baya_6_5",
            tipo="Exterocepcion",
            carga={"clase": "baya", "rasgos": {"nutritivo": 0.6, "proximidad": 1.0}, "datos": {"pos": (6, 5)}},
        )
        oeste = Pieza(
            id="celda_4_5",
            tipo="Exterocepcion",
            carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "peligro": 0.0}, "datos": {"pos": (4, 5)}},
        )
        ctx = _ctx_dos_necesidades(comida=95.0, agua=15.0, objetos_vistos=[baya_vista], lugares_vistos=[oeste], latido=30)
        ctx.memoria.registrar_transicion("celda_5_5", "celda_4_5", 5)
        ctx.memoria.registrar_donde("fuente", "celda_4_5", 5)
        assert RecordarComida().elegible(ctx, "sed", 0.84) is False
    finally:
        MemoriaEpisodica.MEMORIA_POR_NECESIDAD = previo


def test_integracion_valoracion_y_recordar_comida_no_eligen_recurso_equivocado() -> None:
    """Integración: si solo se recuerda ``baya`` (hambre) y el impulso es ``sed``, ``RecordarComida``
    no debe proponer ir hacia la baya; si se recuerda ``fuente`` (sed), sí propone ir hacia ella."""
    oeste = Pieza(
        id="celda_4_5",
        tipo="Exterocepcion",
        carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0, "peligro": 0.0}, "datos": {"pos": (4, 5)}},
    )
    ctx = _ctx_dos_necesidades(comida=95.0, agua=15.0, objetos_vistos=[], lugares_vistos=[oeste], latido=30)
    ctx.memoria.registrar_transicion("celda_5_5", "celda_4_5", 5)
    ctx.memoria.registrar_donde("baya", "celda_4_5", 5)

    rc = RecordarComida()
    # Solo se conoce dónde está "baya" (hambre), pero el impulso es "sed": no elegible
    assert rc.elegible(ctx, "sed", 0.84) is False

    # Al recordar también "fuente" (sed), sí se vuelve elegible y propone moverse hacia ella
    ctx.memoria.registrar_donde("fuente", "celda_4_5", 6)
    assert rc.elegible(ctx, "sed", 0.84) is True
    prop = rc.actuar(ctx, Pieza(id="e_rc", tipo="Estrategia", carga={"impulso": "sed"}))
    assert prop is not None
    assert prop.verbo == Verbo.MOVER
    assert prop.objetivo == "celda_4_5"

