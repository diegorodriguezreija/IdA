"""Prueba animal del olvido (fase 1, paso 4, R10): el horario de sus fases, los ensayos hasta el criterio, las dos firmas
sobre series conocidas y el sintético del olvido (con y sin olvido, con y sin ahorro)."""

import os
import random
import sys
from typing import Any, Dict, List

import pytest

pytest.importorskip("scipy")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402


@pytest.mark.parametrize("mundo", ["minigrid", "camara"])
def test_fases_del_olvido_mantenimiento_y_hambre_igualada(mundo):
    espec = lab.leer_espec("olvido", mundo)
    h = espec["horario"]
    for condicion in ("corto", "medio", "largo"):
        fases = lab.fases_olvido(espec, condicion)
        assert fases[0] == {"fase": "A", "ensayos": h["A"], "alimenta": True}
        assert fases[-1] == {"fase": "T", "ensayos": h["T"], "alimenta": True, "nivel": h["nivel_T"]}
        pausas = fases[1:-1]
        assert sum(f["pausa"] for f in pausas) == h["pausas"][condicion]
        assert all(f["fase"] == "C" and f["pausa"] <= h["mantenimiento"] and f["nivel"] == h["nivel_mantenimiento"]
                   for f in pausas)
    assert len(lab.fases_olvido(espec, "corto")) == 2


@pytest.mark.parametrize("mundo", ["minigrid", "camara"])
def test_especificacion_del_olvido_y_su_variante(mundo):
    espec = lab.leer_espec("olvido", mundo)
    assert set(espec["esperado"]) - {"nota"} == set(lab.SINTETICOS["olvido"])
    assert espec["esperado"]["sin_olvido"]["olvido"] == "no" and espec["esperado"]["borrado"]["ahorro"] == "no"
    var = lab.aplicar_variante(espec)
    assert var != espec and var["horario"]["pausas"] != espec["horario"]["pausas"]
    bloque = range(5050, 5060) if mundo == "camara" else range(5060, 5070)
    assert lab.bloques_reservados(mundo)["olvido"] == bloque
    assert lab.validar_semilla("olvido", bloque[0], True, mundo) is None
    assert lab.validar_semilla("olvido", bloque[0], False, mundo) is not None


def test_ensayos_hasta_el_criterio():
    assert est.ensayos_hasta_criterio([False, True, True, False], 2) == {"primera": 2, "criterio": 3, "L": 1,
                                                                         "desde_inicio": 3}
    assert est.ensayos_hasta_criterio([True, False, True, False, True, True], 2)["L"] == 5
    assert est.ensayos_hasta_criterio([False] * 12, 2) == {"primera": 0, "criterio": 0, "L": 12, "desde_inicio": 13}
    assert est.ensayos_hasta_criterio([False] * 11 + [True], 2)["L"] == 12


def _vida(a: List[int], t: List[int]) -> List[Dict[str, Any]]:
    return [{"fase": f, "respondio": bool(x)} for f, xs in (("A", a), ("T", t)) for x in xs]


def test_firmas_del_olvido_sobre_series_conocidas():
    espec = lab.leer_espec("olvido")
    n = 40
    lento = [0, 1, 0, 1, 0, 0, 1, 1, 1, 1, 1, 1]          # L = 6
    rapido = [1, 1] + [1] * 10                             # L = 1
    olvidado = [0, 0, 0, 1, 1] + [1] * 7                   # T_ini 0, L = 1
    positivo = {"corto": [_vida(lento, rapido) for _ in range(n)], "medio": [_vida(lento, rapido) for _ in range(n)],
                "largo": [_vida(lento, olvidado) for _ in range(n)]}
    f = est.firmas_olvido(positivo, espec)
    assert (f["olvido"]["veredicto"], f["ahorro"]["veredicto"]) == ("aparece", "aparece")
    assert f["ahorro"]["L_A_media"] == 6.0 and f["ahorro"]["L_T_media"] == 1.0
    sin_olvido = {c: [_vida(lento, rapido) for _ in range(n)] for c in positivo}
    f = est.firmas_olvido(sin_olvido, espec)
    assert f["olvido"]["veredicto"] == "no aparece" and f["ahorro"]["veredicto"] == "aparece"
    borrado = dict(positivo, largo=[_vida(lento, lento) for _ in range(n)])
    f = est.firmas_olvido(borrado, espec)
    assert f["olvido"]["veredicto"] == "aparece" and f["ahorro"]["veredicto"] == "no aparece"


def _agente(**p: Any) -> Any:
    base = {"alfa": 0.3, "tau": 150, "olvida": True, "ahorro": True}
    espec = {"sinteticos": {"q_min": 0.02, "q_max": 0.6, "x": {"modelo": "olvido", **base, **p}},
             "mundo": {"clase_comedero": "comedero", "config": {"ventana": 4}}}
    return sin.agente_extincion("x", espec, random.Random(1))


def test_sintetico_del_olvido_decae_y_ahorra():
    ag = _agente()
    e = ag.nuevo()
    for _ in range(3):
        ag.aprender(e, True)
        ag.t += 10
    v = e["v"]
    assert ag.fuerza(e) < v                                      # la recuperación decae
    ag.t += 100000
    assert ag.fuerza(e) < 1e-6 and e["v"] == v                   # lo guardado se conserva
    ag.aprender(e, True)
    assert abs(e["v"] - min(1.0, v + 0.3)) < 1e-9 and ag.fuerza(e) == e["v"]   # el refuerzo recupera lo guardado
    sin_o = _agente(olvida=False)
    e2 = sin_o.nuevo()
    sin_o.aprender(e2, True)
    sin_o.t += 100000
    assert sin_o.fuerza(e2) == e2["v"] > 0


def test_sintetico_borrado_pierde_lo_guardado_y_la_practica_protege():
    borr = _agente(ahorro=False, proteccion_practica=False)
    e = borr.nuevo()
    for _ in range(5):
        borr.aprender(e, True)
    borr.t += 3000
    assert borr.fuerza(e) < 1e-8
    borr.aprender(e, True)
    assert abs(e["v"] - 0.3) < 1e-6                              # reaprende desde cero: no hay ahorro
    prot = _agente()
    e2 = prot.nuevo()
    for _ in range(5):
        prot.aprender(e2, True)
    prot.t += 3000
    assert prot.fuerza(e2) > 0.01                                # τ = tau × (1 + n)
