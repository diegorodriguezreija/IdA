"""Contrato 2 del ajedrez: solo el mate mata y ganar sacia la necesidad del tiempo (D19)."""
import pytest

pytest.importorskip("chess")
import chess  # noqa: E402

from ida.mundos.ajedrez import MundoAjedrez  # noqa: E402
from ida.nucleo.vocabulario import Verbo  # noqa: E402


def mundo(fen, contrato):
    m = MundoAjedrez(dificultad=1, contrato=contrato)
    m.reiniciar(1)
    m.tablero = chess.Board(fen)
    return m


def test_perder_la_dama_no_mata():
    fen = "4k3/8/8/3r4/8/8/P2Q4/K7 w - - 0 1"   # con poco material, la dama se pone a tiro de la torre
    for contrato, mata in ((1, True), (2, False)):
        m = mundo(fen, contrato)
        antes = m.observar().vitales["vitalidad"]
        ef = m.ejecutar(Verbo.MOVER, "d2d4", {})
        assert not ef.muerte and "vitalidad" in ef.delta
        assert (antes + ef.delta["vitalidad"] <= 0) is mata


def test_ganar_sacia_el_tiempo_aunque_vaya_ganando():
    fen = "6k1/5ppp/8/8/8/8/5PPP/K2RQQ2 w - - 0 1"
    m = mundo(fen, 2)
    v = m.observar().vitales
    assert v["alimentacion"] == 100.0 and v["tiempo"] == 50.0
    ef = m.ejecutar(Verbo.MOVER, "d1d8", {})
    assert m.resultado == "VICTORIA" and v["tiempo"] + ef.delta["tiempo"] == pytest.approx(100.0)
    assert m.observar().vitales["tiempo"] == 100.0


def test_contrato_1_no_cambia():
    m = MundoAjedrez()
    assert m.perfil == MundoAjedrez.perfil and "tiempo" not in m.observar().vitales


def test_el_tope_de_jugadas_acaba_la_partida_cuando_se_agota_el_tiempo():
    m = mundo(chess.STARTING_FEN, 2)
    m.jugadas = MundoAjedrez.MAX_JUGADAS - 1
    assert m.observar().vitales["tiempo"] > 0.0 and not m.terminado()
    ef = m.ejecutar(Verbo.MOVER, "e2e4", {})
    assert not ef.muerte and m.resultado == "TABLAS" and m.terminado()
    assert m.observar().vitales["tiempo"] == 0.0 and ef.delta["tiempo"] < 0.0
    viejo = mundo(chess.STARTING_FEN, 1)   # contrato 1: sin tope
    viejo.jugadas = MundoAjedrez.MAX_JUGADAS - 1
    viejo.ejecutar(Verbo.MOVER, "e2e4", {})
    assert viejo.resultado == "" and not viejo.terminado()


def _jugadas_v2(volteados: bool, latidos: int = 12):
    """Las jugadas de una vida corta de la v2 en el contrato 2; con ``volteados``, ``nutritivo`` y ``peligro`` invertidos."""
    import dataclasses

    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    m = MundoAjedrez(dificultad=1, contrato=2)
    if volteados:
        observar = m.observar

        def observar_volteado():
            obs = observar()
            for e in obs.entidades:
                e.rasgos.update({k: 1.0 - v for k, v in e.rasgos.items() if k in ("nutritivo", "peligro")})
            return obs
        m.observar = observar_volteado   # type: ignore[method-assign]
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
    m.reiniciar(1)
    org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), Memoria(m.perfil.memoria), Azar(1))
    org.ops_por_ms = 40.0
    for _ in range(latidos):
        org.latir()
        if not org.soma.esta_vivo or m.terminado():
            break
    return [j.uci() for j in m.tablero.move_stack]


def test_la_v2_no_lee_nutritivo_ni_peligro():
    """El adaptador sigue declarando ``nutritivo`` y ``peligro`` (``Perfil.rasgos_declarados``), pero la v2 no los lee:
    invertidos, juega lo mismo jugada a jugada."""
    assert set(MundoAjedrez.perfil.rasgos_declarados) == {"nutritivo", "peligro"}
    normal = _jugadas_v2(False)
    assert len(normal) >= 4 and normal == _jugadas_v2(True)
