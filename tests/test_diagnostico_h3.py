"""Diagnóstico del hito 3 (``herramientas/diagnostico_h3.py``): el registro solo lee.

- Con y sin registro, la vida sale idéntica acto a acto (y en el legado), dos vidas heredadas de KeyCorridorS3R1.
- Las probabilidades condicionales del informe, en un caso hecho a mano.
"""

from typing import Any, Dict, List, Optional

import pytest

from herramientas import diagnostico_h3 as d
from herramientas.arnes.medicion import CONTRATO_ARNES, crear_mundo, preparar_perfil
from ida.nucleo.azar import Azar


def _serie(registrar: bool, tarea: str = "MiniGrid-KeyCorridorS3R1-v0", vidas: int = 2) -> List[Any]:
    pytest.importorskip("minigrid")
    mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2")
    registro = d.espiar(mundo) if registrar else None
    base, legado, salida = Azar(d.SEMILLA), {}, []
    try:
        for g in range(1, vidas + 1):
            res, legado = d.vida(mundo, registro, int(base.derivar(10000 + g).semilla or 0), legado, True, d.PLAZO,
                                 grabar_actos=True)
            salida.append((res["actos"], res["pasos"], res["latidos"], res["latidos_cortados"], legado,
                           res.get("eslabones"), res.get("tras_abrir")))
    finally:
        mundo.cerrar()
    return salida


def test_con_y_sin_registro_la_vida_sale_identica_acto_a_acto():
    con, sin = _serie(True), _serie(False)
    assert [x[:5] for x in con] == [x[:5] for x in sin]
    assert all(len(x[0]) > 0 and x[3] == 0 for x in con)
    assert all(x[5] is None and x[6] is None for x in sin)
    for _, pasos, _, _, _, eslabones, tras in con:
        assert set(tras) == {"recoge", "sueltas", "sin_efecto", "sin_llevar", "acciones", "max_pasos", "truncado",
                             "lleva_al_final"}
        if eslabones["abre_puerta"] is None:
            assert tras["acciones"] == {} and tras["recoge"] == 0
        else:
            assert sum(tras["acciones"].values()) <= pasos - eslabones["abre_puerta"]
        if eslabones["suelta_llave"] is None:
            assert tras["recoge"] == 0
        assert set(eslabones) == set(d.ESLABONES + d.EXTRA)
        if eslabones["suelta_llave"] is not None:
            assert eslabones["abre_puerta"] is not None and eslabones["suelta_llave"] > eslabones["abre_puerta"]
        assert all(v is None or 0 <= v <= pasos for v in eslabones.values())


def _vida(**primeros: Optional[int]) -> Dict[str, Any]:
    return {"exito": primeros.get("coge_objeto") is not None, "eslabones": {e: primeros.get(e) for e in d.ESLABONES}}


def test_las_probabilidades_son_condicionales_al_eslabon_anterior():
    vidas = [_vida(), _vida(ve_llave=3), _vida(ve_llave=5, coge_llave=9),
             _vida(ve_llave=1, coge_llave=4, ve_puerta_con_llave=7, abre_puerta=8, suelta_llave=9, ve_objeto=10, coge_objeto=12),
             _vida(coge_llave=2)]   # no vio la llave: no cuenta para «la coge»
    filas = {f["eslabon"]: f for f in d.condicionales(vidas)}
    assert (filas["ve_llave"]["k"], filas["ve_llave"]["n"]) == (3, 5)
    assert (filas["coge_llave"]["k"], filas["coge_llave"]["n"]) == (2, 3)
    assert (filas["ve_puerta_con_llave"]["k"], filas["ve_puerta_con_llave"]["n"]) == (1, 2)
    assert filas["coge_objeto"]["p"] == 1.0 and filas["ve_llave"]["mediana_paso"] == 3
    lo, hi = d.wilson(3, 5)
    assert lo < 0.6 < hi


def test_resumen_del_bucle_solo_cuenta_las_que_abren_y_fallan():
    def v(abre, exito, recoge=0, sin_efecto=None, pasos=270, suelta=None):
        return {"exito": exito, "pasos": pasos, "causa": "tiempo",
                "eslabones": {**dict.fromkeys(d.ESLABONES), "abre_puerta": abre, "suelta_llave": suelta},
                "tras_abrir": {"recoge": recoge, "sueltas": 1, "sin_efecto": sin_efecto or {}, "sin_llevar": 0,
                               "acciones": {"drop": 2}, "max_pasos": 270, "truncado": True, "lleva_al_final": "key"}}
    vidas = [v(None, False), v(50, True, recoge=3), v(100, False, recoge=2, suelta=120),
             v(200, False, sin_efecto={"wall": 4}, suelta=210), v(70, False)]
    r = d.resumen_bucle(vidas)
    assert r["n"] == 3 and r["con_recogida"] == 1 and r["recogidas"] == 2 and r["sueltan"] == 2
    assert r["sin_efecto"] == {"wall": 4} and r["con_sin_efecto"] == 1
    assert sorted(r["pasos_tras_abrir"]) == [70, 170, 200] and r["quedaban"] == r["pasos_tras_abrir"]
