"""Tests de herramientas/generalidad.py (encargo 71)."""

from __future__ import annotations

import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Tuple

import pytest

from herramientas.arnes.medicion import CONTRATO_ARNES, _ejecutar_vida_real, crear_mundo, preparar_perfil
from herramientas.generalidad import (
    CONSTANTES_SPEC,
    MundoNombresCambiados,
    cargar_jsonl,
    comparar_emparejado,
    con_constantes,
    escribir_jsonl,
    leer_constantes,
)
from ida.nucleo.azar import Azar


def _vida_actos(
    tarea: str,
    semilla: int,
    *,
    envolver: bool = False,
    identidad: bool = False,
    cambios: Dict[str, float] | None = None,
) -> Tuple[List[str], bool, int]:
    with con_constantes(cambios):
        mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=())
        if envolver:
            mundo = MundoNombresCambiados(mundo, semilla_mapa=semilla, identidad=identidad)
        try:
            res, _ = _ejecutar_vida_real(
                mundo,
                Azar(semilla),
                {},
                True,
                plazo_logico=40.0,
                grabar_actos=True,
            )
            return list(res["actos"]), bool(res["exito"]), int(res["pasos"])
        finally:
            mundo.cerrar()


def _worker_comprobar_constantes(cambios: Dict[str, float]) -> Tuple[Dict[str, float], Dict[str, float]]:
    claves = list(cambios.keys())
    antes = leer_constantes(claves)
    with con_constantes(cambios):
        dentro = leer_constantes(claves)
    despues = leer_constantes(claves)
    assert antes == despues
    return dentro, despues


def _worker_actos_temperatura(temp: float) -> List[str]:
    actos, _, _ = _vida_actos("MiniGrid-DoorKey-8x8-v0", 370001, cambios={"TEMPERATURA": temp})
    return actos


def test_nombres_identidad_acto_a_acto_minigrid() -> None:
    actos_base, exito_base, pasos_base = _vida_actos("MiniGrid-DoorKey-8x8-v0", 370001, envolver=False)
    actos_id, exito_id, pasos_id = _vida_actos(
        "MiniGrid-DoorKey-8x8-v0", 370001, envolver=True, identidad=True
    )
    assert len(actos_base) > 0
    assert actos_id == actos_base
    assert exito_id == exito_base
    assert pasos_id == pasos_base


@pytest.mark.skipif(sys.platform == "win32", reason="MiniHack solo corre en Linux/WSL")
def test_nombres_identidad_acto_a_acto_minihack() -> None:
    actos_base, exito_base, pasos_base = _vida_actos("MiniHack-KeyRoom-S5-v0", 370001, envolver=False)
    actos_id, exito_id, pasos_id = _vida_actos(
        "MiniHack-KeyRoom-S5-v0", 370001, envolver=True, identidad=True
    )
    assert len(actos_base) > 0
    assert actos_id == actos_base
    assert exito_id == exito_base
    assert pasos_id == pasos_base


def test_nombres_identidad_acto_a_acto_pradera() -> None:
    def correr(envolver: bool) -> Tuple[List[str], int]:
        mundo = crear_mundo("pradera", contrato=CONTRATO_ARNES)
        mundo.longitud = 150
        mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2", ablaciones=())
        if envolver:
            mundo = MundoNombresCambiados(mundo, semilla_mapa=370001, identidad=True)
        try:
            res, _ = _ejecutar_vida_real(
                mundo,
                Azar(370001),
                {},
                True,
                plazo_logico=40.0,
                grabar_actos=True,
            )
            return list(res["actos"]), int(res["pasos"])
        finally:
            mundo.cerrar()

    actos_base, pasos_base = correr(False)
    actos_id, pasos_id = correr(True)
    assert len(actos_base) > 0
    assert actos_id == actos_base
    assert pasos_id == pasos_base


def test_nombres_cambiados_traduce_y_cambia_entre_linajes() -> None:
    mundo1 = crear_mundo("MiniGrid-DoorKey-8x8-v0", contrato=CONTRATO_ARNES)
    mundo2 = crear_mundo("MiniGrid-DoorKey-8x8-v0", contrato=CONTRATO_ARNES)
    try:
        env1 = MundoNombresCambiados(mundo1, semilla_mapa=37 * 1_000_003 + 1)
        env2 = MundoNombresCambiados(mundo2, semilla_mapa=37 * 1_000_003 + 2)
        env1.reiniciar(370001)
        env2.reiniciar(370001)
        obs1 = env1.observar()
        env2.observar()

        assert obs1.inventario is not None
        assert all(k.startswith("k") for k in obs1.inventario)
        assert all(e.clase.startswith("k") for e in obs1.entidades)
        assert obs1.cuerpo is not None
        assert all(v.startswith("k") for v in obs1.cuerpo["casillas"].values())
        assert env1.mapa != env2.mapa
    finally:
        mundo1.cerrar()
        mundo2.cerrar()


def test_constantes_cambian_en_procesos_hijos() -> None:
    todos_cambios = [dict(spec["menos"]) for spec in CONSTANTES_SPEC] + [
        dict(spec["mas"]) for spec in CONSTANTES_SPEC
    ]
    with ProcessPoolExecutor(max_workers=2) as pool:
        resultados = list(pool.map(_worker_comprobar_constantes, todos_cambios))
    for esperado, (dentro, _) in zip(todos_cambios, resultados, strict=True):
        for clave, val in esperado.items():
            assert dentro[clave] == pytest.approx(val)


def test_temperatura_alta_cambia_actos_en_proceso_hijo() -> None:
    with ProcessPoolExecutor(max_workers=2) as pool:
        actos_normal, actos_azar = list(pool.map(_worker_actos_temperatura, [0.03, 10.0]))
    assert len(actos_normal) > 0
    assert len(actos_azar) > 0
    assert actos_normal != actos_azar


def test_comparar_emparejado_se_hunde_e_identica() -> None:
    ref = [80.0] * 10
    igual = comparar_emparejado(ref, ref, metrica="exito")
    assert igual["identica"] is True
    assert igual["se_hunde"] is False

    hundida = comparar_emparejado([50.0, 52.0, 48.0, 50.0, 51.0, 49.0, 50.0, 52.0, 48.0, 50.0], ref, metrica="exito")
    assert hundida["se_hunde"] is True

    leve = comparar_emparejado([60.0] * 10, ref, metrica="exito")
    assert leve["se_hunde"] is False

    pradera_ref = [1000.0] * 10
    pradera_hunde = comparar_emparejado(
        [550.0, 560.0, 540.0, 550.0, 555.0, 545.0, 550.0, 560.0, 540.0, 550.0],
        pradera_ref,
        metrica="pasos",
    )
    assert pradera_hunde["se_hunde"] is True

    pradera_no = comparar_emparejado([700.0] * 10, pradera_ref, metrica="pasos")
    assert pradera_no["se_hunde"] is False


def test_jsonl_reanudacion(tmp_path: Path) -> None:
    ruta = tmp_path / "res.jsonl"
    reg = {"prueba": "referencia", "condicion": "ref", "tarea": "pradera", "media": 1234.0, "_privado": 1}
    escribir_jsonl(ruta, reg)
    cargados = cargar_jsonl(ruta)
    assert ("referencia", "ref", "pradera") in cargados
    assert "_privado" not in cargados[("referencia", "ref", "pradera")]
