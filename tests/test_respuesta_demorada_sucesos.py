"""Tests de la respuesta demorada con sucesos interpuestos (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``,
B.2): el horario, los sucesos, la demora, el mantenimiento, que ninguna fijación caiga en un COMER (F2-10), que sin la
opción el aparato sea el del paso 0b, los sintéticos, las medidas y las semillas reservadas 5110–5119."""

import os
import random
import sys
from collections import Counter
from typing import Any, Dict, List, Tuple

import pytest

from ida.mundos.respuesta_demorada import (CIERRE, CLASE_W, CLASE_X, DEMORA, INTERVALO, MUESTRA, RESPUESTA, SUCESO,
                                           Protocolo)

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

CELDAS = [[2, 4, 0], [2, 60, 0], [2, 4, 1], [2, 60, 1], [4, 4, 1], [4, 60, 1]]


def _proto(**kw: Any) -> Protocolo:
    base: Dict[str, Any] = {"demora_larga": 60, "ventana": (4, 4), "intervalo": 2, "nivel_fijado": 20.0,
                            "celdas_sucesos": CELDAS, "mantenimiento": 10, "previos_x": 8}
    base.update(kw)
    p = Protocolo(**base)
    p.reiniciar(7)
    return p


def _hasta(p: Protocolo, fase: str, limite: int = 2000) -> None:
    for _ in range(limite):
        if p.fase == fase:
            return
        if p.fase == MUESTRA:
            for c in sorted(p.presentes()):
                p.elegir(c)
        p.avanzar()
    raise AssertionError(f"no se llegó a {fase}")


def _con_sucesos(p: Protocolo, demora: int = 4) -> Dict[str, Any]:
    """Lleva el protocolo al primer suceso de un ensayo con esa demora."""
    while True:
        _hasta(p, SUCESO)
        assert p.fila is not None
        if p.fila["d"] == demora:
            return p.fila
        while p.fase == SUCESO:
            p.avanzar()                                    # sin recoger: se anula


@pytest.mark.parametrize("sucesos", [(5, 0), (5, 4)])     # los del paso 3, y con vacías
def test_horario_con_previos_de_las_dos_clases_y_sucesos(sucesos: Tuple[int, int]) -> None:
    p = _proto(sucesos=sucesos)
    assert len(p.plan) == 16 + 24
    assert Counter(x["clase"] for x in p.plan[:16]) == {CLASE_W: 8, CLASE_X: 8} and all(x["previo"] for x in p.plan[:16])
    for b in range(4):
        bloque = p.plan[16 + 6 * b:16 + 6 * (b + 1)]
        assert sorted([x["k"], x["d"], int(x["con_sucesos"])] for x in bloque) == sorted(CELDAS)
        for x in bloque:
            assert len(x["sucesos"]) == (sum(sucesos) if x["con_sucesos"] else 0)
            if x["con_sucesos"]:
                donde = [q for q, _ in x["sucesos"]]
                assert len(set(donde)) == sum(sucesos) and set(donde) <= set(range(9))
                assert sum(v for _, v in x["sucesos"]) == sucesos[0]


def test_sin_la_opcion_el_plan_y_las_filas_son_los_de_antes() -> None:
    p = Protocolo()
    p.reiniciar(31)
    assert all(set(x) == {"previo", "k", "d", "cebadas", "intervalo"} for x in p.plan) and len(p.plan) == 32
    assert p.fila is not None and not {"clase", "sucesos", "mantenimientos"} & set(p.fila)


def test_sucesos_valiosos_alimentan_y_vacios_no() -> None:
    p = _proto()
    fila = _con_sucesos(p)
    for j in range(9):
        _hasta(p, SUCESO)
        assert p.clase_presente() == CLASE_X and len(p.presentes()) == 1
        pos = next(iter(p.presentes()))
        nivel = p.nivel
        assert p.elegir(pos) is fila["sucesos"][j]["valioso"]
        assert (p.nivel > nivel) is fila["sucesos"][j]["valioso"] and p.presentes() == set()
        p.avanzar()
    assert fila["valiosos"] == 5 and p.fase == DEMORA and p.clase_presente() == CLASE_W
    fin = p.pasos
    _hasta(p, RESPUESTA)
    assert p.pasos - fin == 4 and fila["demora_real"] > 4 and p.presentes() == set(range(9))


def test_con_menos_de_cuatro_valiosos_se_anula() -> None:
    p = _proto()
    fila = _con_sucesos(p)
    perdidos = 0
    while p.fila is fila and p.fase != CIERRE:
        if p.fase == SUCESO and p.presentes():
            if fila["sucesos"][-1]["valioso"] and perdidos < 2:
                perdidos += 1
                j = len(fila["sucesos"])
                while p.fase == SUCESO and len(fila["sucesos"]) == j:
                    p.avanzar()
                continue
            p.elegir(next(iter(p.presentes())))
        p.avanzar()
    assert perdidos == 2 and fila["anulado"] and fila["inicio_respuesta"] is None


def test_la_demora_larga_se_cuenta_desde_la_muestra() -> None:
    p = _proto()
    fila = _con_sucesos(p, 60)
    while p.fase != RESPUESTA:
        if p.fase == SUCESO and p.presentes():
            p.elegir(next(iter(p.presentes())))
        p.avanzar()
    assert fila["demora_real"] == 60 and not fila["anulado"]


def test_mantenimiento_y_ninguna_fijacion_en_un_comer() -> None:
    p = _proto()
    _hasta(p, DEMORA)
    while p.fila is not None and p.fila["d"] != 60:
        p.avanzar()
        _hasta(p, DEMORA)
    fila = p.fila
    assert fila is not None
    t0 = p.pasos
    p.avanzar(comer=True)                                   # un COMER sobre cualquier cosa: la fijación espera
    assert fila["mantenimientos"] == []
    p.avanzar()
    assert [m["t"] for m in fila["mantenimientos"]] == [t0 + 2] and p.nivel == 20.0
    while p.fase == DEMORA:
        p.avanzar()
    assert len(fila["mantenimientos"]) == 6


def test_tras_un_error_la_fijacion_espera_solo_con_la_opcion() -> None:
    """F2-10: con la k-ésima elección errónea, el ensayo siguiente empieza un paso después; en el aparato del paso 0b, en
    el mismo paso (su especificación se conserva)."""
    for nuevo in (True, False):
        p = _proto() if nuevo else _proto(celdas_sucesos=None, previos_x=0)
        _hasta(p, RESPUESTA)
        fila = p.fila
        assert fila is not None
        malas = [i for i in range(9) if i not in fila["cebadas"]]
        for c in malas[:fila["k"]]:
            assert p.elegir(c) is False
        p.avanzar()
        assert p.fase == (CIERRE if nuevo else INTERVALO)
        if nuevo:
            p.avanzar()
            assert p.fase == INTERVALO


def test_los_previos_de_x_no_son_el_ensayo_anterior() -> None:
    p = _proto()
    ultimo_w: List[int] = []
    while p.i < 16:
        fila = p.fila
        assert fila is not None
        if p.fase == MUESTRA:
            assert p.clase_presente() == fila["clase"] and fila["previas"] == ultimo_w
            for c in sorted(p.presentes()):
                p.elegir(c)
            if fila["clase"] == CLASE_W:
                ultimo_w = list(fila["cebadas"])
        p.avanzar()


# --------------------------------------------------------------------------------------------- laboratorio
def _lab() -> Any:
    pytest.importorskip("minigrid")
    import laboratorio_rd as lrd
    return lrd, lrd.leer_espec("minigrid", lrd.PRUEBA_SUCESOS)


def test_sintetico_perfecto_en_el_laboratorio() -> None:
    lrd, espec = _lab()
    f = lrd.ejecutar(espec, "minigrid", "perfecta", 31, 1, None, quiet=True)[0]
    assert f["terminado"] and len(f["ensayos"]) == 40 and f["correcciones"] == 0 and f["error_posicion"] == 0
    validos = [e for e in f["ensayos"] if not e["previo"] and not e["anulado"] and (e["m"] or 0) >= 1]
    assert len(validos) >= 15 and all(e["R"] == e["k"] for e in validos)
    con = [e for e in validos if e["con_sucesos"]]
    assert con and all(s["a_la_vista"] for e in con for s in e["sucesos"]) and all(
        len(e["sucesos"]) == 5 and all(s["valioso"] for s in e["sucesos"]) for e in con)
    comeres = {x["t"] for e in f["ensayos"] for x in e["elecciones"] + e["recogidas"] + [s for s in e["sucesos"] if s["comida"]]}
    fijaciones = {e["inicio"] for e in f["ensayos"]} | {e["inicio_respuesta"] for e in validos} | {
        m["t"] for e in f["ensayos"] for m in e["mantenimientos"]}
    assert not fijaciones & {t + 1 for t in comeres}          # un COMER en ``t`` es el del paso que acaba en t + 1


def test_la_capacidad_4_pierde_la_muestra_con_los_sucesos() -> None:
    lrd, espec = _lab()
    import laboratorio_estadistica as est
    celdas = espec["mundo"]["config"]["celdas_sucesos"]
    vidas = [est.rds_vida(f["ensayos"], celdas) for f in lrd.ejecutar(espec, "minigrid", "capacidad_4", 31, 3, None, quiet=True)]
    sin = [v["celdas"]["2,330,0"] for v in vidas if v["celdas"]["2,330,0"] is not None]
    con = [v["cortas"] for v in vidas if v["cortas"] is not None]
    assert sum(sin) / len(sin) == pytest.approx(2.0) and sum(con) / len(con) < 1.0


# --------------------------------------------------------------------------------------------- medidas y semillas
def test_pendiente_de_la_carga() -> None:
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    assert est.rd_pendiente(0.8, 0.1, 0.4) == pytest.approx(-0.1) and est.rd_pendiente(0.8, None, 0.4) is None
    rng = random.Random(1)
    baja = est.rd_resumen_pendiente([-0.05 + rng.gauss(0, 0.05) for _ in range(60)], 0.01)
    plana = est.rd_resumen_pendiente([rng.gauss(0, 0.05) for _ in range(60)], 0.01)
    assert baja["pasa"] is True and baja["ic95"][1] < 0 and plana["pasa"] is False


def test_rds_vida_y_resumen() -> None:
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    celdas = [[2, 4, 0], [2, 330, 0], [2, 4, 1], [2, 330, 1], [4, 4, 1], [4, 330, 1]]
    e = {"alfa": 0.01, "umbral_b": 1.25, "margen_pi": 0.1, "margen_disociacion": 0.1, "max_anulados_celda": 0.2,
         "max_censuradas_celda": 0.1}
    rng = random.Random(3)

    def vida(sabe: bool) -> Dict[str, Any]:
        filas = []
        for k, d, x in celdas * 4:
            ceb = rng.sample(range(9), k)
            el = [{"pos": c, "acierto": c in ceb} for c in (ceb if sabe else rng.sample(range(9), k))]
            R = next((j for j, y in enumerate(el) if not y["acierto"]), k)
            filas.append({"previo": False, "k": k, "d": d, "con_sucesos": bool(x), "cebadas": ceb, "previas": [],
                          "sucesos": [{"pos": 0, "valioso": True, "comida": True}] if x else [], "anulado": False,
                          "elecciones": el, "m": k, "R": R, "omision": False, "censurada": False, "valor_W": 0.6})
        return est.rds_vida(filas, celdas)

    buenas, azar, azar2 = ([vida(s) for _ in range(40)] for s in (True, False, False))
    r = est.rds_resumen(buenas, azar, celdas, e)
    assert r["b_cortas"]["pasa"] and r["b_largas"]["pasa"] and r["celdas"]["4,4,+"] == pytest.approx(4.0)
    assert r["disociacion"]["media"] == 0.0 and r["max_anulados"] == 0.0 and all(r["cuenta_para_hito"].values())
    r0 = est.rds_resumen(azar2, azar, celdas, e)
    assert not r0["b_cortas"]["pasa"] and not r0["b_largas"]["pasa"]


def test_semillas_reservadas_5110_5119_y_variante() -> None:
    import laboratorio as lab
    import laboratorio_rd as lrd
    s = lrd.PRUEBA_SUCESOS
    assert lab.bloque_reservado_sucesos() == range(5110, 5120)
    assert lrd.validar_semilla(5110, False, "minigrid", s) is not None
    assert lrd.validar_semilla(5110, True, "minigrid", s) is None
    assert lrd.validar_semilla(5110, True, "minigrid") is not None         # no, con la prueba del paso 0b
    assert lrd.validar_semilla(5090, True, "minigrid", s) is not None
    assert lrd.validar_semilla(31, True, "minigrid", s) is not None and lrd.validar_semilla(31, False, "minigrid", s) is None
    assert lab.validar_semilla("extincion", 5115, False) is not None
    v = lrd.aplicar_variante(lrd.leer_espec("minigrid", s))["mundo"]
    assert (v["clase_w"], v["clase_x"], v["config"]["forma"], v["config"]["forma_sucesos"]) == ("bola", "caja", "bola", "caja")
    assert v["config"]["reflejado"] is True and [2, 380, 1] in v["config"]["celdas_sucesos"]
