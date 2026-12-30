"""Pruebas de la pradera 2 (solo llano), sus reglas del cuerpo, sus controles sin IdA y la identidad de pradera 1."""

from __future__ import annotations

import ast
import hashlib
import json
import pathlib
import random
from typing import Tuple

import pytest

from ida.mundos import MUNDOS, cargar
from ida.mundos.opciones import convertir, validar_declaracion
from ida.mundos.pradera import MundoPradera
from ida.mundos.pradera2 import EntornoPradera2, MundoPradera2, PERFIL_PRADERA2
from herramientas.pradera2.controles import (
    NOMBRES_CONTROLES,
    ControlReactivo,
    crear_control,
    ejecutar_vida_control,
    medir_control,
)
from ida.mundos.pradera2.entorno import (
    ACCIONES,
    LADO_MAPA,
    LLANURA,
    LONGITUD_DEFECTO,
    MAX_BAYAS,
    PASOS_AGUA_DORMIDA,
    PASOS_AGUA_MOV,
    PASOS_AGUA_REPOSO,
    PASOS_CURA_DESPIERTA,
    PASOS_CURA_DORMIDA,
    PASOS_DANO_DESPIERTA,
    PASOS_DANO_DORMIDA,
    PASOS_ENERGIA_DORMIDA,
    PASOS_ENERGIA_MOV,
    PASOS_ENERGIA_REPOSO,
    PASOS_HAMBRE_DORMIDA,
    PASOS_HAMBRE_MOV,
    PASOS_HAMBRE_REPOSO,
    RIO,
    Arbusto,
    Lobo,
)

# Hashes SHA-256 de trazas completas + diagnostico() de MundoPradera en origin/main (5ae46191)
HASHES_PRADERA1_ORIGIN_MAIN = {
    31: "57fa7cf7ffd347fa8178a151d20ad4c9cdcaaf28b6735f6f9396a76fcdfb8baf",
    32: "0da00a93096c5163085c49c6f9b0fe0399315d3dc62675022304d2769cbe8d10",
    33: "65a058f013d157f0cb41a5fc114657be7a7ca0ab686be98582310c978e248d42",
}


def _entorno_llano_limpio(terreno_default: str = LLANURA) -> EntornoPradera2:
    """Mapa 96×96 despejado y sin lobos, para probar cada regla fisiológica de forma aislada y exacta."""
    env = EntornoPradera2(n_lobos=1, longitud=10000)
    env.reiniciar(31)
    env.terreno = [[terreno_default for _ in range(LADO_MAPA)] for _ in range(LADO_MAPA)]
    env.dist_agua = [[15 for _ in range(LADO_MAPA)] for _ in range(LADO_MAPA)]
    env.arbustos.clear()
    env.manchas.clear()
    env.lobos.clear()
    env._lobos_por_pos.clear()
    env.pos = (48, 48)
    env.orientacion = (1, 0)
    env.paso = 0
    env._en_crepusculo_previo = env.es_crepusculo()
    return env


def _avanzar_ida_y_vuelta(env: EntornoPradera2, pasos: int) -> None:
    """Camina cambiando siempre de casilla entre (48, 48) y (49, 48)."""
    for _ in range(pasos):
        act = "move_right" if env.pos[0] == 48 else "move_left"
        res = env.step(act)
        assert res["avance"] is True


# --- 1. Identidad de la pradera 1 frente a origin/main -----------------------

@pytest.mark.parametrize("semilla", [31, 32, 33])
def test_pradera_actual_trazas_identicas_a_origin_main(semilla: int) -> None:
    mundo = MundoPradera()
    mundo.reiniciar(semilla)
    rng = random.Random(semilla * 1009 + 7)
    traza = []
    for _ in range(4000):
        if mundo.terminado():
            break
        mundo.observar()
        mundo.ejecutar_primitivas([rng.choice(ACCIONES)])
        e = mundo.env
        traza.append((e.paso, e.pos, e.comida, e.agua, e.energia, e.salud, e.dormido))
    huella = hashlib.sha256(
        json.dumps({"tr": traza, "d": mundo.diagnostico()}, sort_keys=True).encode("utf-8")
    ).hexdigest()
    assert huella == HASHES_PRADERA1_ORIGIN_MAIN[semilla]


# --- 2. Reglas del cuerpo de la pradera 2 ------------------------------------

def test_regla_1_energia_reposo_movimiento_y_sueno() -> None:
    """Cambio 1: energía despierta -1 cada 25 en reposo, -1 cada 20 moviéndose; dormida +1 cada 11."""
    assert (PASOS_ENERGIA_REPOSO, PASOS_ENERGIA_MOV, PASOS_ENERGIA_DORMIDA) == (25, 20, 11)

    # En reposo: baja 1 exactamente en el paso 25, y llega a 0 en 9 * 25 = 225 pasos
    env = _entorno_llano_limpio()
    for _ in range(24):
        env.step("noop")
    assert env.energia == 9
    env.step("noop")
    assert env.energia == 8
    for _ in range(200):
        env.step("noop")
    assert env.paso == 225 and env.energia == 0

    # Moviéndose: baja 1 exactamente en el paso 20, y llega a 0 en 9 * 20 = 180 pasos
    env_m = _entorno_llano_limpio()
    _avanzar_ida_y_vuelta(env_m, 19)
    assert env_m.energia == 9
    _avanzar_ida_y_vuelta(env_m, 1)
    assert env_m.energia == 8
    _avanzar_ida_y_vuelta(env_m, 160)
    assert env_m.paso == 180 and env_m.energia == 0

    # Día mixto previsto: 100 pasos moviéndose (5 puntos) + 100 en reposo (4 puntos) = 200 pasos exactos hasta 0
    env_mix = _entorno_llano_limpio()
    _avanzar_ida_y_vuelta(env_mix, 100)
    assert env_mix.energia == 4
    for _ in range(99):
        env_mix.step("noop")
    assert env_mix.energia == 1
    env_mix.step("noop")
    assert env_mix.paso == 200 and env_mix.energia == 0

    # Dormida: +1 cada 11 pasos (de 0 a 9 en 9 * 11 = 99 pasos, incluido el paso de "sleep")
    env_mix.step("sleep")   # paso 1 de sueño
    assert env_mix.dormido is True and env_mix.energia == 0
    for _ in range(9):
        env_mix.step("noop")
    assert env_mix.energia == 0 and env_mix.dormido is True
    env_mix.step("noop")    # paso 11 de sueño
    assert env_mix.energia == 1 and env_mix.dormido is True
    for _ in range(87):     # hasta el paso 98 de sueño
        env_mix.step("noop")
    assert env_mix.energia == 8 and env_mix.dormido is True
    env_mix.step("noop")    # paso 99 de sueño -> energía 9 y despierta en ese mismo paso
    assert env_mix.energia == 9 and env_mix.dormido is False


def test_tasas_agua_y_hambre_en_reposo_movimiento_y_sueno() -> None:
    """Sección 1 de A2: agua (100/50/200) y hambre (220/110/240), exactas y combinables por fracción."""
    # Agua y hambre en reposo (manteniendo energía > 0)
    env = _entorno_llano_limpio()
    for i in range(1, PASOS_HAMBRE_REPOSO + 1):
        env.energia = 9
        env.step("noop")
        if i == PASOS_AGUA_REPOSO - 1:
            assert env.agua == 9
        elif i == PASOS_AGUA_REPOSO:
            assert env.agua == 8
        if i == PASOS_HAMBRE_REPOSO - 1:
            assert env.comida == 9
        elif i == PASOS_HAMBRE_REPOSO:
            assert env.comida == 8

    # Agua y hambre moviéndose
    env_m = _entorno_llano_limpio()
    for i in range(1, PASOS_HAMBRE_MOV + 1):
        env_m.energia = 9
        _avanzar_ida_y_vuelta(env_m, 1)
        if i == PASOS_AGUA_MOV - 1:
            assert env_m.agua == 9
        elif i == PASOS_AGUA_MOV:
            assert env_m.agua == 8
        if i == PASOS_HAMBRE_MOV - 1:
            assert env_m.comida == 9
        elif i == PASOS_HAMBRE_MOV:
            assert env_m.comida == 8

    # Agua y hambre dormida (200 y 240)
    env_d = _entorno_llano_limpio()
    for i in range(1, PASOS_HAMBRE_DORMIDA + 1):
        env_d.energia = 1
        env_d.dormido = True
        env_d.step("noop")
        if i == PASOS_AGUA_DORMIDA - 1:
            assert env_d.agua == 9
        elif i == PASOS_AGUA_DORMIDA:
            assert env_d.agua == 8
        if i == PASOS_HAMBRE_DORMIDA - 1:
            assert env_d.comida == 9
        elif i == PASOS_HAMBRE_DORMIDA:
            assert env_d.comida == 8

    # Combinación fraccionaria exacta: medio periodo en reposo + medio periodo en movimiento = -1 agua exacta
    env_f = _entorno_llano_limpio()
    for _ in range(PASOS_AGUA_REPOSO // 2):
        env_f.energia = 9
        env_f.step("noop")
    assert env_f.agua == 9 and env_f.fraccion_sed() == pytest.approx(0.5)
    for _ in range(PASOS_AGUA_MOV // 2 - 1):
        env_f.energia = 9
        _avanzar_ida_y_vuelta(env_f, 1)
    assert env_f.agua == 9
    env_f.energia = 9
    _avanzar_ida_y_vuelta(env_f, 1)
    assert env_f.agua == 8 and env_f.fraccion_sed() == 0.0


def test_regla_2_dano_empieza_de_cero_tasas_y_no_se_suma() -> None:
    """Cambio 2: el contador de daño empieza de 0 al llegar una necesidad a 0 (sin saldo a favor); -1 cada 16 despierta
    y cada 31 dormida; no se suma por tener varias necesidades a 0."""
    assert (PASOS_DANO_DESPIERTA, PASOS_DANO_DORMIDA) == (16, 31)

    # Tras pasos sana (que en Crafter dejarían saldo a favor), el agua cae de 1 a 0 en PASOS_AGUA_REPOSO
    # y pierde 1 de salud exactamente 16 pasos después.
    env = _entorno_llano_limpio()
    env.agua = 1
    for _ in range(PASOS_AGUA_REPOSO):
        env.energia = 9
        env.step("noop")
    assert env.paso == PASOS_AGUA_REPOSO and env.agua == 0 and env.salud == 9 and env._acc_dano == 0
    for _ in range(15):
        env.energia = 9
        env.step("noop")
    assert env.salud == 9
    env.energia = 9
    env.step("noop")
    assert env.paso == PASOS_AGUA_REPOSO + 16 and env.salud == 8

    # Varias necesidades a 0 a la vez (hambre=0, sed=0, agotamiento=0): sigue perdiendo 1 cada 16 pasos, sin sumar
    env_mult = _entorno_llano_limpio()
    env_mult.comida = 0
    env_mult.agua = 0
    env_mult.energia = 0
    for _ in range(15):
        env_mult.step("noop")
    assert env_mult.salud == 9
    env_mult.step("noop")
    assert env_mult.salud == 8
    for _ in range(8 * 16):
        env_mult.step("noop")
    assert env_mult.paso == 9 * 16 and env_mult.salud == 0 and env_mult.terminado is True

    # Dormida con agua a 0: pierde 1 de salud en el paso 31 (y se despierta en ese paso)
    env_d = _entorno_llano_limpio()
    env_d.agua = 0
    env_d.energia = 1
    env_d.dormido = True
    for _ in range(30):
        env_d.step("noop")
        assert env_d.salud == 9 and env_d.dormido is True
    env_d.step("noop")   # paso 31
    assert env_d.salud == 8 and env_d.dormido is False


def test_regla_3_curacion_despierta_y_dormida() -> None:
    """Cambio 3: curación con todo cubierto: +1 cada 26 pasos despierta y cada 13 dormida."""
    assert (PASOS_CURA_DESPIERTA, PASOS_CURA_DORMIDA) == (26, 13)

    # Despierta: +1 exactamente a los 26 pasos
    env = _entorno_llano_limpio()
    env.salud = 7
    for _ in range(25):
        env.energia = 9
        env.step("noop")
    assert env.salud == 7
    env.energia = 9
    env.step("noop")
    assert env.salud == 8

    # Dormida: +1 exactamente a los 13 pasos
    env_d = _entorno_llano_limpio()
    env_d.salud = 6
    env_d.energia = 2
    env_d.dormido = True
    for _ in range(12):
        env_d.step("noop")
    assert env_d.salud == 6
    env_d.step("noop")
    assert env_d.salud == 7


def test_regla_4_energia_cero_sin_dano_mientras_duerme() -> None:
    """Cambio 4: con energía 0 no hay daño mientras duerme (despierta sí hay daño por agotamiento)."""
    # Despierta sin dormir: energía llega a 0 en el paso 225 y muere de agotamiento en 225 + 144 = 369
    env_desp = _entorno_llano_limpio()
    while not env_desp.terminado:
        env_desp.step("noop")
    assert env_desp.paso == 225 + 9 * 16 == 369
    assert env_desp.causa_muerte == "agotamiento"

    # Durmiendo con energía 0: 0 daño (y si estaba herida con comida y agua > 0, se cura en 13 pasos)
    env_dorm = _entorno_llano_limpio()
    env_dorm.energia = 0
    env_dorm.salud = 7
    env_dorm.step("sleep")   # paso 1 de sueño con energía 0
    assert env_dorm.dormido is True
    for _ in range(12):      # completa 13 pasos de sueño (energía 0 en pasos 1..10, sube a 1 en el 11)
        env_dorm.step("noop")
    assert env_dorm.salud == 8
    assert env_dorm._acc_dano == 0


def test_regla_5_despertar_energia_llena_o_perdida_salud_sin_tercer_despertar() -> None:
    """Cambio 5: despierta con energía llena o con cualquier pérdida de salud en ese mismo paso; no existe el tercer
    despertar al bajar una necesidad a 1 (ni al llegar a 0 antes de perder salud)."""
    # 1) No hay tercer despertar cuando agua baja de 2 a 1 ni de 1 a 0 mientras duerme
    env = _entorno_llano_limpio()
    env.agua = 2
    env.energia = 1
    env.dormido = True
    # Hacer que el agua baje a 1 en 5 pasos y siga durmiendo
    env._acc_sed = env._u_sed - 5 * (env._u_sed // env.pasos_agua_dormida)
    for _ in range(5):
        env.step("noop")
    assert env.agua == 1 and env.dormido is True   # bajar a 1 NO despierta

    # Hacer que el agua baje de 1 a 0 en otros 5 pasos: aún no perdió salud, sigue dormida
    env._acc_sed = env._u_sed - 5 * (env._u_sed // env.pasos_agua_dormida)
    for _ in range(5):
        env.step("noop")
    assert env.agua == 0 and env.salud == 9 and env.dormido is True

    # 31 pasos después pierde 1 de salud y se despierta EN ESE MISMO PASO
    for _ in range(30):
        env.energia = 1
        env.step("noop")
        assert env.dormido is True and env.salud == 9
    env.energia = 1
    env.step("noop")
    assert env.salud == 8 and env.dormido is False

    # 2) Mordisco de lobo durmiendo: quita 6 y despierta en ese mismo paso
    env_l = _entorno_llano_limpio()
    env_l.energia = 4
    env_l.dormido = True
    lobo = Lobo(id="lobo_1", pos=(49, 48), centro=(49, 48))
    env_l.lobos = [lobo]
    env_l._lobos_por_pos = {lobo.pos: lobo}
    res = env_l.step("noop")
    assert res["mordido"] is True and env_l.salud == 3 and env_l.dormido is False


def test_regla_6_comer_y_beber_lleno_y_reinicio_de_fraccion() -> None:
    """Cambio 6: comer o beber lleno no gasta nada ni cuenta; cuando no está lleno, pone a cero la fracción."""
    env = _entorno_llano_limpio()
    arb = Arbusto(id="arbusto_1", pos=(49, 48), mancha_id=0, bayas_ref=MAX_BAYAS, paso_ref=0)
    env.arbustos[arb.pos] = arb
    env.manchas[0] = [arb]
    env.terreno[48][49] = RIO

    # Avanzar 80 pasos en reposo: comida=9 (fracción 80/220) y agua=9 (fracción 80/100)
    for _ in range(80):
        env.energia = 9
        env.step("noop")
    assert env.comida == 9 and env.agua == 9
    assert env.fraccion_hambre() > 0 and env.fraccion_sed() > 0

    # Intentar comer estando lleno (comida == 9): no gasta baya, no cuenta como comer y no pone a 0 la fracción
    env.orientacion = (1, 0)
    frac_h_antes = env.fraccion_hambre()
    res_c = env.step("do")
    assert res_c["comio"] is False
    assert arb.bayas(env.paso, env.reposicion) == MAX_BAYAS
    assert env.registro["bayas_comidas"] == 0
    assert env.fraccion_hambre() > frac_h_antes

    # Intentar beber estando lleno (agua == 9): no cuenta como trago ni reinicia la fracción (de hecho, 20 pasos tras 80 baja a 8)
    env.orientacion = (0, 1)
    res_b = env.step("do")
    assert res_b["bebio"] is False
    assert env.registro["tragos_bebidos"] == 0

    # Bajar comida a 8 con fracción acumulada (150/220) y comer 1 baya: gasta 1 baya, sube a 9 y fracción queda en 0
    env.comida = 8
    env._acc_hambre = 150 * (env._u_hambre // env.pasos_hambre_reposo)
    env.orientacion = (1, 0)
    res_c2 = env.step("do")
    assert res_c2["comio"] is True
    assert env.comida == 9
    assert env.fraccion_hambre() == 0.0
    assert arb.bayas(env.paso, env.reposicion) == MAX_BAYAS - 1
    assert env.registro["bayas_comidas"] == 1
    # Tarda los 220 pasos íntegros en reposo en volver a bajar de 9 a 8
    for _ in range(219):
        env.energia = 9
        env.agua = 9
        env.step("noop")
    assert env.comida == 9
    env.energia = 9
    env.agua = 9
    env.step("noop")
    assert env.comida == 8

    # Bajar agua a 7 con fracción acumulada (90/100) y beber: sube a 8 y fracción queda en 0
    env.agua = 7
    env._acc_sed = 90 * (env._u_sed // env.pasos_agua_reposo)
    env.orientacion = (0, 1)
    res_b2 = env.step("do")
    assert res_b2["bebio"] is True
    assert env.agua == 8
    assert env.fraccion_sed() == 0.0
    assert env.registro["tragos_bebidos"] == 1


def test_regla_7_moverse_solo_cuenta_si_cambia_de_casilla() -> None:
    """Cambio 7: chocar contra río, arbusto, lobo o borde del mapa no cambia de casilla y gasta como reposo."""
    env = _entorno_llano_limpio()
    env.terreno[49][48] = RIO   # bloquea move_right

    for _ in range(24):
        res = env.step("move_right")
        assert res["avance"] is False and env.pos == (48, 48)
    # Con tasa de movimiento (20) ya habría bajado a 8 en el paso 20; como no cambió de casilla, sigue en 9 hasta el 25
    assert env.energia == 9
    res25 = env.step("move_right")
    assert res25["avance"] is False and env.energia == 8


def test_regla_8_al_morir_registra_todas_las_necesidades_a_cero_y_causa_principal() -> None:
    """Cambio 8: registra todas las necesidades a 0 al morir, además de la causa principal."""
    # Caso A: sed llega a 0 primero, hambre llega a 0 justo antes de morir -> causa_muerte="sed", necesidades_a_cero=["hambre", "sed"]
    mundo = MundoPradera2(lobos=1)
    mundo.reiniciar(31)
    env = mundo.env
    env.lobos.clear()
    env._lobos_por_pos.clear()
    env.agua = 0
    env.comida = 1
    env.energia = 9
    env.salud = 1
    for _ in range(15):
        env.energia = 9
        env.step("noop")
    # Hacer que el hambre llegue también a 0 en el paso 16 (cuando la sed remata el último punto de salud)
    env._acc_hambre = env._u_hambre - (env._u_hambre // env.pasos_hambre_reposo)
    env.energia = 9
    env.step("noop")
    assert env.terminado is True
    assert env.causa_muerte == "sed"
    assert env.necesidades_a_cero == ["hambre", "sed"]
    assert mundo.diagnostico()["necesidades_a_cero"] == ["hambre", "sed"]
    assert mundo.puntuacion()["necesidades_a_cero"] == ["hambre", "sed"]

    # Caso B: muerte por lobo teniendo sed y agotamiento a 0 -> causa_muerte="lobo", necesidades_a_cero=["sed", "agotamiento"]
    env_l = _entorno_llano_limpio()
    env_l.agua = 0
    env_l.energia = 0
    env_l.comida = 5
    env_l.salud = 3
    lobo = Lobo(id="lobo_1", pos=(49, 48), centro=(49, 48))
    env_l.lobos = [lobo]
    env_l._lobos_por_pos = {lobo.pos: lobo}
    env_l.step("noop")
    assert env_l.terminado is True
    assert env_l.causa_muerte == "lobo"
    assert env_l.necesidades_a_cero == ["sed", "agotamiento"]
    assert env_l.registro["necesidades_a_cero"] == ["sed", "agotamiento"]


def test_regla_9_horizonte_6000_pasos() -> None:
    """Cambio 9: horizonte por defecto de 6000 pasos (20 días)."""
    assert LONGITUD_DEFECTO == 6000
    mundo = MundoPradera2()
    assert mundo.longitud == 6000
    opts = {d["nombre"]: d for d in MundoPradera2.opciones()}
    assert opts["longitud"]["defecto"] == 6000

    assert EntornoPradera2().longitud == 6000
    env = _entorno_llano_limpio()
    env.longitud = 6000
    for _ in range(5999):
        env.comida = env.agua = env.energia = env.salud = 9
        env.step("noop")
    assert env.terminado is False and env.paso == 5999
    env.comida = env.agua = env.energia = env.salud = 9
    env.step("noop")
    assert env.terminado is True and env.paso == 6000
    assert env.causa_muerte is None and env.necesidades_a_cero == []


# --- 3. Registro del mundo y contratos del adaptador -------------------------

def test_registro_y_contratos_mundo_pradera2() -> None:
    assert "pradera2" in MUNDOS
    clase = cargar("pradera2")
    assert clase is MundoPradera2

    ops = clase.opciones()
    for d in ops:
        assert validar_declaracion(d) == []
        assert convertir(ops, {d["nombre"]: d["defecto"]}) == {d["nombre"]: d["defecto"]}

    m = MundoPradera2()
    assert m.nombre == "pradera2"
    assert m.perfil == PERFIL_PRADERA2
    assert len(m.manual().get("hechos", [])) == 3
    assert MundoPradera2(manual=False).manual() == {}

    # Registro completo en presets e i18n de la web
    from ida.telemetria.presets import OPTIMO_POR_MUNDO
    from ida.telemetria.servidor import WEB

    assert "pradera2" in OPTIMO_POR_MUNDO
    assert set(OPTIMO_POR_MUNDO) == set(MUNDOS)
    web_dir = pathlib.Path(WEB)
    es_i18n = json.loads((web_dir / "i18n" / "es.json").read_text(encoding="utf-8"))
    en_i18n = json.loads((web_dir / "i18n" / "en.json").read_text(encoding="utf-8"))
    assert set(es_i18n) == set(en_i18n)
    assert "mundo.pradera2.nombre" in es_i18n and "mundo.pradera2.desc" in es_i18n
    clases_p2 = json.loads((web_dir / "i18n" / "clases" / "pradera2.json").read_text(encoding="utf-8"))
    assert clases_p2["mundo"] == "pradera2" and "arbusto_con_bayas" in clases_p2["clases"]

    # Regla 1 de proximidad de adaptadores de rejilla: nada a distancia > 1 tiene proximidad >= 0,9
    rng = random.Random(31)
    m.reiniciar(31)
    for _ in range(80):
        if m.terminado():
            break
        obs = m.observar()
        _, ux, uy = obs.ubicacion.rsplit("_", 2)
        pos_yo: Tuple[int, int] = (int(ux), int(uy))
        for ent in obs.entidades:
            if "pos" in ent.datos and "proximidad" in ent.rasgos:
                ep = tuple(ent.datos["pos"])
                d = abs(ep[0] - pos_yo[0]) + abs(ep[1] - pos_yo[1])
                if d > 1:
                    assert float(ent.rasgos["proximidad"]) < 0.9
        m.ejecutar_primitivas([rng.choice(ACCIONES)])


# --- 4. Controles sin IdA ----------------------------------------------------

def test_controles_no_importan_ida_y_son_deterministas() -> None:
    ruta = pathlib.Path(__file__).resolve().parent.parent / "herramientas" / "pradera2" / "controles.py"
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    prohibidos = ("ida.nucleo", "ida.core", "ida.sistemas", "ida.s1", "ida.s2", "ida.s3", "ida.ejecutor")
    for nodo in ast.walk(arbol):
        mods = []
        if isinstance(nodo, ast.Import):
            mods = [a.name for a in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            mods = [nodo.module]
        for m in mods:
            assert not any(m == p or m.startswith(p + ".") for p in prohibidos), f"controles.py importa {m}"

    # Reactivo no guarda ningún atributo de instancia (0 memoria)
    r_ctrl = ControlReactivo()
    env = EntornoPradera2()
    env.reiniciar(31)
    r_ctrl.reiniciar(env)
    assert r_ctrl.__dict__ == {}
    _ = r_ctrl.actuar(env, random.Random(1))
    assert r_ctrl.__dict__ == {}

    # Determinismo de los 4 controles
    for nombre in NOMBRES_CONTROLES:
        a = ejecutar_vida_control(nombre, 3101, 3102, longitud=400)
        b = ejecutar_vida_control(nombre, 3101, 3102, longitud=400)
        assert a == b
        assert crear_control(nombre).nombre == nombre

    res = medir_control("quieto", 31, 2, longitud=1500)
    assert res["vidas"] == 2 and res["ms_por_paso"] < 1.0
