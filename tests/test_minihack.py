"""Tests del adaptador de MiniHack (encargo 63): el contrato del mundo, el manual, el cuerpo y el determinismo.

MiniHack depende de NLE, que solo corre en Linux (WSL en Windows): sin él, se saltan.
"""

import os
import random
import sys

import pytest

pytest.importorskip("minihack")
pytest.importorskip("nle")

from ida.cuerpos.cuadricula import Cuadricula  # noqa: E402
from ida.mundos import cargar  # noqa: E402
from ida.mundos.minihack import PERFIL_MINIHACK, TAREAS, MundoMiniHack, cargar_manual  # noqa: E402
from ida.mundos.minihack.adaptador import TRANSITABLES  # noqa: E402
from ida.mundos.minihack.cuerpo import CuerpoMiniHack  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas"))
import evaluar_minihack as ev  # noqa: E402

ROOM, KEYROOM, MEMENTO = TAREAS


@pytest.fixture(scope="module")
def room():
    m = MundoMiniHack(entorno=ROOM)
    yield m
    m.cerrar()


@pytest.fixture(scope="module")
def keyroom():
    m = MundoMiniHack(entorno=KEYROOM)
    yield m
    m.cerrar()


def test_registrado_y_perfil():
    assert cargar("minihack") is MundoMiniHack
    assert MundoMiniHack.perfil is PERFIL_MINIHACK
    assert {n.nombre for n in PERFIL_MINIHACK.necesidades} == {"hambre", "salud"}
    assert PERFIL_MINIHACK.rasgos_declarados == ()


def test_manual_estricto_con_citas():
    manual = cargar_manual()
    assert manual["hechos"]
    for h in manual["hechos"]:
        assert h["cita"].strip() and h["lugar"].startswith("https://minihack.readthedocs.io/")
        assert h["clase"] in ("invariante", "tarea")
    # D19: la documentación no dice que los monstruos dañen; no se declara.
    assert not any(h.get("sujeto") == "monstruo" for h in manual["hechos"])
    assert MundoMiniHack(entorno=ROOM, manual=False).manual() == {}


def test_misma_semilla_mismo_nivel(room):
    room.reiniciar(31)
    a = (room._pos(), sorted(room._pantalla().items()))
    room.reiniciar(32)
    b = (room._pos(), sorted(room._pantalla().items()))
    room.reiniciar(31)
    assert (room._pos(), sorted(room._pantalla().items())) == a != b


def test_observacion_en_bruto(room):
    room.reiniciar(31)
    o = room.observar()
    x, y = room._pos()
    assert o.ubicacion == f"celda_{x}_{y}"
    assert o.vitales is not None and o.vitales["vitalidad"] == 100.0 and o.vitales["comida"] == 100.0
    cosas = [e for e in o.entidades if e.rasgos.get("lugar", 0.0) < 0.5]
    lugares = [e for e in o.entidades if e.rasgos.get("lugar", 0.0) >= 0.5]
    assert any(e.clase == "escalera" for e in cosas)
    assert all(e.clase not in ("pared", "suelo") for e in cosas)        # van en las casillas
    for e in cosas:
        assert set(e.rasgos) == {"proximidad", "agente"}                 # sin valoraciones
        assert e.rasgos["agente"] == (1.0 if e.clase in ("monstruo", "mascota") else 0.0)
        assert e.id == f"{e.clase}_{e.datos['pos'][0]}_{e.datos['pos'][1]}"
    for lugar in lugares:
        px, py = lugar.datos["pos"]
        assert abs(px - x) + abs(py - y) == 1
        assert o.cuerpo is not None and o.cuerpo["casillas"][(px, py)] in TRANSITABLES | {"llave"}
    assert room.verbos() == {Verbo.MOVER, Verbo.COMER, Verbo.ATACAR}
    assert type(room.registro().cuerpo) is Cuadricula


def test_observacion_y_efecto_sin_recompensa(room):
    """La recompensa del entorno solo va al diagnóstico: ni la Observación ni el Efecto la llevan."""
    room.reiniciar(31)
    obs = room.observar()
    ef = room.ejecutar_primitivas(["move_right"])
    obs2 = room.observar()
    for o in (obs, obs2):
        assert "recompensa" not in vars(o) and "recompensa" not in str(o.cuerpo)
        assert all("recompensa" not in e.rasgos and "recompensa" not in e.datos for e in o.entidades)
    assert "recompensa" not in vars(ef) and "recompensa" not in str(ef.medidas) and "recompensa" not in ef.delta


def test_keyroom_coger_y_usar(keyroom):
    """COGER la llave ([mover hacia ella] + [do]) y USAR la puerta ([apply]) en un nivel con la llave y la puerta a la
    vista desde el nacimiento."""
    assert {Verbo.COGER, Verbo.USAR} <= keyroom.verbos()
    assert isinstance(keyroom.registro().cuerpo, CuerpoMiniHack)
    assert keyroom.registro().cuerpo.motor().actua_sobre_cosa(Verbo.USAR)
    for semilla in range(1, 40):
        keyroom.reiniciar(semilla)
        vistas = keyroom._pantalla()
        llave = [p for p, c in vistas.items() if c[0] == "llave"]
        if llave and any(c[0] == "puerta" for c in vistas.values()):
            break
    else:
        pytest.fail("ningún nivel con la llave y la puerta a la vista")
    obtenido = None
    for _ in range(40):
        (x, y), (lx, ly) = keyroom._pos(), llave[0]
        if abs(lx - x) + abs(ly - y) == 1:
            paso = {(1, 0): "move_right", (-1, 0): "move_left", (0, 1): "move_down", (0, -1): "move_up"}[(lx - x, ly - y)]
            obtenido = keyroom.ejecutar_primitivas([paso, "do"]).obtenido
            break
        paso = "move_right" if lx > x else "move_left" if lx < x else "move_down" if ly > y else "move_up"
        keyroom.ejecutar_primitivas([paso])
    assert obtenido == "llave" and keyroom.observar().inventario == {"llave": 1.0}


def test_fin_por_tiempo_conserva_las_constantes(keyroom):
    keyroom.reiniciar(31)
    while not keyroom.terminado():
        keyroom.ejecutar_primitivas(["move_up"])    # contra la pared: el tiempo corre y no pasa nada
    assert keyroom.diagnostico()["causa_fin"] == "tiempo"
    assert keyroom.observar().vitales["vitalidad"] == 100.0     # NLE pone blstats a cero al terminar


def test_azar_termina_con_causa():
    m = MundoMiniHack(entorno=MEMENTO)
    try:
        rng = random.Random(1)
        m.reiniciar(31)
        while not m.terminado():
            m.paso_nativo(rng.randrange(m.acciones_nativas()))
        assert m.diagnostico()["causa_fin"] in ("meta", "trampa", "tiempo", "muerte")
    finally:
        m.cerrar()


def test_misma_semilla_misma_vida():
    """Determinismo: dos vidas de IdA con la misma semilla dan la misma traza (plazo lógico, tope corto de latidos)."""
    assert ev.verificar_determinismo(ROOM, 31, plazo_logico=40.0, latidos_por_paso=2)


def test_newcombe():
    d, ic = ev.diferencia_newcombe(50, 100, 20, 100)
    assert d == 30.0 and ic[0] < 30.0 < ic[1]
