"""Diagnóstico de la reparación del 4c (6/12/2026, ``diagnostico_coste_crafter.py``): sus ganchos solo leen (la vida
medida con ellos es la misma que sin ellos y no se quedan puestos) y sus cantidades salen de lo guardado."""

import math
import os
import sys
from types import SimpleNamespace

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import diagnostico_coste_crafter as dc  # noqa: E402

INF = math.inf


def test_cuartiles_por_rango_con_censura():
    assert dc.cuartiles([1, 2, 3, 4]) == [1, 2, 3]
    assert dc.cuartiles([1, 2, INF, INF]) == [1, 2, INF]
    assert dc.cuartiles([]) == [INF, INF, INF]


def test_clase_de_los_candidatos_del_tribunal():
    assert dc.clase_candidato({"verbo": "COGER", "objetivo": "hierba_3_4", "motivo": "metas: hierba ← COGER hierba"}) == "hierba"
    assert dc.clase_candidato({"verbo": "USAR", "objetivo": "place_table", "motivo": "metas: place_table ← USAR"}) == "mesa"
    assert dc.clase_candidato({"verbo": "COGER", "objetivo": "arbol_1_1", "motivo": "curiosidad: coger arbol"}) == "util"
    assert dc.clase_candidato({"verbo": "MOVER", "objetivo": "celda_1_1", "motivo": "curiosidad: explorar"}) is None


def test_tribunal_codifica_presencia_y_mejor():
    ev = [{"verbo": "MOVER", "objetivo": "celda_1_1", "motivo": "curiosidad: explorar"},
          {"verbo": "COGER", "objetivo": "hierba_0_1", "motivo": "metas: hierba ← COGER hierba"}]
    c = dc.tribunal(ev)
    assert (dc.estado(c, "hierba"), dc.estado(c, "mesa"), dc.estado(c, "util")) == (1, 0, 0)
    c = dc.tribunal(list(reversed(ev)) + [{"verbo": "USAR", "objetivo": "place_table", "motivo": ""}])
    assert (dc.estado(c, "hierba"), dc.estado(c, "mesa"), dc.estado(c, "util")) == (2, 1, 0)
    assert dc.tribunal([]) == 0


def test_percepcion_lee_yo_y_lo_util_al_alcance():
    def pieza(clase, **rasgos):
        return SimpleNamespace(clase=clase, rasgo=lambda r, _d=rasgos: _d.get(r, 0.0))

    yo = SimpleNamespace(carga={"inventario": {"sapling": 2.0, "wood": 1.0}, "cuerpo": {"delante": {"id": "h", "clase": "hierba"}}})
    objetos = {"a": pieza("arbol", proximidad=1.0, recurso=0.8), "v": pieza("vaca", proximidad=0.5, recurso=0.9),
               "z": pieza("zombi", proximidad=1.0, recurso=0.9, peligro=0.8)}
    onda = SimpleNamespace(ev=lambda tipo: {"yo": yo} if tipo == "Propiocepcion" else objetos)
    assert dc.percepcion(onda) == {"delante": "hierba", "retono": 2, "madera": 1, "util": "arbol"}
    vacia = SimpleNamespace(ev=lambda tipo: {})
    assert dc.percepcion(vacia) == {"delante": "", "retono": 0, "madera": 0, "util": ""}


def _vida(origen, delante, retono, madera, tribunal, util, logros, explorar=None, motivo=None):
    return {"origen": origen, "delante": delante, "retono": retono, "madera_inv": madera, "tribunal": tribunal,
            "util": util, "logros": logros, "explorar": explorar or {}, "motivo": motivo or [""] * len(origen)}


def test_cantidades_y_emparejados():
    hierba_pierde = dc.tribunal([{"verbo": "MOVER", "objetivo": "c", "motivo": "curiosidad: explorar"},
                                 {"verbo": "COGER", "objetivo": "hierba_0_1", "motivo": ""}])
    hierba_gana = dc.tribunal([{"verbo": "COGER", "objetivo": "hierba_0_1", "motivo": ""}])
    ref = {"version": "ref", "semilla": 31, "score": 1.0, "latidos_cortados": 0, "vidas": [_vida(
        ["perseguir_metas · COGER", "perseguir_metas · USAR", "explorar · MOVER", "perseguir_metas · USAR"],
        ["hierba", "hierba", "hierba", "hierba"], [0, 1, 0, 0], [0, 0, 2, 2],
        [hierba_gana, 0, 0, dc.tribunal([{"verbo": "USAR", "objetivo": "place_table", "motivo": ""}])],
        ["", "arbol", "", ""], {"collect_sapling": 1, "place_plant": 2, "place_table": 4}, explorar={3: "frontera"})]}
    q = dc.cantidades(ref, madera_mesa=2)
    c = q["c"]
    assert c["intentos_hierba"] == 1 and c["intentos_hierba · perseguir_metas"] == 1
    assert c["retonos"] == 1 and c["plantas"] == 1
    assert c["cand_hierba"] == 1 and c["cand_hierba_mejor"] == 1
    assert c["util"] == 1 and q["gana_util"] == {"perseguir_metas": 1}
    assert c["explorar_frontera"] == 1
    assert c["mesa_posible"] == 2 and c["cand_mesa"] == 1 and c["cand_mesa_mejor"] == 1   # latidos 3 y 4 (el de la mesa)
    assert q["frac_logro"]["collect_sapling"] == 100.0
    nueva = {"version": "nueva", "semilla": 31, "score": 1.0, "latidos_cortados": 0, "vidas": [_vida(
        ["perseguir_metas · COGER", "explorar · MOVER"], ["hierba", "hierba"], [0, 0], [0, 0], [hierba_pierde, 0],
        ["", ""], {}, motivo=["", "curiosidad: explorar"])]}
    e = dc.emparejados(ref, nueva)
    assert e["gana"] == {"perseguir_metas · COGER": 1}     # en el latido 1 la referencia recoge el retoño
    assert e["lat_div"] == [2] and e["diverg_nueva"] == {"explorar": 1}
    qn = dc.cantidades(nueva, madera_mesa=2)
    assert qn["c"]["cand_hierba"] == 1 and qn["c"].get("cand_hierba_mejor", 0) == 0
    assert qn["gana_hierba_pierde"] == {"perseguir_metas · COGER": 1}


def test_crafter_el_gancho_no_cambia_la_vida(tmp_path):
    pytest.importorskip("crafter")
    import evaluar_crafter as ec
    from ida.core.latido import Organismo

    vivir = Organismo.vivir
    ruta = str(tmp_path / "d.json")
    dc.ejecutar(RAIZ, "prueba", 31, 300, ruta)
    assert Organismo.vivir is vivir                       # el gancho no se queda puesto
    sin = ec.evaluar(300, 31, sin_herencia=True, manual="estricto", quiet=True, plazo_logico=40.0, constantes=False)
    d = dc._cargar(ruta)
    assert d["score"] == sin["score"]
    assert [len(v["origen"]) for v in d["vidas"]] == [e["latidos"] for e in sin["por_episodio"]]
    for v in d["vidas"]:
        n = len(v["origen"])
        assert len(v["motivo"]) == len(v["delante"]) == len(v["retono"]) == len(v["tribunal"]) == len(v["util"]) == n
    q = dc.cantidades(d, madera_mesa=1)
    assert q["latidos"] == sum(e["latidos"] for e in sin["por_episodio"])


def test_solo_semillas_de_desarrollo():
    with pytest.raises(SystemExit):
        dc.main(["ejecutar", "--raiz", RAIZ, "--version", "x", "--semilla", "71", "--salida", "x.json"])
