"""Herramientas del diagnóstico de la atribución del cierre (6/12/2026): ``diagnostico_coste_crafter.py`` (mecanismo de la
madera) y ``diagnostico_lava.py`` (muertes en la lava de MiniGrid). Sus ganchos solo leen: la vida medida con ellos es la
misma que sin ellos, y no se quedan puestos."""

import math
import os
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import diagnostico_coste_crafter as dc  # noqa: E402
import diagnostico_lava as dl  # noqa: E402

INF = math.inf


def test_cuartiles_por_rango_con_censura():
    assert dc.cuartiles([1, 2, 3, 4]) == [1, 2, 3]
    assert dc.cuartiles([4, 3, 2, 1, 5]) == [2, 3, 4]
    assert dc.cuartiles([7]) == [7, 7, 7]
    assert dc.cuartiles([1, 2, INF, INF]) == [1, 2, INF]      # la mitad no lo consigue: el tercer cuartil es «nunca»
    assert dc.cuartiles([]) == [INF, INF, INF]


def test_mecanismo_de_agrega_logros_conducta_temprana_y_causas():
    d = {"version": "v", "semilla": 31, "score": 20.0, "latidos_cortados": 0, "vidas": [
        {"origen": ["explorar · MOVER"] * 50 + ["huir · MOVER"] * 100, "logros": {"collect_wood": 10, "place_table": 30},
         "causa_muerte": "zombi"},
        {"origen": ["perseguir_metas · USAR"] * 20, "logros": {"collect_wood": 5}, "causa_muerte": "sed"},
    ]}
    m = dc.mecanismo_de(d)
    assert m["episodios"] == 2
    assert m["logros"]["collect_wood"] == {"cuartiles": [5.0, 5.0, 10.0], "consiguen": 2}
    assert m["logros"]["place_table"]["consiguen"] == 1
    assert m["logros"]["make_wood_pickaxe"] == {"cuartiles": [INF, INF, INF], "consiguen": 0}
    assert m["temprano"] == {"explorar": 50, "huir": 50, "perseguir_metas": 20}     # solo los latidos 1–100
    assert m["causas"] == {"zombi": 1, "sed": 1}


def test_categoria_de_la_conducta():
    assert dl.categoria("perseguir_metas · USAR", "metas: probar a usar caja (sin plan)", "saber", None) == \
        "perseguir_metas: juego M6"
    assert dl.categoria("perseguir_metas · MOVER", "metas: probar a coger llave", "hambre", None) == \
        "perseguir_metas: balbuceo G3-b"
    assert dl.categoria("perseguir_metas · MOVER", "metas: COMER meta ← x", "hambre", None) == "perseguir_metas: meta"
    assert dl.categoria("perseguir_metas · MOVER", "metas (hambre): meta ← COMER meta ← volver a meta (mapa, 4 pasos)",
                        "hambre", None) == "perseguir_metas: meta"
    assert dl.categoria("explorar · MOVER", "", "", "prueba") == "explorar: prueba"
    assert dl.categoria("explorar · MOVER", "", "", None) == "explorar"
    assert dl.categoria("huir · MOVER", "", "", None) == "huir"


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
    assert [v["causa_muerte"] for v in d["vidas"]] == [
        e["causa_muerte"] if e["causa_muerte"] is not None else ("cortado por presupuesto" if e["vivo"] else "desconocida")
        for e in sin["por_episodio"]]
    assert [len(v["origen"]) for v in d["vidas"]] == [e["latidos"] for e in sin["por_episodio"]]
    m = dc.mecanismo_de(d)
    assert sum(m["temprano"].values()) == sum(min(dc.TEMPRANO, e["latidos"]) for e in sin["por_episodio"])


def test_minigrid_posiciones_absolutas_de_lo_visto():
    pytest.importorskip("minigrid")
    from ida.mundos.minigrid.adaptador import MundoMiniGrid

    m = MundoMiniGrid(entorno="MiniGrid-LavaGapS7-v0")
    try:
        vistas = 0
        for s in range(5):
            m.reiniciar(1000 + s)
            for primitiva in ("left", "forward", "right", "forward"):
                base = m._base
                for tipo in ("lava", "wall", "goal"):
                    for x, y in dl.absolutas(m, tipo):
                        celda = base.grid.get(x, y)
                        assert celda is not None and celda.type == tipo
                        vistas += 1
                if not m.terminado():
                    m.ejecutar_primitivas([primitiva])
        assert vistas > 0
    finally:
        m.cerrar()


def test_minigrid_el_gancho_no_cambia_la_vida():
    pytest.importorskip("minigrid")
    import evaluar_minigrid as em
    from ida.core.latido import Organismo
    from ida.mundos.minigrid.adaptador import MundoMiniGrid

    antes = (Organismo.vivir, MundoMiniGrid.observar, MundoMiniGrid.reiniciar, MundoMiniGrid.ejecutar_primitivas)
    for sin_manual in (False, True):
        d = dl.ejecutar(RAIZ, "prueba", "MiniGrid-LavaGapS7-v0", 31, 3, sin_manual)
        sin = em.evaluar_entorno("MiniGrid-LavaGapS7-v0", 3, 31, sin_manual=sin_manual, plazo_logico=40.0,
                                 constantes=False, quiet=True)
        assert [(f["causa_fin"], f["pasos"], f["latidos"]) for f in d["por_episodio"]] == [
            (e["causa_fin"], e["pasos"], e["latidos"]) for e in sin["por_episodio"]]
        for f in d["por_episodio"]:
            assert f["latidos_gancho"] == f["latidos"]
            assert (f["muerte"] is not None) == (f["causa_fin"] == "lava")
    assert (Organismo.vivir, MundoMiniGrid.observar, MundoMiniGrid.reiniciar, MundoMiniGrid.ejecutar_primitivas) == antes
    r = dl.resumen(d)
    assert r["muertes"] == sum(1 for f in d["por_episodio"] if f["causa_fin"] == "lava")


def test_minigrid_rechaza_tareas_reservadas_y_semillas_que_no_son_de_desarrollo():
    with pytest.raises(ValueError):
        dl.ejecutar(RAIZ, "prueba", "MiniGrid-LavaCrossingS9N1-v0", 31, 1, False)
    with pytest.raises(SystemExit):
        dl.main(["ejecutar", "--raiz", RAIZ, "--version", "x", "--entorno", "MiniGrid-LavaGapS7-v0", "--semilla", "3000",
                 "--salida", "x.json"])
