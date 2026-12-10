"""Tests del instrumento de la prueba animal «apetito_especifico» (fase 1, paso 1c)."""

import os
import random
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402
from ida.mundos.camara import MundoCamara  # noqa: E402
from ida.mundos.camara.entorno import Caja  # noqa: E402


def test_caja_dos_necesidades_y_privacion_controlada() -> None:
    fases = [
        {"fase": "E_hambre", "ensayos": 2, "alimenta": True, "niveles": {"comida": 40.0, "agua": 100.0}},
        {"fase": "E_sed", "ensayos": 2, "alimenta": True, "niveles": {"comida": 100.0, "agua": 40.0}},
    ]
    caja = Caja(
        fases=fases,
        ventana=4,
        intervalo=2,
        ranuras=3,
        necesidades=[
            {"nombre": "hambre", "constante": "comida", "umbral": 95.0, "nivel_inicial": 40.0},
            {"nombre": "sed", "constante": "agua", "umbral": 95.0, "nivel_inicial": 100.0},
        ],
        fuentes=[
            {"clase": "comedero", "ranura": 0, "necesidad": "hambre"},
            {"clase": "bebedero", "ranura": 1, "necesidad": "sed"},
        ],
        inertes=[{"clase": "palanca", "ranura": 2}],
        gasto=0.1,
        racion=2.0,
    )
    assert caja.niveles["comida"] == 40.0
    assert caja.niveles["agua"] == 100.0
    # Dos pasos de intervalo hasta la primera ventana
    caja.empezar_actuacion()
    caja.actuar("esperar")
    caja.empezar_actuacion()
    caja.actuar("esperar")
    # Agua estaba saciada (100.0): se mantiene en 100.0; comida baja gasto
    assert caja.niveles["agua"] == 100.0
    assert caja.niveles["comida"] < 40.0
    # Morder comedero (ranura 0) sube comida y registra fuente="comedero"
    antes = caja.niveles["comida"]
    caja.empezar_actuacion()
    caja.actuar("morder_0")
    assert caja.niveles["comida"] > antes
    assert caja.ensayos[0]["respondio"] is True
    assert caja.ensayos[0]["fuente"] == "comedero"


def test_mundo_camara_dos_necesidades_monta_apetencia() -> None:
    espec = lab.leer_espec("apetito_especifico", "camara")
    m = lab.mundo_apetito_especifico(espec)
    assert len(m.perfil.necesidades) == 2
    assert {n.nombre for n in m.perfil.necesidades} == {"hambre", "sed"}
    assert "Apetencia" in m.registro().opcionales
    m.reiniciar(31)
    obs = m.observar()
    assert "comida" in obs.vitales and "agua" in obs.vitales


def test_especificacion_y_variante_reservada_apetito() -> None:
    espec = lab.leer_espec("apetito_especifico", "camara")
    var = lab.aplicar_variante(espec)
    assert espec["mundo"]["fuente_hambre"] == "comedero"
    assert var["mundo"]["fuente_hambre"] == "tolva"
    assert var["mundo"]["fuente_sed"] == "fuente"
    assert var["horario"]["fases"][0]["fase"] == "E_sed"
    assert lab.validar_semilla("apetito_especifico", 5030, False, "camara") is not None
    assert lab.validar_semilla("apetito_especifico", 5030, True, "camara") is None


def test_sinteticos_apetito_corto() -> None:
    pytest.importorskip("scipy")
    espec = lab.leer_espec("apetito_especifico", "camara")
    m = lab.mundo_apetito_especifico(espec)
    camino = sin.CaminoCamara(m.primitivas())
    for nombre in ("positivo", "nutritivo_general", "azar"):
        ag = sin.agente_apetito_especifico(nombre, espec, random.Random(31), camino)
        pasos = sin.vida_sintetica(m, ag, 31)
        assert pasos > 0
        res = est.firmas_apetito_especifico([m.diagnostico()["ensayos"]], espec)
        assert "apetito_especifico" in res


def test_mundo_camara_extincion_sin_cambios() -> None:
    m = MundoCamara()
    assert len(m.perfil.necesidades) == 1
    assert m.registro().opcionales == []


def test_valor_accion_y_probada_por_necesidad() -> None:
    from ida.nucleo.memoria import Memoria
    from ida.nucleo.memoria.proposiciones import Proposicion
    from ida.nucleo.vocabulario import Relacion, Verbo

    mem = Memoria("completa")
    mem.aprender(Verbo.COMER, "comedero", {"alimentacion": 2.0}, None, None, True, 1, subieron=("hambre",), activas=("hambre",))
    assert mem.valor_accion(Verbo.COMER, "comedero", 1, necesidad="hambre") > 0.0
    assert mem.valor_accion(Verbo.COMER, "comedero", 1, necesidad="sed") == 0.0
    # Ablación: sin APETITO_ESPECIFICO devuelve el valor global para cualquier necesidad
    try:
        Proposicion.APETITO_ESPECIFICO = False
        assert mem.valor_accion(Verbo.COMER, "comedero", 1, necesidad="sed") > 0.0
    finally:
        Proposicion.APETITO_ESPECIFICO = True

    # Probada por necesidad: probar bebedero con hambre activa no lo marca probado para sed
    mem.aprender(Verbo.COMER, "bebedero", {}, None, None, False, 2, juicio="sin_efecto", activas=("hambre",))
    assert mem.probada("bebedero", Relacion.NUTRITIVO, necesidad="hambre") is True
    assert mem.probada("bebedero", Relacion.NUTRITIVO, necesidad="sed") is False


def test_sin_evidencia_saciado_por_necesidad() -> None:
    from types import SimpleNamespace

    from ida.core.actuar.actuador import sin_evidencia_nutritiva
    from ida.nucleo.memoria import Memoria
    from ida.nucleo.mundo import Necesidad, Perfil
    from ida.nucleo.pieza import Pieza
    from ida.s1.interpretar.apetencia import Aliestesia

    perfil = Perfil(
        necesidades=(
            Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
            Necesidad("sed", ("agua",), 95.0, "nutritivo"),
        ),
    )
    mem = Memoria("completa")
    sec = Aliestesia()
    sec.aprender_satisface("agua", {"hambre": False, "sed": True})
    sec.aprender_satisface("agua", {"hambre": False, "sed": True})
    sec.aprender_satisface("vaca", {"hambre": True, "sed": False})
    sec.aprender_satisface("vaca", {"hambre": True, "sed": False})
    mem.registrar_seccion("satisface", "Apetencia", sec)

    piezas = {
        "Interocepcion": {
            "comida": Pieza("comida", "Interocepcion", carga={"valor": 50.0}),
            "agua": Pieza("agua", "Interocepcion", carga={"valor": 100.0}),
        },
        "Exterocepcion": {
            "agua_1": Pieza("agua_1", "Exterocepcion", carga={"clase": "agua", "rasgos": {"agente": 0.0}}),
            "vaca_1": Pieza("vaca_1", "Exterocepcion", carga={"clase": "vaca", "rasgos": {"agente": 0.0}}),
            "palanca_1": Pieza("palanca_1", "Exterocepcion", carga={"clase": "palanca", "rasgos": {"agente": 0.0}}),
        },
    }
    ctx = SimpleNamespace(onda=SimpleNamespace(ev=lambda c: piezas.get(c, {})), memoria=mem, perfil=perfil)
    # agua satisface sed (llena) -> saciado
    assert sin_evidencia_nutritiva(ctx, "agua_1") == "saciado"  # type: ignore[arg-type]
    # vaca (sin agente aquí) satisface hambre (no llena) -> evidencia real (None)
    assert sin_evidencia_nutritiva(ctx, "vaca_1") is None  # type: ignore[arg-type]
    # palanca (desconocida) con hambre no llena -> evidencia real (None)
    assert sin_evidencia_nutritiva(ctx, "palanca_1") is None  # type: ignore[arg-type]
    # Con ambas llenas -> saciado siempre
    piezas["Interocepcion"]["comida"] = Pieza("comida", "Interocepcion", carga={"valor": 100.0})
    assert sin_evidencia_nutritiva(ctx, "palanca_1") == "saciado"  # type: ignore[arg-type]

