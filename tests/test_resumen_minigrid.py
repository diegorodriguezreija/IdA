"""Tests de ``herramientas/resumen_minigrid.py`` (PROTOCOLO_MINIGRID.md, apartados 5 a 7) y de las reservas de
``herramientas/evaluar_minigrid.py``.

Origen de los valores de prueba:
- Newcombe (1998a), 56/70 frente a 48/80: IC de la diferencia [0,0524; 0,3339], publicado en el artículo (método 10).
- Wilson: propiedad que lo define (en cada límite, el estadístico de puntuación vale z), no un valor publicado.
- Newcombe (1998b): sin valor publicado; propiedades verificables (simetría, 0 discordantes, límites en [−1, 1],
  acuerdo con Wald para n grande).
- McNemar exacto: valores calculados a mano con la binomial(b + c, 1/2).
"""

import math
import random
from typing import Any, Dict, List, Optional

import pytest

from herramientas import evaluar_minigrid as ev
from herramientas import resumen_minigrid as rm

Z = rm.Z


# ---------------------------------------------------------------- Wilson


@pytest.mark.parametrize("x,n", [(0, 20), (1, 29), (15, 148), (81, 263), (50, 50), (27, 50)])
def test_wilson_invierte_la_prueba_de_puntuacion(x: int, n: int) -> None:
    p = x / n
    lo, hi = rm.wilson(x, n)
    assert 0.0 <= lo <= p <= hi <= 1.0
    for lim in (lo, hi):
        if 0.0 < lim < 1.0:
            assert abs(abs(p - lim) / math.sqrt(lim * (1 - lim) / n) - Z) < 1e-9


def test_wilson_extremos() -> None:
    assert rm.wilson(0, 20)[0] == 0.0
    assert rm.wilson(20, 20)[1] == 1.0
    assert rm.wilson(0, 20)[1] == pytest.approx(1 - rm.wilson(20, 20)[0])


# ---------------------------------------------------------------- Newcombe 1998a


def test_newcombe_1998a_ejemplo_publicado() -> None:
    d, lo, hi = rm.newcombe_independientes(56, 70, 48, 80)
    assert d == pytest.approx(0.2)
    assert round(lo, 4) == 0.0524
    assert round(hi, 4) == 0.3339


def test_newcombe_1998a_antisimetria() -> None:
    d, lo, hi = rm.newcombe_independientes(30, 50, 300, 400)
    d2, lo2, hi2 = rm.newcombe_independientes(300, 400, 30, 50)
    assert d2 == pytest.approx(-d) and lo2 == pytest.approx(-hi) and hi2 == pytest.approx(-lo)


# ---------------------------------------------------------------- Newcombe 1998b


def test_newcombe_1998b_simetria() -> None:
    for a, b, c, d in [(36, 12, 2, 0), (5, 5, 4, 0), (300, 30, 10, 60), (0, 3, 1, 0)]:
        dif, lo, hi = rm.newcombe_pareadas(a, b, c, d)
        dif2, lo2, hi2 = rm.newcombe_pareadas(a, c, b, d)
        assert dif2 == pytest.approx(-dif)
        assert lo2 == pytest.approx(-hi) and hi2 == pytest.approx(-lo)


def test_newcombe_1998b_sin_discordantes() -> None:
    for a, d in [(400, 0), (0, 400), (200, 200), (390, 10)]:
        dif, lo, hi = rm.newcombe_pareadas(a, 0, 0, d)
        assert dif == 0.0
        assert lo <= 0.0 <= hi
        assert lo == pytest.approx(-hi)


@pytest.mark.parametrize("tabla", [(0, 10, 0, 0), (0, 0, 10, 0), (10, 0, 0, 0), (0, 0, 0, 10), (1, 9, 0, 0),
                                   (0, 400, 0, 0), (36, 12, 2, 0), (5, 5, 4, 0)])
def test_newcombe_1998b_limites_dentro(tabla: tuple) -> None:
    dif, lo, hi = rm.newcombe_pareadas(*tabla)
    assert -1.0 <= lo <= dif <= hi <= 1.0


def test_newcombe_1998b_acuerdo_con_wald_para_n_grande() -> None:
    a, b, c, d = 400_000, 100_000, 50_000, 450_000
    n = a + b + c + d
    dif, lo, hi = rm.newcombe_pareadas(a, b, c, d)
    se = math.sqrt((b + c) - (b - c) ** 2 / n) / n
    assert dif == pytest.approx((b - c) / n)
    assert lo == pytest.approx(dif - Z * se, abs=2e-4)
    assert hi == pytest.approx(dif + Z * se, abs=2e-4)


def test_phi_corregida() -> None:
    assert rm.phi_corregida(10, 0, 0, 0) == 0.0          # un margen es 0
    n = 20
    # AD − BC = 100 > n/2: el numerador pierde n/2
    assert rm.phi_corregida(10, 0, 0, 10) == pytest.approx((100 - n / 2) / math.sqrt(10 * 10 * 10 * 10))
    assert rm.phi_corregida(1, 1, 1, 1) == 0.0           # AD − BC = 0
    assert rm.phi_corregida(0, 5, 5, 0) == pytest.approx(-1.0)   # AD < BC: sin corrección


# ---------------------------------------------------------------- McNemar


def test_mcnemar_exacto() -> None:
    assert rm.mcnemar_exacto(0, 0) == 1.0
    assert rm.mcnemar_exacto(5, 5) == 1.0
    assert rm.mcnemar_exacto(12, 2) == pytest.approx(2 * (1 + 14 + 91) / 2 ** 14)
    assert rm.mcnemar_exacto(2, 12) == rm.mcnemar_exacto(12, 2)
    assert rm.mcnemar_exacto(6, 0) == pytest.approx(2 / 64)
    assert rm.mcnemar_exacto(5, 0) == pytest.approx(2 / 32)


# ---------------------------------------------------------------- JSON sintéticos


def _json(semilla: int, conf: str, tareas: Dict[str, List[bool]], ruta: str = "", **extra: Any) -> Dict[str, Any]:
    base = {"semilla": semilla, "configuracion": conf, "plazo_logico": None if conf == "azar" else 40.0,
            "latidos_por_paso": 20, "herencia": False, "_ruta": ruta or f"{conf}_{semilla}.json"}
    base["episodios"] = max((len(v) for v in tareas.values()), default=0)
    base["entornos"] = [{"entorno": t, "por_episodio": [{"semilla": semilla * 1_000_000 + k, "exito": e}
                                                        for k, e in enumerate(exitos)]}
                        for t, exitos in tareas.items()]
    base.update(extra)
    return base


TAREAS = rm.tareas_desarrollo()


def _todas(conf: str, semilla: int, n: int, exitos: int, especial: Optional[Dict[str, int]] = None) -> Dict[str, Any]:
    esp = especial or {}
    return _json(semilla, conf, {t: [i < esp.get(t, exitos) for i in range(n)] for t in TAREAS})


def test_emparejar_por_semilla_de_episodio() -> None:
    ref = [{"semilla": s, "exito": e} for s, e in [(1, True), (2, False), (3, True), (4, False)]]
    nueva = [{"semilla": s, "exito": e} for s, e in [(4, True), (3, True), (2, False), (1, False)]]
    random.Random(0).shuffle(nueva)
    assert rm.emparejar(ref, nueva) == (1, 1, 1, 1)   # a: 3; b: 4; c: 1; d: 2


def test_emparejar_rechaza_episodios_distintos() -> None:
    with pytest.raises(rm.ErrorProtocolo):
        rm.emparejar([{"semilla": 1, "exito": True}], [{"semilla": 2, "exito": True}])


def test_configuracion_distinta_se_rechaza() -> None:
    a = _json(41, "manual", {"X": [True]}, "a.json")
    b = _json(42, "manual", {"X": [True]}, "b.json", latidos_por_paso=5)
    with pytest.raises(rm.ErrorProtocolo, match="latidos_por_paso"):
        rm.comprobar_configuracion([a, b])
    c = _json(42, "manual", {"X": [True]}, "c.json", plazo_logico=20.0)
    with pytest.raises(rm.ErrorProtocolo, match="plazo_logico"):
        rm.comprobar_configuracion([a, c])
    d = _json(42, "manual", {"X": [True]}, "d.json")
    del d["herencia"]
    with pytest.raises(rm.ErrorProtocolo, match="herencia"):
        rm.comprobar_configuracion([a, d])
    # distinta del apartado 2 aunque igual entre sí
    e = _json(41, "manual", {"X": [True]}, "e.json", plazo_logico=20.0)
    with pytest.raises(rm.ErrorProtocolo, match="apartado 2"):
        rm.comprobar_configuracion([c, e])
    # el azar no lleva plazo lógico
    rm.comprobar_configuracion([a, _json(41, "azar", {"X": [True]}, "z.json")])


def test_sobreajuste_veredictos() -> None:
    dev = [_todas("manual", 31, 50, 50, {TAREAS[0]: 50, TAREAS[1]: 50, TAREAS[2]: 5})]
    # TAREAS[0]: 100 % frente a 75 % → SOBREAJUSTE. TAREAS[1]: 100 % frente a 95 % → NO (caída < 10).
    # TAREAS[2]: 10 % (5/50) frente a 0 % (0/400): caída de 10 puntos con IC por encima de 0 → SOBREAJUSTE
    val = [_todas("manual", s, 200, 200, {TAREAS[0]: 150, TAREAS[1]: 190, TAREAS[2]: 0}) for s in (41, 42)]
    texto, res = rm.sobreajuste(dev, val)
    por = {r["entorno"]: r for r in res["tareas"]}
    assert por[TAREAS[0]]["veredicto"] == "SOBREAJUSTE"
    assert por[TAREAS[0]]["validacion"] == (300, 400)
    assert por[TAREAS[1]]["veredicto"] == "NO"
    assert por[TAREAS[2]]["veredicto"] == "SOBREAJUSTE"
    assert por[TAREAS[3]]["veredicto"] == "NO"
    assert res["veredicto"] == "SOBREAJUSTE"
    assert TAREAS[0] in res["marcadas"] and TAREAS[1] not in res["marcadas"]
    assert "SOBREAJUSTE" in texto


def test_sobreajuste_caida_grande_pero_no_significativa() -> None:
    # 5/10 frente a 160/400: caída de 10 puntos, pero el IC incluye el 0 → NO
    dev = [_json(31, "manual", {t: [i < 5 for i in range(10)] for t in TAREAS})]
    val = [_json(s, "manual", {t: [i < 80 for i in range(200)] for t in TAREAS}) for s in (41, 42)]
    _, res = rm.sobreajuste(dev, val)
    r = res["tareas"][0]
    assert r["caida"] == pytest.approx(0.10)
    assert r["ic"][0] < 0 and r["veredicto"] == "NO"
    assert res["veredicto"] == "SIN SOBREAJUSTE"


def test_sobreajuste_incompleto_y_semillas() -> None:
    dev = [_json(31, "manual", {TAREAS[0]: [True] * 50})]
    val = [_json(41, "manual", {TAREAS[0]: [True] * 200})]
    _, res = rm.sobreajuste(dev, val)
    assert res["veredicto"] == "INCOMPLETA"
    with pytest.raises(rm.ErrorProtocolo):
        rm.sobreajuste([_json(32, "manual", {TAREAS[0]: [True]})], val)       # desarrollo debe ser la 31
    with pytest.raises(rm.ErrorProtocolo):
        rm.sobreajuste(dev, [_json(3000, "manual", {TAREAS[0]: [True]})])     # reservada
    with pytest.raises(rm.ErrorProtocolo):
        rm.sobreajuste(dev, [_json(32, "manual", {TAREAS[0]: [True]})])       # 32 no es de validación


def test_pareada_veredictos() -> None:
    ref = [_todas("manual", s, 200, 100) for s in (41, 42)]
    nueva = [_todas("manual", s, 200, 100, {TAREAS[6]: 160, TAREAS[5]: 70}) for s in (41, 42)]
    _, res = rm.pareada(ref, nueva, objetivo=TAREAS[6])
    por = {r["entorno"]: r for r in res["tareas"]}
    assert por[TAREAS[6]]["veredicto"] == "MEJORA"
    assert por[TAREAS[6]]["tabla"] == (200, 120, 0, 80)
    assert por[TAREAS[5]]["veredicto"] == "INFERIOR"
    assert por[TAREAS[0]]["veredicto"] == "NO INFERIOR"
    assert res["veredicto"] == "NO CUMPLE"
    nueva_ok = [_todas("manual", s, 200, 100, {TAREAS[6]: 160}) for s in (41, 42)]
    _, res = rm.pareada(ref, nueva_ok, objetivo=TAREAS[6])
    assert res["veredicto"] == "CUMPLE"
    _, res = rm.pareada(ref, ref)
    assert res["veredicto"] == "CUMPLE" and all(r["veredicto"] == "NO INFERIOR" for r in res["tareas"])


@pytest.mark.parametrize("mejora,no_inferior,b,c,p,hi,esperado", [
    (True, True, 30, 5, 0.0001, 0.1, "MEJORA"),
    (False, True, 5, 5, 1.0, 0.03, "NO INFERIOR"),
    (False, False, 5, 30, 0.0001, -0.02, "INFERIOR"),        # límite superior < 0
    (False, False, 40, 60, 0.04, 0.004, "INFERIOR"),         # p < 0,05 con menos éxitos, aunque el IC toque el 0
    (False, False, 60, 40, 0.04, 0.09, "NO CONCLUYENTE"),    # p < 0,05 pero con más éxitos: no es inferior
    (False, False, 38, 42, 0.74, 0.034, "NO CONCLUYENTE"),   # el IC cruza el margen de −5 sin ser inferior
])
def test_veredicto_pareado(mejora: bool, no_inferior: bool, b: int, c: int, p: float, hi: float, esperado: str) -> None:
    assert rm.veredicto_pareado(mejora, no_inferior, b, c, p, hi) == esperado


def test_pareada_no_concluyente_cuenta_como_no_cumple() -> None:
    """Pocos pares con discordantes equilibrados: el IC cruza −5 puntos sin ser inferior. La puerta no se cumple (hasta la
    ampliación), pero el veredicto de la tarea es NO CONCLUYENTE, no INFERIOR."""
    ref = [_todas("manual", s, 10, 5) for s in (41, 42)]
    nueva = [_todas("manual", s, 10, 5, {TAREAS[0]: 4}) for s in (41, 42)]
    texto, res = rm.pareada(ref, nueva)
    por = {r["entorno"]: r for r in res["tareas"]}
    assert por[TAREAS[0]]["veredicto"] == "NO CONCLUYENTE"
    assert res["veredicto"] == "NO CUMPLE" and "no concluyente en" in texto


def _fila(conf: str, tarea: str, veredicto: str, p: float) -> dict:
    return {"configuracion": conf, "entorno": tarea, "veredicto": veredicto, "p": p}


def test_coste_tolerado_con_mejora_en_otra_tarea() -> None:
    filas = [_fila("manual", TAREAS[6], "NO CONCLUYENTE", 0.19), _fila("sin_manual", TAREAS[3], "NO INFERIOR", 1.0)]
    _, res = rm.veredicto_ampliacion(filas, ["manual/MiniGrid-FourRooms-v0"])
    assert res["veredicto"] == "CUMPLE" and res["tolerados"] == [f"manual/{TAREAS[6]}"]


def test_coste_tolerado_no_vale_sin_mejora_ni_con_la_propia() -> None:
    filas = [_fila("manual", TAREAS[6], "NO CONCLUYENTE", 0.19)]
    assert rm.veredicto_ampliacion(filas, [])[1]["veredicto"] == "NO CUMPLE"
    assert rm.veredicto_ampliacion(filas, [f"manual/{TAREAS[6]}"])[1]["veredicto"] == "NO CUMPLE"   # la mejora, en otra


def test_inferior_bloquea_siempre() -> None:
    filas = [_fila("sin_manual", TAREAS[2], "INFERIOR", 0.016)]
    _, res = rm.veredicto_ampliacion(filas, ["manual/MiniGrid-FourRooms-v0"])
    assert res["veredicto"] == "NO CUMPLE" and res["bloquean"] == [f"sin_manual/{TAREAS[2]}"]


def test_tercer_par_de_validacion() -> None:
    ref = [_todas("manual", s, 200, 100) for s in (51, 52)]
    _, res = rm.pareada(ref, ref)
    assert res["veredicto"] == "CUMPLE"


def test_pareada_rechaza_semillas_distintas() -> None:
    ref = [_todas("manual", 41, 10, 5)]
    with pytest.raises(rm.ErrorProtocolo):
        rm.pareada(ref, [_todas("manual", 42, 10, 5)])


def test_pareada_m6() -> None:
    ref = [_todas("manual", s, 200, 100) for s in (41, 42)]
    nueva = [*ref, *[_todas("sin_manual", s, 200, 60, {TAREAS[1]: 12}) for s in (41, 42)],
             *[_todas("azar", s, 200, 10) for s in (41, 42)]]
    _, res = rm.pareada(ref, nueva, m6=True)
    assert res["m6"][TAREAS[0]] is True       # 30 % frente a 5 %
    assert res["m6"][TAREAS[1]] is False      # 6 % frente a 5 %


def test_main_se_niega_con_configuraciones_distintas(tmp_path: Any, capsys: Any) -> None:
    import json
    a = _json(41, "manual", {"X": [True]})
    b = _json(42, "manual", {"X": [True]}, latidos_por_paso=5)
    rutas = []
    for i, d in enumerate((a, b)):
        p = tmp_path / f"{i}.json"
        p.write_text(json.dumps({k: v for k, v in d.items() if k != "_ruta"}), encoding="utf-8")
        rutas.append(str(p))
    assert rm.main(["pareada", "--referencia", rutas[0], "--nueva", rutas[1]]) == 2
    assert "latidos_por_paso" in capsys.readouterr().err


# ---------------------------------------------------------------- muestra (PUERTAS_CONDUCTA.md, apartado 3)


def test_pares_fase2_caso_a_mano() -> None:
    # d = 0,30: (1,96 + 1,75)² · 0,30 / 0,05² = 13,7641 · 0,30 / 0,0025 = 1651,69 → 1652 pares;
    # 1652 / 2 = 826 por semilla → 900 (múltiplo de 100 hacia arriba) → 1800 pares
    assert rm.pares_fase2(0.30, 2) == (1652, 900)


def test_pares_fase2_minimo_y_maximo() -> None:
    # d por debajo del mínimo cuenta como 0,05: 13,7641 · 0,05 / 0,0025 = 275,28 → 276 → 138 por semilla → 200
    assert rm.pares_fase2(0.02, 2) == (276, 200)
    assert rm.pares_fase2(0.0, 2) == rm.pares_fase2(0.05, 2)
    # d = 0,95: 13,7641 · 0,95 / 0,0025 = 5230,36 → 5231 → 2616 por semilla → 2700, con el máximo de 1000 por semilla
    assert rm.pares_fase2(0.95, 2) == (5231, 1000)


def test_pares_fase2_cuatro_semillas_con_el_tope_de_2000_pares() -> None:
    # Cierre de la fase (81–84): d = 0,30 → 1652 pares → 413 por semilla → 500 (2000 pares, justo el tope)
    assert rm.pares_fase2(0.30, 4) == (1652, 500)
    # d = 0,20: 13,7641 · 0,20 / 0,0025 = 1101,13 → 1102 → 275,5 por semilla → 300 (1200 pares)
    assert rm.pares_fase2(0.20, 4) == (1102, 300)
    # d = 0,95: 5231 pares → 1308 por semilla → 1400, con el tope de 2000 pares en total → 500 por semilla
    assert rm.pares_fase2(0.95, 4) == (5231, 500)


def _tabla_por_semilla(a: int, b: int, c: int, d: int) -> tuple:
    """Éxitos (referencia, nueva) de una semilla con la tabla pareada (a, b, c, d) dada (b: solo la nueva)."""
    ref = [True] * a + [True] * c + [False] * b + [False] * d
    nueva = [True] * a + [False] * c + [True] * b + [False] * d
    return ref, nueva


def test_muestra_amplia_solo_las_no_concluyentes() -> None:
    ref_ok, nueva_ok = _tabla_por_semilla(70, 28, 32, 70)      # por semilla; con las dos, b = 56, c = 64, n = 400
    ref = [_json(s, "manual", {t: (ref_ok if t == TAREAS[0] else [i < 100 for i in range(200)]) for t in TAREAS})
           for s in (43, 44)]
    nueva = [_json(s, "manual", {t: (nueva_ok if t == TAREAS[0] else [i < 100 for i in range(200)]) for t in TAREAS})
             for s in (43, 44)]
    texto, res = rm.muestra(ref, nueva)
    por = {r["entorno"]: r for r in res["tareas"]}
    t0 = por[TAREAS[0]]
    assert t0["veredicto"] == "NO CONCLUYENTE"
    assert t0["pares_fase1"] == 400 and t0["discordantes"] == 120 and t0["d"] == pytest.approx(0.30)
    assert (t0["n"], t0["por_semilla"], t0["pares_fase2"]) == (1652, 900, 1800)
    assert all(por[t]["veredicto"] == "NO INFERIOR" and "por_semilla" not in por[t] for t in TAREAS[1:])
    assert [f["entorno"] for f in res["ampliar"]] == [TAREAS[0]]
    assert "900 episodios por semilla" in texto


def test_muestra_sin_fase_2_y_main(tmp_path: Any, capsys: Any) -> None:
    import json
    ref = [_todas("manual", s, 200, 100) for s in (43, 44)]
    _, res = rm.muestra(ref, ref)
    assert res["ampliar"] == []
    rutas = []
    for i, d in enumerate(ref):
        p = tmp_path / f"{i}.json"
        p.write_text(json.dumps({k: v for k, v in d.items() if k != "_ruta"}), encoding="utf-8")
        rutas.append(str(p))
    salida = tmp_path / "muestra.md"
    assert rm.main(["muestra", "--referencia", *rutas, "--nueva", *rutas, "--salida", str(salida)]) == 0
    assert "Sin fase 2" in salida.read_text(encoding="utf-8")
    capsys.readouterr()


def test_semillas_de_los_bloques_de_conducta_son_de_validacion() -> None:
    for s in (43, 44, 45, 46, 47, 48, 53, 54, 55, 56, 57, 58, 59, 60, 81, 82, 83, 84):
        assert s in rm.SEMILLAS_VALIDACION
    assert not set(rm.SEMILLAS_VALIDACION) & {31, 32, 33}


# ---------------------------------------------------------------- evaluar_minigrid: reservas


@pytest.mark.parametrize("semilla", [3000, 3005, 3009])
def test_evaluar_rechaza_semillas_reservadas(semilla: int) -> None:
    with pytest.raises(SystemExit) as e:
        ev.main(["--semilla", str(semilla), "--episodios", "1", "--quiet"])
    assert e.value.code == 2


@pytest.mark.parametrize("tarea", ev.TAREAS_RESERVADAS)
def test_evaluar_rechaza_tareas_reservadas_sin_opcion(tarea: str) -> None:
    with pytest.raises(SystemExit) as e:
        ev.main(["--entorno", tarea, "--episodios", "1", "--semilla", "31", "--quiet"])
    assert e.value.code == 2


def test_tareas_reservadas_del_protocolo() -> None:
    assert set(ev.TAREAS_RESERVADAS) == {
        "MiniGrid-MultiRoom-N2-S4-v0", "MiniGrid-DoorKey-16x16-v0", "MiniGrid-KeyCorridorS3R3-v0",
        "MiniGrid-LavaCrossingS9N1-v0", "MiniGrid-MemoryS13Random-v0", "MiniGrid-ObstructedMaze-1Dl-v0",
        "MiniGrid-BlockedUnlockPickup-v0", "MiniGrid-LockedRoom-v0",
        "MiniGrid-LavaCrossingS9N2-v0"}
    en_niveles = {t for tareas in ev.NIVELES.values() for t in tareas}
    assert not en_niveles & set(ev.TAREAS_RESERVADAS)
    assert list(ev.RESERVADAS) == list(range(3000, 3010)) + list(range(3100, 3110)) + list(range(3110, 3120))
