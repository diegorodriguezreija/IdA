"""``herramientas/resumen_linaje.py`` (docs/PROTOCOLO_LINAJE.md): Holm, Wilson, el método de scipy y los veredictos,
con datos sintéticos (ningún test lee ni ejecuta las semillas reservadas)."""

import gzip
import json
import os
import sys
from typing import Any, Dict, List

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

pytest.importorskip("scipy")

from herramientas import resumen_linaje as rl  # noqa: E402


def test_holm() -> None:
    assert rl.holm([0.01, 0.04, 0.03]) == pytest.approx([0.03, 0.06, 0.06])
    assert rl.holm([0.5, 0.9]) == pytest.approx([1.0, 1.0])
    assert rl.holm([0.2, 0.3]) == pytest.approx([0.4, 0.4])
    assert rl.holm([1.0, 1.0]) == [1.0, 1.0]


def test_wilson_como_evaluar_minigrid() -> None:
    assert rl.wilson(0, 100) == (0.0, 3.7)
    assert rl.wilson(10, 10) == (72.2, 100.0)


def test_metodo_y_contraste() -> None:
    assert rl.metodo_scipy([1, 2, 3, 4, 5, 6, 7, 8, 9, 10]) == "exacto"
    assert rl.metodo_scipy([19] * 10).startswith("exacto por permutación")
    c = rl.contraste([19] * 10)
    assert c["n_no_descartados"] == 10 and c["p"] == pytest.approx(1 / 1024)
    assert rl.contraste([0] * 10)["p"] is None
    assert rl.contraste([3, 2, 0, 0, 1, 0])["n_no_descartados"] == 3


def _fila(g: int, exito: bool, lava: bool, semilla: int, heredados: int) -> Dict[str, Any]:
    return {"generacion": g, "semilla": semilla * 100 + g, "exito": exito,
            "causa_fin": "lava" if lava else ("meta" if exito else "tiempo"), "heredados": heredados}


def _escribir(directorio: str, c: str, b: str, s: int, entornos: List[Dict[str, Any]]) -> None:
    d = {"commit": rl.COMMIT_MEDIDO, "semilla_reservada": "linaje", "semilla": s, "generaciones": 20,
         "plazo_logico": 40.0, "configuracion": rl.CONFIGURACION[c], "herencia": b == "her",
         "herencia_control": b == "ctl", "entornos": entornos}
    with gzip.open(os.path.join(directorio, f"{c}_{b}_{s}.json.gz"), "wt", encoding="utf-8") as f:
        json.dump(d, f)


def test_resumen_sintetico(tmp_path: Any) -> None:
    # herencia: éxito desde la generación 2 en todas las tareas; control: muere en la lava siempre
    for c, tareas in rl.TAREAS.items():
        for s in rl.SEMILLAS:
            for b in ("her", "ctl"):
                ents = []
                for t in tareas:
                    filas = [_fila(g, b == "her" and g > 1, not (b == "her" and g > 1), s,
                                   (1 if b == "her" and g > 1 else 0)) for g in range(1, 21)]
                    ents.append({"entorno": t, "latidos_cortados": 0, "por_episodio": filas,
                                 "legado_final": {"previos": [{"sujeto": "lava", "relacion": "PELIGROSO",
                                                               "confianza": 0.7, "demostrada": True}]}})
                _escribir(str(tmp_path), c, b, s, ents)
    res = rl.resumir(str(tmp_path))
    assert res["integridad"] == []
    for fam in res["reglas"].values():
        assert all(r["veredicto"] == "sí" for r in fam.values())
    t = res["tareas"]["c1|MiniGrid-LavaGapS7-v0"]
    assert t["E_total"] == 190 and t["L_total"] == 190 and t["ic_lava_her_11_20"] == (0.0, 3.7)
    assert t["legado_final"]["lava PELIGROSO"]["demostrada"] == 10


def test_integridad_detecta_legado_en_el_control(tmp_path: Any) -> None:
    for c, tareas in rl.TAREAS.items():
        for s in rl.SEMILLAS:
            for b in ("her", "ctl"):
                ents = [{"entorno": t, "latidos_cortados": 0,
                         "por_episodio": [_fila(g, False, True, s, 1) for g in range(1, 21)]} for t in tareas]
                _escribir(str(tmp_path), c, b, s, ents)
    assert any("legado" in p for p in rl.resumir(str(tmp_path))["integridad"])


def _linajes(directorio: str, semillas: Any, commit: str, bloque: str) -> None:
    """Linajes sintéticos en los que la herencia aprende y el control no, con la cabecera de ``bloque``."""
    for c, tareas in rl.TAREAS.items():
        for s in semillas:
            for b in ("her", "ctl"):
                ents = []
                for t in tareas:
                    filas = [_fila(g, b == "her" and g > 1, not (b == "her" and g > 1), s,
                                   (1 if b == "her" and g > 1 else 0)) for g in range(1, 21)]
                    ents.append({"entorno": t, "latidos_cortados": 0, "por_episodio": filas})
                d = {"commit": commit, "semilla_reservada": bloque, "semilla": s, "generaciones": 20,
                     "plazo_logico": 40.0, "configuracion": rl.CONFIGURACION[c], "herencia": b == "her",
                     "herencia_control": b == "ctl", "entornos": ents}
                with gzip.open(os.path.join(directorio, f"{c}_{b}_{s}.json.gz"), "wt", encoding="utf-8") as f:
                    json.dump(d, f)


def test_bloque_como_parametro(tmp_path: Any) -> None:
    """Tarea 4a del paso 5b: el bloque 3110–3119 se resume con su commit y su etiqueta (``linaje_3110``)."""
    assert rl.semillas_del_bloque(3100) == rl.SEMILLAS == tuple(range(3100, 3110))
    assert rl.semillas_del_bloque(3110) == tuple(range(3110, 3120))
    with pytest.raises(ValueError):
        rl.semillas_del_bloque(3120)
    semillas = rl.semillas_del_bloque(3110)
    _linajes(str(tmp_path), semillas, "abc123", rl.BLOQUES[3110])
    res = rl.resumir(str(tmp_path), semillas, "abc123", "linaje_3110")
    assert res["integridad"] == []
    assert all(r["veredicto"] == "sí" for fam in res["reglas"].values() for r in fam.values())
    assert res["tareas"]["c1|MiniGrid-LavaGapS7-v0"]["E_total"] == 190
    malo = rl.resumir(str(tmp_path), semillas, "abc123", "linaje")          # etiqueta del bloque equivocado
    assert any("cabecera" in p for p in malo["integridad"])
    assert any("cabecera" in p for p in rl.resumir(str(tmp_path), semillas, "otro", "linaje_3110")["integridad"])


def test_bloque_3110_en_la_linea_de_ordenes(tmp_path: Any, capsys: Any) -> None:
    semillas = rl.semillas_del_bloque(3110)
    _linajes(str(tmp_path), semillas, "abc123", "linaje_3110")
    with pytest.raises(SystemExit):
        rl.main([str(tmp_path), "--bloque", "3110"])                       # sin --commit: error
    assert rl.main([str(tmp_path), "--bloque", "3110", "--commit", "abc123"]) == 0
    assert "INTEGRIDAD: OK" in capsys.readouterr().out
