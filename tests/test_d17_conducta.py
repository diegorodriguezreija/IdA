"""D17 de conducta en ``herramientas/resumen_evaluacion.py`` (``docs/PUERTAS_CONDUCTA.md``, apartado 4).

Casos:
- Holm con un caso hecho a mano (p = 0,01; 0,04; 0,03; 0,005 → 0,03; 0,06; 0,06; 0,02).
- Efecto nulo sintético: la nueva es la referencia con un 10 % de episodios sustituidos por otros de la misma
  distribución. Cumple con los dos alcances y ningún logro cambia según Holm.
- Caída clara: la nueva pierde ``collect_coal`` en la mitad de los episodios en que lo consigue la referencia. No
  cumple y ``collect_coal`` sale como logro que baja con p de Holm < 0,05.
- La regla: media mínima −0,3 pp y margen por alcance (−1,5 por paso, −1,0 por fase).
- Sin parada temprana: menos de 100 000 pasos o un número de semillas distinto del alcance se rechazan.
"""

import os
import random
import sys
from typing import Any, Dict, List, Tuple

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import resumen_evaluacion as re_  # noqa: E402

PROB = dict(zip(re_.LOGROS_CRAFTER, (0.55, 0.0, 0.95, 0.05, 0.9, 0.8, 0.98, 0.1, 0.6, 0.7, 0.05, 0.0, 0.0,
                                     0.4, 0.3, 0.85, 0.6, 0.35, 0.8, 0.7, 0.9, 0.75), strict=True))
N_BOOT = 300


def _episodio(rnd: random.Random) -> Dict[str, Any]:
    return {"logros": [lg for lg, p in PROB.items() if rnd.random() < p]}


def _json(semilla: int, eps: List[Dict[str, Any]], pasos: int = 100_000) -> Dict[str, Any]:
    n = len(eps)
    return {"semilla_base": semilla, "contabilidad": "entorno", "pasos_entorno": pasos, "por_episodio": eps,
            "tasas_logros": {lg: 100.0 * sum(lg in ep["logros"] for ep in eps) / n for lg in re_.LOGROS_CRAFTER}}


def _pares(semillas: Tuple[int, ...], cambio: Any, n: int = 330) -> List[Tuple[Dict[str, Any], Dict[str, Any]]]:
    pares = []
    for s in semillas:
        rnd = random.Random(s)
        ref = [_episodio(rnd) for _ in range(n)]
        nueva = [cambio(ep, rnd) for ep in ref]
        pares.append((_json(s, ref), _json(s, nueva)))
    return pares


def _nulo(ep: Dict[str, Any], rnd: random.Random) -> Dict[str, Any]:
    return _episodio(rnd) if rnd.random() < 0.10 else {"logros": list(ep["logros"])}


def _sin_carbon(ep: Dict[str, Any], rnd: random.Random) -> Dict[str, Any]:
    quitar = "collect_coal" in ep["logros"] and rnd.random() < 0.5
    return {"logros": [lg for lg in ep["logros"] if not (quitar and lg == "collect_coal")]}


# ---------------------------------------------------------------- Holm


def test_holm_caso_a_mano() -> None:
    # ordenadas: d 0,005 (×4 = 0,02); a 0,01 (×3 = 0,03); c 0,03 (×2 = 0,06); b 0,04 (×1 = 0,04 → máx. 0,06)
    ajustadas = re_.holm({"a": 0.01, "b": 0.04, "c": 0.03, "d": 0.005})
    assert ajustadas == pytest.approx({"a": 0.03, "b": 0.06, "c": 0.06, "d": 0.02})


def test_holm_satura_en_1_y_es_monotona() -> None:
    assert re_.holm({"x": 0.5, "y": 0.6}) == {"x": 1.0, "y": 1.0}
    assert re_.holm({"solo": 0.02}) == {"solo": 0.02}
    p = {f"l{i}": v for i, v in enumerate((0.001, 0.2, 0.004, 0.03, 0.9))}
    aj = re_.holm(p)
    orden = sorted(p, key=p.get)
    assert all(aj[orden[i]] <= aj[orden[i + 1]] for i in range(len(orden) - 1))
    assert all(aj[k] >= p[k] for k in p)


def test_son_los_22_logros_de_crafter() -> None:
    assert len(re_.LOGROS_CRAFTER) == 22
    crafter = pytest.importorskip("crafter")
    assert set(re_.LOGROS_CRAFTER) == set(crafter.constants.achievements)


# ---------------------------------------------------------------- regla


def test_veredicto_regla_y_margen_por_alcance() -> None:
    paso = re_.ALCANCES_D17_CONDUCTA["paso"]["margen"]
    fase = re_.ALCANCES_D17_CONDUCTA["fase"]["margen"]
    assert (paso, fase) == (-1.5, -1.0)
    assert re_.ALCANCES_D17_CONDUCTA["paso"]["semillas"] == 3 and re_.ALCANCES_D17_CONDUCTA["fase"]["semillas"] == 7
    assert re_.veredicto_d17_conducta(0.0, -1.2, paso) == "CUMPLE"
    assert re_.veredicto_d17_conducta(0.0, -1.2, fase) == "NO CUMPLE"
    assert re_.veredicto_d17_conducta(-0.3, -1.5, paso) == "CUMPLE"          # en los dos bordes
    assert re_.veredicto_d17_conducta(-0.31, -0.5, paso) == "NO CUMPLE"      # media mínima
    assert re_.veredicto_d17_conducta(0.5, -1.51, paso) == "NO CUMPLE"


# ---------------------------------------------------------------- casos sintéticos


def test_efecto_nulo_cumple_en_los_dos_alcances() -> None:
    res = re_.evaluar_d17_conducta(_pares((31, 32, 33), _nulo), "paso", n_boot=N_BOOT)
    assert res["veredicto"] == "CUMPLE"
    assert res["margen"] == -1.5
    assert abs(res["delta"]) < 0.5 and res["ic"][0] <= res["delta"] <= res["ic"][1]
    assert res["cambios"] == [] and res["bajan"] == []
    assert len(res["logros"]) == 22
    assert res["episodios_pareados"] == 3 * 330
    res7 = re_.evaluar_d17_conducta(_pares(tuple(range(61, 68)), _nulo, n=150), "fase", n_boot=N_BOOT)
    assert res7["veredicto"] == "CUMPLE" and res7["margen"] == -1.0 and res7["cambios"] == []


def test_caida_clara_no_cumple_y_marca_el_logro() -> None:
    pares = _pares((31, 32, 33), _sin_carbon)
    res = re_.evaluar_d17_conducta(pares, "paso", n_boot=N_BOOT)
    assert res["veredicto"] == "NO CUMPLE"
    assert res["delta"] < re_.MEDIA_MINIMA_D17 and res["ic"][1] < 0     # Δ ≈ −0,8 pp con este caso
    carbon = res["logros"]["collect_coal"]
    assert carbon["b"] == 0 and carbon["c"] > 50
    assert carbon["p_holm"] < 0.05 and carbon["cambio"] and carbon["baja"]
    assert carbon["tasa_nueva"] == pytest.approx(carbon["tasa_ref"] + carbon["diferencia"])
    assert res["cambios"] == ["collect_coal"] and res["bajan"] == ["collect_coal"]
    tabla = re_.generar_tabla_d17_conducta([(f"ref_{s}", f"nueva_{s}") for s in (31, 32, 33)], res)
    assert "**NO CUMPLE**" in tabla and "diagnóstico obligatorio" in tabla and "`collect_coal`" in tabla


def test_rechaza_semillas_que_no_cuadran_con_el_alcance() -> None:
    with pytest.raises(ValueError, match="3 pares"):
        re_.evaluar_d17_conducta(_pares((31, 32), _nulo, n=20), "paso", n_boot=10)
    with pytest.raises(ValueError, match="distintas"):
        re_.evaluar_d17_conducta(_pares((31, 31, 32), _nulo, n=20), "paso", n_boot=10)
    with pytest.raises(ValueError, match="7 pares"):
        re_.evaluar_d17_conducta(_pares((31, 32, 33), _nulo, n=20), "fase", n_boot=10)
    with pytest.raises(ValueError, match="alcance"):
        re_.evaluar_d17_conducta(_pares((31, 32, 33), _nulo, n=20), "limpieza", n_boot=10)


def test_sin_parada_temprana() -> None:
    pares = _pares((31, 32, 33), _nulo, n=20)
    pares[1][1]["pasos_entorno"] = 60_000
    with pytest.raises(ValueError, match="parada temprana"):
        re_.evaluar_d17_conducta(pares, "paso", n_boot=10)


def test_main_d17_conducta(tmp_path: Any, monkeypatch: pytest.MonkeyPatch, capsys: Any) -> None:
    import json
    rutas = []
    for ref, nueva in _pares((31, 32, 33), _nulo, n=40):
        for nombre, d in (("ref", ref), ("nueva", nueva)):
            p = tmp_path / f"{nombre}_{d['semilla_base']}.json"
            p.write_text(json.dumps(d), encoding="utf-8")
            rutas.append(str(p))
    monkeypatch.setattr(sys, "argv", ["resumen_evaluacion.py", "--d17-conducta", *rutas, "--alcance", "paso"])
    assert re_.main() == 0
    salida = capsys.readouterr().out
    assert "D17 de conducta por paso" in salida and "p de Holm" in salida
    monkeypatch.setattr(sys, "argv", ["resumen_evaluacion.py", "--d17-conducta", *rutas, "--alcance", "fase"])
    assert re_.main() == 1
    assert "7 pares" in capsys.readouterr().out


def test_logros_con_n_pares_como_evaluar_d17() -> None:
    """``logros_d17_conducta`` (encargo 44, R1): con 3 pares da los mismos logros que ``evaluar_d17_conducta``; acepta
    también 7 y 2 pares, y rechaza semillas repetidas o ninguna."""
    pares = _pares((31, 32, 33), _sin_carbon, n=120)
    ref = re_.evaluar_d17_conducta(pares, "paso", n_boot=N_BOOT)
    solo = re_.logros_d17_conducta(pares, n_boot=N_BOOT)
    assert solo["logros"] == ref["logros"] and solo["cambios"] == ref["cambios"] and solo["bajan"] == ref["bajan"]
    assert solo["episodios_pareados"] == 3 * 120 and solo["semillas"] == [31, 32, 33]
    siete = re_.logros_d17_conducta(_pares(tuple(range(125, 132)), _sin_carbon, n=60), n_boot=N_BOOT)
    assert siete["episodios_pareados"] == 7 * 60 and siete["logros"]["collect_coal"]["c"] > 0
    assert siete["logros"]["collect_coal"]["b"] == 0
    dos = re_.logros_d17_conducta(_pares((31, 32), _nulo, n=20), n_boot=10)
    assert len(dos["logros"]) == 22
    with pytest.raises(ValueError, match="distintas"):
        re_.logros_d17_conducta(_pares((31, 31), _nulo, n=20), n_boot=10)
    with pytest.raises(ValueError, match="al menos un par"):
        re_.logros_d17_conducta([], n_boot=10)
    corto = _pares((31, 32), _nulo, n=20)
    corto[0][0]["pasos_entorno"] = 60_000
    with pytest.raises(ValueError, match="parada temprana"):
        re_.logros_d17_conducta(corto, n_boot=10)
