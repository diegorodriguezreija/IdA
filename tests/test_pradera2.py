"""Tests de la pradera 2 (opción hogar, encargo 50, especificación docs/propuestas/pradera2.md)."""

from __future__ import annotations

import gzip
import hashlib
import json
import pathlib
import random

from ida.core.latido import Organismo
from ida.mundos.opciones import convertir, validar_declaracion
from ida.mundos.pradera import EntornoPradera, MundoPradera
from ida.mundos.pradera.entorno import ACCIONES, MAX_BAYAS, ORILLA, RADIO_DIA, _chebyshev
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas


# Hashes de trayectoria de la pradera 1 medidos ANTES de añadir la opción hogar (semillas 31-33, 500 pasos).
HASHES_PRADERA1 = {
    31: "9bf9b06a2bd3d931a9a861143e32de66425a0692b49722367023fe522e3c4ef1",
    32: "24f9e4012d5220fbe004589f006377af2a49df27536581c1b6472e1d00caa854",
    33: "5b8458f16abb2f77cb4f21d848905393573c72a00b30d56e1421fd6dd3b1d000",
}


def test_pradera2_hogar_por_defecto_y_mancha_natal() -> None:
    """Opción hogar encendida por defecto: 5 arbustos llenos sin reposición y ≥ 8 casillas a las demás."""
    ops = MundoPradera.opciones()
    assert all(validar_declaracion(o) == [] for o in ops)
    hogar_op = next(o for o in ops if o["nombre"] == "hogar")
    assert hogar_op["defecto"] is True
    assert convertir(ops, {"hogar": "false"})["hogar"] is False

    for sem in (31, 32, 33):
        env = EntornoPradera()
        env.reiniciar(sem)
        assert env.hogar is True
        assert env.mancha_hogar_id == 0
        assert 16 <= len(env.manchas) <= 24

        hogar_arbs = env.manchas[0]
        assert len(hogar_arbs) == 5
        assert sum(a.bayas(0, env.reposicion) for a in hogar_arbs) == 25
        for a in hogar_arbs:
            assert a.se_repone is False
            assert a.bayas(0, env.reposicion) == MAX_BAYAS

        # Distancia mínima de 8 casillas entre cualquier arbusto del hogar y cualquier otra mancha
        hogar_pos = [a.pos for a in hogar_arbs]
        for mid, arbs in env.manchas.items():
            if mid == 0:
                continue
            for a in arbs:
                assert a.se_repone is True
                assert all(_chebyshev(a.pos, h) >= 8 for h in hogar_pos)


def test_pradera2_hogar_no_se_repone_nunca() -> None:
    env = EntornoPradera(hogar=True)
    env.reiniciar(31)
    arb = env.manchas[0][0]
    for _ in range(MAX_BAYAS):
        assert arb.comer(10, 60) is True
    assert arb.bayas(10, 60) == 0
    assert arb.bayas(70, 60) == 0
    assert arb.bayas(1000, 60) == 0
    assert arb.comer(1000, 60) is False


def test_pradera2_nacimiento_junto_al_agua_y_hogar() -> None:
    """Nace de día (paso 0), en orilla, con agua y al menos un arbusto del hogar en su vista diurna (radio 4)."""
    for sem in (31, 32, 33, 34, 35):
        m = MundoPradera()
        m.reiniciar(sem)
        env = m.env
        assert env.paso == 0
        assert env.es_dia() is True
        px, py = env.pos
        assert env.terreno[px][py] == ORILLA
        assert env.pos not in env.arbustos
        assert env._hay_agua_en_ventana() is True
        assert any(_chebyshev(env.pos, a.pos) <= RADIO_DIA for a in env.manchas[0])


def test_pradera2_registro_vaciado_y_excursiones() -> None:
    env = EntornoPradera(hogar=True, longitud=200)
    env.reiniciar(31)
    env.lobos.clear()
    env._lobos_por_pos.clear()
    assert env.registro["paso_hogar_vacio"] is None
    assert env.registro["paso_primer_bocado_otra_mancha"] is None
    assert env.registro["vueltas_a_casa"] == 0
    assert env.registro["excursiones"] == []

    # Vaciar los 5 arbustos del hogar
    for a in env.manchas[0]:
        a.bayas_ref = 1
    ultimo = env.manchas[0][-1]
    for a in env.manchas[0][:-1]:
        a.bayas_ref = 0
    vecina = next(
        (ultimo.pos[0] + dx, ultimo.pos[1] + dy)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        if env.es_transitable((ultimo.pos[0] + dx, ultimo.pos[1] + dy))
    )
    env.pos = vecina
    env.orientacion = (ultimo.pos[0] - vecina[0], ultimo.pos[1] - vecina[1])
    res = env.step("do")
    assert res["comio"] is True
    assert env.registro["paso_hogar_vacio"] == env.paso


def test_pradera1_identidad_con_hogar_apagado() -> None:
    """Con hogar=False reproduce la pradera 1 con hashes de trayectoria idénticos en semillas 31-33."""
    for sem, esperado in HASHES_PRADERA1.items():
        env = EntornoPradera(n_lobos=3, reposicion=60, longitud=500, hogar=False)
        env.reiniciar(sem)
        rng = random.Random(sem + 999)
        hh = hashlib.sha256()
        hh.update(repr((env.pos, sorted(env.arbustos.keys()), [(l.id, l.pos) for l in env.lobos])).encode())
        while not env.terminado:
            act = rng.choice(ACCIONES)
            res = env.step(act)
            hh.update(repr((env.paso, env.pos, env.comida, env.agua, env.energia, env.salud, env.dormido, res)).encode())
        assert hh.hexdigest() == esperado, f"semilla {sem} divergió de pradera 1"


def test_pradera1_reproduce_vida_cierre_6000() -> None:
    """Con hogar=False reproduce exactamente la primera vida guardada del cierre de fase 2 (semilla 6000)."""
    ruta = pathlib.Path(__file__).resolve().parents[1] / "datos" / "evaluacion" / "fase2_cierre" / "datos" / "pradera" / "rama" / "pradera_6000.json.gz"
    if not ruta.exists():
        return
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        guardada = json.load(f)["vidas"][0]
    sem = int(guardada["sem_vida"])
    m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True, hogar=False)
    m.reiniciar(sem)
    mem = Memoria(m.perfil.memoria)
    mem.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sem))
    org.ops_por_ms = 40.0
    lat = 0
    while not m.terminado():
        org.latir()
        lat += 1
    assert org.contadores["guillotinas"] == 0
    assert m.t == guardada["pasos"]
    assert lat == guardada["latidos"]
    assert m.env.causa_muerte == guardada["causa_muerte"]
    assert m.env.registro["bayas_comidas"] == guardada["bayas_comidas"]
    assert m.env.registro["tragos_bebidos"] == guardada["tragos_bebidos"]
    assert m.env.registro["paso_ultimo_trago"] == guardada["paso_ultimo_trago"]
