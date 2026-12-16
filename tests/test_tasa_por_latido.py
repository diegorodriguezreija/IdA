"""Fase 2, paso 0d (P2b): el «no» caduca a los τ latidos dentro de un encuentro continuo (``Alimentarse._sorteo``,
``Alimentarse.TASA_POR_LATIDO``; datos/evaluacion/fase2_paso0d/DISENO.md, D2)."""

from types import SimpleNamespace
from typing import Any, Dict, Hashable, List, Optional, Tuple

import pytest

from ida.nucleo.azar import Azar
from ida.s1.reaccionar.estrategias.alimentarse import Alimentarse

TAU = 6


@pytest.fixture(autouse=True)
def _interruptor():
    previo = Alimentarse.TASA_POR_LATIDO
    yield
    Alimentarse.TASA_POR_LATIDO = previo


class AzarContado:
    """Un ``Azar`` que cuenta sus extracciones y guarda su secuencia."""

    def __init__(self, semilla: int) -> None:
        self.azar = Azar(semilla)
        self.extracciones: List[float] = []

    def probabilidad(self, p: float) -> bool:
        r = self.azar.probabilidad(p)
        self.extracciones.append(p)
        return r


class AzarFijo:
    """Devuelve las decisiones dadas, en orden, y cuenta las extracciones."""

    def __init__(self, decisiones: List[bool]) -> None:
        self.decisiones = list(decisiones)
        self.extracciones = 0

    def probabilidad(self, p: float) -> bool:
        self.extracciones += 1
        return self.decisiones.pop(0)


def ctx(latido: int, azar: Any, origen: Optional[str] = None) -> SimpleNamespace:
    """Un contexto mínimo: el latido, el azar, el Perfil (τ) y la acción ejecutada en el latido anterior."""
    accion = {"Accion": SimpleNamespace(carga={"origen": {"estrategia": origen}})} if origen is not None else {}
    onda = SimpleNamespace(ei=lambda canal: accion if canal == "Accion" else {})
    return SimpleNamespace(latido=latido, azar=azar, perfil=SimpleNamespace(latidos_por_episodio=TAU), onda=onda)


def sorteo_de_main(estado: Dict[Hashable, Tuple[int, bool]], c: SimpleNamespace, clave: Hashable, p: float) -> bool:
    """El ``_sorteo`` de main (``d528a08``, alimentarse.py:92-106), copiado como referencia."""
    if p >= 1.0:
        return True
    if p <= 0.0:
        return False
    previo = estado.get(clave)
    if previo is not None and c.latido - previo[0] <= 1:
        decision = previo[1]
    else:
        decision = c.azar.probabilidad(p)
    estado[clave] = (c.latido, decision)
    return decision


def test_el_no_se_vuelve_a_sortear_a_los_tau_latidos_y_no_antes():
    a = Alimentarse()
    azar = AzarFijo([False, False, True])
    decisiones = [a._sorteo(ctx(t, azar), "k", 0.5) for t in range(10, 10 + 2 * TAU + 3)]
    assert azar.extracciones == 3
    assert decisiones[:2 * TAU] == [False] * (2 * TAU)          # «no» en t0 y en t0 + τ
    assert decisiones[2 * TAU:] == [True, True, True]          # el tercer sorteo, en t0 + 2τ, «sí»
    assert a._encuentros["k"][2] == 10 + 2 * TAU                 # t_sorteo de la última extracción


def test_un_reencuentro_tras_un_hueco_sortea_como_en_main_sin_heredar_el_plazo():
    a = Alimentarse()
    azar = AzarFijo([False, False, False])
    for t in range(1, 5):                                        # 4 latidos con «no»
        a._sorteo(ctx(t, azar), "k", 0.5)
    assert azar.extracciones == 1
    a._sorteo(ctx(6, azar), "k", 0.5)                            # hueco de un latido: encuentro nuevo
    assert azar.extracciones == 2
    for t in range(7, 6 + TAU):                                  # el plazo cuenta desde el latido 6, no desde el 1
        a._sorteo(ctx(t, azar), "k", 0.5)
    assert azar.extracciones == 2
    a._sorteo(ctx(6 + TAU, azar), "k", 0.5)
    assert azar.extracciones == 3


def test_el_si_persiste_hasta_consumar_o_perder_la_cosa_de_vista():
    a = Alimentarse()
    azar = AzarFijo([True, False])
    assert all(a._sorteo(ctx(t, azar, origen="S1:alimentarse:hambre"), "k", 0.3) for t in range(1, 5 * TAU))
    assert azar.extracciones == 1                                # el «sí» no caduca
    assert not a._sorteo(ctx(5 * TAU + 2, azar), "k", 0.3)       # se dejó de ver: encuentro nuevo, se sortea
    assert azar.extracciones == 2


def test_si_el_tribunal_ejecuta_otra_estrategia_el_si_se_suelta_y_se_resortea_al_cumplir_su_plazo():
    a = Alimentarse()
    azar = AzarFijo([True, False])
    assert a._sorteo(ctx(1, azar), "k", 0.5)
    assert a._sorteo(ctx(2, azar, origen="S1:huir:seguridad"), "k", 0.5)      # soltado, pero dentro del plazo
    for t in range(3, 1 + TAU):
        assert a._sorteo(ctx(t, azar, origen="S1:alimentarse:hambre"), "k", 0.5)
    assert azar.extracciones == 1                                # no se vuelve a sortear en el latido siguiente
    assert not a._sorteo(ctx(1 + TAU, azar, origen="S1:alimentarse:hambre"), "k", 0.5)
    assert azar.extracciones == 2                                # al cumplirse el plazo, sí
    # Un ESPERAR sin candidatos (origen vacío) no suelta nada.
    b = Alimentarse()
    azar = AzarFijo([True])
    for t in range(1, 3 * TAU):
        assert b._sorteo(ctx(t, azar, origen=""), "k", 0.5)
    assert azar.extracciones == 1


def test_el_si_soltado_tras_su_plazo_se_resortea_en_el_latido_siguiente():
    a = Alimentarse()
    azar = AzarFijo([True, False])
    for t in range(1, 2 * TAU):
        a._sorteo(ctx(t, azar, origen="S1:alimentarse:hambre"), "k", 0.5)
    assert azar.extracciones == 1
    assert not a._sorteo(ctx(2 * TAU, azar, origen="S3:perseguir_metas:hambre"), "k", 0.5)
    assert azar.extracciones == 2


def _consultas_con_huecos() -> List[Tuple[int, str, float]]:
    """Consultas de varias claves con huecos, encuentros cortos y largos, varias por latido y p fuera de (0, 1)."""
    consultas = []
    for t in range(1, 120):
        if t % 17 not in (0, 1):
            consultas.append((t, "habito", 0.4))
            consultas.append((t, "habito", 0.4))                 # otra consulta en el mismo latido
        if t % 5 != 0:
            consultas.append((t, "probar", 0.3 if t < 60 else 1.0))
        if 30 < t < 40 or t % 9 == 0:
            consultas.append((t, "olvidado", 0.0 if t == 36 else 0.2))
    return consultas


def test_con_el_interruptor_apagado_el_sorteo_es_el_de_main():
    Alimentarse.TASA_POR_LATIDO = False
    a, estado = Alimentarse(), {}
    azar_a, azar_m = AzarContado(7), AzarContado(7)
    rama = [a._sorteo(ctx(t, azar_a, origen="S1:huir:seguridad"), k, p) for t, k, p in _consultas_con_huecos()]
    main = [sorteo_de_main(estado, ctx(t, azar_m), k, p) for t, k, p in _consultas_con_huecos()]
    assert rama == main
    assert azar_a.extracciones == azar_m.extracciones


def test_en_los_encuentros_de_tau_latidos_o_menos_es_identico_a_main():
    """DISENO.md, 2.5: con encuentros de D ≤ τ, encendido y main dan las mismas decisiones y extracciones, aunque el
    Tribunal ejecute otra estrategia dentro del encuentro."""
    consultas = []
    t = 1
    for d in [1, 2, 3, 4, 5, 6, 6, 3, 1, 6, 2, 4] * 3:          # encuentros de D ≤ τ separados por un hueco
        consultas += [(t + i, "k", 0.5) for i in range(d)]
        t += d + 2
    Alimentarse.TASA_POR_LATIDO = True
    a, estado = Alimentarse(), {}
    azar_a, azar_m = AzarContado(11), AzarContado(11)
    rama = [a._sorteo(ctx(t, azar_a, origen="S1:huir:seguridad" if t % 3 else "S1:alimentarse:hambre"), k, p)
            for t, k, p in consultas]
    main = [sorteo_de_main(estado, ctx(t, azar_m), k, p) for t, k, p in consultas]
    assert rama == main
    assert azar_a.extracciones == azar_m.extracciones


def test_una_sola_extraccion_por_clave_y_latido():
    a = Alimentarse()
    azar = AzarFijo([False, True])
    for t in range(1, TAU + 2):
        for _ in range(4):                                       # elegible, paso y actuar consultan varias veces
            a._sorteo(ctx(t, azar), "k", 0.5)
    assert azar.extracciones == 2                                # t = 1 y t = 1 + τ, una vez cada uno
    assert a._encuentros["k"][1] is True and a._encuentros["k"][2] == TAU + 1


def test_encendido_por_defecto_y_con_p_extremo_sin_extraccion():
    assert Alimentarse.TASA_POR_LATIDO is True
    a = Alimentarse()
    azar = AzarFijo([])
    assert a._sorteo(ctx(1, azar), "k", 1.0) and not a._sorteo(ctx(2, azar), "k", 0.0)
    assert azar.extracciones == 0 and "k" not in a.__dict__.get("_encuentros", {})
