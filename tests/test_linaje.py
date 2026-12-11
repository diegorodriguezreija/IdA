"""Tests del paso del linaje (``docs/historico/PASO_LINAJE.md``):
- L3: la clase sobre la que se actúa (``sobre_que``), NUTRITIVO con cualquier verbo cuando baja la necesidad que sacia, y
  la última acción de una vida que termina con el mundo se aprende;
- L1: el daño sin causa se atribuye por contigüidad a la cosa sobre la que se actuó (con bloqueo por Amenaza,
  interocepción e inhibición latente), y el trauma lo deja demostrado aunque el manual diga lo contrario;
- L2: lo no demostrado pasa al linaje como previo, pesa menos que lo vivido, se atenúa si no se confirma hasta
  desaparecer, y permite refutar en el linaje un hecho falso del manual.
"""

from types import SimpleNamespace
from typing import Any, Dict

import pytest

from ida.core.actuar.actuador import sobre_que
from ida.core.latido import Organismo
from ida.cuerpos.cuadricula import Cuadricula
from ida.nucleo.memoria import Memoria
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo


def _poner(onda: Onda, pid: str, tipo: str, carga: Dict[str, Any]) -> None:
    onda.percibir(tipo, Pieza(id=pid, tipo=tipo, carga=carga))


def _ctx_casillas() -> Any:
    """Yo en (0, 0); lava en (1, 0) con su lugar; un lugar vacío en (0, 1); una llave en (0, −1); el lugar de (0, 0)."""
    onda = Onda(1, 50, 100.0)
    _poner(onda, "yo", "Propiocepcion", {"ubicacion": "celda_0_0"})
    _poner(onda, "lava_1_0", "Exterocepcion", {"clase": "lava", "rasgos": {"proximidad": 1.0}, "datos": {"pos": (1, 0)}})
    _poner(onda, "celda_1_0", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (1, 0)}})
    _poner(onda, "celda_0_1", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0, "proximidad": 1.0}, "datos": {"pos": (0, 1)}})
    _poner(onda, "llave_0_-1", "Exterocepcion", {"clase": "llave", "rasgos": {"proximidad": 1.0}, "datos": {"pos": (0, -1)}})
    _poner(onda, "celda_0_0", "Exterocepcion", {"clase": "suelo", "rasgos": {"lugar": 1.0}, "datos": {"pos": (0, 0)}})
    return SimpleNamespace(onda=onda, espacio=Cuadricula(), ubicacion=lambda: "celda_0_0")


def test_sobre_que_da_la_cosa_de_la_casilla_de_destino() -> None:
    ctx = _ctx_casillas()
    assert sobre_que(ctx, "celda_1_0") == "lava"        # entrar en la casilla de la lava: se actúa sobre la lava
    assert sobre_que(ctx, "celda_0_1") is None          # un lugar sin nada encima no es una cosa
    assert sobre_que(ctx, "llave_0_-1") == "llave"      # el objeto de la acción
    assert sobre_que(ctx, "celda_0_0") is None          # nunca la casilla donde ya se estaba
    assert sobre_que(ctx, "nada") is None


def test_nutritivo_se_confirma_con_cualquier_verbo_si_baja_la_necesidad() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    p = mem.proposicion("meta", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones == 1 and p.confianza == pytest.approx(0.405)
    assert mem.proposicion("suelo", Relacion.NUTRITIVO) is None


def test_sin_bajada_de_la_necesidad_o_sin_cosa_no_se_confirma() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": -1.0}, None, None, True, 1, sacia=False, sobre="meta")
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 2, sacia=True, sobre=None)
    assert mem.proposicion("meta", Relacion.NUTRITIVO) is None and mem.proposicion("suelo", Relacion.NUTRITIVO) is None


def test_comer_sigue_como_antes() -> None:
    a, b = Memoria(), Memoria()
    a.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, 1)
    b.aprender(Verbo.COMER, "baya", {"alimentacion": 20.0}, None, None, True, 1, sacia=True, sobre="baya")
    assert a.proposicion("baya", Relacion.NUTRITIVO) == b.proposicion("baya", Relacion.NUTRITIVO)
    assert b.saber[("baya", Relacion.NUTRITIVO)].confirmaciones == 1


def test_la_ultima_accion_de_una_vida_que_llega_a_la_meta_se_aprende() -> None:
    """L3: la vida termina con el mundo (``terminado()``) y su última acción, la que llega a la meta, se aprende."""
    pytest.importorskip("minigrid")
    from ida.core.latido import Organismo
    from ida.mundos.minigrid import MundoMiniGrid
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.sistemas import crear_sistemas

    m = MundoMiniGrid(entorno="MiniGrid-Empty-5x5-v0")
    m.reiniciar(31)
    memoria = Memoria(m.perfil.memoria)
    memoria.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid"), memoria, Azar(31), con_experiencia=True)
    org.ops_por_ms = 40.0
    org.vivir(200)
    assert m.diagnostico()["causa_fin"] == "meta"
    p = memoria.proposicion("meta", Relacion.NUTRITIVO)
    assert p is not None and p.confirmaciones >= 1
    m.cerrar()


# --- L1 ---------------------------------------------------------------------------------------------------------------

def _contiguidad(c: Dict[str, Any], notas: Dict[str, Any], memoria: Memoria, agotada: str = "desgaste") -> Any:
    yo = SimpleNamespace(memoria=memoria, _necesidad_agotada=lambda onda: agotada)
    return Organismo._contiguidad(yo, c, SimpleNamespace(notas=notas), "sospecha")   # type: ignore[arg-type]


def test_el_dano_sin_causa_se_atribuye_a_la_cosa_sobre_la_que_se_actuo() -> None:
    c = {"verbo": Verbo.MOVER, "clase": "suelo", "delta": {"vitalidad": -100.0}, "sobre": "lava"}
    assert _contiguidad(c, {}, Memoria()) == "lava"
    assert _contiguidad({**c, "delta": {"vitalidad": 0.0}}, {}, Memoria()) is None       # sin daño
    assert _contiguidad({**c, "sobre": None}, {}, Memoria()) is None                     # un lugar sin cosa, o donde ya estaba


def test_la_contiguidad_cede_ante_amenaza_la_interocepcion_y_lo_familiar() -> None:
    c = {"verbo": Verbo.COGER, "clase": "arbol", "delta": {"vitalidad": -2.0}, "sobre": "arbol"}
    assert _contiguidad(c, {"sospecha": {"zombi": 1.0}}, Memoria()) is None              # Amenaza lo explica: bloqueo
    assert _contiguidad(c, {}, Memoria(), agotada="hambre") is None                      # una necesidad agotada lo explica
    mem = Memoria()
    mem.aprender(Verbo.COGER, "arbol", {}, None, None, True, 1)                          # ya se cogió sin daño
    assert _contiguidad(c, {}, mem) is None                                              # inhibición latente
    assert _contiguidad(c, {}, Memoria()) == "arbol"


def test_el_trauma_de_la_contiguidad_demuestra_la_causa_y_no_culpa_al_suelo() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    assert mem.demostrada("lava", Relacion.PELIGROSO, 100)
    assert mem.recordar(Verbo.MOVER, "suelo") == (0.0, 1)                                 # el daño no va al suelo


def test_el_trauma_queda_demostrado_aunque_el_manual_lo_niegue() -> None:
    mem = Memoria()
    mem.aplicar_manual({"hechos": [{"tipo": "proposicion", "sujeto": "lava", "relacion": "PELIGROSO", "veredicto": "niega"}]})
    assert mem.saber[("lava", Relacion.PELIGROSO)].confianza == pytest.approx(0.25)
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    p = mem.saber[("lava", Relacion.PELIGROSO)]
    assert p.estado(100) == EstadoSaber.DEMOSTRADA and p.confianza >= 0.7
    sin = Memoria()
    sin.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    assert sin.saber[("lava", Relacion.PELIGROSO)].confianza == pytest.approx(0.7)      # sin manual, como antes


# --- L2 ---------------------------------------------------------------------------------------------------------------

NIEGA_LAVA = {"hechos": [{"tipo": "proposicion", "sujeto": "lava", "relacion": "PELIGROSO", "veredicto": "niega"}]}


def _previo(legado: Dict[str, Any], sujeto: str, relacion: str) -> Any:
    return next((d for d in legado.get("previos", []) if d["sujeto"] == sujeto and d["relacion"] == relacion), None)


def test_lo_no_demostrado_pasa_como_previo_con_menos_peso() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    legado = mem.legado(100)
    assert legado["proposiciones"] == []
    d = _previo(legado, "meta", "NUTRITIVO")
    assert d == {"sujeto": "meta", "relacion": "NUTRITIVO", "confianza": 0.405, "peso": Memoria.PESO_HERENCIA}
    hija = Memoria()
    hija.heredar(legado)
    p = hija.saber[("meta", Relacion.NUTRITIVO)]
    assert p.c_her == pytest.approx(0.405) and p.w_her == pytest.approx(0.5)
    assert p.confianza == pytest.approx((1 * 0.3 + 0.5 * 0.405) / 1.5)          # el previo, una fuente más
    assert p.estado(100) == EstadoSaber.HIPOTESIS


def _generaciones(legado: Dict[str, Any], n: int, tocar: bool) -> list:
    pesos = []
    for _ in range(n):
        hija = Memoria()
        hija.heredar(legado)
        if tocar:                                                                # la toca sin que baje la necesidad
            hija.aprender(Verbo.MOVER, "suelo", {"alimentacion": -1.0}, None, None, True, 1, sobre="meta")
        legado = hija.legado(100)
        d = _previo(legado, "meta", "NUTRITIVO")
        pesos.append(d["peso"] if d else None)
    return pesos


def test_el_previo_tocado_sin_confirmacion_se_atenua_hasta_desaparecer() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    assert _generaciones(mem.legado(100), 3, tocar=True) == [0.25, None, None]   # 0,5 → 0,25 → 0,125: desaparece


def test_sin_exposicion_el_previo_no_se_extingue() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    assert _generaciones(mem.legado(100), 3, tocar=False) == [0.5, 0.5, 0.5]


def test_lo_que_solo_dice_el_manual_no_pasa() -> None:
    mem = Memoria()
    mem.aplicar_manual(NIEGA_LAVA)
    assert "previos" not in mem.legado(100)


def test_lo_demostrado_se_hereda_como_antes() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    legado = mem.legado(100)
    assert legado["proposiciones"] == [{"sujeto": "lava", "relacion": "PELIGROSO", "confianza": 0.7, "peso": 1.5}]
    assert "previos" not in legado
    hija = Memoria()
    hija.heredar(legado)
    p = hija.saber[("lava", Relacion.PELIGROSO)]
    assert p.confianza == pytest.approx(0.56) and p.confirmaciones == 2 and p.w_her == 0.0   # como antes
    nieta_legado = hija.legado(100)              # la evitó sin tocarla: pasa como previo, con su peso de linaje
    d = _previo(nieta_legado, "lava", "PELIGROSO")
    assert d is not None and d["confianza"] == pytest.approx(0.7) and d["peso"] == pytest.approx(1.5)
    nieta = Memoria()
    nieta.heredar(nieta_legado)
    assert nieta.peligrosa("lava")                                               # (0,3 + 1,5 · 0,7) / 2,5 = 0,54


@pytest.mark.parametrize("sin_acumular", [True, False])
def test_el_linaje_refuta_un_hecho_falso_del_manual(monkeypatch, sin_acumular: bool) -> None:
    """El manual niega que la lava sea peligrosa; cada generación muere en ella. El linaje lo lleva en el legado.
    Paso 3 (R4, ``Proposicion.PREVIO_SIN_ACUMULAR``): el peso es el que muestra cada vida (1,5), no la suma de las tres;
    con la ablación ``sin_previo`` (apagado, la conducta de main) se suma y crece."""
    from ida.nucleo.memoria.proposiciones import Proposicion
    monkeypatch.setattr(Proposicion, "PREVIO_SIN_ACUMULAR", sin_acumular)
    legado: Dict[str, Any] = {}
    for _ in range(3):
        mem = Memoria()
        mem.aplicar_manual(NIEGA_LAVA)
        if legado:
            mem.heredar(legado)
        mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
        legado = mem.legado(100)
    d = next(d for d in legado["proposiciones"] if d["sujeto"] == "lava")
    assert d["relacion"] == "PELIGROSO" and d["confianza"] == pytest.approx(0.7, abs=1e-3)
    assert d["peso"] == pytest.approx(1.5) if sin_acumular else d["peso"] > 1.5


@pytest.mark.parametrize("sin_acumular, esperado", [(True, [0.5, 0.5, 0.5]), (False, [1.0, 1.5, 2.0])])
def test_r4_el_previo_confirmado_en_cada_generacion_no_crece(monkeypatch, sin_acumular: bool, esperado: list) -> None:
    """Paso 3 (R4): un previo que cada generación confirma una vez (sin llegar a demostrarlo) pasa con el peso de una
    vida; en main (``PREVIO_SIN_ACUMULAR`` apagado) el peso se suma y crece sin límite (el defecto de PASO_L2B, 1)."""
    from ida.nucleo.memoria.proposiciones import Proposicion
    monkeypatch.setattr(Proposicion, "PREVIO_SIN_ACUMULAR", sin_acumular)
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    legado = mem.legado(100)
    pesos = []
    for _ in range(3):
        hija = Memoria()
        hija.heredar(legado)
        hija.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
        legado = hija.legado(100)
        d = _previo(legado, "meta", "NUTRITIVO")
        pesos.append(d["peso"] if d else None)
    assert pesos == pytest.approx(esperado)


def test_sin_previo_la_confianza_no_cambia() -> None:
    from ida.nucleo.memoria.proposiciones import Proposicion
    p = Proposicion("x", Relacion.UTIL)
    p.aplicar_autoridad("afirma", 0.8, 1.0, 0)
    assert p.confianza == (1 * 0.3 + 1.0 * 0.8) / 2
