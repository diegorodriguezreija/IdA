"""Pruebas de las dos cajas (encargo 105): ``python -m pytest -q herramientas/dos_cajas``. Usan semillas distintas de las de
medida (105000 a 105199)."""

from __future__ import annotations

import dataclasses
from typing import Any, List

import pytest

from herramientas.dos_cajas import LIMITES, TIPOS, MundoDosCajas, contenido_de, necesidad_de
from herramientas.dos_cajas.medir import azar_vida, resolver_semilla
from herramientas.dos_cajas.mundo import BOLA, CAJA_CERRADA, CAJAS, LLAVE, SACIA, Estado
from ida.core.actuar.tribunal_v2 import TribunalV2
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas

SEMILLAS = range(20)


def _en(tipo: str, cosas: Any, necesidad: Any = None, linaje: int = 0) -> MundoDosCajas:
    """Un mundo con el cuerpo en (2, 2) mirando al este y las cosas donde se diga."""
    m = MundoDosCajas(tipo, linaje, max_pasos=100)
    m.estado = Estado((2, 2), (1, 0), tuple(sorted(cosas.items())), necesidad)
    m.necesidad, m._nacimiento = necesidad, (2, 2)
    return m


def _deficits(m: MundoDosCajas) -> List[float]:
    return [round(n.deficit(m.observar().vitales or {}) or 0.0, 3) for n in m.perfil.necesidades]


@pytest.mark.parametrize("tipo", TIPOS)
def test_solucion_sin_pistas_y_dentro_del_limite(tipo: str) -> None:
    for s in SEMILLAS:
        f = resolver_semilla(tipo, s)
        assert f["repetido"] and f["sin_pistas"] and f.get("hace_falta_la_buena", True), f
        assert f["pasos"] <= LIMITES[tipo]


def test_sorteos_equilibrados_y_fijos() -> None:
    for k in range(50):
        assert contenido_de(2 * k) != contenido_de(2 * k + 1)
        assert {necesidad_de("EXAMEN", 2 * k), necesidad_de("EXAMEN", 2 * k + 1)} == {"hambre", "sed"}
    assert len({contenido_de(2 * k)[CAJAS[0]] for k in range(20)}) == 2     # la paridad del linaje no dice el contenido
    assert len({necesidad_de("EXAMEN", 2 * k) for k in range(20)}) == 2
    m = MundoDosCajas("EXAMEN", 7)
    contenidos = []
    for s in SEMILLAS:
        m.reiniciar(s)
        contenidos.append(dict(m.contenido))
    assert all(c == contenido_de(7) for c in contenidos)                     # por linaje, no por vida


def test_necesidades_de_cada_tipo() -> None:
    """Sin déficit en E1; en los demás, solo la que toca, y por encima del umbral con el que el cuerpo la siente."""
    for s in SEMILLAS:
        for tipo in TIPOS:
            m = MundoDosCajas(tipo, s)
            m.reiniciar(s)
            esperado = {None: [0.0, 0.0], "hambre": [0.501, 0.0], "sed": [0.0, 0.501]}[m.necesidad]
            assert _deficits(m) == esperado
            assert (m.necesidad is None) == (tipo == "E1")


def test_e1_abrir_deja_el_objeto_y_comerlo_no_hace_nada() -> None:
    m = _en("E1", {(3, 2): CAJAS[0], (2, 1): CAJAS[1]})
    m.ejecutar_primitivas(["usar"])
    assert dict(m.estado.cosas) == {(3, 2): m.contenido[CAJAS[0]], (2, 1): CAJAS[1]} and not m.terminado()
    antes = m.estado
    efecto = m.ejecutar_primitivas(["comer"])
    assert m.estado == antes and efecto.delta == {} and _deficits(m) == [0.0, 0.0]
    m.ejecutar_primitivas(["izquierda", "usar"])
    assert m.terminado() and m.diagnostico()["causa_fin"] == "abiertas" and m.diagnostico()["acierto"] is None


@pytest.mark.parametrize("necesidad", ["hambre", "sed"])
@pytest.mark.parametrize("caja", CAJAS)
def test_examen_una_caja_cierra_la_otra(necesidad: str, caja: str) -> None:
    otra = next(c for c in CAJAS if c != caja)
    m = _en("EXAMEN", {(3, 2): caja, (2, 1): otra}, necesidad)
    m.ejecutar_primitivas(["usar"])
    assert m.estado.en((2, 1)) == CAJA_CERRADA
    buena = SACIA[m.contenido[caja]] == necesidad
    efecto = m.ejecutar_primitivas(["comer"])
    assert m.terminado() == buena == (efecto.delta.get("alimentacion", 0.0) > 0)
    if not buena:
        m.ejecutar_primitivas(["izquierda", "usar"])                          # la cerrada no se abre
        assert m.estado.en((2, 1)) == CAJA_CERRADA
    d = m.diagnostico()
    assert (d["primera"], d["acierto"], d["saciado"], d["abiertas"]) == (caja, buena, buena, [caja])


def test_limite_y_latido_sin_accion() -> None:
    m = MundoDosCajas("E2a", max_pasos=3)
    for _ in range(4):
        m.observar()                                                          # la primera no gasta paso; las demás, uno
    assert m.t == 3 and m.terminado() and m.diagnostico()["causa_fin"] == "tiempo"


def test_azar_repetible() -> None:
    assert azar_vida(3, 0) == azar_vida(3, 0)


@pytest.mark.parametrize("tipo", TIPOS)
def test_el_cuerpo_real_ofrece_y_ejecuta_los_actos(tipo: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Con el ``Repertorio`` y el Motor reales del núcleo v2, un guion que elige entre los actos ofrecidos termina cada tipo.
    El guion sustituye la elección del Tribunal: comprueba el cuerpo, no mide a IdA."""
    for s in range(8):
        m = MundoDosCajas(tipo, s)
        m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
        m.reiniciar(s)
        if tipo in ("E1", "EXAMEN"):
            metas = [("usar", c) for c in CAJAS if tipo == "E1" or SACIA[m.contenido[c]] == m.necesidad]
        else:
            metas = []
        if tipo != "E1":
            metas.append(("comer", next(o for o in (LLAVE, BOLA) if SACIA[o] == m.necesidad)))
        siento: List[List[str]] = []

        def guion(self: Any, ctx: Any, metas: Any = metas, siento: Any = siento) -> None:
            carga = ctx.onda.ev("Repertorio")["repertorio"].carga
            siento.append([r for r in carga["rasgos"] if r.startswith("siento:")])
            actos = {a["clave"]: a for a in carga["actos"]}
            verbo, clase = metas[0]
            a = actos.get(f"{verbo}:{clase}") or actos[f"ir:{clase}"]
            if a["clave"].startswith(verbo):
                metas.pop(0)
            self._decidir(ctx, a["verbo"], a["objetivo"], a["clase"], a["clave"], dict(a["datos"]), {"acto": a["clave"]}, 0.0)

        monkeypatch.setattr(TribunalV2, "reactiva", guion)
        org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), Memoria(m.perfil.memoria), Azar(s))
        org.ops_por_ms = 40.0
        while metas:
            org.latir()
        d = m.diagnostico()
        assert d["causa_fin"] == ("abiertas" if tipo == "E1" else "saciado"), d
        assert d["error_posicion"] == 0 and d["acierto"] is (True if tipo == "EXAMEN" else None)
        assert all(r == ([f"siento:{m.necesidad}"] if m.necesidad else []) for r in siento)
