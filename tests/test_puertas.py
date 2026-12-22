"""Tests unitarios y de integración para conducta/puertas (apertura general de barreras)."""

from __future__ import annotations

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Necesidad, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.estrategias.seguir_en_movimiento import SeguirEnMovimiento


def _ctx_barrera_al_alcance(
    *,
    clase_barrera: str = "puerta",
    pared_ya_fallo: bool = False,
    barrera_ya_abrio: bool = False,
) -> Contexto:
    """Pasillo cerrado sin frontera transitable (``ir_a_la_frontera is None``):
    el agente está en (1, 1) con suelo conocido en (1, 1) y (1, 2), paredes conocidas alrededor,
    y una casilla no transitable ``clase_barrera`` en (2, 1) que linda con espacio desconocido (3, 1)."""
    perfil = Perfil(
        vitales_propios=True,
        necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
        rasgos_declarados=(),
    )
    mem = Memoria("completa")
    mapa = MapaCuadricula()
    # Pasillo (1,1) y (1,2) rodeado de paredes conocidas, salvo la barrera en (2,1) que da a (3,1) desconocido
    casillas = {
        (1, 1): "vacio",
        (1, 2): "vacio",
        (0, 1): "pared",
        (0, 2): "pared",
        (1, 0): "pared",
        (1, 3): "pared",
        (2, 2): "pared",
        (2, 1): clase_barrera,
    }
    mapa.casillas.update(casillas)
    mapa.paso_libre["vacio"] = 10
    mapa.paso_bloqueado["pared"] = 10
    mapa.paso_bloqueado[clase_barrera] = 2
    mapa.pisadas.add("vacio")
    if pared_ya_fallo:
        mapa.aprender_apertura(Verbo.USAR, "pared", abrio=False)  # type: ignore[attr-defined]
    if barrera_ya_abrio:
        mapa.aprender_apertura(Verbo.USAR, clase_barrera, abrio=True)  # type: ignore[attr-defined]
    mem.registrar_seccion("cuadricula", "Cuadricula", mapa)

    onda = Onda(ciclo=10, amplitud_max=20, frecuencia_ms=1000.0)
    onda.percibir(
        "Propiocepcion",
        Pieza(id="yo", tipo="Propiocepcion", carga={"ubicacion": "celda_1_1", "cuerpo": {"casillas": casillas, "orientacion": (1, 0)}}),
    )
    # Único lugar transitable contiguo: (1, 2)
    onda.percibir(
        "Exterocepcion",
        Pieza(
            id="celda_1_2",
            tipo="Exterocepcion",
            carga={"clase": "suelo", "rasgos": {"lugar": 1.0, "novedad": 0.0, "peligro": 0.0, "nutritivo": 0.0}, "datos": {"pos": (1, 2)}},
        ),
    )
    # Barrera al alcance en (2, 1)
    onda.percibir(
        "Exterocepcion",
        Pieza(
            id=f"{clase_barrera}_2_1",
            tipo="Exterocepcion",
            carga={
                "clase": clase_barrera,
                "rasgos": {"proximidad": 1.0, "lugar": 0.0, "nutritivo": 0.0, "recurso": 0.0, "peligro": 0.0},
                "datos": {"pos": (2, 1), "rel": (1, 0)},
            },
        ),
    )
    onda.reactiva.ef["Impulso"] = {
        "hambre": Pieza(id="hambre", tipo="Impulso", carga={"intensidad": 0.5, "rasgo": "nutritivo", "deficit": 0.5}),
    }
    return Contexto(
        onda=onda,
        soma=Soma(vitalidad=100.0, alimentacion=50.0, energia=100.0),
        arquetipo=Arquetipo(),
        memoria=mem,
        azar=Azar(1),
        perfil=perfil,
        con_experiencia=True,
        verbos={Verbo.MOVER, Verbo.COGER, Verbo.USAR},
        cuerpo=Cuadricula(),
    )


def test_reproduccion_barrera_cerrada_sin_frontera_propone_abrir() -> None:
    """Reproduce el defecto de main: con una barrera cerrada al alcance que linda con espacio
    desconocido y sin frontera transitable (``ir_a_la_frontera is None``), con ``ABRIR_BARRERAS = False``
    (``main``) ``SeguirEnMovimiento`` solo propone ``MOVER`` por el pasillo; con el arreglo propone
    ``USAR`` sobre la barrera con las mismas fuerzas ``0,3 / 0,5``."""
    ctx = _ctx_barrera_al_alcance(clase_barrera="puerta")
    assert ctx.espacio.ir_a_la_frontera(ctx) is None

    est = SeguirEnMovimiento()
    prop = est.actuar(ctx, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert prop is not None
    assert prop.verbo == Verbo.USAR
    assert prop.objetivo == "puerta_2_1"
    assert prop.arousal == 0.3 and prop.confianza == 0.5
    assert ctx.onda.notas["barrera_propuesta"] == {"tipo": "abrir", "verbo": "USAR", "clase": "puerta"}

    prev = SeguirEnMovimiento.ABRIR_BARRERAS
    SeguirEnMovimiento.ABRIR_BARRERAS = False
    try:
        ctx_off = _ctx_barrera_al_alcance(clase_barrera="puerta")
        prop_off = est.actuar(ctx_off, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
        assert prop_off is not None and prop_off.verbo == Verbo.MOVER
    finally:
        SeguirEnMovimiento.ABRIR_BARRERAS = prev


def test_descarta_clase_fija_tras_un_fallo_y_prioriza_aprendida() -> None:
    """Tras un fallo sobre una barrera fija (``pared``), no vuelve a proponer abrirla; si solo hay
    paredes ya probadas, cae a ``MOVER``."""
    ctx = _ctx_barrera_al_alcance(clase_barrera="pared", pared_ya_fallo=True)
    est = SeguirEnMovimiento()
    prop = est.actuar(ctx, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert prop is not None and prop.verbo == Verbo.MOVER

    ctx2 = _ctx_barrera_al_alcance(clase_barrera="puerta", pared_ya_fallo=True, barrera_ya_abrio=True)
    prop2 = est.actuar(ctx2, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert prop2 is not None and prop2.verbo == Verbo.USAR and prop2.objetivo == "puerta_2_1"


def test_barrera_respeta_requisitos_de_inventario_faltantes() -> None:
    """Si ``Requisitos`` indica que ``USAR`` sobre una clase requiere un objeto que falta en el
    inventario, ``barrera_abrible`` no intenta abrirla."""
    from ida.s3.interpretar.requisito import RequisitoAccion, Requisitos

    ctx = _ctx_barrera_al_alcance(clase_barrera="puerta_con_llave", pared_ya_fallo=True)
    reqs = Requisitos()
    reqs.requisitos[(Verbo.USAR, "puerta_con_llave")] = RequisitoAccion(
        verbo=Verbo.USAR, objetivo="puerta_con_llave", requiere_inventario={"llave": 1}
    )
    ctx.memoria.registrar_seccion("requisitos", "Requisitos", reqs)

    est = SeguirEnMovimiento()
    prop = est.actuar(ctx, Pieza(id="e_mov", tipo="Estrategia", carga={"impulso": "hambre"}))
    assert prop is not None and prop.verbo == Verbo.MOVER


def test_integracion_keycorridor_abre_puerta_y_limita_fallos_en_pared() -> None:
    """Integración en un episodio corto de ``KeyCorridorS3R2`` (semilla 31, con manual):
    con ``ABRIR_BARRERAS = True`` propone y abre al menos una puerta en <= 80 pasos, y tras aprender
    que la pared no se abre, los fallos sobre pared quedan en <= 1."""
    import pytest

    pytest.importorskip("minigrid")
    from ida.core.latido import Organismo
    from ida.mundos.minigrid.adaptador import MundoMiniGrid
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid("MiniGrid-KeyCorridorS3R2-v0")
    ag = Azar(31).derivar(1)
    m.reiniciar(ag.semilla)
    mem = Memoria(m.perfil.memoria)
    mem.aplicar_manual(m.manual())
    arq = Arquetipo(linaje="MiniGrid", apertura=0.5, responsabilidad=0.5, neuroticismo=0.5, extraversion=0.5, umbral_miedo=0.6)
    org = Organismo(m, crear_sistemas(), arq, mem, ag, con_experiencia=True)
    org.ops_por_ms = 40.0

    propuestas = 0

    def al_latir(o: object, onda: Onda) -> None:
        nonlocal propuestas
        if "barrera_propuesta" in onda.notas:
            propuestas += 1

    org.vivir(160, al_latir=al_latir)
    mapa = mem.seccion("cuadricula")
    assert isinstance(mapa, MapaCuadricula)
    assert propuestas > 0
    assert m.hitos.get("puerta_abierta") is not None
    assert mapa.aperturas_fallo.get((Verbo.USAR, "pared"), 0) <= 1

