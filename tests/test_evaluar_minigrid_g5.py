"""Herramientas de G5 en ``evaluar_minigrid.py`` (``docs/historico/PROTOCOLO_G5.md``): la bandera de las semillas reservadas, la
curva de ablación del manual (apartado 3.1) y la herencia (apartado 4.1). Ningún test ejecuta una semilla reservada ni
una tarea reservada: donde hace falta el camino de las reservadas, ``evaluar_entorno`` se sustituye por un doble."""

import json
import os
import sys
from typing import Any, Dict, List

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

pytest.importorskip("minigrid")

from herramientas import evaluar_minigrid as em  # noqa: E402
from ida.mundos.minigrid.adaptador import cargar_manual  # noqa: E402

CAMPOS = ("episodio", "semilla", "exito", "causa_fin", "pasos", "latidos", "pos_final")


def _doble(llamadas: List[Dict[str, Any]]) -> Any:
    def evaluar(entorno: str, episodios: int, semilla: int, *args: Any, **kw: Any) -> Dict[str, Any]:
        llamadas.append({"entorno": entorno, "episodios": episodios, "semilla": semilla, "args": args, **kw})
        return {"entorno": entorno, "episodios": 0, "exitos": 0, "tasa_exito": 0.0, "ic95_exito": [0.0, 0.0],
                "recompensa_media": None, "pasos_medios": None, "pasos_medios_exito": None, "latidos_medios": None,
                "causas_fin": {}, "latidos_cortados": 0, "error_posicion_max": 0, "correcciones": 0, "ms_por_latido": 0.0,
                "por_episodio": []}
    return evaluar


# --- 1.1: semillas reservadas ---------------------------------------------------------------------------------------

def test_semilla_reservada_bloqueada_sin_la_bandera() -> None:
    with pytest.raises(SystemExit):
        em.main(["--semilla", "3100", "--entorno", "MiniGrid-Empty-5x5-v0", "--episodios", "1"])


def test_la_bandera_solo_vale_con_las_reservadas() -> None:
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--semilla-reservada", "linaje", "--entorno", "MiniGrid-Empty-5x5-v0", "--episodios", "1"])


def test_la_bandera_deja_rastro_en_el_json(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    llamadas: List[Dict[str, Any]] = []
    monkeypatch.setattr(em, "evaluar_entorno", _doble(llamadas))
    salida = tmp_path / "r.json"
    assert em.main(["--semilla", "3104", "--semilla-reservada", "linaje", "--entorno", "MiniGrid-Empty-5x5-v0", "--episodios", "1",
                    "--salida", str(salida)]) == 0
    real = salida if salida.exists() else tmp_path / "r.json.gz"
    from herramientas.datos_json import leer_json
    d = leer_json(str(real))
    assert d["semilla"] == 3104 and d["semilla_reservada"] == "linaje"
    assert llamadas[0]["semilla"] == 3104


def test_sin_la_bandera_no_hay_rastro(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    monkeypatch.setattr(em, "evaluar_entorno", _doble([]))
    salida = tmp_path / "r.json"
    em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--episodios", "1", "--salida", str(salida)])
    from herramientas.datos_json import leer_json
    d = leer_json(str(salida if salida.exists() else tmp_path / "r.json.gz"))
    assert "semilla_reservada" not in d and d["configuracion"] == "manual" and d["herencia"] is False


# --- 1.2: curva de ablación del manual ------------------------------------------------------------------------------

def test_ablacion_50_es_el_corte_del_apartado_3_1() -> None:
    original = cargar_manual()
    manual, cab = em.manual_ablacion(original, "50")
    ids = [h["id"] for h in manual["hechos"] if h.get("tipo") != "nota"]
    assert ids == ["P01", "P02", "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09"]
    assert cab["hechos"] == ids
    assert set(cab["retirados"]) == {"R01", "R02", "R03", "R04", "M10"}
    assert all("pasos" not in h for h in manual["hechos"])
    assert set(cab["cambiados"]) == {h["id"] for h in original["hechos"] if "pasos" in h}
    assert [h["id"] for h in manual["hechos"] if h.get("tipo") == "nota"] == \
        [h["id"] for h in original["hechos"] if h.get("tipo") == "nota"]
    # P01 y P02, intactos; el manual original no cambia
    assert next(h for h in manual["hechos"] if h["id"] == "P02") == next(h for h in original["hechos"] if h["id"] == "P02")
    assert any("pasos" in h for h in original["hechos"])


def test_ablacion_falso_invierte_solo_p02() -> None:
    original = cargar_manual()
    manual, cab = em.manual_ablacion(original, "falso")
    assert cab["cambiados"] == ["P02"] and cab["retirados"] == []
    for a, b in zip(original["hechos"], manual["hechos"], strict=True):
        if a["id"] == "P02":
            assert a["veredicto"] == "afirma" and b["veredicto"] == "niega"
            assert {k: v for k, v in a.items() if k != "veredicto"} == {k: v for k, v in b.items() if k != "veredicto"}
        else:
            assert a == b


def test_hash_del_manual_reproducible_y_distinto() -> None:
    h50 = em.manual_ablacion(cargar_manual(), "50")[1]["hash_sha256"]
    hf = em.manual_ablacion(cargar_manual(), "falso")[1]["hash_sha256"]
    assert h50 == em.manual_ablacion(cargar_manual(), "50")[1]["hash_sha256"]
    assert len(h50) == 64 and h50 != hf


def test_ablacion_en_la_cabecera_del_json(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    llamadas: List[Dict[str, Any]] = []
    monkeypatch.setattr(em, "evaluar_entorno", _doble(llamadas))
    salida = tmp_path / "a.json"
    em.main(["--semilla", "31", "--entorno", "MiniGrid-LavaGapS7-v0", "--episodios", "1", "--manual-ablacion", "falso",
             "--salida", str(salida)])
    from herramientas.datos_json import leer_json
    d = leer_json(str(salida if salida.exists() else tmp_path / "a.json.gz"))
    assert d["configuracion"] == "ablacion_falso"
    assert d["manual_ablacion"] == em.manual_ablacion(cargar_manual(), "falso")[1]
    usado = llamadas[0]["manual"]
    assert next(h for h in usado["hechos"] if h["id"] == "P02")["veredicto"] == "niega"


@pytest.mark.parametrize("extra", [["--sin-manual"], ["--azar"]])
def test_ablacion_incompatible(extra: List[str]) -> None:
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--manual-ablacion", "50", *extra])


def test_el_manual_cortado_llega_al_organismo() -> None:
    """Con el 50 %, DoorKey sigue reconociendo su misión (M03) pero su meta del episodio ya no lleva el paso USAR."""
    from ida.mundos.minigrid import MundoMiniGrid
    manual, _ = em.manual_ablacion(cargar_manual(), "50")
    m = MundoMiniGrid(entorno="MiniGrid-DoorKey-5x5-v0")
    m._manual = manual
    try:
        m.reiniciar(31)
        metas = [h for h in m.manual()["hechos"] if h.get("tipo") == "meta"]
    finally:
        m.cerrar()
    assert m.plantilla == "M03"
    assert [(h["verbo"], h["objetivo"]) for h in metas] == [("COMER", "meta")]
    assert not any(h.get("tipo") == "requisito" for h in m.manual()["hechos"])


# --- 1.3: herencia ------------------------------------------------------------------------------------------------

def test_herencia_necesita_generaciones() -> None:
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--herencia"])
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--generaciones", "3"])


def test_linaje_de_tres_generaciones() -> None:
    res = em.evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, sin_manual=True, plazo_logico=40.0, constantes=False,
                             quiet=True, herencia=True)
    sueltos = em.evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, sin_manual=True, plazo_logico=40.0, constantes=False,
                                 quiet=True)
    filas = res["por_episodio"]
    assert [f["generacion"] for f in filas] == [1, 2, 3]
    assert [f["semilla"] for f in filas] == [f["semilla"] for f in sueltos["por_episodio"]]   # Azar(semilla).derivar(g)
    assert filas[0]["heredados"] == 0
    assert res["generaciones"] == 3 and isinstance(res["legado_final"], dict)
    assert res["legado_final"].get("proposiciones", []) == filas[-1]["legado_proposiciones"]
    # la primera generación no hereda nada: es la misma vida que el primer episodio sin herencia
    assert tuple(filas[0][c] for c in CAMPOS) == tuple(sueltos["por_episodio"][0][c] for c in CAMPOS)
    json.dumps(res, default=str)


def test_herencia_cabecera(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    llamadas: List[Dict[str, Any]] = []
    monkeypatch.setattr(em, "evaluar_entorno", _doble(llamadas))
    salida = tmp_path / "h.json"
    em.main(["--semilla", "31", "--entorno", "MiniGrid-FourRooms-v0", "--sin-manual", "--herencia", "--generaciones", "7",
             "--salida", str(salida)])
    from herramientas.datos_json import leer_json
    d = leer_json(str(salida if salida.exists() else tmp_path / "h.json.gz"))
    assert d["herencia"] is True and d["generaciones"] == 7 and d["configuracion"] == "sin_manual"
    assert llamadas[0]["episodios"] == 7 and llamadas[0]["herencia"] is True


# --- linaje de control (evaluación reservada del linaje) -------------------------------------------------------------

def test_control_del_linaje_mismas_semillas_sin_legado() -> None:
    con = em.evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, sin_manual=True, plazo_logico=40.0, constantes=False,
                             quiet=True, herencia=True)
    ctl = em.evaluar_entorno("MiniGrid-Empty-5x5-v0", 3, 31, sin_manual=True, plazo_logico=40.0, constantes=False,
                             quiet=True, herencia=True, control=True)
    f_con, f_ctl = con["por_episodio"], ctl["por_episodio"]
    assert [f["generacion"] for f in f_ctl] == [1, 2, 3]
    assert [f["semilla"] for f in f_ctl] == [f["semilla"] for f in f_con]   # las mismas semillas por generación
    assert all(f["heredados"] == 0 for f in f_ctl)                         # ninguna generación recibe legado
    assert ctl["herencia_control"] is True and con["herencia_control"] is False
    # la primera generación es la misma vida en los dos linajes
    assert tuple(f_ctl[0][c] for c in CAMPOS) == tuple(f_con[0][c] for c in CAMPOS)


def test_control_necesita_herencia() -> None:
    with pytest.raises(ValueError):
        em.evaluar_entorno("MiniGrid-Empty-5x5-v0", 1, 31, sin_manual=True, constantes=False, quiet=True, control=True)


def test_control_cabecera_y_banderas(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    llamadas: List[Dict[str, Any]] = []
    monkeypatch.setattr(em, "evaluar_entorno", _doble(llamadas))
    salida = tmp_path / "c.json"
    em.main(["--semilla", "31", "--entorno", "MiniGrid-FourRooms-v0", "--sin-manual", "--herencia-control",
             "--generaciones", "7", "--salida", str(salida)])
    from herramientas.datos_json import leer_json
    d = leer_json(str(salida if salida.exists() else tmp_path / "c.json.gz"))
    assert d["herencia"] is False and d["herencia_control"] is True and d["generaciones"] == 7
    assert llamadas[0]["episodios"] == 7 and llamadas[0]["herencia"] is True and llamadas[0]["control"] is True
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--herencia", "--herencia-control",
                 "--generaciones", "3"])
    with pytest.raises(SystemExit):
        em.main(["--semilla", "31", "--entorno", "MiniGrid-Empty-5x5-v0", "--herencia-control"])
