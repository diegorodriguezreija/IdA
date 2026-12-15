"""Tests del aparato de la respuesta demorada (fase 2, paso 0b; ``datos/evaluacion/fase2_paso0b/DISENO.md``): el
protocolo común, la caja de la cámara, el semidiamante del laboratorio con su traslado pasivo, las medidas de §3.2, los
sintéticos en el aparato y las semillas reservadas 5090–5109."""

import os
import random
import sys
from collections import Counter
from typing import Any, Dict, List

import pytest

from ida.mundos.camara import MundoCamara
from ida.mundos.camara.cuerpo import CuerpoCamara
from ida.mundos.respuesta_demorada import (CIERRE, DEMORA, INTERVALO, MUESTRA, RESPUESTA, TRASLADO_MUESTRA,
                                           TRASLADO_RESPUESTA, Mazo, Protocolo)
from ida.nucleo.pieza import Pieza

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))


def _proto(**kw: Any) -> Protocolo:
    base: Dict[str, Any] = {"demora_larga": 24, "ventana": (4, 4), "intervalo": 2}
    base.update(kw)
    p = Protocolo(**base)
    p.reiniciar(7)
    return p


def _hasta(p: Protocolo, fase: str, en_inicio: bool = True, limite: int = 500) -> None:
    for _ in range(limite):
        if p.fase == fase:
            return
        p.avanzar(en_inicio=en_inicio)
    raise AssertionError(f"no se llegó a {fase}")


# --------------------------------------------------------------------------------------------- protocolo
def test_horario_previos_y_bloques_con_las_seis_celdas() -> None:
    p = _proto()
    assert len(p.plan) == 8 + 24
    assert all(x["previo"] and x["k"] == 1 and x["d"] == 0 for x in p.plan[:8])
    celdas = [(1, 0), (1, 4), (1, 24), (2, 4), (4, 4), (6, 4)]
    for b in range(4):
        bloque = p.plan[8 + 6 * b: 8 + 6 * (b + 1)]
        assert sorted((x["k"], x["d"]) for x in bloque) == sorted(celdas)
    for x in p.plan:
        assert len(set(x["cebadas"])) == x["k"] and all(0 <= c < 9 for c in x["cebadas"])


def test_mazos_equilibrados_por_carga() -> None:
    for semilla in range(20):
        p = Protocolo(demora_larga=48)
        p.reiniciar(semilla)
        for k in (1, 2, 4, 6):
            cuenta = Counter(c for x in p.plan if not x["previo"] and x["k"] == k for c in x["cebadas"])
            valores = [cuenta.get(i, 0) for i in range(9)]
            assert max(valores) - min(valores) <= 1, (semilla, k, valores)
    mazo = Mazo(9, random.Random(1))
    assert len(set(mazo.repartir(6))) == 6 and len(set(mazo.repartir(6))) == 6


def test_mismo_horario_con_la_misma_semilla() -> None:
    a, b = Protocolo(), Protocolo()
    a.reiniciar(31)
    b.reiniciar(31)
    assert a.plan == b.plan
    b.reiniciar(32)
    assert a.plan != b.plan


def test_cotas_de_la_condicion_0a() -> None:
    lab = Protocolo(demora_larga=48, ventana=(12, 8), intervalo=4, traslado=True, cota_traslado=12)
    cam = Protocolo(demora_larga=24, ventana=(4, 4), intervalo=(2, 6))
    # 3040 y 1088 de 0a, más un paso por cada transición aplazada (cierre y apertura de la respuesta tras una comida)
    assert lab.cota_pasos() == 3040 + 8 + 2 * 24
    assert cam.cota_pasos() == 1088 + 8 + 2 * 24
    assert lab.ventana(6) == 80 and cam.ventana(6) == 28


def test_muestra_forzada_alimenta_y_retira_solo_esa_w() -> None:
    p = _proto(previos=0)
    _hasta(p, MUESTRA)
    fila = p.fila
    assert fila is not None and fila["fijacion_ensayo"]["despues"] == 50.0
    cebadas = list(fila["cebadas"])
    assert p.presentes() == set(cebadas)
    nivel = p.nivel
    assert p.elegir(cebadas[0]) is True
    assert p.nivel == pytest.approx(nivel + 0.32)
    assert p.presentes() == set(cebadas[1:])
    assert p.elegir(cebadas[0]) is False            # ya no está
    otra = next(i for i in range(9) if i not in cebadas)
    assert p.elegir(otra) is False                  # no hay W ahí
    p.avanzar()
    for c in cebadas[1:]:
        p.elegir(c)
    p.avanzar()
    assert fila["fin_muestra"] is not None and not fila["anulado"]
    assert [r["pos"] for r in fila["recogidas"]] == cebadas


def test_muestra_incompleta_anula_sin_respuesta() -> None:
    p = _proto(previos=0)
    _hasta(p, MUESTRA)
    fila = p.fila
    assert fila is not None
    for _ in range(p.ventana(fila["k"])):
        p.avanzar()
    assert fila["anulado"] and fila["inicio_respuesta"] is None and fila["m"] is None
    assert p.fila is not fila and p.presentes() == set()


def _respuesta(p: Protocolo) -> Dict[str, Any]:
    """Lleva el protocolo hasta una respuesta: recoge la muestra entera."""
    while True:
        _hasta(p, MUESTRA)
        fila = p.fila
        assert fila is not None
        for c in fila["cebadas"]:
            p.elegir(c)
        p.avanzar()
        if not fila["previo"]:
            _hasta(p, RESPUESTA)
            return fila


def test_respuesta_k_elecciones_sin_reposicion_y_racha() -> None:
    p = _proto(previos=0)
    while True:
        fila = _respuesta(p)
        if fila["k"] >= 2:
            break
        while p.fase == RESPUESTA:
            p.avanzar()
    assert fila["fijacion_respuesta"]["despues"] == 50.0 and p.nivel == 50.0
    assert p.presentes() == set(range(9))
    malas = [i for i in range(9) if i not in fila["cebadas"]]
    buenas = list(fila["cebadas"])
    p.elegir(buenas[0])
    p.elegir(malas[0])
    assert p.elegir(malas[0]) is False              # sin reposición
    for c in buenas[1:]:
        if len(fila["elecciones"]) < fila["k"]:
            p.elegir(c)
    p.avanzar()
    assert fila["m"] == fila["k"] and fila["R"] == 1 and fila["H"] == fila["k"] - 1 and fila["errores"] == 1
    assert fila["censurada"] is False and fila["omision"] is False and fila["fin_respuesta"] == "completa"
    assert set(fila["demora_efectiva"]) == {str(c) for c in buenas}
    assert p.presentes() == set()


def test_omision_y_racha_censurada() -> None:
    p = _proto(previos=0)
    fila = _respuesta(p)
    while p.fase == RESPUESTA:
        p.avanzar()
    assert fila["omision"] is True and fila["m"] == 0 and fila["fin_respuesta"] == "ventana"
    while True:
        fila = _respuesta(p)
        if fila["k"] >= 2:
            break
        while p.fase == RESPUESTA:
            p.avanzar()
    p.elegir(fila["cebadas"][0])
    while p.fase == RESPUESTA:
        p.avanzar()
    assert fila["m"] == 1 and fila["censurada"] is True and fila["R"] == 1


def test_fijacion_no_cae_en_el_paso_de_una_comida() -> None:
    """La k-ésima elección cierra el ensayo: el siguiente (y su fijación) empieza un paso después; con demora 0 y sin
    traslado, la respuesta se abre un paso después de la última recogida."""
    p = _proto(previos=0)
    while True:
        fila = _respuesta(p)
        if fila["d"] == 0:
            break
        while p.fase == RESPUESTA:
            p.avanzar()
    assert fila["demora_real"] == 1
    nivel = p.nivel
    p.elegir(fila["cebadas"][0])
    p.avanzar()
    assert p.fase == CIERRE and p.nivel == pytest.approx(nivel + 0.32 - 0.04)
    p.avanzar()
    assert p.fase == INTERVALO and p.nivel == 50.0


def test_traslado_espera_al_inicio() -> None:
    p = _proto(previos=0, traslado=True, cota_traslado=12)
    _hasta(p, TRASLADO_MUESTRA, en_inicio=False)
    for _ in range(5):
        p.avanzar(en_inicio=False)
    assert p.fase == TRASLADO_MUESTRA and p.presentes() == set()
    p.avanzar(en_inicio=True)
    assert p.fase == MUESTRA and p.fila is not None and p.fila["traslado_muestra"] == 6
    for c in p.fila["cebadas"]:
        p.elegir(c)
    p.avanzar(en_inicio=False)
    assert p.fase == DEMORA
    _hasta(p, TRASLADO_RESPUESTA, en_inicio=False)
    p.avanzar(en_inicio=True)
    assert p.fase == RESPUESTA


def test_vida_entera_termina_con_32_ensayos() -> None:
    p = _proto()
    for _ in range(p.cota_pasos()):
        if p.terminado():
            break
        p.avanzar()
    assert p.terminado() and len(p.ensayos) == 32
    assert sum(1 for e in p.ensayos if e["anulado"]) == 32


# --------------------------------------------------------------------------------------------- cámara
def _camara(**cambios: Any) -> MundoCamara:
    import laboratorio_rd as lrd
    espec = lrd.leer_espec("camara")
    config = dict(espec["mundo"]["config"], **cambios)
    return MundoCamara({"respuesta_demorada": config})


def test_camara_nueve_ranuras_y_morder() -> None:
    m = _camara()
    m.reiniciar(31)
    assert m.caja.ranuras == 9 and len(m.primitivas()) == 3 * 9 + 1
    while not m.caja.a_la_vista():
        m.observar()
        m.ejecutar_primitivas(["esperar"])
    obs = m.observar()
    assert [e.clase for e in obs.entidades] == ["cuenco"]
    r = obs.entidades[0].datos["ranura"]
    ef = m.ejecutar_primitivas([f"morder_{r}"])
    assert ef.delta["alimentacion"] == pytest.approx(0.28)
    assert ef.medidas["en_ranura_antes"] == "cuenco" and ef.medidas["en_ranura_despues"] is None
    assert m.diagnostico()["ensayos"][0]["recogidas"][0]["pos"] == r


def test_camara_orden_inverso() -> None:
    m = _camara(orden_inverso=True)
    m.reiniciar(31)
    caja = m.caja
    while not caja.a_la_vista():
        caja.empezar_actuacion()
        caja.actuar("esperar")
    pos = next(iter(caja.protocolo.presentes()))
    assert caja.a_la_vista() == [(8 - pos, "cuenco")]


def test_camara_sin_opcion_sigue_igual() -> None:
    from ida.mundos.camara.entorno import Caja
    m = MundoCamara()
    assert isinstance(m.caja, Caja) and m.caja.ranuras == 3


def test_ubicacion_de_la_camara_es_la_ranura() -> None:
    cuerpo = CuerpoCamara()
    pieza = Pieza(id="cuenco_4", tipo="Exterocepcion", carga={"clase": "cuenco", "datos": {"ranura": 4}})
    assert cuerpo.ubicacion_de(pieza, "camara") == "camara_ranura_4"
    assert cuerpo.ubicacion_de(Pieza(id="x", tipo="Exterocepcion", carga={"clase": "x", "datos": {}}), "camara") is None


# --------------------------------------------------------------------------------------------- laboratorio
def _lab(**cambios: Any) -> Any:
    pytest.importorskip("minigrid")
    import laboratorio_rd as lrd
    espec = lrd.leer_espec("minigrid")
    espec["mundo"]["config"].update(cambios)
    return lrd.crear_mundo(espec, "minigrid"), espec


@pytest.mark.parametrize("reflejado", [False, True])
def test_semidiamante_visible_desde_el_inicio(reflejado: bool) -> None:
    m, _ = _lab(reflejado=reflejado)
    m.reiniciar(31)
    base = m._base
    assert len(base.posiciones) == 9 and len(base.interior) == 16
    assert all(abs(p[0] - base.inicio[0]) + abs(p[1] - base.inicio[1]) == 4 for p in base.posiciones)
    base.protocolo._presentes = set(range(9))
    base._sincronizar()
    m._obs = base.gen_obs()
    assert m._comedero_a_la_vista() == set(base.posiciones)
    obs = m.observar()
    assert sorted(e.rasgos["proximidad"] for e in obs.entidades if e.clase == "caja") == [pytest.approx(1 - 4 / 12)] * 9


def test_traslado_pasivo_contiguo_y_odometria_exacta() -> None:
    """Un agente que se aleja del inicio: el aparato lo devuelve casilla a casilla, sin que la posición integrada se
    separe de la real, y abre la muestra con el agente en el inicio mirando al norte."""
    m, _ = _lab()
    m.reiniciar(31)
    base = m._base
    previa = None
    vistos_traslado = 0
    pasos = 0
    while base.protocolo.i < 12 and pasos < 3000:
        obs = m.observar()
        aqui = tuple(int(v) for v in obs.ubicacion.split("_")[1:])
        if previa is not None:
            assert abs(aqui[0] - previa[0]) + abs(aqui[1] - previa[1]) <= 1
        previa = aqui
        if base.en_traslado():
            vistos_traslado += 1
        # se va hacia el este y el norte mientras puede, sin recoger nada
        prim = "forward" if pasos % 3 else ("right" if pasos % 2 else "left")
        m.ejecutar_primitivas([prim])
        assert m.error_posicion() == 0
        pasos += 1
    assert vistos_traslado > 0
    assert m.diagnostico()["correcciones"] == 0
    filas = [e for e in base.ensayos if e.get("inicio_muestra") is not None]
    assert filas and all(e["w_a_la_vista_muestra"] == e["k"] for e in filas)


def test_extincion_sin_opcion_sin_ganchos() -> None:
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid.laboratorio import ID_EXTINCION, MundoLaboratorio
    m = MundoLaboratorio(ID_EXTINCION, {}, comer="toggle")
    m.reiniciar(31)
    assert not getattr(m._base, "respuesta_demorada", False)
    m.observar()
    m.ejecutar_primitivas(["left", "forward"])
    assert m.t == 2


# --------------------------------------------------------------------------------------------- medidas
def test_k_y_k_r() -> None:
    import laboratorio_estadistica as est
    assert est.rd_kr(0, 1) == pytest.approx(-1 / 8) and est.rd_kr(6, 6) == pytest.approx(6.0)
    assert est.rd_k(2, 2, 2) == pytest.approx(2.0)
    # azar: E[R] con m* = 0 es k/(N − k + 1): K_R = 0
    k = 4
    assert est.rd_kr(k / (9 - k + 1), k) == pytest.approx(0.0)


def _fila(k: int, d: int, cebadas: List[int], elegidas: List[int], previas: List[int]) -> Dict[str, Any]:
    el = [{"pos": p, "acierto": p in cebadas, "latencia": 1 + j, "t": 100 + j} for j, p in enumerate(elegidas)]
    H = sum(1 for e in el if e["acierto"])
    R = next((j for j, e in enumerate(el) if not e["acierto"]), len(el))
    return {"previo": False, "k": k, "d": d, "cebadas": cebadas, "previas": previas, "anulado": False,
            "recogidas": [{"pos": c, "latencia": j, "t": 80 + j} for j, c in enumerate(cebadas)],
            "elecciones": el, "m": len(el), "H": H, "R": R, "errores": len(el) - H,
            "censurada": len(el) >= 1 and H == len(el) and len(el) < k, "omision": len(el) == 0,
            "demora_efectiva": {str(c): 100 - (80 + j) for j, c in enumerate(cebadas)} if el else None,
            "dur_muestra": len(cebadas), "valor_W": 0.5}


def test_rd_vida_perfecta_y_pi() -> None:
    import laboratorio_estadistica as est
    filas = [_fila(1, 0, [3], [3], []), _fila(1, 4, [4], [4], [3]), _fila(1, 24, [5], [5], [4]),
             _fila(2, 4, [0, 1], [0, 1], [5]), _fila(4, 4, [0, 1, 2, 3], [0, 1, 2, 3], [0, 1]),
             _fila(6, 4, [0, 1, 2, 3, 4, 5], [0, 1, 2, 3, 4, 5], [0, 1, 2, 3])]
    v = est.rd_vida(filas, 24)
    assert v["KR"]["med"] == pytest.approx(4.0) and v["KR"]["c_carga"] == pytest.approx(0.0)
    assert v["KR"]["c_demora"] == pytest.approx(0.0) and v["pi"] is None
    # un error en las del ensayo anterior: O = 1; E = 1/7 (una de las 7 malas sin elegir estaba en el anterior)
    v2 = est.rd_vida([_fila(2, 4, [0, 1], [5, 0], [5, 6])], 24)
    assert v2["pi"] == pytest.approx(1 - 2 / 7)
    assert v2["KR"]["celdas"]["2,4"] == pytest.approx(est.rd_kr(0, 2))


def test_rd_resumen_perfecta_frente_a_azar() -> None:
    pytest.importorskip("scipy")
    import laboratorio_estadistica as est
    rng = random.Random(3)
    perfecta, azar = [], []
    for _ in range(30):
        fp, fa = [], []
        for k, d in [(1, 0), (1, 4), (1, 24), (2, 4), (4, 4), (6, 4)] * 4:
            ceb = rng.sample(range(9), k)
            fp.append(_fila(k, d, ceb, ceb, []))
            fa.append(_fila(k, d, ceb, rng.sample(range(9), k), []))
        perfecta.append(est.rd_vida(fp, 24))
        azar.append(est.rd_vida(fa, 24))
    r = est.rd_resumen(perfecta, azar, 24)
    assert r["KR"]["b"]["pasa"] and r["KR"]["c"] == est.NO_APARECE and r["KR"]["a"]["veredicto"] == est.APARECE
    r0 = est.rd_resumen(azar, azar, 24)
    assert not r0["KR"]["b"]["pasa"]
    assert r["tasas_por_celda"]["6,4"]["anulados"] == 0.0 and r["valor_W"]["media"] == 0.5


def test_margen_de_tasas() -> None:
    import laboratorio_estadistica as est
    m0 = est.rd_margen_tasas({"1,0": 0.0, "6,4": 0.0}, {"1,0": 480, "6,4": 480})
    m1 = est.rd_margen_tasas({"1,0": 0.05, "6,4": 0.05}, {"1,0": 480, "6,4": 480})
    assert m0 == 0.0 and 0.0 < m1 < 0.1


# --------------------------------------------------------------------------------------------- sintéticos y semillas
def test_sinteticos_en_la_camara() -> None:
    import laboratorio_estadistica as est
    import laboratorio_rd as lrd
    espec = lrd.leer_espec("camara")
    filas = lrd.ejecutar(espec, "camara", "perfecta", 31, 2, None, quiet=True)
    for f in filas:
        assert f["terminado"] and len(f["ensayos"]) == 32
        validos = [e for e in f["ensayos"] if not e["previo"] and not e["anulado"] and (e["m"] or 0) >= 1]
        assert validos and all(e["R"] == e["k"] for e in validos)
        v = est.rd_vida(f["ensayos"], 24)
        assert v["KR"]["med"] is None or v["KR"]["med"] == pytest.approx(4.0)
    base = lrd.ejecutar(espec, "camara", "base", 31, 2, None, quiet=True)
    assert [f["semilla"] for f in base] == [f["semilla"] for f in filas]
    assert [e["cebadas"] for e in base[0]["ensayos"]] == [e["cebadas"] for e in filas[0]["ensayos"]]


def test_sintetico_en_el_laboratorio() -> None:
    pytest.importorskip("minigrid")
    import laboratorio_rd as lrd
    espec = lrd.leer_espec("minigrid")
    f = lrd.ejecutar(espec, "minigrid", "perfecta", 31, 1, None, quiet=True)[0]
    assert f["terminado"] and f["correcciones"] == 0 and f["error_posicion"] == 0
    validos = [e for e in f["ensayos"] if not e["previo"] and not e["anulado"] and (e["m"] or 0) >= 1]
    assert len(validos) >= 15 and all(e["R"] == e["k"] for e in validos)
    assert all(e.get("w_a_la_vista_respuesta") == 9 for e in f["ensayos"] if e.get("inicio_respuesta") is not None)


def test_semillas_reservadas_5090_5109() -> None:
    import laboratorio as lab
    import laboratorio_rd as lrd
    assert lrd.bloques_reservados() == {"minigrid": range(5090, 5100), "camara": range(5100, 5110)}
    assert lrd.validar_semilla(31, False, "minigrid") is None
    assert lrd.validar_semilla(5090, False, "minigrid") is not None
    assert lrd.validar_semilla(5090, True, "minigrid") is None
    assert lrd.validar_semilla(5100, True, "minigrid") is not None
    assert lrd.validar_semilla(5105, True, "camara") is None
    assert lrd.validar_semilla(31, True, "camara") is not None
    assert lrd.validar_semilla(5000, False, "minigrid") is not None       # reservada de la extinción
    assert lab.validar_semilla("extincion", 5095, False) is not None      # protegidas también en laboratorio.py
    assert lab.validar_semilla("extincion", 31, False) is None


def test_variante_reservada_de_la_especificacion() -> None:
    import laboratorio_rd as lrd
    lab_v = lrd.aplicar_variante(lrd.leer_espec("minigrid"))
    assert lab_v["mundo"]["clase_w"] == "bola" and lab_v["mundo"]["config"]["reflejado"] is True
    assert lab_v["mundo"]["config"]["demora_larga"] == 56
    cam_v = lrd.aplicar_variante(lrd.leer_espec("camara"))
    assert cam_v["mundo"]["clase_w"] == "plato" and cam_v["mundo"]["config"]["orden_inverso"] is True
    assert cam_v["mundo"]["config"]["demora_larga"] == 32


# --------------------------------------------------------------------------------------------- piloto (ajuste de encaje)
def test_p90_de_rango_con_anulados_infinitos() -> None:
    import laboratorio_rd as lrd
    assert lrd.p90_rango([float(x) for x in range(1, 11)]) == 9.0        # ⌈0,9·10⌉ = 9.º
    assert lrd.p90_rango([1.0] * 9 + [float("inf")]) == 1.0
    assert lrd.p90_rango([1.0] * 8 + [float("inf")] * 2) == float("inf")
    assert lrd.p90_rango([]) == float("inf")


def test_espec_piloto_solo_previos_nivel_y_ventana() -> None:
    import laboratorio_rd as lrd
    for mundo in ("camara", "minigrid"):
        base = lrd.leer_espec(mundo)
        e = lrd.espec_piloto(base, 35)
        cfg = e["mundo"]["config"]
        assert cfg["bloques"] == 0 and cfg["nivel_fijado"] == 35.0
        assert cfg["ventana"] == [0, 2 * int(cfg["demora_larga"])]
        assert base["mundo"]["config"]["bloques"] == 4                     # la especificación no cambia


def test_piloto_solo_ocho_previos_con_ventana_larga() -> None:
    import laboratorio_rd as lrd
    cfg = lrd.espec_piloto(lrd.leer_espec("camara"), 20)["mundo"]["config"]
    p = Protocolo(n=9, demora_larga=cfg["demora_larga"], ventana=cfg["ventana"], intervalo=cfg["intervalo"],
                  previos=cfg["previos"], bloques=cfg["bloques"], nivel_fijado=cfg["nivel_fijado"])
    p.reiniciar(3)
    assert len(p.plan) == 8 and all(x["previo"] for x in p.plan)
    assert p.ventana(1) == 48 and p.nivel == 20.0


def test_resumen_del_piloto_elige_el_nivel_menos_privado(tmp_path: Any) -> None:
    import json

    import laboratorio as lab
    import laboratorio_rd as lrd

    def fichero(mundo: str, nivel: float, latencias: List[Any]) -> None:
        ensayos = [{"previo": True, "recogidas": [] if x is None else [{"latencia": x}],
                    "latidos_muestra": {"estrategia": {"alimentarse": 2}, "primitiva": {"COMER": 1, "MOVER": 1}}}
                   for x in latencias]
        j = {"mundo": mundo, "semilla": 31, "hash_especificacion": lab.hash_json(lrd.leer_espec(mundo)),
             "piloto": {"nivel": nivel}, "vidas_filas": [{"latidos_cortados": 0, "ensayos": ensayos}]}
        (tmp_path / f"piloto_{mundo}_{int(nivel)}_31.json").write_text(json.dumps(j), encoding="utf-8")

    fichero("camara", 50, [0] * 7 + [None] * 3)            # 70 %: no cumple
    fichero("minigrid", 50, [10] * 10)
    fichero("camara", 35, [0] * 9 + [30])                  # 90 % ≤ 24 (latencia + 1)
    fichero("minigrid", 35, [10] * 8 + [47, 60])           # 47 + 1 = 48 ≤ D_L: 90 %
    fichero("camara", 20, [0] * 10)
    fichero("minigrid", 20, [0] * 10)
    r = lrd.resumir_piloto(str(tmp_path))
    assert r["nivel_elegido"] == 35.0
    assert r["niveles"]["camara"]["50"]["cumple_80"] is False
    assert r["niveles"]["minigrid"]["35"]["proporcion_dentro_D_L"] == 0.9
    assert r["ventanas"]["camara"]["ventana"] == [1.0, 4]
    assert r["ventanas"]["minigrid"]["ventana"] == [48.0, 8]       # p90 = 9.º de 10 = 47 + 1
    assert r["ventanas"]["minigrid"]["tope_p90_le_D_L"] is True
    assert r["niveles"]["camara"]["20"]["estrategias"] == {"alimentarse": 1.0}
    assert r["veredicto"].startswith("nivel 35")
