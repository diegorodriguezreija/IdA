"""Tests de G4a (peligro estático y obstáculos dinámicos):
- Valoracion._lugares marca peligro en lugares ocupados por una clase peligrosa y 0 en los seguros contiguos;
- ir_por_el_mapa, ir_a_la_frontera y MapaCuadricula.vecinos_de_lugar rodean las casillas peligrosas;
- MotorCuadricula con observar_al_girar=True solo gira ante casillas por_ver o en entornos dinámicos;
- MapaLocal detecta dinamismo espontáneo sin confundirlo con las propias acciones de interacción.
"""

from types import SimpleNamespace
from typing import Any, Dict, Iterable, Tuple

from ida.cuerpos.cuadricula import Cuadricula
from ida.cuerpos.cuadricula.mapa import ir_a_la_frontera, ir_por_el_mapa
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.cuerpos.cuadricula.motor import MotorCuadricula
from ida.cuerpos.cuadricula.s1.interpretar.mapa_local import MapaLocal
from ida.nucleo.mundo import Efecto, Perfil
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Verbo
from ida.s1.sentir.valoracion import Valoracion

GIRO = {"izquierda": "left", "derecha": "right", "avanzar": "forward", "comer": "forward", "coger": "pickup",
        "soltar": "drop", "usar": "toggle"}
TODAS = ["left", "right", "forward", "pickup", "drop", "toggle", "done"]


def _mem_con_mapa(mapa: MapaCuadricula, peligrosas: Iterable[str] = ()) -> Any:
    pel = set(peligrosas)
    return SimpleNamespace(
        tiene_seccion=lambda n: n == "cuadricula",
        seccion=lambda n: mapa,
        seccion_propia=lambda n, d: mapa,
        peligrosa=lambda c: c in pel,
        proposicion=lambda c, r: None,
    )


def _poner(onda: Onda, pid: str, tipo: str, carga: Dict[str, Any]) -> None:
    onda.percibir(tipo, Pieza(id=pid, tipo=tipo, carga=carga))


def test_valoracion_marca_peligro_en_lugar_ocupado_y_no_en_vecinos() -> None:
    onda = Onda(1, 50, 100.0)
    _poner(onda, "yo", "Propiocepcion", {"ubicacion": "celda_0_0"})
    _poner(onda, "peligro_1_0", "Exterocepcion", {
        "clase": "fuego", "rasgos": {"proximidad": 1.0, "agente": 0.0}, "datos": {"pos": (1, 0)},
    })
    _poner(onda, "celda_1_0", "Exterocepcion", {
        "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (1, 0)},
    })
    _poner(onda, "celda_0_1", "Exterocepcion", {
        "clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (0, 1)},
    })
    cuerpo = Cuadricula()
    ctx = SimpleNamespace(
        onda=onda,
        perfil=Perfil(),
        espacio=cuerpo,
        cuerpo=cuerpo,
        memoria=_mem_con_mapa(MapaCuadricula(), peligrosas=("fuego",)),
    )
    Valoracion().reactiva(ctx)
    assert onda.ev("Exterocepcion")["celda_1_0"].rasgo("peligro") == Valoracion.PELIGRO_LUGAR
    assert onda.ev("Exterocepcion")["celda_0_1"].rasgo("peligro") == 0.0


def test_mapa_cognitivo_rodea_casillas_peligrosas() -> None:
    mapa = MapaCuadricula()
    # Pasillo recto (0,0)-(1,0)-(2,0) bloqueado por clase peligrosa en (1,0), rodeo por y=1
    for p, c in (((0, 0), "suelo"), ((1, 0), "trampa"), ((2, 0), "meta"),
                 ((0, 1), "suelo"), ((1, 1), "suelo"), ((2, 1), "suelo")):
        mapa.casillas[p] = c
    mapa.paso_libre["suelo"] = 5
    mapa.paso_libre["trampa"] = 2

    ctx = SimpleNamespace(
        ubicacion=lambda: "celda_0_0",
        con_experiencia=True,
        memoria=_mem_con_mapa(mapa, peligrosas=("trampa",)),
    )
    ruta = ir_por_el_mapa(ctx, "meta")
    assert ruta is not None
    assert ruta[0] == (0, 1)      # rodea hacia (0, 1), nunca entra en (1, 0)

    # vecinos_de_lugar también excluye trampa como paso intermedio
    vecinos = mapa.vecinos_de_lugar("celda_0_0", "celda_2_0", peligrosa=lambda c: c == "trampa")
    assert "celda_1_0" not in vecinos
    assert "celda_0_1" in vecinos

    # ir_a_la_frontera tampoco atraviesa trampa
    mapa2 = MapaCuadricula()
    for p, c in (((0, 0), "suelo"), ((1, 0), "trampa"), ((0, 1), "suelo"), ((-1, 0), "pared"), ((0, -1), "pared")):
        mapa2.casillas[p] = c
    mapa2.paso_libre["suelo"] = 5
    mapa2.paso_libre["trampa"] = 2
    mapa2.paso_bloqueado["pared"] = 5
    mapa2.pisadas.add("suelo")
    ctx2 = SimpleNamespace(
        ubicacion=lambda: "celda_0_0",
        con_experiencia=True,
        memoria=_mem_con_mapa(mapa2, peligrosas=("trampa",)),
    )
    # Ya está en frontera? (0,0) tiene las 4 vecinas en mapa2, así que busca frontera por (0,1)
    frontera = ir_a_la_frontera(ctx2)
    assert frontera is not None
    assert frontera[0] == (0, 1)


def test_motor_observar_al_girar_en_por_ver_y_dinamico() -> None:
    motor = MotorCuadricula(3, "giro", GIRO, observar_al_girar=True)
    mapa = MapaCuadricula()

    def _ctx(por_ver: bool, dinamico: bool) -> Any:
        mapa.dinamico = dinamico
        onda = Onda(1, 50, 100.0)
        _poner(onda, "yo", "Propiocepcion", {"ubicacion": "celda_2_2", "cuerpo": {"orientacion": (1, 0)}})
        _poner(onda, "celda_2_3", "Exterocepcion", {
            "clase": "suelo", "rasgos": {"lugar": 1.0}, "datos": {"pos": (2, 3), "por_ver": por_ver},
        })
        return SimpleNamespace(onda=onda, memoria=_mem_con_mapa(mapa))

    mover = SimpleNamespace(carga={"verbo": Verbo.MOVER, "objetivo": "celda_2_3"})
    # Estático y ya visto: sinergia normal
    assert motor.primitivas(mover, _ctx(por_ver=False, dinamico=False), TODAS) == ["right", "forward"]
    # Casilla no vista (por_ver): solo gira para mirar
    assert motor.primitivas(mover, _ctx(por_ver=True, dinamico=False), TODAS) == ["right"]
    # Entorno dinámico: solo gira para observar antes de avanzar
    assert motor.primitivas(mover, _ctx(por_ver=False, dinamico=True), TODAS) == ["right"]
    # Juzgar: un giro puro de orientación cuenta como éxito cuando observar_al_girar=True
    assert motor.juzgar(mover, ["right"], Efecto(medidas={"avance": None}))
    assert not motor.juzgar(mover, ["forward"], Efecto(medidas={"avance": False}))


def test_mapa_local_detecta_dinamismo_espontaneo_y_no_accion_propia() -> None:
    def _correr(prev_accion: Dict[str, Any], casillas_nuevas: Dict[Tuple[int, int], str]) -> bool:
        mapa = MapaCuadricula()
        mapa.casillas = {(0, 0): "vacio", (1, 0): "puerta_cerrada", (3, 0): "vacio"}
        mapa.yo_previo = ((0, 0), (0, 1))
        onda = Onda(2, 50, 100.0, ef_anterior={"Accion": {"Accion": Pieza(id="Accion", tipo="Accion", carga=prev_accion)}})
        _poner(onda, "yo", "Propiocepcion", {
            "ubicacion": "celda_0_0",
            "cuerpo": {"orientacion": (1, 0), "casillas": casillas_nuevas},
        })
        ctx = SimpleNamespace(onda=onda, memoria=_mem_con_mapa(mapa))
        comp = MapaLocal()
        comp.de_cuerpo = "cuadricula"
        comp.aprender(ctx)
        return mapa.dinamico

    # Abrir una puerta delante tras girar: NO es dinamismo espontáneo
    assert not _correr(
        {"verbo": Verbo.USAR, "objetivo": "puerta_cerrada_1_0", "exito": True},
        {(0, 0): "vacio", (1, 0): "puerta", (3, 0): "vacio"},
    )
    # Una casilla lejana cambia sola sin actuar sobre ella: SÍ es dinamismo espontáneo
    assert _correr(
        {"verbo": Verbo.MOVER, "objetivo": "celda_0_1", "exito": True},
        {(0, 0): "vacio", (1, 0): "puerta_cerrada", (3, 0): "obstaculo"},
    )
