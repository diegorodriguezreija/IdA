"""Fase 2, paso 0b (encargo 16): la versión de la especificación de olvido con la medida S del ahorro (F1-13), el
sintético con el contacto forzado y el acceso por objeto en la extinción con elección del laboratorio (F1-14)."""

import json
import os
import random
import sys
from typing import Any, Dict, List

import pytest

pytest.importorskip("minigrid")
pytest.importorskip("scipy")

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_sinteticos as sin  # noqa: E402


# --------------------------------------------------------------------------------------------- la medida S
def test_tasa_tras_primera():
    assert est.tasa_tras_primera([False, True, True, False, True, True], 4) == 0.75
    assert est.tasa_tras_primera([False, False, True, True, True], 4) is None      # quedan 2 ensayos tras la 1.ª
    assert est.tasa_tras_primera([False] * 12, 4) is None                         # sin respuesta
    assert est.tasa_tras_primera([True, False, False, False, False], 4) == 0.0


def _vida(a: List[int], t: List[int]) -> List[Dict[str, Any]]:
    return ([{"fase": "A", "respondio": bool(x)} for x in a] + [{"fase": "T", "respondio": bool(x)} for x in t])


def _espec_s() -> Dict[str, Any]:
    return lab.leer_espec("olvido", "camara", ahorro_s=True)


def test_firmas_olvido_s_aparece_con_ahorro_y_excluye_las_vidas_sin_h_ensayos():
    rng = random.Random(3)
    vidas: Dict[str, List[List[Dict[str, Any]]]] = {"corto": [], "medio": [], "largo": []}
    for i in range(80):
        a = [0] * 4 + [1] + [1 if rng.random() < 0.3 else 0 for _ in range(7)]
        t = [0, 0, 1] + [1 if rng.random() < 0.9 else 0 for _ in range(17)]
        vidas["corto"].append(_vida(a, [1] * 20))
        vidas["medio"].append(_vida(a, [1] * 3 + [0] * 17))
        vidas["largo"].append(_vida(a, t) if i % 10 else _vida([0] * 12, t))   # 1 de cada 10, sin respuesta en A
    f = est.firmas_olvido_s(vidas, _espec_s())
    assert f["ahorro"]["veredicto"] == est.APARECE
    assert f["ahorro"]["excluidas_largo"] == 8 and f["ahorro"]["n"] == 72
    assert f["olvido"]["veredicto"] == est.APARECE                              # T_ini(corto) 1 frente a ~0,3
    exc = f["excluidas"]
    assert exc["por_condicion"]["largo"]["excluidas"] == 8
    assert exc["por_condicion"]["corto"]["excluidas"] == 0
    assert exc["frente_a_largo"]["corto_menos_largo"]["diferencia"] == pytest.approx(-0.1)
    assert "ahorro_L_informacion" in f


def test_firmas_olvido_s_no_aparece_sin_ahorro():
    rng = random.Random(5)
    vidas: Dict[str, List[List[Dict[str, Any]]]] = {"corto": [], "medio": [], "largo": []}
    for _ in range(120):
        def fase(n: int) -> List[int]:
            return [1] + [1 if rng.random() < 0.5 else 0 for _ in range(n - 1)]
        v = _vida(fase(12), fase(20))
        for c in vidas:
            vidas[c].append(v)
    f = est.firmas_olvido_s(vidas, _espec_s())
    assert f["ahorro"]["veredicto"] == est.NO_APARECE


def test_firmas_olvido_s_solo_con_la_especificacion_s():
    with pytest.raises(ValueError):
        est.firmas_olvido_s({"corto": [], "medio": [], "largo": []}, lab.leer_espec("olvido", "camara"))


# --------------------------------------------------------------------------------------------- la especificación
@pytest.mark.parametrize("mundo", ["camara", "minigrid"])
def test_la_version_s_es_una_especificacion_aparte_y_la_validada_no_cambia(mundo: str):
    base = lab.leer_espec("olvido", mundo)
    s = lab.leer_espec("olvido", mundo, ahorro_s=True)
    assert "medida_ahorro" not in base and base["horario"]["T"] == 12
    assert s["medida_ahorro"] == "S" and s["horario"]["T"] == 20 and s["firmas"]["ahorro_S"]["H"] == 4
    assert s["iteracion_diseno"] == base["iteracion_diseno"] + 1
    assert lab.hash_json(s) != lab.hash_json(base)
    # Lo demás de la especificación validada, igual.
    for clave in ("mundo", "condiciones", "vidas", "ida", "estadistica", "esperado", "sinteticos", "variante_reservada"):
        assert s[clave] == base[clave], clave
    assert {k: v for k, v in s["horario"].items() if k not in ("T", "T_nota")} == \
        {k: v for k, v in base["horario"].items() if k != "T"}
    assert lab.sinteticos_contacto_forzado(base) == ()
    assert set(lab.sinteticos_contacto_forzado(s)) == {f"{m}_contacto_{k}" for m in ("borrado", "positivo") for k in (1, 5, 8)}
    with pytest.raises(ValueError):
        lab.leer_espec("extincion", mundo, ahorro_s=True)


def test_ahorro_s_solo_con_olvido_y_acceso_objeto_solo_con_eleccion_en_minigrid():
    with pytest.raises(SystemExit):
        lab.main(["ejecutar", "--prueba", "extincion", "--ahorro-s", "--agente", "positivo", "--semilla", "31"])
    with pytest.raises(SystemExit):
        lab.main(["ejecutar", "--prueba", "extincion", "--acceso-objeto", "--agente", "positivo", "--semilla", "31"])
    with pytest.raises(SystemExit):
        lab.main(["ejecutar", "--mundo", "camara", "--prueba", "extincion", "--eleccion", "--acceso-objeto",
                  "--agente", "positivo", "--semilla", "31"])


# --------------------------------------------------------------------------------------------- el contacto forzado
@pytest.mark.parametrize("mundo", ["camara", "minigrid"])
@pytest.mark.parametrize("latencia", [1, 5, 8])
def test_contacto_forzado_responde_por_primera_vez_en_su_ensayo(mundo: str, latencia: int):
    from ida.nucleo.azar import Azar
    espec = lab.leer_espec("olvido", mundo, ahorro_s=True)
    m = lab.mundo_extincion(espec, "corto", mundo)
    try:
        for k in (1, 2, 3):
            azar_k = Azar(31).derivar(k)
            camino = lab.camino_sintetico(m, mundo, espec)
            rng = random.Random(azar_k.derivar(lab.DERIVA_AGENTE).semilla)
            ag = sin.agente_olvido_contacto(f"borrado_contacto_{latencia}", espec, rng, camino)
            sin.vida_sintetica(m, ag, azar_k.semilla)
            a = [e for e in m.diagnostico()["ensayos"] if e["fase"] == "A"]
            assert len(a) == 12
            assert next(i + 1 for i, e in enumerate(a) if e["respondio"]) == latencia
    finally:
        m.cerrar()


def test_agente_olvido_contacto_rechaza_lo_no_declarado():
    espec = lab.leer_espec("olvido", "camara", ahorro_s=True)
    for nombre in ("borrado_contacto_3", "sin_olvido_contacto_1", "azar_contacto_1"):
        with pytest.raises(ValueError):
            sin.agente_olvido_contacto(nombre, espec, random.Random(0))


def test_resumen_s_con_datos_sinteticos(tmp_path):
    for agente in ("positivo", "borrado", "borrado_contacto_5"):
        assert lab.main(["ejecutar", "--mundo", "camara", "--prueba", "olvido", "--ahorro-s", "--agente", agente,
                         "--semilla", "31", "--vidas", "4", "--quiet",
                         "--salida", str(tmp_path / f"camara_olvido_{agente}_31.json")]) == 0
    res = lab.resumir("olvido", str(tmp_path), "camara", ahorro_s=True)
    assert res["medida_ahorro"] == "S"
    assert res["agentes"]["borrado"]["firmas"]["ahorro"]["medida"] == "S"
    assert res["agentes"]["borrado_contacto_5"]["criterio_instrumento"]["cumple"] in (True, False)
    assert res["contacto_forzado_valido"] is False         # faltan los demás sintéticos de contacto forzado
    with pytest.raises(SystemExit):                        # sin --ahorro-s no hay datos de la validada en la carpeta
        lab.resumir("olvido", str(tmp_path), "camara")


# --------------------------------------------------------------------------------------------- F1-14
def _entorno_eleccion(acceso: bool) -> Any:
    from ida.mundos.minigrid.laboratorio import ID_EXTINCION, MundoLaboratorio
    espec = lab.leer_espec("extincion", eleccion=True)
    fases = [{"fase": "A", "ensayos": 2, "alimenta": True}, {"fase": "D", "ensayos": 2, "alimenta": False}]
    config = dict(espec["mundo"]["config"], fases=fases)
    if acceso:
        config["acceso_por_objeto"] = True
    return MundoLaboratorio(ID_EXTINCION, config, comer="toggle")


def test_acceso_por_objeto_apagado_no_cambia_los_registros_y_encendido_los_anota():
    filas = {}
    for acceso in (False, True):
        m = _entorno_eleccion(acceso)
        try:
            m.fijar_combinacion(0)
            rng = random.Random(4)
            camino = sin.CaminoMiniGridEleccion(("caja", "bola"))
            ag = sin.AgenteEleccion("bouton", {"alfa": 0.3, "beta": 0.35, "tau_inhibicion": 150, "q_min": 0.9, "q_max": 0.9},
                                    {"q_min": 0.02, "q_max": 0.6}, rng, camino)
            sin.vida_sintetica(m, ag, 1234)
            filas[acceso] = m.diagnostico()["ensayos"]
        finally:
            m.cerrar()
    assert all("acceso_en_activo" not in e for e in filas[False])
    quitar = {"acceso_en_activo", "acceso_en_inerte"}
    assert [{k: v for k, v in e.items() if k not in quitar} for e in filas[True]] == filas[False]
    for e in filas[True]:
        if e["objeto"] in ("activo", "inerte"):
            assert e[f"acceso_en_{e['objeto']}"] is not None and e[f"acceso_en_{e['objeto']}"] <= e["latencia"]


def test_recuperacion_eleccion_acceso_filtra_d_ini():
    espec = lab.leer_espec("extincion", eleccion=True)

    def vida(d_resp: List[int], d_acc: List[bool]) -> List[Dict[str, Any]]:
        b = [{"fase": "B", "respondio": False} for _ in range(4)]
        d = [{"fase": "D", "respondio": bool(r), "acceso_en_activo": 0 if a else None} for r, a in zip(d_resp, d_acc, strict=True)]
        return b + d
    # normal: responde en los ensayos de D con acceso (el 1.º sin acceso); las otras condiciones, nunca.
    normal = [vida([0, 1, 1, 1], [False, True, True, True]) for _ in range(40)]
    otras = [vida([0, 0, 0, 0], [False, True, True, True]) for _ in range(40)]
    vidas = {"normal": normal, "pausa_corta": otras, "sin_efecto": otras, "efecto_continuo": otras}
    r = est.recuperacion_eleccion_acceso(vidas, espec)
    assert r["pausa_larga_frente_a_corta"]["media"] == pytest.approx(1.0)
    assert r["veredicto"] == est.APARECE
    sin_filtro = est.firmas_extincion_eleccion(vidas, espec)
    assert sin_filtro["tasas_medias"]["normal"]["D_ini"] == pytest.approx(2 / 3, abs=1e-3)
    sin_acceso = [vida([0, 0, 0, 0], [False] * 4) for _ in range(40)]
    r2 = est.recuperacion_eleccion_acceso({**vidas, "normal": sin_acceso}, espec)
    assert r2["vidas_sin_acceso_en_D"]["normal"] == 40 and r2["veredicto"] == est.SIN_POTENCIA


def test_especificaciones_s_son_json_valido():
    for ruta in (os.path.join(RAIZ, "ida", "mundos", "camara", "pruebas", lab.ESPEC_AHORRO_S),
                 os.path.join(lab.DIR_PRUEBAS, lab.ESPEC_AHORRO_S)):
        with open(ruta, encoding="utf-8") as f:
            assert json.load(f)["prueba"] == "olvido"
