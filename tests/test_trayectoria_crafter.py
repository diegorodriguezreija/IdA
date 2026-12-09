"""G2 en Crafter: la posición del jugador en el mapa no llega al organismo; el cuerpo integra su trayectoria.

- Al nacer, la ubicación es el origen del marco propio, aunque el jugador esté en el centro del mapa.
- Lo visto llega en el marco propio (posición real − nacimiento), con error de posición 0 a lo largo de un paseo.
- ``jugador.pos`` solo se lee en ``_real``, y ``_real`` solo desde el sensor, la propiocepción del avance, el canal de
  diagnóstico, la medida del error y la interfaz (escena y vista). Ningún paquete de ``ida`` fuera de los adaptadores lee
  el error de posición.
"""

import inspect
import os
import re

import pytest

pytest.importorskip("crafter")

from ida.mundos.crafter import MundoCrafter  # noqa: E402
from ida.mundos.crafter import adaptador  # noqa: E402

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# Quién puede leer la posición real y para qué (docstring de ``ida/mundos/crafter/adaptador.py``).
LECTORES_DE_REAL = {
    "reiniciar",            # el nacimiento, para medir el error
    "_marco",               # sensor: de la casilla leída a lo relativo al cuerpo
    "error_posicion",       # medida
    "_vista_local",         # sensor: el mundo alrededor del cuerpo
    "_cosas",               # sensor
    "_delante",             # sensor
    "_cosa_delante",        # medida en bruto para el juicio del efecto (fase 1, paso 1): la clase de delante, sin posición
    "observar",             # sensor: el mundo alrededor del cuerpo, pasado a relativo
    "_paso",                # propiocepción: si el paso movió el cuerpo
    "_peligrosos_cerca",    # canal de diagnóstico
    "_contacto",            # canal de diagnóstico
    "escena",               # interfaz (no la lee el organismo)
    "vista",                # interfaz
}


def test_nace_en_el_origen_de_su_marco_y_el_error_es_cero():
    m = MundoCrafter(vista="oficial")
    m.reiniciar(31)
    real0 = tuple(int(v) for v in m.jugador.pos)
    assert real0 != (0, 0)
    o = m.observar()
    assert o.ubicacion == "celda_0_0"
    for paso in ["move_left"] * 6 + ["move_up"] * 4 + ["move_right"] * 3 + ["move_down"] * 5:
        m.ejecutar_primitivas([paso])
        o = m.observar()
        real = tuple(int(v) for v in m.jugador.pos)
        assert o.ubicacion == f"celda_{real[0] - real0[0]}_{real[1] - real0[1]}"
        assert m.error_posicion() == 0
        for e in o.entidades:
            x, y = e.datos["pos"]
            mat, obj = m.env._world[(x + real0[0], y + real0[1])]
            assert e.clase in (adaptador.MATERIALES.get(mat), "suelo") or obj is not None, e.id
        for (x, y), clase in o.cuerpo["casillas"].items():
            mat, _ = m.env._world[(x + real0[0], y + real0[1])]
            assert clase == (adaptador.MATERIALES.get(mat) or adaptador.SUELOS.get(mat) or mat)
    assert m.correcciones == []


def test_la_posicion_real_solo_se_lee_donde_se_declara():
    fuente = inspect.getsource(adaptador.MundoCrafter)
    assert fuente.count("self.jugador.pos") == 1                       # solo en _real
    lectores = {n for n, f in vars(adaptador.MundoCrafter).items()
                if callable(f) and n != "_real" and "_real()" in inspect.getsource(f)}
    assert lectores == LECTORES_DE_REAL


def test_el_organismo_no_lee_el_error_de_posicion():
    patron = re.compile(r"error_posicion|_nacimiento|\._real\(\)")
    for raiz, _, ficheros in os.walk(os.path.join(RAIZ, "ida")):
        if os.sep + "mundos" + os.sep in raiz + os.sep:
            continue
        for f in ficheros:
            if f.endswith(".py"):
                with open(os.path.join(raiz, f), encoding="utf-8") as fh:
                    assert not patron.search(fh.read()), os.path.join(raiz, f)
