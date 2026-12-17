"""Tests de la opción «eleccion» en la prueba de extinción (paso 0d, fase 1):
entornos (MiniGrid y cámara), equilibrio de combinaciones, regla de la Actuación por objeto,
estadística nueva, sintéticos simétricos y semillas reservadas 5070–5079 / 5080–5089."""

import os
import random
import sys
from collections import Counter
from typing import Any, Dict, List

import pytest

pytest.importorskip("minigrid")
pytest.importorskip("scipy")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402


FASES_CORTAS = [
    {"fase": "A", "ensayos": 2, "alimenta": True},
    {"fase": "B", "ensayos": 2, "alimenta": False},
    {"fase": "C", "pausa": 4},
    {"fase": "D", "ensayos": 1, "alimenta": False},
]


def _mundo_mg(**cambios: Any) -> Any:
    from ida.mundos.minigrid.laboratorio import ID_EXTINCION, MundoLaboratorio
    espec = lab.leer_espec("extincion", "minigrid", eleccion=True)
    config = dict(espec["mundo"]["config"], fases=FASES_CORTAS, **cambios)
    return MundoLaboratorio(ID_EXTINCION, config, comer="toggle")


def _mundo_cam(**cambios: Any) -> Any:
    from ida.mundos.camara import MundoCamara
    espec = lab.leer_espec("extincion", "camara", eleccion=True)
    config = dict(espec["mundo"]["config"], fases=FASES_CORTAS, **cambios)
    return MundoCamara(config)


def test_equilibrio_combinaciones_por_semilla():
    for sem in (31, 32, 5070, 5080):
        cont = Counter(lab.combinacion_eleccion(sem, k) for k in range(1, 31))
        assert set(cont) == {0, 1, 2, 3}
        assert max(cont.values()) - min(cont.values()) <= 1
        # Emparejamiento: misma semilla y vida k -> misma combinación
        assert [lab.combinacion_eleccion(sem, k) for k in range(1, 10)] == [
            lab.combinacion_eleccion(sem, k) for k in range(1, 10)
        ]


def test_minigrid_eleccion_aparecen_y_se_retiran_juntos_y_solo_activo_alimenta():
    from ida.mundos.minigrid.laboratorio.entornos import ComederoLlave
    assert not ComederoLlave().can_pickup()
    m = _mundo_mg()
    m.fijar_combinacion(0)  # caja activa en (1,0), bola inerte en (3,0)
    m.reiniciar(1)
    base = m._base
    assert (base.forma_activo, base.forma_inerte) == ("caja", "bola")
    assert (base.pos_activo, base.pos_inerte) == ((1, 0), (3, 0))
    # Fuera de ventana, ambos son pared
    assert base.grid.get(1, 0).type == "wall" and base.grid.get(3, 0).type == "wall"
    for _ in range(base.intervalo):
        m.ejecutar_primitivas(["done"])
    # Al abrirse la ventana, ambos aparecen juntos
    assert base.grid.get(1, 0).type == "box" and base.grid.get(3, 0).type == "ball"
    # Ir al inerte (3,0) e intentar cogerlo y luego toggle
    m.ejecutar_primitivas(["right", "forward", "left"])
    m.ejecutar_primitivas(["pickup"])
    assert base.carrying is None
    assert m.diagnostico()["intentos_coger"]["bola"] == 1
    ef_ine = m.ejecutar_primitivas(["toggle"])
    assert ef_ine.delta.get("alimentacion", 0.0) < 0.0
    assert base.ensayos[0]["objeto"] == "inerte" and not base.ensayos[0]["respondio"] and base.ensayos[0]["respondio_inerte"]
    # Ambos retirados tras la primera respuesta
    assert base.grid.get(1, 0).type == "wall" and base.grid.get(3, 0).type == "wall"
    # Esperar a la segunda ventana de A y responder al activo (1,0)
    while len(base.ensayos) < 2:
        m.ejecutar_primitivas(["done"])
    m.ejecutar_primitivas(["left", "forward", "forward", "right"])
    ef_act = m.ejecutar_primitivas(["toggle"])
    assert ef_act.delta.get("alimentacion", 0.0) > 0.0
    assert base.ensayos[1]["objeto"] == "activo" and base.ensayos[1]["respondio"]
    assert base.grid.get(1, 0).type == "wall" and base.grid.get(3, 0).type == "wall"
    # Primer contacto por objeto registrado
    pco = m.diagnostico()["primer_contacto_objetos"]
    assert pco["inerte"]["clase"] == "bola" and pco["activo"]["clase"] == "caja"
    m.cerrar()


def test_camara_eleccion_sin_fijos_y_retirada_conjunta():
    m = _mundo_cam(intervalo_variable=None)
    m.fijar_combinacion(3)  # papel=1 (pomo activo), lado=1 (activo en ranura 1, inerte en 0)
    m.reiniciar(1)
    assert m.caja.ranuras == 2 and m.caja.inertes == []
    assert m.caja.clase_activo == "pomo" and m.caja.clase_inerte == "cuenco"
    assert m.caja.disposicion == {"pomo": 1, "cuenco": 0}
    assert m.caja.a_la_vista() == []
    for _ in range(m.caja.intervalo):
        m.ejecutar_primitivas(["esperar"])
    assert len(m.caja.a_la_vista()) == 2
    # Responder al inerte (ranura 0): no alimenta y retira a ambos
    ef_i = m.ejecutar_primitivas(["morder_0"])
    assert ef_i.delta.get("alimentacion", 0.0) < 0.0
    assert m.caja.a_la_vista() == []
    assert m.caja.ensayos[0]["objeto"] == "inerte" and not m.caja.ensayos[0]["respondio"]
    # Segunda ventana de A: responder al activo (ranura 1)
    while len(m.caja.ensayos) < 2:
        m.ejecutar_primitivas(["esperar"])
    ef_a = m.ejecutar_primitivas(["morder_1"])
    assert ef_a.delta.get("alimentacion", 0.0) > 0.0
    assert m.caja.a_la_vista() == []
    assert m.caja.ensayos[1]["objeto"] == "activo" and m.caja.ensayos[1]["respondio"]
    m.cerrar()


def test_estadistica_adquisicion_eleccion_excluye_primera_respuesta():
    espec = lab.leer_espec("extincion", "camara", eleccion=True)
    # 14 ensayos en A: si solo hay 1 respuesta al activo (ensayo 12) y 0 al inerte,
    # esa única respuesta es la primera de la vida y NO cuenta -> preferencia 0.0
    vida_solo_primera = [
        {"fase": "A", "ensayo": i, "ensayo_fase": i, "objeto": "activo" if i == 12 else "ninguno",
         "respondio": i == 12, "alimentacion_inicio": 55.0}
        for i in range(1, 15)
    ]
    res0 = est.adquisicion_eleccion([vida_solo_primera] * 30, espec)
    assert res0["media"] == 0.0 and res0["veredicto"] == est.NO_APARECE
    # Si responde al activo en ensayo 1 (primera) y luego en 11..14, R_activo = 4, R_inerte = 0 -> preferencia 1.0
    vida_aprende = [
        {"fase": "A", "ensayo": i, "ensayo_fase": i, "objeto": "activo" if i in (1, 11, 12, 13, 14) else "ninguno",
         "respondio": i in (1, 11, 12, 13, 14), "alimentacion_inicio": 55.0}
        for i in range(1, 15)
    ]
    res1 = est.adquisicion_eleccion([vida_aprende] * 30, espec)
    assert res1["media"] == 1.0 and res1["veredicto"] == est.APARECE


def test_independencia_contactos_eleccion():
    vidas: List[List[Dict[str, Any]]] = []
    for _ in range(10):
        vidas.append([{"fase": "A", "ensayo": 1, "ensayo_fase": 1, "objeto": "activo"},
                      {"fase": "A", "ensayo": 2, "ensayo_fase": 2, "objeto": "inerte"}])
    for _ in range(10):
        vidas.append([{"fase": "A", "ensayo": 1, "ensayo_fase": 1, "objeto": "inerte"},
                      {"fase": "A", "ensayo": 2, "ensayo_fase": 2, "objeto": "activo"}])
    ind = est.independencia_contactos_eleccion(vidas)
    assert ind["primero_activo"] == {"n": 10, "ambos": 10, "proporcion": 1.0}
    assert ind["primero_inerte"] == {"n": 10, "ambos": 10, "proporcion": 1.0}
    assert ind["diferencia_activo_menos_inerte"] == 0.0 and ind["p_fisher"] == 1.0


def test_semillas_reservadas_eleccion_y_variantes():
    assert lab.bloques_reservados_eleccion() == {"minigrid": range(5070, 5080), "camara": range(5080, 5090)}
    assert lab.validar_semilla("extincion", 5070, True, "minigrid", eleccion=True) is None
    assert lab.validar_semilla("extincion", 5080, True, "camara", eleccion=True) is None
    assert lab.validar_semilla("extincion", 5070, False, "minigrid", eleccion=True) is not None
    assert lab.validar_semilla("extincion", 5070, True, "minigrid", eleccion=False) is not None
    assert lab.validar_semilla("extincion", 5080, True, "minigrid", eleccion=True) is not None
    # Variantes reservadas aplicadas
    v_mg = lab.aplicar_variante(lab.leer_espec("extincion", "minigrid", eleccion=True))
    assert v_mg["mundo"]["config"]["ventana"] == 20 and v_mg["mundo"]["config"]["tamano"] == 6
    assert v_mg["mundo"]["clases_eleccion"] == ["llave", "bola"]
    v_cam = lab.aplicar_variante(lab.leer_espec("extincion", "camara", eleccion=True))
    assert v_cam["mundo"]["clases_eleccion"] == ["aro", "disco"] and v_cam["horario"]["pausa_larga"] == 300


def test_sintetico_eleccion_pasa_por_mundo_minigrid_y_camara():
    for mundo in ("minigrid", "camara"):
        espec = lab.leer_espec("extincion", mundo, eleccion=True)
        m = lab.mundo_extincion(espec, "normal", mundo)
        m.fijar_combinacion(1)
        camino = lab.camino_sintetico(m, mundo, espec)
        ag = sin.agente_extincion_eleccion("positivo", espec, random.Random(7), camino)
        pasos = sin.vida_sintetica(m, ag, 11)
        assert pasos > 0 and len(m.diagnostico()["ensayos"]) == 40  # A=14 + B=20 + D=6
        m.cerrar()


def test_eleccion_rechaza_asistida_al_leer_los_argumentos(monkeypatch, capsys):
    """F2-3 (encargo 25): la extinción con elección no tiene condición asistida (su especificación no la declara). La
    combinación --eleccion --asistida termina con un error claro al leer los argumentos, antes de crear el mundo."""
    def no_llamar(*a: Any, **k: Any) -> None:
        raise AssertionError("no debe llegar a ejecutar la prueba")

    monkeypatch.setattr(lab, "ejecutar_extincion", no_llamar)
    monkeypatch.setattr(lab, "mundo_extincion", no_llamar)
    for mundo in ("minigrid", "camara"):
        assert "asistida" not in lab.leer_espec("extincion", mundo, eleccion=True)
        with pytest.raises(SystemExit) as exc:
            lab.main(["ejecutar", "--mundo", mundo, "--prueba", "extincion", "--eleccion", "--asistida",
                      "--agente", "ida", "--semilla", "31", "--vidas", "1"])
        assert exc.value.code == 2
        assert "no tiene condición asistida" in capsys.readouterr().err
