"""Tests de F1-10 (paso 4 de la fase 1): lo peligroso, heredado o vivido, ni decae ni se vuelve a probar.

- En el legado, lo PELIGROSO que una generación toca sin confirmarlo no se atenúa (``Proposicion.preparada``); lo demás
  sigue la regla de L2 (se atenúa).
- La curiosidad (``requisito.a_la_vista`` y ``requisito.temida``) no propone probar lo que la memoria cree peligroso.
- Con ``Proposicion.MIEDO_PREPARADO`` apagado (ablación), la conducta de antes.
"""

from types import SimpleNamespace
from typing import Any, Dict

import pytest

from ida.nucleo.memoria import Memoria
from ida.nucleo.memoria.proposiciones import Proposicion
from ida.nucleo.onda import Onda
from ida.nucleo.pieza import Pieza
from ida.nucleo.vocabulario import Relacion, Verbo
from ida.s3.interpretar.requisito import a_la_vista, temida


def _legado_lava() -> Dict[str, Any]:
    """Una generación que muere en la lava (trauma: queda demostrada) y una hija que la evita: «lava PELIGROSO» llega a la
    nieta como previo demostrado, con peso 1,5."""
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"vitalidad": -100.0}, "lava", None, True, 1, mortal=True, sobre="lava")
    hija = Memoria()
    hija.heredar(mem.legado(100))
    return hija.legado(100)


def _peso_tras_tocar(legado: Dict[str, Any]) -> float:
    nieta = Memoria()
    nieta.heredar(legado)
    nieta.aprender(Verbo.COGER, "lava", {}, None, None, False, 5, sobre="lava", juicio="sin_efecto")   # la toca, sin daño
    assert "lava" in nieta.tocadas
    d = next(d for d in nieta.legado(100).get("previos", []) if d["sujeto"] == "lava")
    return float(d["peso"])


@pytest.mark.parametrize("preparado, peso", [(True, 1.5), (False, 0.75)])
def test_lo_peligroso_tocado_sin_confirmar_no_se_atenua(monkeypatch, preparado: bool, peso: float) -> None:
    monkeypatch.setattr(Proposicion, "MIEDO_PREPARADO", preparado)
    assert _peso_tras_tocar(_legado_lava()) == pytest.approx(peso)


def test_lo_que_no_es_peligro_se_sigue_atenuando() -> None:
    mem = Memoria()
    mem.aprender(Verbo.MOVER, "suelo", {"alimentacion": 60.0}, None, None, True, 1, sacia=True, sobre="meta")
    hija = Memoria()
    hija.heredar(mem.legado(100))
    hija.aprender(Verbo.MOVER, "suelo", {"alimentacion": -1.0}, None, None, True, 1, sobre="meta")
    d = next(d for d in hija.legado(100)["previos"] if d["sujeto"] == "meta")
    assert d["peso"] == pytest.approx(0.25)                 # 0,5 × 0,5: como en L2


def test_lo_peligroso_refutado_si_cuenta() -> None:
    """El miedo no se desvanece solo, pero la propia experiencia lo puede refutar (R2): la confianza que pasa baja."""
    p = Proposicion("x", Relacion.PELIGROSO, confianza=0.7)
    p.confirmaciones = 3
    c0, w0 = p.evidencia_linaje(0.5, True)
    p.refutaciones = 4
    p.c_exp = 0.2
    c1, _ = p.evidencia_linaje(0.5, True)
    assert c1 < c0 and w0 == pytest.approx(1.5)


def _ctx(memoria: Memoria) -> Any:
    onda = Onda(1, 50, 100.0)
    onda.percibir("Propiocepcion", Pieza(id="yo", tipo="Propiocepcion",
                                         carga={"ubicacion": "celda_0_0",
                                                "cuerpo": {"delante": {"id": "lava_1_0", "clase": "lava"}}}))
    for pid, clase in (("lava_1_0", "lava"), ("llave_0_1", "llave")):
        onda.percibir("Exterocepcion", Pieza(id=pid, tipo="Exterocepcion",
                                             carga={"clase": clase, "rasgos": {"proximidad": 1.0}}))
    return SimpleNamespace(onda=onda, memoria=memoria, cuerpo=None, verbos=[Verbo.COGER, Verbo.USAR])


@pytest.mark.parametrize("preparado", [True, False])
def test_la_curiosidad_no_prueba_lo_que_teme(monkeypatch, preparado: bool) -> None:
    monkeypatch.setattr(Proposicion, "MIEDO_PREPARADO", preparado)
    mem = Memoria()
    mem.heredar(_legado_lava())
    assert mem.peligrosa("lava")
    ctx = _ctx(mem)
    clases = {c for _, c in a_la_vista(ctx)}
    assert temida(ctx, "lava") is preparado and not temida(ctx, "llave")
    assert ("lava" in clases) is not preparado and "llave" in clases
