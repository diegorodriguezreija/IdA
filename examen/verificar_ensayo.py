"""Comprobaciones automáticas del ensayo general (sección 7).

Verifica:
1. Que cada condición hace lo que dice (incluyendo que los azares no aprenden ni heredan y que
   ``sin_aprender`` mantiene la defensa innata).
2. Determinismo byte a byte (mismo linaje y condición lanzado dos veces).
3. Reanudación byte a byte (corrida cortada a mitad y reanudada vs sin cortar, en v2 y en actual).
4. Análisis con datos sintéticos de respuesta conocida (cumple / no cumple cada pregunta A–E y D no evaluable).
5. Integridad ante un latido cortado y ante una vida faltante introducidos a propósito.
"""

from __future__ import annotations

import shutil
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Mapping, Tuple

from examen.analizar import analizar_datos
from examen.comun import (
    CONTRATO_DEFECTO,
    PLAZO_LOGICO_DEFECTO,
    POR_CLAVE,
    RAIZ_REPO,
    SELLO_ESPERADO_DEFECTO,
    asegurar_raiz_en_path,
    escribir_json_atomico,
    leer_json,
    ruta_linaje,
    ruta_manifiesto,
    sello_codigo,
)
from examen.integridad import verificar_integridad
from examen.medir import ejecutar_linaje, medir_lote

asegurar_raiz_en_path(RAIZ_REPO)


def comprobar_condiciones() -> Dict[str, Any]:
    """Comprueba configuración y conducta básica de las condiciones (sin usar tareas del sorteo)."""
    from ida.mundos.minihack import MundoMiniHack
    from ida.nucleo.azar import Azar
    from ida.s1.reaccionar.valor_presente import defiende, empuje_defensa

    # 1. Revisión estructural de perfiles y herencia
    assert POR_CLAVE["ida_sin_manual"].nucleo == "v2" and not POR_CLAVE["ida_sin_manual"].manual
    assert POR_CLAVE["ida_con_manual"].nucleo == "v2" and POR_CLAVE["ida_con_manual"].manual
    assert POR_CLAVE["sin_aprender"].nucleo_sin == ("aprender",)
    assert "defensa" not in POR_CLAVE["sin_aprender"].nucleo_sin
    assert "peligro" not in POR_CLAVE["sin_aprender"].nucleo_sin
    assert empuje_defensa() > 0.0
    assert defiende({"clave": "tocar:monstruo", "hacia": ["monstruo", True]}, {"monstruo": 0.2})
    assert not POR_CLAVE["sin_herencia"].con_herencia
    assert POR_CLAVE["anterior_con_herencia"].nucleo == "actual" and POR_CLAVE["anterior_con_herencia"].con_herencia
    assert POR_CLAVE["anterior_sin_herencia"].nucleo == "actual" and not POR_CLAVE["anterior_sin_herencia"].con_herencia
    assert not POR_CLAVE["azar_cuerpo"].con_herencia and not POR_CLAVE["azar_cuerpo"].con_experiencia
    assert set(POR_CLAVE["azar_cuerpo"].nucleo_sin) == {"s1", "s2", "s3", "aprender", "peligro"}
    assert POR_CLAVE["azar_nativo"].tipo == "nativo" and not POR_CLAVE["azar_nativo"].con_herencia

    # 2. Comprobar empíricamente que ambos azares no heredan ni aprenden entre vidas:
    #    la vida 3 dentro de un linaje de 3 vidas debe ser idéntica a ejecutar solo la vida 3 aislada.
    tarea = "MiniHack-KeyRoom-S5-v0"
    semilla = 46
    with tempfile.TemporaryDirectory(prefix="ida_verif_azar_") as tmp:
        p = Path(tmp)
        for cond in ("azar_cuerpo", "azar_nativo"):
            ejecutar_linaje(tarea, cond, semilla, 3, PLAZO_LOGICO_DEFECTO, CONTRATO_DEFECTO, p, checkpoint_cada=0)
            reg = leer_json(ruta_linaje(p, tarea, cond, semilla))
            vida3_linaje = dict(reg["vidas"][2])
            vida3_linaje.pop("vida")

            # Vida 3 aislada con la misma semilla derivada
            m = MundoMiniHack(entorno=tarea, manual=False, contrato=CONTRATO_DEFECTO)
            try:
                az3 = Azar(semilla).derivar(3)
                if cond == "azar_nativo":
                    from examen.medir import _ejecutar_vida_nativa

                    vida3_aislada, _ = _ejecutar_vida_nativa(m, az3)
                else:
                    from examen.medir import _ejecutar_vida_ida, _preparar_perfil

                    m.perfil = _preparar_perfil(m.perfil, POR_CLAVE[cond])
                    vida3_aislada, _ = _ejecutar_vida_ida(m, POR_CLAVE[cond], az3, {}, PLAZO_LOGICO_DEFECTO)
            finally:
                m.cerrar()
            assert vida3_linaje == vida3_aislada, f"{cond}: vida 3 difiere entre linaje y aislada"

    return {"ok": True, "detalle": "8 condiciones verificadas; azares sin aprendizaje ni herencia; sin_aprender con defensa innata"}


def comprobar_determinismo() -> Dict[str, Any]:
    """Un mismo linaje y condición lanzado dos veces produce ficheros idénticos byte a byte."""
    tarea = "MiniHack-KeyRoom-S5-v0"
    semilla = 46
    with tempfile.TemporaryDirectory(prefix="ida_verif_det_") as tmp:
        d1 = Path(tmp) / "run1"
        d2 = Path(tmp) / "run2"
        for cond in ("ida_sin_manual", "azar_cuerpo", "azar_nativo"):
            ejecutar_linaje(tarea, cond, semilla, 5, PLAZO_LOGICO_DEFECTO, CONTRATO_DEFECTO, d1, checkpoint_cada=0)
            ejecutar_linaje(tarea, cond, semilla, 5, PLAZO_LOGICO_DEFECTO, CONTRATO_DEFECTO, d2, checkpoint_cada=0)
            b1 = ruta_linaje(d1, tarea, cond, semilla).read_bytes()
            b2 = ruta_linaje(d2, tarea, cond, semilla).read_bytes()
            assert b1 == b2, f"Determinismo fallido en {cond}"
    return {"ok": True, "detalle": "Idénticos byte a byte en ida_sin_manual, azar_cuerpo y azar_nativo (5 vidas)"}


def comprobar_reanudacion() -> Dict[str, Any]:
    """Una corrida cortada a mitad y reanudada produce lo mismo byte a byte que una sin cortar."""
    tarea = "MiniHack-KeyRoom-S5-v0"
    semilla = 46
    with tempfile.TemporaryDirectory(prefix="ida_verif_rean_") as tmp:
        d_cont = Path(tmp) / "continua"
        d_cort = Path(tmp) / "cortada"
        for cond in ("ida_sin_manual", "anterior_con_herencia"):
            # Corrida sin cortar (6 vidas)
            medir_lote(
                tareas=[tarea],
                condiciones=[cond],
                semillas=[semilla],
                n_vidas=6,
                plazo_logico=PLAZO_LOGICO_DEFECTO,
                contrato=CONTRATO_DEFECTO,
                dir_salida=d_cont,
                procesos=1,
                checkpoint_cada=3,
                quiet=True,
            )
            # Corrida cortada en la vida 3 y luego reanudada hasta la 6
            medir_lote(
                tareas=[tarea],
                condiciones=[cond],
                semillas=[semilla],
                n_vidas=6,
                plazo_logico=PLAZO_LOGICO_DEFECTO,
                contrato=CONTRATO_DEFECTO,
                dir_salida=d_cort,
                procesos=1,
                checkpoint_cada=3,
                detener_en_vida=3,
                quiet=True,
            )
            medir_lote(
                tareas=[tarea],
                condiciones=[cond],
                semillas=[semilla],
                n_vidas=6,
                plazo_logico=PLAZO_LOGICO_DEFECTO,
                contrato=CONTRATO_DEFECTO,
                dir_salida=d_cort,
                procesos=1,
                checkpoint_cada=3,
                quiet=True,
            )
            b_cont = ruta_linaje(d_cont, tarea, cond, semilla).read_bytes()
            b_cort = ruta_linaje(d_cort, tarea, cond, semilla).read_bytes()
            assert b_cont == b_cort, f"Reanudación difiere byte a byte en {cond}"
    return {"ok": True, "detalle": "Reanudación idéntica byte a byte en ida_sin_manual (v2) y anterior_con_herencia (actual)"}


def _linaje_sintetico(exito: float, muertes: float, pasos: float = 100.0) -> Dict[str, Any]:
    return {
        "exito": exito,
        "muertes": muertes,
        "pasos_medios": pasos,
        "muertes_por_1000_pasos": (1000.0 * (muertes / 100.0) / pasos) if pasos > 0 else 0.0,
        "ventanas": {"1-1": {"exito": exito, "muertes": muertes}},
    }


def _dataset_sintetico(
    tabla: Mapping[str, Mapping[str, Tuple[float, float]]], n_linajes: int = 20
) -> Dict[str, Dict[str, List[Dict[str, Any]]]]:
    out: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for t, conds in tabla.items():
        out[t] = {}
        for c, (ex, mu) in conds.items():
            # Pequeña variación determinista por linaje (+-2 puntos) para bootstrap no degenerado
            out[t][c] = [
                _linaje_sintetico(
                    max(0.0, min(100.0, ex + ((i % 5) - 2) * 1.0)),
                    max(0.0, min(100.0, mu + ((i % 3) - 1) * 0.5)),
                )
                for i in range(n_linajes)
            ]
    return out


def comprobar_analisis_sintetico() -> Dict[str, Any]:
    """Comprueba casos sintéticos de respuesta conocida (cumple y no cumple) para A–E."""
    tareas = ["T1", "T2", "T3", "T4"]
    conds_8 = [
        "ida_sin_manual",
        "ida_con_manual",
        "sin_aprender",
        "sin_herencia",
        "anterior_con_herencia",
        "anterior_sin_herencia",
        "azar_cuerpo",
        "azar_nativo",
    ]

    # Caso 1: todo cumple (A: 3/4, B: 2/4, C: 4/4, D: 4/4, E: 3/4 y 0 peores)
    tabla_ok = {
        "T1": {
            "ida_sin_manual": (70, 5), "ida_con_manual": (68, 5), "sin_aprender": (40, 5), "sin_herencia": (50, 5),
            "anterior_con_herencia": (50, 5), "anterior_sin_herencia": (45, 5), "azar_cuerpo": (10, 10), "azar_nativo": (5, 25),
        },
        "T2": {
            "ida_sin_manual": (60, 10), "ida_con_manual": (58, 10), "sin_aprender": (35, 10), "sin_herencia": (45, 10),
            "anterior_con_herencia": (40, 10), "anterior_sin_herencia": (42, 10), "azar_cuerpo": (15, 10), "azar_nativo": (10, 15),
        },
        "T3": {
            "ida_sin_manual": (50, 2), "ida_con_manual": (50, 2), "sin_aprender": (48, 2), "sin_herencia": (45, 2),
            "anterior_con_herencia": (30, 2), "anterior_sin_herencia": (25, 2), "azar_cuerpo": (5, 5), "azar_nativo": (2, 8),
        },
        "T4": {
            "ida_sin_manual": (0, 0), "ida_con_manual": (0, 0), "sin_aprender": (0, 0), "sin_herencia": (0, 0),
            "anterior_con_herencia": (0, 0), "anterior_sin_herencia": (0, 0), "azar_cuerpo": (0, 0), "azar_nativo": (0, 0),
        },
    }
    res_ok = analizar_datos(_dataset_sintetico(tabla_ok), tareas=tareas, condiciones=conds_8)
    assert res_ok["veredictos"] == {
        "A": "cumplida", "B": "cumplida", "C": "cumplida", "D": "cumplida", "E": "cumplida"
    }, f"Caso OK falló: {res_ok['veredictos']}"
    # Comprobar que en T1 (azar_nativo muere 25% >= 20%) se incluye detalle_letalidad_alta
    assert res_ok["detalle"]["C"]["por_tarea"]["T1"]["detalle_letalidad_alta"] is not None

    # Caso 2: todo falla (A: solo 2/4, B: solo 1/4, C: falla T2 con +8 muertes, D: falla T1 con -15, E: T4 peor)
    tabla_fail = {
        "T1": {
            "ida_sin_manual": (70, 5), "ida_con_manual": (55, 5), "sin_aprender": (40, 5), "sin_herencia": (50, 5),
            "anterior_con_herencia": (50, 5), "anterior_sin_herencia": (45, 5), "azar_cuerpo": (10, 10), "azar_nativo": (5, 10),
        },
        "T2": {
            "ida_sin_manual": (60, 18), "ida_con_manual": (60, 18), "sin_aprender": (55, 10), "sin_herencia": (45, 10),
            "anterior_con_herencia": (40, 10), "anterior_sin_herencia": (42, 10), "azar_cuerpo": (15, 10), "azar_nativo": (10, 12),
        },
        "T3": {
            "ida_sin_manual": (10, 2), "ida_con_manual": (10, 2), "sin_aprender": (10, 2), "sin_herencia": (10, 2),
            "anterior_con_herencia": (5, 2), "anterior_sin_herencia": (5, 2), "azar_cuerpo": (5, 5), "azar_nativo": (2, 5),
        },
        "T4": {
            "ida_sin_manual": (10, 0), "ida_con_manual": (10, 0), "sin_aprender": (10, 0), "sin_herencia": (10, 0),
            "anterior_con_herencia": (30, 0), "anterior_sin_herencia": (10, 0), "azar_cuerpo": (5, 0), "azar_nativo": (5, 0),
        },
    }
    res_fail = analizar_datos(_dataset_sintetico(tabla_fail), tareas=tareas, condiciones=conds_8)
    assert res_fail["veredictos"] == {
        "A": "no cumplida", "B": "no cumplida", "C": "no cumplida", "D": "no cumplida", "E": "no cumplida"
    }, f"Caso FAIL falló: {res_fail['veredictos']}"

    # Caso 3: sin ida_con_manual -> D es «no evaluable»
    conds_7 = [c for c in conds_8 if c != "ida_con_manual"]
    res_7 = analizar_datos(_dataset_sintetico(tabla_ok), tareas=tareas, condiciones=conds_7)
    assert res_7["veredictos"]["D"] == "no evaluable", f"D debería ser no evaluable: {res_7['veredictos']}"

    return {"ok": True, "detalle": "Casos sintéticos OK (A–E cumplida), FAIL (A–E no cumplida) y D no evaluable verificados"}


def comprobar_integridad_inyectada() -> Dict[str, Any]:
    """Comprueba que integridad.py detecta un latido cortado y una vida faltante inyectados."""
    tarea = "MiniHack-KeyRoom-S5-v0"
    semilla = 46
    with tempfile.TemporaryDirectory(prefix="ida_verif_int_") as tmp:
        base = Path(tmp) / "base"
        medir_lote(
            tareas=[tarea],
            condiciones=["azar_nativo"],
            semillas=[semilla],
            n_vidas=5,
            plazo_logico=PLAZO_LOGICO_DEFECTO,
            contrato=CONTRATO_DEFECTO,
            dir_salida=base,
            procesos=1,
            checkpoint_cada=0,
            quiet=True,
        )
        ok_base = verificar_integridad(base, sello_esperado=SELLO_ESPERADO_DEFECTO, comprobar_codigo_actual=True)
        assert ok_base["ok"], f"Integridad base falló: {ok_base}"

        # 1. Inyectar un latido cortado
        d_cortado = Path(tmp) / "cortado"
        shutil.copytree(base, d_cortado)
        p_lin = ruta_linaje(d_cortado, tarea, "azar_nativo", semilla)
        reg = leer_json(p_lin)
        reg["vidas"][2]["latidos_cortados"] = 1
        reg["latidos_cortados"] = 1
        escribir_json_atomico(p_lin, reg)
        r_cort = verificar_integridad(d_cortado, sello_esperado=SELLO_ESPERADO_DEFECTO)
        assert not r_cort["ok"] and any("Latidos cortados" in e for e in r_cort["errores"]), r_cort

        # 2. Quitar una vida
        d_falta = Path(tmp) / "falta_vida"
        shutil.copytree(base, d_falta)
        p_lin2 = ruta_linaje(d_falta, tarea, "azar_nativo", semilla)
        reg2 = leer_json(p_lin2)
        reg2["vidas"].pop()
        escribir_json_atomico(p_lin2, reg2)
        r_falta = verificar_integridad(d_falta, sello_esperado=SELLO_ESPERADO_DEFECTO)
        assert not r_falta["ok"] and any("Número de vidas incorrecto" in e for e in r_falta["errores"]), r_falta

        # 3. Simular proceso abortado
        d_abort = Path(tmp) / "abortado"
        shutil.copytree(base, d_abort)
        p_m = ruta_manifiesto(d_abort)
        m = leer_json(p_m)
        m["estado"] = "en_curso"
        m["procesos_abortados"] = 1
        escribir_json_atomico(p_m, m)
        r_abort = verificar_integridad(d_abort, sello_esperado=SELLO_ESPERADO_DEFECTO)
        assert not r_abort["ok"] and any("Procesos abortados" in e for e in r_abort["errores"]), r_abort

    return {"ok": True, "detalle": "Detecta latido cortado, vida faltante y proceso abortado; sin mostrar éxito"}


def main() -> int:
    sello = sello_codigo(RAIZ_REPO)
    print(f"Sello actual: {sello[:12]} (esperado: {SELLO_ESPERADO_DEFECTO})")
    assert sello.startswith(SELLO_ESPERADO_DEFECTO), f"Sello alterado: {sello[:12]}"

    pruebas = [
        ("condiciones", comprobar_condiciones),
        ("determinismo", comprobar_determinismo),
        ("reanudacion", comprobar_reanudacion),
        ("analisis_sintetico", comprobar_analisis_sintetico),
        ("integridad_inyectada", comprobar_integridad_inyectada),
    ]
    for nombre, fn in pruebas:
        res = fn()
        print(f"[OK] {nombre}: {res['detalle']}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
