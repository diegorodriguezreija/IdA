"""Atención de la Onda (decisiones 15 y 18): amplitud, potencia y fuerza máxima por pieza."""

import pytest

from ida.nucleo.arquitectura import Componente, Contexto
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Perfil
from ida.nucleo.onda import LatidoAgotado, Onda
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo


class _Valor(Componente):
    tipo = "Valor"


class _Impulso(Componente):
    tipo = "Impulso"


class _Accion(Componente):
    tipo = "Accion"


def _ctx(onda: Onda) -> Contexto:
    return Contexto(onda, Soma(), Memoria(), Arquetipo(), Azar(1), Perfil(), {Verbo.MOVER})


def _comp(cls, sistema="S2"):
    c = cls()
    c.sistema = sistema
    return c


def test_pieza_nueva_cuesta_amplitud_y_su_arousal_en_potencia():
    onda = Onda(1, 10, 1e9, potencia_max=10.0)
    ctx, v = _ctx(onda), _comp(_Valor)
    v.percibir(ctx, v.pieza(ctx, "a", 0.6))
    assert onda.amplitud_consumida == 1 and onda.potencia_consumida == pytest.approx(0.6)
    v.registrar(ctx, v.pieza(ctx, "b", 0.9))                  # solo ef: no es atención
    assert onda.amplitud_consumida == 1 and onda.potencia_consumida == pytest.approx(0.6)
    v.percibir(ctx, v.pieza(ctx, "a", 0.2))                   # mismo id: sustituye, no ocupa más
    assert onda.amplitud_consumida == 1 and onda.potencia_consumida == pytest.approx(1.0)
    assert onda.consumo["S2"] == {"amplitud": 1.0, "potencia": pytest.approx(1.0), "rechazos_amplitud": 0.0, "recortes_potencia": 0.0}


def test_cambiar_arousal_cuesta_al_subir_y_al_bajar():
    onda = Onda(1, 10, 1e9, potencia_max=10.0)
    ctx, v = _ctx(onda), _comp(_Valor)
    p = v.percibir(ctx, v.pieza(ctx, "a", 0.5))
    v.modificar(ctx, p, arousal=0.8)
    v.modificar(ctx, p, arousal=0.3)
    v.modificar(ctx, p, confianza=0.1, carga={"x": 1})       # sin cambio de arousal: sin coste
    assert onda.potencia_consumida == pytest.approx(0.5 + 0.3 + 0.5)


def test_fuerza_maxima_por_pieza_recorta_el_cambio():
    onda = Onda(1, 10, 1e9, potencia_max=4.0)                  # fuerza máx. 0,4
    ctx, v = _ctx(onda), _comp(_Valor)
    p = v.percibir(ctx, v.pieza(ctx, "a", 0.9))
    assert p.arousal == pytest.approx(0.4) and p.registro[-1]["cambios"]["arousal_limitado"] == (0.9, pytest.approx(0.4))
    acc = _comp(_Accion)
    c = acc.proponer(ctx, Verbo.MOVER, "x", 0.3, 0.5, "prueba")
    acc.modificar(ctx, c, arousal=1.0)
    assert c.arousal == pytest.approx(0.7)


def test_dentro_de_los_sistemas_nada_es_gratis_y_el_core_exento_si():
    onda = Onda(1, 10, 1e9)
    ctx, v = _ctx(onda), _comp(_Valor)
    v.percibir(ctx, v.pieza(ctx, "a", 0.0))
    assert onda.amplitud_consumida == 1
    onda.exento = True
    v.percibir(ctx, v.pieza(ctx, "b", 1.0, tipo="Valor"))
    onda.exento = False
    assert onda.amplitud_consumida == 1 and onda.potencia_consumida == 0.0


def test_potencia_agotada_recorta_sin_cortar_el_latido():
    onda = Onda(1, 10, 1e9, potencia_max=1.0)                  # fuerza máx. 0,1
    ctx, v = _ctx(onda), _comp(_Valor)
    p = v.percibir(ctx, v.pieza(ctx, "a", 0.1))
    for i in range(20):                                         # cada vaivén cuesta 0,1
        v.modificar(ctx, p, arousal=0.0 if i % 2 == 0 else 0.1, confianza=0.5)
    assert onda.potencia_consumida == pytest.approx(1.0) and not onda.guillotina
    assert p.confianza == 0.5                                   # sin potencia, lo demás sigue
    assert onda.consumo["S2"]["recortes_potencia"] >= 1
    q = v.percibir(ctx, v.pieza(ctx, "b", 0.1))                # pieza nueva sin potencia: entra con arousal 0
    assert "b" in onda.ev("Valor") and q.arousal == 0.0


def test_solo_el_plazo_corta_el_latido():
    tiempo = [0.0]
    onda = Onda(1, 10, 50.0, reloj=lambda: tiempo[0])
    ctx, v = _ctx(onda), _comp(_Valor)
    v.percibir(ctx, v.pieza(ctx, "a", 0.1))
    tiempo[0] = 0.051
    with pytest.raises(LatidoAgotado, match="plazo"):
        v.percibir(ctx, v.pieza(ctx, "b", 0.1))


def test_el_core_escribe_con_autor_sin_pagar_y_percibir_devuelve_none_si_se_rechaza():
    from ida.nucleo.onda import AutorCore
    from ida.nucleo.pieza import Pieza

    onda = Onda(1, 1, 1e9, potencia_max=0.1)
    ctx, v = _ctx(onda), _comp(_Valor)
    assert v.percibir(ctx, v.pieza(ctx, "a", 0.0)) is not None
    assert v.percibir(ctx, v.pieza(ctx, "b", 0.0)) is None                 # sin amplitud: rechazada
    s = Pieza("sorpresa_1", "Sorpresa", arousal=0.85)
    assert onda.percibir("Sorpresa", s, autor=AutorCore("Sorpresa"))         # el Core no paga ni se recorta
    assert s.arousal == 0.85 and s.registro[-1]["autor"] == "CORE.Organismo"
    assert onda.amplitud_consumida == 1 and onda.potencia_consumida == 0.0


def test_presupuesto_por_etapa_la_percepcion_llena_no_deja_sin_sitio_a_la_accion():
    """G3, parte A (D14): con ``amplitud_accion``, los candidatos de acción cobran de su propio presupuesto. Con la
    percepción llena, un sistema aún puede proponer; con la etapa de Actuar llena, el candidato nuevo se rechaza."""
    onda = Onda(1, 2, 1e9, potencia_max=10.0, amplitud_accion=1)
    ctx, v, a = _ctx(onda), _comp(_Valor), _comp(_Accion, "S3")
    assert v.percibir(ctx, v.pieza(ctx, "a", 0.2)) and v.percibir(ctx, v.pieza(ctx, "b", 0.2))
    assert not v.percibir(ctx, v.pieza(ctx, "c", 0.2)) and onda.rechazos_etapa == {"ev": 1, "acc": 0}
    assert a.proponer(ctx, Verbo.MOVER, "x", 0.5, 0.5, "m") is not None
    assert onda.amplitud_consumida == 2 and onda.amplitud_accion_consumida == 1
    assert a.proponer(ctx, Verbo.MOVER, "y", 0.5, 0.5, "m") is None and onda.rechazos_etapa["acc"] == 1


def test_sin_presupuesto_de_accion_un_solo_fondo():
    """Sin ``amplitud_accion`` (None), como antes: un único fondo para percibir y proponer (y, con la parte B, la admisión
    por relevancia compara todo lo admitido en ese fondo)."""
    onda = Onda(1, 1, 1e9, potencia_max=10.0)
    ctx, v, a = _ctx(onda), _comp(_Valor), _comp(_Accion, "S3")
    assert v.percibir(ctx, v.pieza(ctx, "a", 0.2))
    assert a.proponer(ctx, Verbo.MOVER, "x", 0.2, 0.5, "m") is None and onda.rechazos_etapa == {"ev": 0, "acc": 1}
    assert a.proponer(ctx, Verbo.MOVER, "y", 0.5, 0.5, "m") is not None and "a" not in onda.ev("Valor")
    assert onda.amplitud_consumida == 1 and onda.desplazamientos == {"ev": 1, "acc": 0}


def test_admision_por_relevancia_lo_importante_desplaza_a_lo_trivial():
    """G3, parte B: con la etapa llena, la pieza nueva más relevante (arousal mayor) desplaza a la admitida menos
    relevante, que sale de ``ev`` y queda en el registro (``ef``) anotada; si no la supera, se rechaza como antes."""
    onda = Onda(1, 2, 1e9, potencia_max=10.0, amplitud_accion=1)
    ctx, v = _ctx(onda), _comp(_Valor)
    assert v.percibir(ctx, v.pieza(ctx, "a", 0.2)) and v.percibir(ctx, v.pieza(ctx, "b", 0.5))
    assert not v.percibir(ctx, v.pieza(ctx, "c", 0.2))                 # igual que la menos relevante: se queda la admitida
    assert v.percibir(ctx, v.pieza(ctx, "d", 0.8))                     # desplaza a «a»
    assert set(onda.ev("Valor")) == {"b", "d"} and "a" in onda.ef("Valor")
    assert onda.ef("Valor")["a"].registro[-1]["op"] == "desplazada"
    assert onda.amplitud_consumida == 2 and onda.desplazamientos == {"ev": 1, "acc": 0} and onda.amplitud_agotada


def test_admision_por_relevancia_en_la_accion():
    """En la etapa de Actuar, un candidato más urgente desplaza al menos urgente."""
    onda = Onda(1, 5, 1e9, potencia_max=10.0, amplitud_accion=1)
    ctx, a = _ctx(onda), _comp(_Accion, "S3")
    assert a.proponer(ctx, Verbo.MOVER, "x", 0.3, 0.5, "m") is not None
    assert a.proponer(ctx, Verbo.MOVER, "y", 0.6, 0.5, "m") is not None
    assert set(onda.acc("Accion")) == {"S3:MOVER:y"} and onda.desplazamientos["acc"] == 1
