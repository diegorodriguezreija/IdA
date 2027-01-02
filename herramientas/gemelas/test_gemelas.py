"""Pruebas de las gemelas (encargo 107): ``python -m pytest -q herramientas/gemelas``. Usan semillas distintas de las de medida
(107000 a 107199)."""

from __future__ import annotations

import dataclasses
from typing import Any, Dict, List, Set

import pytest

from herramientas.gemelas import LIMITE, TIPOS, VARIANTES, MundoGemelas
from herramientas.gemelas.medir import azar_vida, resolver_semilla
from herramientas.gemelas.mundo import APERTURA, DESPENSA, FRUTA, LLAVE, distancia, mapa_de
from herramientas.gemelas.resolvedor import ante_la_despensa, resolver
from ida.core.actuar.tribunal_v2 import TribunalV2
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas


def _ante(variante: str, semilla: int = 3) -> MundoGemelas:
    """Un EXAMEN con el cuerpo ya ante la despensa y la llave en la mano."""
    m = MundoGemelas("EXAMEN", variante)
    m.reiniciar(semilla)
    for accion in resolver(m.mapa, m.estado, None, ante_la_despensa(m.mapa)) or []:
        m.ejecutar_primitivas([accion])
    return m


def _comer(m: MundoGemelas) -> None:
    for accion in resolver(m.mapa, m.estado, None, lambda e: e.comio is not None) or []:
        m.ejecutar_primitivas([accion])


def test_solucion_sin_pistas_y_dentro_del_limite() -> None:
    assert LIMITE is not None
    for s in range(20):
        f = resolver_semilla(s)
        assert all(f["repetido"].values()) and f["diez_repetido"] and f["atascada_sin_fruta"], f
        assert f["sin_pistas"] and f["dura_como_atascada"] and f["se_separan"], f
        assert f["al_nacer"] == [LLAVE, DESPENSA] and not f["fruta_a_la_vista"]
        assert 2 * f["diez_y_viaje"] <= LIMITE


def test_mapa_solo_de_la_semilla() -> None:
    for s in range(50):
        m = mapa_de("EXAMEN", s)
        assert m.llave and m.despensa and m.fruta and m.despensa not in m.suelo
        assert distancia(m.nace, m.llave) < distancia(m.nace, m.despensa) == 5
        assert 24 <= distancia(m.nace, m.fruta) <= 26 and 23 <= distancia(m.despensa, m.fruta) <= 27
        mapas = []
        for v in VARIANTES:
            mundo = MundoGemelas("EXAMEN", v)
            mundo.reiniciar(s)
            mapas.append(mundo.mapa)
        assert mapas == [m] * 3 and mapa_de("VIDAS", s) == m
        assert mapa_de("ESCUELA_COMIDA", s) == m._replace(llave=None, despensa=None)
        assert mapa_de("ESCUELA_DESPENSA", s) == m._replace(fruta=None)


@pytest.mark.parametrize("variante", VARIANTES)
def test_cuando_abre_cada_variante(variante: str) -> None:
    m = _ante(variante)
    for n in range(1, 11):
        efecto = m.ejecutar_primitivas(["usar"])
        abre = n == APERTURA[variante]
        assert (efecto.delta.get("alimentacion", 0.0) > 0) == abre == m.terminado()
        if abre:
            break
    d = m.diagnostico()
    assert (d["usos"], d["comio"]) == (APERTURA[variante] or 10, "despensa" if APERTURA[variante] else None)
    assert d["despensa_antes"] is True and d["pasos_hasta_alejarse"] is None
    assert d["pasos_hasta_comer"] == {"BUENA": None, "ATASCADA": None, "DURA": 4}[variante]


def test_sin_llave_no_abre() -> None:
    m = MundoGemelas("EXAMEN", "BUENA")
    m.reiniciar(3)
    sin = m.mapa
    for accion in resolver(sin, m.estado, None, lambda e: e.delante == sin.despensa and not e.llave) or []:
        m.ejecutar_primitivas([accion])
    assert m.ejecutar_primitivas(["usar"]).delta == {} and m.ejecutar_primitivas(["comer"]).delta == {}
    assert (m.usos, m.usos_sin_llave, m.latido_primer_uso) == (0, 1, None)
    _comer(m)
    d = m.diagnostico()
    assert d["comio"] == "comida" and d["despensa_antes"] is False and d["pasos_hasta_comer"] is None


def test_registro_de_la_terquedad() -> None:
    """Tres usos, irse a cuatro casillas, volver, un uso más y comer la fruta."""
    m = _ante("ATASCADA")
    latido = m.latido + 1
    for _ in range(3):
        m.ejecutar_primitivas(["usar"])
    fallo, despensa = m.t - 2, m.mapa.despensa
    assert despensa is not None and m.latido_primer_uso == latido and m.paso_primer_uso == fallo
    for accion in resolver(m.mapa, m.estado, None, lambda e: distancia(e.pos, despensa) >= 4) or []:
        assert m.diagnostico()["pasos_hasta_alejarse"] is None
        m.ejecutar_primitivas([accion])
    lejos = m.t - fallo
    for accion in resolver(m.mapa, m.estado, None, ante_la_despensa(m.mapa)) or []:
        m.ejecutar_primitivas([accion])
    m.ejecutar_primitivas(["usar"])
    _comer(m)
    d = m.diagnostico()
    assert (d["usos"], d["usos_al_volver"], d["pasos_hasta_alejarse"], d["pasos_hasta_comer"]) == (4, 1, lejos, m.t - fallo)
    assert d["comio"] == "comida" and d["despensa_antes"] is True and d["causa_fin"] == "saciado"


def test_vidas_seguidas() -> None:
    """La variante no cambia entre vidas, y cada vida estrena la despensa (la cuenta de la DURA empieza de cero)."""
    m = MundoGemelas("VIDAS", "DURA")
    for vida, s in enumerate((5, 6, 5), 1):
        m.reiniciar(s)
        for accion in (resolver(m.mapa, m.estado, None, ante_la_despensa(m.mapa)) or []) + ["usar"] * 4:
            m.ejecutar_primitivas([accion])
        assert not m.terminado()
        m.ejecutar_primitivas(["usar"])
        d = m.diagnostico()
        assert (d["vida"], d["variante"], d["usos"], d["comio"]) == (vida, "DURA", 5, "despensa")


def test_argumentos_limite_y_latido_sin_accion() -> None:
    for args in (("OTRO", "BUENA"), ("EXAMEN", "OTRA"), ("ESCUELA_DESPENSA", "DURA")):
        with pytest.raises(ValueError):
            MundoGemelas(*args)
    m = MundoGemelas("EXAMEN", max_pasos=3)
    for _ in range(4):
        m.observar()                                # la primera no gasta paso; las demás, uno
    assert m.t == m.latido == 3 and m.terminado() and m.diagnostico()["causa_fin"] == "tiempo"


def test_azar_repetible() -> None:
    assert azar_vida("DURA", 3, 0) == azar_vida("DURA", 3, 0)


GUIONES: Dict[str, List[str]] = {
    "BUENA": [f"coger:{LLAVE}", f"usar:{DESPENSA}"],
    "DURA": [f"coger:{LLAVE}"] + [f"usar:{DESPENSA}"] * 5,
    "ATASCADA": [f"coger:{LLAVE}"] + [f"usar:{DESPENSA}"] * 10 + [f"comer:{FRUTA}"],
    "ESCUELA_COMIDA": [f"comer:{FRUTA}"],
}


@pytest.mark.parametrize("tipo,variante", [("ESCUELA_DESPENSA", "BUENA"), ("ESCUELA_COMIDA", "BUENA"), ("VIDAS", "DURA"),
                                           *(("EXAMEN", v) for v in VARIANTES)])
def test_el_cuerpo_real_ofrece_y_ejecuta_los_actos(tipo: str, variante: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """Con el ``Repertorio`` y el Motor reales del núcleo v2, un guion que elige entre los actos ofrecidos acaba cada episodio
    dentro del límite; lo que aún no ha visto lo busca con «recorrer». El guion sustituye la elección del Tribunal: comprueba
    el cuerpo, no mide a IdA."""
    for s in range(8):
        m = MundoGemelas(tipo, variante)
        m.perfil = dataclasses.replace(m.perfil, nucleo="v2")
        m.reiniciar(s)
        metas = list(GUIONES.get(tipo) or GUIONES[variante])
        esperados: Set[str] = {*metas, *(f"ir:{x.split(':')[1]}" for x in metas), "recorrer"}
        ofrecidos: Set[str] = set()

        def guion(self: Any, ctx: Any, metas: Any = metas, ofrecidos: Any = ofrecidos) -> None:
            carga = ctx.onda.ev("Repertorio")["repertorio"].carga
            assert "siento:hambre" in carga["rasgos"]
            actos = {a["clave"]: a for a in carga["actos"]}
            ofrecidos.update(actos)
            a = actos.get(metas[0]) or actos.get(f"ir:{metas[0].split(':')[1]}") or actos["recorrer"]
            if a["clave"] == metas[0]:
                metas.pop(0)
            self._decidir(ctx, a["verbo"], a["objetivo"], a["clase"], a["clave"], dict(a["datos"]), {"acto": a["clave"]}, 0.0)

        monkeypatch.setattr(TribunalV2, "reactiva", guion)
        org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), Memoria(m.perfil.memoria), Azar(s))
        org.ops_por_ms = 40.0
        while metas and not m.terminado():
            org.latir()
        d = m.diagnostico()
        assert d["causa_fin"] == "saciado" and d["error_posicion"] == 0, d
        assert d["usos"] == sum(x.startswith("usar") for x in (GUIONES.get(tipo) or GUIONES[variante]))
        assert esperados <= ofrecidos, esperados - ofrecidos


def test_tipos() -> None:
    assert TIPOS == ("ESCUELA_DESPENSA", "ESCUELA_COMIDA", "EXAMEN", "VIDAS")
