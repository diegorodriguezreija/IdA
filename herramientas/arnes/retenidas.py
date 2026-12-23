"""Evaluación privada de tareas retenidas (sección B). Solo se importa desde ``aceptar``."""

from __future__ import annotations

import json
import os
import time
import tomllib
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.estadistica import ic95_emparejado
from herramientas.arnes.integridad import verificar_hash_retenidas
from herramientas.arnes.medicion import CorredorVida, medir_tarea

VAR_ENTORNO_RETENIDAS = "IDA_RETENIDAS"


class ErrorRetenidas(RuntimeError):
    """Fallo de configuración o de integridad en las tareas retenidas."""


def cargar_retenidas(ruta_sha256: Path) -> Tuple[Path, Dict[str, Any]]:
    """Lee ``IDA_RETENIDAS``, comprueba su SHA-256 contra ``ruta_sha256`` y devuelve ``(ruta, datos)``."""
    ruta_env = os.environ.get(VAR_ENTORNO_RETENIDAS)
    if not ruta_env:
        raise ErrorRetenidas(f"Falta la variable de entorno {VAR_ENTORNO_RETENIDAS}.")
    ruta = Path(ruta_env)
    ok, msg = verificar_hash_retenidas(ruta, ruta_sha256)
    if not ok:
        raise ErrorRetenidas(msg)
    with ruta.open("rb") as f:
        datos: Dict[str, Any] = tomllib.load(f)
    tareas = datos.get("tareas", [])
    if not tareas:
        raise ErrorRetenidas("El fichero de retenidas no define ninguna tarea.")
    return ruta, datos


def evaluar_retenidas(
    *,
    hito: str,
    ruta_sha256: Path,
    grupos: Sequence[int],
    n_linajes: int,
    n_vidas: int,
    deciden: Tuple[int, int],
    informa: Sequence[Tuple[int, int]],
    plazo_logico: float,
    cortados_max: int = 0,
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
) -> Tuple[bool, str, Path]:
    """Mide las tareas retenidas, guarda los detalles solo junto a ``retenidas.toml`` y devuelve la línea pública.

    La línea pública no contiene nunca nombres ni cifras por tarea.
    """
    ruta_privada, datos = cargar_retenidas(ruta_sha256)
    dir_privado = ruta_privada.parent
    tareas: List[str] = [str(t) for t in datos["tareas"]]
    grupos_ret = [int(g) for g in datos.get("grupos", grupos)]

    res_completo: Dict[str, Dict[str, Any]] = {}
    res_sin_aprender: Dict[str, Dict[str, Any]] = {}
    for t in tareas:
        res_completo[t] = medir_tarea(
            t,
            grupos_ret,
            n_linajes,
            n_vidas,
            deciden,
            informa,
            plazo_logico,
            cortados_max=cortados_max,
            procesos=procesos,
            nucleo=nucleo,
            ablaciones=(),
            corredor_vida=corredor_vida,
        )
        res_sin_aprender[t] = medir_tarea(
            t,
            grupos_ret,
            n_linajes,
            n_vidas,
            deciden,
            informa,
            plazo_logico,
            cortados_max=cortados_max,
            procesos=procesos,
            nucleo=nucleo,
            ablaciones=("aprender",),
            corredor_vida=corredor_vida,
        )

    # 1. Comprobar retroceso frente al hito anterior (guardado en el directorio privado)
    ruta_base = dir_privado / "base_retenidas.json"
    base_anterior: Optional[Dict[str, Any]] = None
    if ruta_base.exists():
        base_anterior = dict(json.loads(ruta_base.read_text(encoding="utf-8")))

    hubo_retroceso = False
    retrocesos_privados: List[Dict[str, Any]] = []
    if base_anterior is not None and base_anterior.get("hito") != hito:
        prev_por_tarea = base_anterior.get("por_tarea", {})
        for t in tareas:
            if t not in prev_por_tarea:
                continue
            act_vals = [v for g in grupos_ret for v in res_completo[t]["por_grupo"][str(g)]]
            prev_vals = [v for g in grupos_ret for v in prev_por_tarea[t][str(g)]]
            media_d, li_d, ls_d = ic95_emparejado(act_vals, prev_vals)
            if media_d < -5.0 and ls_d < 0.0:
                hubo_retroceso = True
                retrocesos_privados.append({"tarea": t, "diff": round(media_d, 3), "ic95": [round(li_d, 3), round(ls_d, 3)]})

    # 2. Superar a «sin aprender» en al menos la mitad de las tareas con «sin aprender» < 85 %
    #    En hito 1: basta media_completo > media_sin_aprender. Desde hito 2: margen >= 5 puntos.
    margen_supera = 0.0 if hito == "hito1" else 5.0
    evaluables = 0
    superadas = 0
    comparaciones_privadas: Dict[str, Any] = {}
    for t in tareas:
        m_comp = float(res_completo[t]["media"])
        m_sin = float(res_sin_aprender[t]["media"])
        evaluable = m_sin < 85.0
        supera = (m_comp > m_sin) if margen_supera == 0.0 else ((m_comp - m_sin) >= margen_supera)
        if evaluable:
            evaluables += 1
            if supera:
                superadas += 1
        comparaciones_privadas[t] = {
            "completo": m_comp,
            "sin_aprender": m_sin,
            "margen_requerido": margen_supera,
            "evaluable": evaluable,
            "supera": supera,
        }

    cumple_aprendizaje = (evaluables == 0) or (superadas * 2 >= evaluables)
    pasa = (not hubo_retroceso) and cumple_aprendizaje

    # Guardar todo el detalle SOLO en el directorio privado
    registro_privado = {
        "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hito": hito,
        "pasa": pasa,
        "hubo_retroceso": hubo_retroceso,
        "evaluables": evaluables,
        "superadas": superadas,
        "retrocesos": retrocesos_privados,
        "comparaciones": comparaciones_privadas,
        "completo": {t: res_completo[t]["por_grupo"] for t in tareas},
        "sin_aprender": {t: res_sin_aprender[t]["por_grupo"] for t in tareas},
    }
    ruta_informe = dir_privado / f"resultado_retenidas_{hito}_{time.strftime('%Y%m%d_%H%M%S')}.json"
    ruta_informe.write_text(json.dumps(registro_privado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    if pasa:
        ruta_base.write_text(
            json.dumps({"hito": hito, "por_tarea": {t: res_completo[t]["por_grupo"] for t in tareas}}, indent=2) + "\n",
            encoding="utf-8",
            newline="\n",
        )

    estado_txt = "PASA" if pasa else "NO PASA"
    retro_txt = "sí" if hubo_retroceso else "no"
    linea_publica = f"RETENIDAS: {estado_txt} (cumplen {superadas}/{evaluables}, retroceso: {retro_txt})"
    return pasa, linea_publica, ruta_informe
