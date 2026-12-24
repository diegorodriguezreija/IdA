"""Tests de herramientas/combinaciones.py (encargo 75, con correcciones de A2)."""

from __future__ import annotations

import sys
from typing import Any, Dict, List, Tuple, cast

import pytest

from herramientas.arnes.medicion import CONTRATO_ARNES, _ejecutar_vida_real, crear_mundo, preparar_perfil
from herramientas.combinaciones import (
    BONO_DEFENSA,
    con_combinacion,
    con_defensa_innata,
    con_observador_rachas_minihack,
    evaluar_regla_eleccion,
    resumir_rachas,
)
from ida.core.memoria.valor_actos import PesosActos, ValorActos
from ida.nucleo.azar import Azar
from ida.nucleo.vocabulario import Verbo
from ida.s1.reaccionar.valor_presente import SECCION_PELIGRO, Peligro, ValorPresente


def _correr_vida(
    tarea: str,
    semilla: int,
    *,
    condicion: str | None = None,
    legado: Dict[str, Any] | None = None,
    longitud_pradera: int | None = None,
    observar_rachas: bool = False,
) -> Tuple[List[str], Dict[str, Any], Dict[str, Any], Dict[str, int]]:
    contador_b: Dict[str, int] = {"disparos": 0, "latidos_con_disparo": 0}
    abl: Tuple[str, ...] = ("aprender",) if condicion in ("X", "XB") else ()

    def _hacer() -> Tuple[List[str], Dict[str, Any], Dict[str, Any], Dict[str, int]]:
        mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        if tarea == "pradera" and longitud_pradera is not None:
            mundo.longitud = longitud_pradera
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=abl)
        estado_rachas: Dict[str, Any] = {"activo": True, "racha_actual": 0, "rachas": []}
        try:
            if observar_rachas:
                with con_observador_rachas_minihack(mundo, estado_rachas):
                    res, nuevo_legado = _ejecutar_vida_real(
                        mundo, Azar(semilla), legado or {}, True, plazo_logico=40.0, grabar_actos=True
                    )
            else:
                res, nuevo_legado = _ejecutar_vida_real(
                    mundo, Azar(semilla), legado or {}, True, plazo_logico=40.0, grabar_actos=True
                )
            return list(res["actos"]), res, nuevo_legado, dict(contador_b)
        finally:
            mundo.cerrar()

    if condicion is None:
        return _hacer()
    with con_combinacion(condicion, contador_b=contador_b):
        return _hacer()


# ---------------------------------------------------------------------------
# 1. B no cambia nada en Pradera 1, UnlockPickup, DoorKey-8x8 ni LavaGapS7
# ---------------------------------------------------------------------------
def test_b_no_cambia_nada_en_pradera() -> None:
    actos_r, res_r, leg_r, _ = _correr_vida("pradera", 410001, condicion="R", longitud_pradera=150)
    actos_rb, res_rb, leg_rb, cont_b = _correr_vida("pradera", 410001, condicion="RB", longitud_pradera=150)
    assert len(actos_r) > 0
    assert actos_rb == actos_r
    assert res_rb["pasos"] == res_r["pasos"]
    assert leg_rb == leg_r
    assert cont_b["disparos"] == 0


@pytest.mark.parametrize(
    "tarea",
    [
        "MiniGrid-UnlockPickup-v0",
        "MiniGrid-DoorKey-8x8-v0",
        "MiniGrid-LavaGapS7-v0",
    ],
)
def test_b_no_cambia_nada_en_minigrid(tarea: str) -> None:
    actos_f, res_f, leg_f, _ = _correr_vida(tarea, 410001, condicion="F")
    actos_fb, res_fb, leg_fb, cont_b = _correr_vida(tarea, 410001, condicion="FB")
    assert len(actos_f) > 0
    assert actos_fb == actos_f
    assert res_fb["exito"] == res_f["exito"]
    assert res_fb["pasos"] == res_f["pasos"]
    assert leg_fb == leg_f
    assert cont_b["disparos"] == 0


@pytest.mark.skipif(sys.platform == "win32", reason="MiniHack solo corre en Linux/WSL")
def test_r_y_observador_rachas_identico_acto_a_acto_en_minihack() -> None:
    actos_puro, res_puro, leg_puro, _ = _correr_vida(
        "MiniHack-Room-Monster-15x15-v0", 410001, condicion=None, observar_rachas=False
    )
    actos_r, res_r, leg_r, _ = _correr_vida(
        "MiniHack-Room-Monster-15x15-v0", 410001, condicion="R", observar_rachas=True
    )
    assert len(actos_puro) > 0
    assert actos_r == actos_puro
    assert res_r["exito"] == res_puro["exito"]
    assert res_r["pasos"] == res_puro["pasos"]
    assert leg_r == leg_puro


# ---------------------------------------------------------------------------
# 2. Pieza B: dispara +0,25 solo cuando se cumplen las tres condiciones y restaura
# ---------------------------------------------------------------------------
class _MemoriaFalsa:
    def __init__(self, peligro: Peligro) -> None:
        self._peligro = peligro

    def tiene_seccion(self, nombre: str) -> bool:
        return nombre == SECCION_PELIGRO

    def seccion(self, nombre: str) -> Peligro:
        assert nombre == SECCION_PELIGRO
        return self._peligro


class _ArquetipoFalso:
    neuroticismo = 0.5


class _CtxFalso:
    def __init__(self, verbos: set[Verbo], peligro: Peligro) -> None:
        self.verbos = verbos
        self.memoria = _MemoriaFalsa(peligro)
        self.arquetipo = _ArquetipoFalso()


def test_pieza_b_regla_tres_condiciones_y_restauracion() -> None:
    orig_valorar = ValorPresente.valorar
    vp = ValorPresente()
    sec = PesosActos()
    actos: List[Dict[str, Any]] = [
        {"clave": "tocar:monstruo", "clase": "monstruo", "hacia": ["monstruo", True]},
        {"clave": "ir:monstruo", "clase": "monstruo", "hacia": ["monstruo", True]},
        {"clave": "tocar:puerta", "clase": "puerta", "hacia": ["puerta", False]},
        {"clave": "alejarse:monstruo", "clase": "monstruo", "hacia": None},
    ]
    rasgos = ["sesgo", "veo:monstruo", "junto:monstruo", "junto:puerta"]

    pel = Peligro()
    pel.dano["monstruo"] = 0.2
    pel.dano["puerta"] = 0.2

    # Base sin B
    base = vp.valorar(cast(Any, _CtxFalso({Verbo.MOVER, Verbo.ATACAR}, pel)), sec, actos, rasgos, [])
    assert base["tocar:monstruo"] == pytest.approx(-0.2)

    contador: Dict[str, int] = {}
    with con_defensa_innata(contador_b=contador):
        # 1) Se cumplen las 3 -> +0,25 solo a tocar:monstruo (no a ir:monstruo ni a tocar:puerta)
        v1 = vp.valorar(cast(Any, _CtxFalso({Verbo.MOVER, Verbo.ATACAR}, pel)), sec, actos, rasgos, [])
        assert v1["tocar:monstruo"] == pytest.approx(-0.2 + BONO_DEFENSA)
        assert v1["ir:monstruo"] == pytest.approx(base["ir:monstruo"])
        assert v1["tocar:puerta"] == pytest.approx(base["tocar:puerta"])
        assert v1["alejarse:monstruo"] == pytest.approx(base["alejarse:monstruo"])
        assert contador["disparos"] == 1

        # 2) Sin Verbo.ATACAR -> no se suma nada
        v2 = vp.valorar(cast(Any, _CtxFalso({Verbo.MOVER, Verbo.COMER}, pel)), sec, actos, rasgos, [])
        assert v2 == base
        assert contador["disparos"] == 1

        # 3) Con dano == 0 -> no se suma nada
        pel0 = Peligro()
        pel0.dano["monstruo"] = 0.0
        v3 = vp.valorar(cast(Any, _CtxFalso({Verbo.MOVER, Verbo.ATACAR}, pel0)), sec, actos, rasgos, [])
        assert v3["tocar:monstruo"] == pytest.approx(0.0)
        assert contador["disparos"] == 1

    assert ValorPresente.valorar is orig_valorar


# ---------------------------------------------------------------------------
# 3. Composición de piezas (FWB) restaura todo y X/XB no aprenden pesos Q
# ---------------------------------------------------------------------------
def test_composicion_fwb_restaura_todo() -> None:
    orig_legado = PesosActos.legado
    orig_heredar = PesosActos.heredar
    orig_td = ValorActos._td
    orig_aprender = ValorActos.aprender
    orig_valorar = ValorPresente.valorar

    with con_combinacion("FWB"):
        assert PesosActos.legado is not orig_legado
        assert ValorActos._td is not orig_td
        assert ValorPresente.valorar is not orig_valorar

    assert PesosActos.legado is orig_legado
    assert PesosActos.heredar is orig_heredar
    assert ValorActos._td is orig_td
    assert ValorActos.aprender is orig_aprender
    assert ValorPresente.valorar is orig_valorar


def test_x_no_aprende_pesos_q() -> None:
    _, _, leg_x, _ = _correr_vida("MiniGrid-DoorKey-8x8-v0", 410001, condicion="X")
    assert not leg_x.get("valor_actos")


# ---------------------------------------------------------------------------
# 4. Resumen de rachas y regla de elección
# ---------------------------------------------------------------------------
def test_resumir_rachas() -> None:
    r = resumir_rachas([(1, False), (1, False), (3, True), (5, True)])
    assert r["n_rachas"] == 4
    assert r["n_golpes"] == 10
    assert r["longitud_media"] == pytest.approx(2.5)
    assert r["fraccion_len_1"] == pytest.approx(0.5)
    assert r["fraccion_desaparecido"] == pytest.approx(0.5)
    assert r["histograma"] == {"1": 2, "2": 0, "3": 1, "4+": 1}


def test_regla_eleccion_desempate_y_puertas() -> None:
    def _reg(tarea_clave: str, cond: str, dec: List[int], ventanas: Dict[str, float]) -> Dict[str, Any]:
        return {
            "tarea_clave": tarea_clave,
            "condicion": cond,
            "deciden": dec,
            "valores": [ventanas[f"{dec[0]}-{dec[1]}"]] * 4,
            "linajes_detalle": [{"ventanas": dict(ventanas)} for _ in range(4)],
        }

    regs: Dict[Tuple[str, str], Dict[str, Any]] = {}
    # Room-Monster: R=60, X=50, XB=60; F=72 (+22 vs X), FW=74 (+24 vs X), FWB=82 (+22 vs XB),
    # FB=76 (+16 vs XB), W=62 (falla 70), WB=76 (+16 vs XB pero caerá en UnlockPickup), RB=68 (falla 70 y +15)
    rm_vals = {
        "R": (60.0, 60.0),
        "X": (50.0, 50.0),
        "XB": (60.0, 60.0),
        "F": (70.0, 72.0),
        "W": (62.0, 62.0),
        "FW": (72.0, 74.0),
        "RB": (68.0, 68.0),
        "FB": (74.0, 76.0),
        "WB": (74.0, 76.0),
        "FWB": (80.0, 82.0),
    }
    for c, (v41, v81) in rm_vals.items():
        regs[("room_monster", c)] = _reg("room_monster", c, [81, 100], {"41-60": v41, "81-100": v81})

    # Pradera: R=600, F=580, W=950, FW=920
    for c, v in (("R", 600.0), ("F", 580.0), ("W", 950.0), ("FW", 920.0)):
        regs[("pradera", c)] = _reg("pradera", c, [31, 50], {"31-50": v})

    # UnlockPickup: W baja >5 pp en 41-60 -> descarta W y WB
    for c, (v41, v81) in (("R", (60.0, 75.0)), ("F", (80.0, 82.0)), ("W", (45.0, 85.0)), ("FW", (75.0, 88.0))):
        regs[("unlockpickup", c)] = _reg("unlockpickup", c, [81, 100], {"41-60": v41, "81-100": v81})

    # DoorKey -> UnlockPickup
    for c, (v1, v41) in (("R", (25.0, 50.0)), ("F", (45.0, 80.0)), ("W", (20.0, 30.0)), ("FW", (40.0, 75.0))):
        regs[("doorkey_a_unlockpickup", c)] = _reg("doorkey_a_unlockpickup", c, [41, 60], {"1-20": v1, "41-60": v41})

    # LavaGapS7: todas 100
    for c in ("R", "F", "W", "FW"):
        regs[("lavagap", c)] = _reg("lavagap", c, [81, 100], {"81-100": 100.0})

    res = evaluar_regla_eleccion(regs)
    assert res["completa"] is True
    assert set(res["pasan"]) == {"F", "FW", "FB", "FWB"}
    # FW (920 pasos, 2 piezas) empata con FWB (920 pasos, 3 piezas) y gana por menos piezas
    assert res["elegida"] == "FW"

    # Si FW fallase LavaGapS7 (< 90), quedan F y FB (580 pasos) y gana F (1 pieza vs 2)
    regs[("lavagap", "FW")] = _reg("lavagap", "FW", [81, 100], {"81-100": 85.0})
    res2 = evaluar_regla_eleccion(regs)
    assert set(res2["pasan"]) == {"F", "FB"}
    assert res2["elegida"] == "F"
