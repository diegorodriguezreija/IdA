"""R10, el olvido (fase 1, paso 4): lo vivido que no se vuelve a confirmar se recupera peor con el tiempo, lo guardado se
conserva (ahorro), lo peligroso no decae, lo que había antes de la vida tampoco, y el descanso consolida lo usado."""

import math

import pytest

from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.proposiciones import Proposicion, Registro, recuperacion
from ida.nucleo.vocabulario import Relacion, Verbo


@pytest.fixture
def olvido():
    antes = Proposicion.OLVIDO
    Proposicion.OLVIDO = True
    yield
    Proposicion.OLVIDO = antes


def _confirmada(rel: Relacion = Relacion.NUTRITIVO, veces: int = 5, t0: int = 0) -> Proposicion:
    p = Proposicion("baya", rel)
    for i in range(veces):
        p.confirmar(t0 + i)
    return p


def test_recuperacion_decae_con_el_tiempo_y_la_practica_la_frena(olvido):
    assert recuperacion(0, 3) == 1.0 and recuperacion(500, 0) == 1.0
    assert recuperacion(300, 1) == pytest.approx(math.exp(-300 / (Proposicion.TAU_OLVIDO * 2)))
    assert recuperacion(300, 1) < recuperacion(300, 5) < 1.0


def test_la_creencia_vivida_se_olvida_sin_perder_lo_guardado(olvido):
    p = _confirmada()
    guardado, t = p.c_exp, p.t_confirmacion
    assert p.c_exp_en(t) == guardado
    tarde = t + 3000
    assert p.c_base == 0.3 < p.c_exp_en(tarde) < guardado
    assert p.confianza_en(tarde) < 0.5 <= p.confianza_en(t)
    assert p.c_exp == guardado                       # leer no muta


def test_ahorro_reaprender_es_mas_rapido_que_aprender(olvido):
    p = _confirmada()
    tarde = p.t_confirmacion + 5000
    olvidada = p.c_exp_en(tarde)
    p.confirmar(tarde)
    nueva = Proposicion("baya", Relacion.NUTRITIVO)
    nueva.c_exp = olvidada                           # quien empezara desde lo que se recuerda, sin lo guardado
    nueva.confirmar(tarde)
    assert p.c_exp_en(tarde) > nueva.c_exp
    assert p.c_exp_en(tarde) == p.c_exp              # la recuperación vuelve a lo guardado


def test_lo_peligroso_no_decae(olvido):
    p = _confirmada(Relacion.PELIGROSO)
    assert p.c_exp_en(p.t_confirmacion + 10**6) == p.c_exp


def test_lo_heredado_o_dicho_no_se_olvida(olvido):
    p = Proposicion("baya", Relacion.NUTRITIVO, c_exp=0.6)
    p.aplicar_autoridad("afirma", 0.8, 2.0, 0)
    assert p.confianza_en(10**6) == p.confianza       # sin confirmaciones de esta vida, nada decae
    p.confirmar(10)
    assert p.c_base == 0.6 and p.c_exp_en(10**6) == pytest.approx(0.6)


@pytest.mark.parametrize("comidas", [1, 2, 3, 12, 40])
def test_lo_vivido_y_olvidado_no_diluye_lo_dicho(olvido, monkeypatch, comidas):
    """Encargo 54a (Crafter, semilla 3: comer una vaca una vez y, 223 latidos después, dejar de creer que alimenta):
    olvidado lo vivido, se vuelve a creer lo que se creía por el manual, no menos. Con la ablación, el defecto."""
    p = Proposicion("vaca", Relacion.NUTRITIVO)
    p.aplicar_autoridad("afirma", 0.8, 1.0, 0)
    antes = p.confianza_en(100)
    for t in range(comidas):
        p.confirmar(100 + t)
    guardada, curva = p.confianza, [p.confianza_en(99 + comidas + int(1.1 ** d)) for d in range(120)]
    assert min(curva) >= min(antes, guardada) - 1e-12 and min(curva) >= 0.5     # en ningún punto del olvido
    assert p.confianza_en(10**6) == pytest.approx(antes)
    assert p.confianza_en(p.t_confirmacion) == p.confianza     # recién vivido, el peso entero
    monkeypatch.setattr(Proposicion, "OLVIDO_ENTERO", False)
    assert p.confianza_en(10**6) < 0.5 < antes


def test_lo_vivido_y_olvidado_no_diluye_lo_heredado_y_las_refutaciones_pesan(olvido):
    p = Proposicion("vaca", Relacion.NUTRITIVO)
    p.c_her, p.w_her = 0.8, 1.0
    antes = p.confianza_en(0)
    p.confirmar(10)
    assert p.confianza_en(10**6) == pytest.approx(antes)
    p.refutaciones = 1
    assert p.confianza_en(10**6) == pytest.approx((2.0 * 0.3 + 0.8) / 3.0)     # el previo y la refutación, enteros
    q = _confirmada(Relacion.PELIGROSO)
    q.aplicar_autoridad("niega", 0.8, 1.0, 0)
    assert q.confianza_en(10**6) == q.confianza                 # lo peligroso no se olvida, ni su peso
    r = _confirmada()                                           # sin manual ni herencia, la regla de siempre
    assert r.confianza_en(700) == pytest.approx(r.c_exp_en(700))


def test_sin_olvido_es_la_regla_de_antes():
    antes = Proposicion.OLVIDO
    Proposicion.OLVIDO = False
    try:
        p = _confirmada()
        c = 0.3
        for _ in range(5):
            c = c + 0.15 * (1.0 - c)
        assert p.c_exp == pytest.approx(c) and p.c_exp_en(10**6) == p.c_exp
        r = Registro()
        r.reforzar(0)
        r.reforzar(1)
        assert r.valor_en(10**6) == r.valor == pytest.approx(0.75)
    finally:
        Proposicion.OLVIDO = antes


def test_el_valor_de_la_accion_se_olvida_y_ahorra(olvido):
    r = Registro()
    for t in range(4):
        r.reforzar(t, necesidades=("hambre",))
    guardado = r.valor
    tarde = 3 + 3000
    assert r.neto(tarde) < 0.5 * guardado and r.valor == guardado
    assert r.neto(tarde, "hambre") == pytest.approx(r.por_necesidad["hambre"][0] * recuperacion(3000, 4))
    recuperado = r.valor_en(tarde)
    r.reforzar(tarde, necesidades=("hambre",))
    assert r.valor == pytest.approx(min(1.0, guardado + 0.5 * (1.0 - recuperado)))
    assert r.neto(tarde) == r.valor


def test_el_descanso_consolida_lo_usado_desde_el_anterior(olvido):
    m = Memoria()
    m.saber[("baya", Relacion.NUTRITIVO)] = _confirmada(t0=10)
    m.saber[("lava", Relacion.PELIGROSO)] = _confirmada(Relacion.PELIGROSO, t0=10)
    m.registros.clear()
    r = Registro()
    r.reforzar(12)
    m.registros[(Verbo.COMER, "baya")] = r
    assert m._consolidar_descanso(100) == 2             # la creencia y el valor; lo peligroso no decae ni se consolida
    assert m.saber[("baya", Relacion.NUTRITIVO)].consolidadas == 1 and r.consolidadas == 1
    assert m._consolidar_descanso(200) == 0             # nada se usó desde el anterior
    p = m.saber[("baya", Relacion.NUTRITIVO)]
    assert p.practica == 6


def test_lo_probado_y_olvidado_vuelve_a_ser_nuevo(olvido):
    """Iteración 2: cuánto se recuerda haber probado algo sigue a lo aprendido al comerlo; lo que no sació no se olvida."""
    m = Memoria()
    assert m.recuerdo_probada("baya", Relacion.NUTRITIVO, 0) == 0.0          # no probada: nueva
    r = Registro(intentos=3)
    for t in range(3):
        r.reforzar(t)
    m.registros[(Verbo.COMER, "baya")] = r
    m.registros[(Verbo.COMER, "piedra")] = Registro(intentos=2)              # probada, nunca sació
    assert m.recuerdo_probada("baya", Relacion.NUTRITIVO, 2) == 1.0
    tarde = m.recuerdo_probada("baya", Relacion.NUTRITIVO, 3000)
    assert tarde == pytest.approx(recuperacion(2998, 3)) and 0.0 < tarde < 0.1
    assert m.recuerdo_probada("piedra", Relacion.NUTRITIVO, 3000) == 1.0
    Proposicion.OLVIDO = False
    assert m.recuerdo_probada("baya", Relacion.NUTRITIVO, 3000) == 1.0         # sin olvido, la conducta de antes
