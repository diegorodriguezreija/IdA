"""Tests de la respuesta demorada del paso 4 de la fase 2 (``datos/evaluacion/fase2_paso4/DISENO.md``): que la especificación
solo cambia lo declarado frente a la del paso 3, los sintéticos que consolidan, las puertas pareadas y las semillas
reservadas 5120–5129."""

import os
import random
import sys
from typing import Any, Dict, List

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
import laboratorio_sinteticos_rd as rd  # noqa: E402

C, S = lrd.PRUEBA_CONSOLIDACION, lrd.PRUEBA_SUCESOS
CELDAS = [[2, 4, 0], [2, 330, 0], [2, 4, 1], [2, 330, 1], [4, 4, 1], [4, 330, 1]]
E = {"alfa": 0.01, "umbral_b": 1.25, "margen_pi": 0.1, "margen_disociacion": 0.1, "margen_seleccion": 0.1, "max_anulados_celda": 0.2,
     "max_censuradas_celda": 0.1}


def test_la_especificacion_solo_cambia_los_vacios_y_las_vidas() -> None:
    a, b = lrd.leer_espec("minigrid", S), lrd.leer_espec("minigrid", C)
    assert a["mundo"]["config"].pop("sucesos") == [5, 0] and b["mundo"]["config"].pop("sucesos") == [5, 2]
    assert a["mundo"] == b["mundo"] and a["ida"] == b["ida"] and a["vidas"]["semillas"] == b["vidas"]["semillas"] == [31, 32]
    assert (a["vidas"]["vidas_por_semilla"], b["vidas"]["vidas_por_semilla"]) == (60, 180)
    assert a["estadistica"]["umbral_b"] == b["estadistica"]["umbral_b"] == 1.25
    assert a["variante_reservada"]["cambios"] == b["variante_reservada"]["cambios"]


def test_semillas_reservadas_5120_5129() -> None:
    assert lab.bloque_reservado_consolidacion() == range(5120, 5130)
    assert lrd.validar_semilla(5120, True, "minigrid", C) is None
    for args in ((5120, False, "minigrid", C), (5120, True, "minigrid", S), (5120, True, "minigrid"), (5110, True, "minigrid", C),
                 (31, True, "minigrid", C)):
        assert lrd.validar_semilla(*args) is not None
    assert lrd.validar_semilla(31, False, "minigrid", C) is None and lab.validar_semilla("extincion", 5125, False) is not None


def test_consolidador_conserva_lo_elegido_y_los_nulos_borran_la_pieza() -> None:
    m = rd.modelo("consolida", random.Random(1), 60.0, "cercania")
    m.comer(3, 10)
    m.comer(5, 20)
    m.suceso(7, 30)
    m.nulo(-1 - 8, 40)
    assert m.recordadas(1000) == [5, 3]   # lo elegido no caduca; lo de la otra clase no es respuesta
    m.nulo(5, 50)
    assert m.recordadas(1000) == [3]                          # cuenta el último suceso de cada pieza
    h = rd.modelo("horizonte", random.Random(1), 60.0, "cercania")
    h.comer(3, 10)
    h.nulo(3, 20)
    assert h.recordadas(100) == [3] and h.recordadas(1000) == []      # los demás modelos no usan ``nulo``


def test_consolidador_al_azar_elige_el_mismo_numero_y_a_veces_nulos() -> None:
    nulos = 0
    for i in range(200):
        a, b = (rd.modelo(n, random.Random(i), 60.0, "cercania") for n in ("consolida_azar", "consolida"))
        for m in (a, b):
            m.nulo(-1, 1)
            m.nulo(-2, 2)
            m.comer(3, 3)
            m.comer(4, 4)
        assert len(a.elegidos) == len(b.elegidos) == 2 and b.elegidos == {3, 4}
        nulos += sum(not a.valioso[x] for x in a.elegidos)
    assert 100 < nulos < 300


def _vidas(sabe: Any, n: int = 40, semilla: int = 3) -> List[Dict[str, Any]]:
    """Vidas fabricadas: ``sabe(k, d, x)`` es la probabilidad de acertar cada elección por memoria."""
    import laboratorio_estadistica as est
    rng, salida = random.Random(semilla), []
    for _ in range(n):
        filas = []
        for k, d, x in CELDAS * 4:
            ceb, pend, libres, el = rng.sample(range(9), k), [], list(range(9)), []
            pend = list(ceb)
            for _ in range(k):
                c = pend[0] if pend and rng.random() < sabe(k, d, x) else rng.choice(libres)
                libres.remove(c)
                pend = [p for p in pend if p != c]
                el.append({"pos": c, "acierto": c in ceb})
            R = next((j for j, y in enumerate(el) if not y["acierto"]), k)
            filas.append({"previo": False, "k": k, "d": d, "con_sucesos": bool(x), "cebadas": ceb, "previas": [], "sucesos": [],
                          "anulado": False, "elecciones": el, "m": k, "R": R, "omision": False, "censurada": False, "valor_W": 0.6})
        salida.append(est.rds_vida(filas, CELDAS))
    return salida


def test_las_puertas_del_paso_4() -> None:
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    nada, corta, todo, casi = (_vidas(f, semilla=i) for i, f in enumerate(
        (lambda k, d, x: 0.0, lambda k, d, x: float(d < 100), lambda k, d, x: 1.0, lambda k, d, x: 0.9 if d > 100 else 1.0)))
    r = est.rdc_resumen(todo, nada, corta, casi, CELDAS, E)
    assert r["veredictos"] == {"b_cortas": True, "b_largas": True, "seleccion": True, "disociacion": True}
    r = est.rdc_resumen(corta, nada, corta, casi, CELDAS, E)
    assert r["veredictos"] == {"b_cortas": True, "b_largas": False, "seleccion": False, "disociacion": False}
    r = est.rdc_resumen(nada, _vidas(lambda k, d, x: 0.0, semilla=9), corta, casi, CELDAS, E)
    assert r["interaccion"]["pasa"] and r["veredictos"]["disociacion"] is False       # sin memoria, la interacción sale sola
    r = est.rdc_resumen(todo, None, corta, None, CELDAS, E)
    assert r["veredictos"] == {"b_cortas": None, "b_largas": True, "seleccion": None, "disociacion": None}
    sin_celda = [{**v, "celdas": {**v["celdas"], "4,330,+": None}, "largas": None} if i < 5 else v for i, v in enumerate(todo)]
    assert est.rdc_resumen(sin_celda, nada, corta, casi, CELDAS, E)["b_largas"]["n"] == 35      # la exclusión es por pares


def test_la_seleccion_cuenta_las_tres_celdas_largas() -> None:
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    todo, sin_esa = _vidas(lambda k, d, x: 1.0), _vidas(lambda k, d, x: 0.0 if d > 100 and not x else 1.0, semilla=5)
    r = est.rdc_resumen(todo, None, None, sin_esa, CELDAS, E)["seleccion"]      # solo difieren en (2, larga, sin sucesos)
    d = [(a["celdas"]["2,330,0"] - b["celdas"]["2,330,0"]) / 2 / 3 for a, b in zip(todo, sin_esa, strict=True)]
    assert r["pasa"] and r["media"] == pytest.approx(sum(d) / len(d), abs=1e-3)


def test_la_vida_sintetica_lleva_dos_vacios() -> None:
    pytest.importorskip("minigrid")
    f = lrd.ejecutar(lrd.leer_espec("minigrid", C), "minigrid", "consolida", 31, 1, None, quiet=True)[0]
    con = [e for e in f["ensayos"] if not e["previo"] and not e["anulado"] and e["con_sucesos"]]
    assert f["terminado"] and con and all(sum(s["valioso"] for s in e["sucesos"]) == 5 and len(e["sucesos"]) == 7 for e in con)
    assert all(e["R"] == e["k"] for e in con if e["m"])
