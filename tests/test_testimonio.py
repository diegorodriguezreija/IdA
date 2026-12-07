"""Paso T: la experiencia demostrada corrige el testimonio del manual que la niega; sin demostración, el manual manda."""

from ida.nucleo.memoria.almacen import Memoria
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.vocabulario import Relacion

MANUAL_NIEGA = {"hechos": [{"tipo": "proposicion", "sujeto": "x", "relacion": "PELIGROSO", "veredicto": "niega"}]}
MANUAL_AFIRMA = {"hechos": [{"tipo": "proposicion", "sujeto": "x", "relacion": "PELIGROSO", "veredicto": "afirma"}]}


def _hija(legado, manual=MANUAL_NIEGA):
    mem = Memoria()
    mem.aplicar_manual(manual)
    mem.heredar(legado)
    return mem


def test_sin_evidencia_demostrada_el_manual_manda():
    p = Proposicion("x", Relacion.PELIGROSO, confianza=0.56)
    p.confirmaciones = 2
    p.aplicar_autoridad("niega", 0.8, 1.0, 0)
    assert abs(p.confianza - (3 * 0.56 + 0.2) / 4) < 1e-9
    assert not p.evidencia_manda()


def test_lo_demostrado_heredado_vence_al_manual_que_lo_niega():
    mem = _hija({"proposiciones": [{"sujeto": "x", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}]})
    p = mem.saber[("x", Relacion.PELIGROSO)]
    assert p.evidencia_manda()
    assert abs(p.confianza - 0.56) < 1e-9
    assert mem.peligrosa("x")


def test_previo_de_lo_que_estuvo_demostrado_vence_al_manual():
    previo = {"sujeto": "x", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}
    sin = _hija({"previos": [previo]})
    con = _hija({"previos": [dict(previo, demostrada=True)]})
    assert not sin.peligrosa("x")          # un previo nunca demostrado no vence al manual
    assert con.peligrosa("x")


def test_el_manual_que_afirma_no_cambia():
    legado = {"proposiciones": [{"sujeto": "x", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}]}
    p = _hija(legado, MANUAL_AFIRMA).saber[("x", Relacion.PELIGROSO)]
    assert not p.evidencia_manda()
    assert abs(p.confianza - (3 * 0.56 + 0.8) / 4) < 1e-9


def test_evidencia_refutada_devuelve_el_mando_al_manual():
    mem = _hija({"proposiciones": [{"sujeto": "x", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}]})
    p = mem.saber[("x", Relacion.PELIGROSO)]
    p.refutar(10)
    assert p.c_exp < Proposicion.UMBRAL_CREENCIA
    assert not p.evidencia_manda()


def test_confirmaciones_propias_demuestran_la_evidencia():
    p = Proposicion("x", Relacion.PELIGROSO, confianza=0.6)
    p.aplicar_autoridad("niega", 0.8, 1.0, 0)
    for t in range(40, 44):
        p.confirmar(t)
    assert p.evidencia_demostrada and p.evidencia_manda()
    assert p.confianza == p.c_exp


def test_el_legado_marca_el_previo_demostrado():
    mem = _hija({"proposiciones": [{"sujeto": "x", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}]})
    leg = mem.legado(100)
    previos = {d["sujeto"]: d for d in leg.get("previos", [])}
    assert previos["x"].get("demostrada") is True
