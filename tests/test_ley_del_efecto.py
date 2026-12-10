"""Fase 1, bloque 1, parte C: R11 (la ley del efecto, con el primer contacto) y R2 (la extinción como aprendizaje nuevo)."""

import math
import os
import sys

import pytest

from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.mundo import CON_EFECTO, SIN_EFECTO
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "herramientas"))


@pytest.fixture(autouse=True)
def _interruptores():
    """Las ablaciones cambian atributos de clase: cada test vuelve a dejarlos como estaban."""
    previos = (Proposicion.LEY_DEL_EFECTO, Proposicion.INHIBICION, Alimentarse.PRIMER_CONTACTO)
    yield
    Proposicion.LEY_DEL_EFECTO, Proposicion.INHIBICION, Alimentarse.PRIMER_CONTACTO = previos


def _comer(mem: Memoria, clase: str, nutre: bool, t: int, **kw) -> None:
    delta = {"alimentacion": 0.3 if nutre else -0.04}
    mem.aprender(Verbo.COMER, clase, delta, None, None, nutre, t, sacia=nutre, sobre=clase, juicio=CON_EFECTO if nutre else SIN_EFECTO,
                 subieron=("hambre",) if nutre else (), **kw)


# --------------------------------------------------------------------------------------------- R11
def test_la_primera_comida_inesperada_cuenta_mucho_y_las_esperadas_poco():
    mem = Memoria()
    _comer(mem, "x", True, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.confianza == pytest.approx(0.3 + 0.5 * 0.7) and p.confianza >= Proposicion.UMBRAL_CREENCIA
    antes = p.confianza
    _comer(mem, "x", True, 2)
    segunda = p.confianza - antes
    assert segunda == pytest.approx(0.5 * (1.0 - antes)) and segunda < 0.35


def test_sin_r11_una_comida_no_basta_para_creer():
    Proposicion.LEY_DEL_EFECTO = False
    mem = Memoria()
    _comer(mem, "x", True, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.confianza == pytest.approx(0.3 + 0.15 * 0.7) and p.confianza < Proposicion.UMBRAL_CREENCIA


def test_el_registro_guarda_que_necesidad_subio():
    mem = Memoria()
    _comer(mem, "x", True, 1)
    _comer(mem, "x", False, 2)
    r = mem.registros[(Verbo.COMER, "x")]
    assert r.necesidades == {"hambre": 1} and r.saciaron == 1 and r.n == 2


# --------------------------------------------------------------------------------------------- R2
def test_un_fallo_no_borra_lo_excitatorio_y_lo_inhibitorio_se_debilita_con_el_tiempo():
    mem = Memoria()
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    excitatoria = p.c_exp
    _comer(mem, "x", False, 4)
    _comer(mem, "x", False, 5)
    assert p.c_exp == excitatoria and p.inhibicion > 0.0 and p.confianza < Proposicion.UMBRAL_CREENCIA
    inhibida = p.inhibicion
    _comer(mem, "y", True, 5 + 400)           # pasa el tiempo (otro aprendizaje cualquiera)
    assert p.inhibicion == pytest.approx(inhibida * math.exp(-400 / Proposicion.TAU_INHIBICION), rel=1e-6)
    assert p.confianza >= Proposicion.UMBRAL_CREENCIA   # la recuperación espontánea


def test_sin_lo_esperado_un_fallo_no_ensena_nada():
    mem = Memoria()
    _comer(mem, "x", True, 1)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    p.c_exp = 0.0
    _comer(mem, "x", False, 2)
    assert p.inhibicion == 0.0


def test_la_persistencia_del_arquetipo_escala_lo_inhibitorio():
    valores = []
    for r in (0.5, 1.0):
        mem = Memoria()
        _comer(mem, "x", True, 1)
        _comer(mem, "x", False, 2, persistencia=r)
        valores.append(mem.proposicion("x", Relacion.NUTRITIVO).inhibicion)   # type: ignore[union-attr]
    assert valores[1] == pytest.approx(valores[0] * 0.5)


def test_sin_r2_vuelve_el_borrado():
    Proposicion.INHIBICION = False
    mem = Memoria()
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None
    antes = p.c_exp
    _comer(mem, "x", False, 4)
    assert p.inhibicion == 0.0 and p.c_exp == pytest.approx(antes * 0.7 - 0.05)


def test_la_evidencia_depende_del_efecto_no_del_verbo():
    """F1-5: USAR que alimentó confirma; USAR ejecutado sin que suba la necesidad, sobre la misma clase, es evidencia en
    contra. Un acto que nunca sació no la tiene."""
    mem = Memoria()
    mem.aprender(Verbo.USAR, "palanca", {"alimentacion": 0.3}, None, None, True, 1, sacia=True, sobre="palanca",
                 juicio=CON_EFECTO, subieron=("hambre",))
    p = mem.proposicion("palanca", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones == 1
    mem.aprender(Verbo.USAR, "palanca", {"alimentacion": -0.04}, None, None, True, 2, sobre="palanca", juicio=SIN_EFECTO)
    assert p.refutaciones == 1 and p.inhibicion > 0.0
    mem.aprender(Verbo.COGER, "palanca", {"alimentacion": -0.04}, None, None, True, 3, sobre="palanca", juicio=SIN_EFECTO)
    assert p.refutaciones == 1


def test_lo_inhibido_no_se_olvida():
    mem = Memoria()
    for t in (1, 2, 3):
        _comer(mem, "x", True, t)
    for t in (4, 5, 6, 7):
        _comer(mem, "x", False, t)
    p = mem.proposicion("x", Relacion.NUTRITIVO)
    assert p is not None and p.confianza < 0.4 <= p.excitatoria
    mem._olvidar_hipotesis(1000)
    assert mem.proposicion("x", Relacion.NUTRITIVO) is p


def test_probada_cuenta_solo_la_experiencia():
    mem = Memoria()
    assert not mem.probada("x", Relacion.NUTRITIVO)
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "x", "relacion": "NUTRITIVO", "veredicto": "afirma"}]})
    assert not mem.probada("x", Relacion.NUTRITIVO)
    _comer(mem, "x", False, 1)
    assert mem.probada("x", Relacion.NUTRITIVO)


# --------------------------------------------------------------------------------------------- el primer contacto
def _vida_camara(condicion: str = "normal"):
    pytest.importorskip("scipy")
    import laboratorio as lab
    from ida.nucleo.azar import Azar
    espec = lab.leer_espec("extincion", "camara")
    m = lab.mundo_extincion(espec, condicion, "camara")
    fila, _, _ = lab.vida_ida(m, Azar(31).derivar(1), espec, plazo=40, linaje="Camara")
    fila["ensayos"] = m.diagnostico()["ensayos"]
    return fila, m


def test_con_hambre_ida_prueba_lo_nuevo_y_repite_lo_que_la_alimento():
    fila, m = _vida_camara()
    respuestas = [e["respondio"] for e in fila["ensayos"] if e["fase"] == "A"]
    assert fila["acciones"].get("COMER dispensador", 0) > 0 and sum(respuestas) >= 10
    assert fila["acciones"].get("COMER palanca", 0) == 1      # probada una vez: no nutre, no se repite


def test_sin_primer_contacto_no_hay_comer():
    Alimentarse.PRIMER_CONTACTO = False
    fila, _ = _vida_camara()
    assert not any(k.startswith("COMER") for k in fila["acciones"])
    assert not any(e["respondio"] for e in fila["ensayos"])
