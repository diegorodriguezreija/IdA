"""Tests de la consolidación en calma de la memoria episódica (fase 2, paso 4; ``datos/evaluacion/fase2_paso4/DISENO.md``,
B.6 y «Decisiones»): qué se repasa, cuánto dura, cuándo, y una vida entera con piezas reales y su ablación."""

import random
from typing import Any, Dict, List, Tuple

import pytest
from test_memoria_episodica import BIEN, MAL, _e, _Vida, _vida

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.nucleo.memoria.episodios import DANINO, NULO, VALIOSO, Episodios
from ida.nucleo.vocabulario import Afecto


# --------------------------------------------------------------------------------------------- la sección
def test_repasa_lo_valioso_que_antes_caduca_y_dura_mas() -> None:
    s = Episodios()
    for e in (_e("n1", 0, NULO), _e("d1", 1, DANINO), _e("c1", 2), _e("c2", 10)):
        s.registrar(e)
    assert [e.id for e in s.repasables()] == ["c1", "c2"]
    assert [s.repasar().id for _ in range(3)] == ["c1", "c2", "c1"]     # type: ignore[union-attr]   # 152, 160 y 302
    assert s.repasos == {"c1": 2, "c2": 1}
    s.caducar(152)
    assert set(s.ultimo) == {"c1", "c2"}                      # sin repasos, n1 y d1 ya no están
    s.caducar(310)
    assert set(s.ultimo) == {"c1", "c2"}                      # c2: 10 + 150·2
    s.caducar(311)
    assert set(s.ultimo) == {"c1"} and s.repasos == {"c1": 2}
    s.caducar(453)
    assert len(s) == 0 and s.repasos == {} and s.repasar() is None


def test_un_suceso_nuevo_sustituye_al_repasado() -> None:
    s = Episodios()
    s.registrar(_e("c1", 0))
    for _ in range(5):
        s.repasar()
    s.registrar(_e("c1", 200))                                # empieza sin repasos, y el anterior deja de durar más
    assert s.repasos == {} and len(s) == 2
    s.caducar(201)
    assert [e.latido for e in s.sucesos] == [200]
    s.repasar()
    s.registrar(_e("c1", 210, NULO))                          # vacía: ya no se repasa ni atrae
    assert s.repasables() == [] and s.repasar() is None
    s.caducar(361)
    assert len(s) == 0                                        # y al caducar el nulo no vuelve el valioso


def test_la_cota_saca_el_que_antes_caduca_y_se_cuenta_la_ocupacion() -> None:
    s = Episodios(3)
    s.registrar(_e("c1", 0))
    s.repasar()
    for i in (2, 3, 4):
        s.registrar(_e(f"c{i}", i))
    assert set(s.ultimo) == {"c1", "c3", "c4"} and s.maximo == 3
    s.caducar(1000)
    assert len(s) == 0 and s.maximo == 3


def test_la_seccion_es_la_regla_escrita_aparte() -> None:
    """La regla del diseño, calculada aparte sobre la historia entera, en 100 historias al azar con calma y nulos."""
    for semilla in range(100):
        rng, s = random.Random(semilla), Episodios()
        mem: Dict[str, List[Any]] = {}                        # pieza -> [latido, repasos, valioso] de su último suceso
        for t in range(1, 900):
            s.caducar(t)
            mem = {i: x for i, x in mem.items() if t - x[0] <= 150 * (1 + x[1])}
            if rng.random() < 0.05:
                i, ok = f"c{rng.randrange(12)}", rng.random() < 0.7
                s.registrar(_e(i, t, VALIOSO if ok else NULO))
                mem[i] = [t, 0, ok]
            if rng.random() < 0.03:
                s.repasar()
                val = [x for x in mem.values() if x[2]]
                if val:
                    min(val, key=lambda x: (x[0] + 150 * (1 + x[1]), x[0]))[1] += 1
            assert {i: (e.latido, s.repasos.get(i, 0)) for i, e in s.ultimo.items()} == {i: (x[0], x[1]) for i, x in mem.items()}


# --------------------------------------------------------------------------------------------- el Componente
def test_repasa_solo_en_calma_y_despierto(monkeypatch: pytest.MonkeyPatch) -> None:
    v = _Vida()
    s = v.latido(1, "c1", BIEN)
    for a in Afecto:
        if a not in (Afecto.CALMA, Afecto.DORMIDO):
            v.latido(2, afecto=a)
    v.latido(3, dormido=True)
    assert s.repasos == {}
    v.latido(4, afecto=Afecto.CALMA)
    assert s.repasos == {"c1": 1}
    v.latido(5, "c2", BIEN, afecto=Afecto.CALMA)              # lo de este latido ya puede repasarse
    assert s.repasos == {"c1": 1, "c2": 1}
    v.latido(6, "c2", MAL, afecto=Afecto.CALMA)
    assert s.repasos == {"c1": 2}
    monkeypatch.setattr(MemoriaEpisodica, "CONSOLIDA", False)
    v.latido(7, afecto=Afecto.CALMA)
    assert s.repasos == {"c1": 2}


# --------------------------------------------------------------------------------------------- vidas con piezas reales
def test_en_una_vida_lo_repasado_llega_a_la_demora_larga(monkeypatch: pytest.MonkeyPatch) -> None:
    """Integración: solo se repasa con el afecto CALMA del latido anterior, un repaso por latido y nunca algo no valioso; los
    sucesos de más de 150 latidos que quedan son valiosos y repasados; el umbral no cambia. Sin ``CONSOLIDA`` no queda ninguno."""
    cuenta = {"repasos": 0, "viejos": 0, "umbral": 0}
    previo: Dict[str, Any] = {"afecto": None, "n": (0, 0)}
    _repasar = Episodios.repasar

    def repasar(self: Episodios) -> Any:
        e = _repasar(self)
        if e is not None:
            assert previo["afecto"] == Afecto.CALMA and e.resultado == VALIOSO
            cuenta["repasos"] += 1
        return e

    def al_latir(o: Any, onda: Any) -> None:
        s = o.memoria.seccion("episodios")
        assert cuenta["repasos"] - previo["n"][0] <= 1 and len(s) <= s.maximo
        viejos: List[Tuple[str, int]] = [(e.id, s.repasos.get(e.id, 0)) for e in s.ultimo.values() if onda.ciclo - e.latido > 150]
        assert all(n > 0 for _, n in viejos)
        cuenta["viejos"] += len(viejos)
        cosas = [p for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") < 0.5]
        for clase in {p.clase for p in cosas}:
            assert len({p.rasgo("nutritivo") for p in cosas if p.clase == clase}) == 1
            cuenta["umbral"] += 1
        previo["afecto"], previo["n"] = o.soma.afecto, (cuenta["repasos"], 0)

    monkeypatch.setattr(Episodios, "repasar", repasar)
    con = _vida("respuesta_demorada_consolidacion", al_latir)
    assert con["latidos_cortados"] == 0 and cuenta["repasos"] > 100 and cuenta["viejos"] > 100 and cuenta["umbral"] > 0
    monkeypatch.setattr(MemoriaEpisodica, "CONSOLIDA", False)
    cuenta.update(repasos=0, viejos=0)
    previo.update(afecto=None, n=(0, 0))
    sin = _vida("respuesta_demorada_consolidacion", al_latir)
    assert cuenta["repasos"] == cuenta["viejos"] == 0 and sin["ensayos"] != con["ensayos"]
