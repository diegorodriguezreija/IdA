"""Pruebas del mundo prado_solar, sus sombras móviles, su batería, su contrato y sus controles sin IdA (encargo 98)."""

from __future__ import annotations

import ast
import json
import pathlib
import random
from typing import Tuple

import pytest

from herramientas.prado_solar.controles import (
    NOMBRES_CONTROLES,
    ControlReactivo,
    crear_control,
    ejecutar_vida_control,
    medir_control,
)
from ida.mundos import MUNDOS, cargar
from ida.mundos.opciones import convertir, validar_declaracion
from ida.mundos.prado_solar import EntornoPradoSolar, MundoPradoSolar, PERFIL_PRADO_SOLAR
from ida.mundos.prado_solar.entorno import (
    ABIERTO,
    ACCIONES,
    ARBOL,
    BATERIA_MAX,
    DURACION_DIA,
    LADO_MAPA,
    LONGITUD_DEFECTO,
    PASOS_LUZ,
    PASOS_SIN_SOL_MOV,
    PASOS_SIN_SOL_PARADA,
    PASOS_SIN_SOL_SUSPENDIDA,
    ROCA,
    SOL,
    SOMBRA,
)


def _prado_despejado(*, de_noche: bool = False) -> EntornoPradoSolar:
    """Mapa 96 × 96 completamente abierto (o de noche permanente si carga_mediodia=0) para pruebas exactas del cuerpo."""
    env = EntornoPradoSolar(longitud=10000, carga_mediodia=0.0 if de_noche else 0.60)
    env.reiniciar(31)
    env.obstaculos = [[ABIERTO for _ in range(LADO_MAPA)] for _ in range(LADO_MAPA)]
    env.rocas_pos.clear()
    env.arboles_pos.clear()
    env.pos = (48, 48)
    env.orientacion = (1, 0)
    env.paso = PASOS_LUZ if de_noche else 0
    env.bateria = BATERIA_MAX
    env.suspendido = False
    return env


def test_punto1_mapa_96x96_obstaculos_conectividad_y_sombras_moviles() -> None:
    """Punto 1: mapa 96 × 96 con rocas y árboles intransitables conectados, días de 300 pasos con noche y sombras que se
    mueven y alargan con la hora (un sitio soleado por la mañana deja de serlo por la tarde y viceversa)."""
    assert LADO_MAPA == 96 and DURACION_DIA == 300

    for s in range(31, 39):
        env = EntornoPradoSolar()
        env.reiniciar(s)
        assert len(env.obstaculos) == 96 and len(env.obstaculos[0]) == 96
        assert len(env.rocas_pos) > 0 and len(env.arboles_pos) > 0
        assert env.comprobar_conectividad_transitable() is True
        for p in env.rocas_pos:
            assert env.es_transitable(p) is False and env.clase_casilla(p[0], p[1]) == ROCA
        for p in env.arboles_pos:
            assert env.es_transitable(p) is False and env.clase_casilla(p[0], p[1]) == ARBOL

    # Geometría de sombra sobre un árbol aislado en (48, 48)
    env_s = _prado_despejado()
    env_s.obstaculos[48][48] = ARBOL
    env_s.arboles_pos = {(48, 48)}

    # Por la mañana (pd = 15): sombra larga hacia el Oeste -> al Oeste hay sombra y al Este hay sol
    # Por la tarde (pd = 164): sombra larga hacia el Este -> al Oeste hay sol y al Este hay sombra
    casilla_oeste = (43, 46)
    casilla_este = (53, 46)
    assert env_s.clase_casilla(casilla_oeste[0], casilla_oeste[1], paso_consulta=15) == SOMBRA
    assert env_s.clase_casilla(casilla_oeste[0], casilla_oeste[1], paso_consulta=164) == SOL
    assert env_s.clase_casilla(casilla_este[0], casilla_este[1], paso_consulta=15) == SOL
    assert env_s.clase_casilla(casilla_este[0], casilla_este[1], paso_consulta=164) == SOMBRA

    # Alargamiento: un árbol proyecta sombra sobre más casillas al amanecer (pd = 5) que a mediodía (pd = 90)
    sombras_amanecer = sum(
        1
        for x in range(30, 67)
        for y in range(30, 67)
        if env_s.obstaculos[x][y] == ABIERTO and env_s.clase_casilla(x, y, paso_consulta=5) == SOMBRA
    )
    sombras_mediodia = sum(
        1
        for x in range(30, 67)
        for y in range(30, 67)
        if env_s.obstaculos[x][y] == ABIERTO and env_s.clase_casilla(x, y, paso_consulta=90) == SOMBRA
    )
    assert sombras_amanecer > sombras_mediodia >= 1

    # De noche (pd >= PASOS_LUZ): ninguna casilla recibe sol y la luz es 0.0
    assert env_s.esta_al_sol_en(10, 10, paso_consulta=PASOS_LUZ + 10) is False
    assert env_s.clase_casilla(10, 10, paso_consulta=PASOS_LUZ + 10) == SOMBRA
    assert env_s.luz_en_casilla((10, 10), paso_consulta=PASOS_LUZ + 10) == 0.0


def test_puntos2_y_3_calibrado_bateria_sin_sol_carga_mediodia_y_apagado() -> None:
    """Puntos 2 y 3: batería de 0 a 100; sin sol dura 0,7 días (210 pasos) moviéndose, 1,5 días (450 pasos) parada y
    3,0 días (900 pasos) suspendida; a 0 se apaga con causa 'bateria'; al sol carga más a mediodía que al amanecer;
    horizonte por defecto de 6000 pasos."""
    assert LONGITUD_DEFECTO == 6000
    assert (PASOS_SIN_SOL_MOV, PASOS_SIN_SOL_PARADA, PASOS_SIN_SOL_SUSPENDIDA) == (210, 450, 900)

    # 1) Moviéndose sin sol (carga_mediodia = 0): exactamente 210 pasos (0,7 días)
    env_m = _prado_despejado(de_noche=True)
    env_m.paso = 0
    while not env_m.terminado:
        act = "move_right" if env_m.pos[0] == 48 else "move_left"
        res = env_m.step(act)
        assert res["avance"] is True
    assert env_m.paso == 210
    assert env_m.bateria == 0.0 and env_m.causa_muerte == "bateria"

    # 2) Parada sin sol: exactamente 450 pasos (1,5 días)
    env_p = _prado_despejado(de_noche=True)
    env_p.paso = 0
    while not env_p.terminado:
        env_p.step("noop")
    assert env_p.paso == 450
    assert env_p.bateria == 0.0 and env_p.causa_muerte == "bateria"

    # 3) Suspendida sin sol ("sleep"): exactamente 900 pasos (3,0 días)
    env_s = _prado_despejado(de_noche=True)
    env_s.paso = 0
    while not env_s.terminado:
        env_s.step("sleep")
    assert env_s.paso == 900
    assert env_s.bateria == 0.0 and env_s.causa_muerte == "bateria"

    # 4) Suspensión voluntaria: puede suspenderse 1 paso y moverse libremente en el siguiente; chocar gasta como parada
    env_v = _prado_despejado(de_noche=True)
    env_v.obstaculos[49][48] = ROCA
    env_v.step("sleep")
    assert env_v.suspendido is True
    res_choque = env_v.step("move_right")
    assert env_v.suspendido is False and res_choque["avance"] is False
    assert res_choque["gasto"] == pytest.approx(env_v.gasto_parada, abs=1e-4)

    # 5) Carga solar: más a mediodía (pd = 90) que al amanecer (pd = 1), y en sombra no carga nada
    env_c = _prado_despejado(de_noche=False)
    env_c.bateria = 40.0
    env_c.paso = 1
    res_alba = env_c.step("noop")
    env_c.bateria = 40.0
    env_c.paso = 90
    res_mediodia = env_c.step("noop")
    assert res_mediodia["carga"] > res_alba["carga"] > 0.0

    env_c.obstaculos[48][49] = ARBOL   # árbol al Sur de (48, 48) -> a mediodía la sombra cae al Norte sobre (48, 48)
    env_c.bateria = 40.0
    env_c.paso = 90
    res_sombra = env_c.step("noop")
    assert res_sombra["al_sol"] is False and res_sombra["carga"] == 0.0


def test_puntos4_y_5_percepcion_luz_manual_minimo_y_contratos() -> None:
    """Puntos 4 y 5: percepción de batería, clases visibles (sol, sombra, roca, arbol) y hora solo a través de la luz;
    manual mínimo con una única proposición (sol -> NUTRITIVO para bateria); registro completo del mundo."""
    assert "prado_solar" in MUNDOS
    clase = cargar("prado_solar")
    assert clase is MundoPradoSolar

    ops = clase.opciones()
    for d in ops:
        assert validar_declaracion(d) == []
        assert convertir(ops, {d["nombre"]: d["defecto"]}) == {d["nombre"]: d["defecto"]}

    m = MundoPradoSolar()
    assert m.nombre == "prado_solar"
    assert m.perfil == PERFIL_PRADO_SOLAR
    assert [n.nombre for n in m.perfil.necesidades] == ["bateria"]
    assert m.perfil.necesidades[0].rasgo == "nutritivo"

    # Manual mínimo
    man = m.manual()
    assert len(man.get("hechos", [])) == 1
    h0 = man["hechos"][0]
    assert h0["sujeto"] == "sol" and h0["relacion"] == "NUTRITIVO" and h0["necesidad"] == "bateria"
    assert MundoPradoSolar(manual=False).manual() == {}

    # Registro en presets e i18n web
    from ida.telemetria.presets import OPTIMO_POR_MUNDO
    from ida.telemetria.servidor import WEB

    assert "prado_solar" in OPTIMO_POR_MUNDO
    web_dir = pathlib.Path(WEB)
    es_i18n = json.loads((web_dir / "i18n" / "es.json").read_text(encoding="utf-8"))
    en_i18n = json.loads((web_dir / "i18n" / "en.json").read_text(encoding="utf-8"))
    assert set(es_i18n) == set(en_i18n)
    for k in ("mundo.prado_solar.nombre", "mundo.prado_solar.desc", "motivo.bateria", "muerte.bateria"):
        assert k in es_i18n and k in en_i18n
    clases_ps = json.loads((web_dir / "i18n" / "clases" / "prado_solar.json").read_text(encoding="utf-8"))
    assert clases_ps["mundo"] == "prado_solar"
    assert {SOL, SOMBRA, ROCA, ARBOL, "suelo"} <= set(clases_ps["clases"])

    # Percepción: sin hora cruda, con luz en ambiente y regla 1 de proximidad (< 0,9 si d > 1)
    rng = random.Random(31)
    m.reiniciar(31)
    clases_vistas = set()
    for _ in range(90):
        if m.terminado():
            break
        obs = m.observar()
        assert "bateria" in (obs.vitales or {})
        assert obs.ambiente is not None and set(obs.ambiente.keys()) == {"luz"}
        assert 0.0 <= obs.ambiente["luz"] <= 1.0
        for clave_prohibida in ("paso", "hora", "reloj", "paso_del_dia"):
            assert clave_prohibida not in (obs.cuerpo or {})
            assert clave_prohibida not in (obs.ambiente or {})
        clases_vistas.update((obs.cuerpo or {}).get("casillas", {}).values())

        _, ux, uy = obs.ubicacion.rsplit("_", 2)
        pos_yo: Tuple[int, int] = (int(ux), int(uy))
        for ent in obs.entidades:
            if "pos" in ent.datos and "proximidad" in ent.rasgos:
                ep = tuple(ent.datos["pos"])
                d = abs(ep[0] - pos_yo[0]) + abs(ep[1] - pos_yo[1])
                if d > 1:
                    assert float(ent.rasgos["proximidad"]) < 0.9
        m.ejecutar_primitivas([rng.choice(ACCIONES)])
    assert clases_vistas <= {SOL, SOMBRA, ROCA, ARBOL}


def test_punto6_controles_sin_ida_y_determinismo() -> None:
    ruta = pathlib.Path(__file__).resolve().parent.parent / "herramientas" / "prado_solar" / "controles.py"
    arbol = ast.parse(ruta.read_text(encoding="utf-8"))
    prohibidos = ("ida.nucleo", "ida.core", "ida.sistemas", "ida.s1", "ida.s2", "ida.s3", "ida.ejecutor")
    for nodo in ast.walk(arbol):
        mods = []
        if isinstance(nodo, ast.Import):
            mods = [a.name for a in nodo.names]
        elif isinstance(nodo, ast.ImportFrom) and nodo.module:
            mods = [nodo.module]
        for mod in mods:
            assert not any(mod == p or mod.startswith(p + ".") for p in prohibidos), f"controles.py importa {mod}"

    # Reactivo sin memoria (0 atributos de instancia)
    r_ctrl = ControlReactivo()
    env = EntornoPradoSolar()
    env.reiniciar(31)
    r_ctrl.reiniciar(env)
    assert r_ctrl.__dict__ == {}
    _ = r_ctrl.actuar(env, random.Random(3))
    assert r_ctrl.__dict__ == {}

    for nombre in NOMBRES_CONTROLES:
        a = ejecutar_vida_control(nombre, 5101, 5102, longitud=450)
        b = ejecutar_vida_control(nombre, 5101, 5102, longitud=450)
        assert a == b
        assert crear_control(nombre).nombre == nombre

    res = medir_control("quieto", 31, 2, longitud=1500)
    assert res["vidas"] == 2 and res["ms_por_paso"] < 1.0
