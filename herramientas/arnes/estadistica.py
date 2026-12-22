"""Estadística (sin scipy) y lógica de veredictos del arnés."""

from __future__ import annotations

import math
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

# Valores críticos t de Student (dos colas, IC 95 %, alpha = 0.05, cuantil 0.975) para gl = 1..120.
_T_CRIT_95: Dict[int, float] = {
    1: 12.7062047364,
    2: 4.3026527299,
    3: 3.1824463053,
    4: 2.7764451052,
    5: 2.5705818366,
    6: 2.4469118488,
    7: 2.3646242510,
    8: 2.3060041350,
    9: 2.2621571627,
    10: 2.2281388520,
    11: 2.2009851601,
    12: 2.1788128297,
    13: 2.1603686565,
    14: 2.1447866879,
    15: 2.1314495456,
    16: 2.1199052992,
    17: 2.1098155778,
    18: 2.1009220402,
    19: 2.0930240544,
    20: 2.0859634473,
    21: 2.0796138447,
    22: 2.0738730679,
    23: 2.0686576104,
    24: 2.0638985616,
    25: 2.0595385528,
    26: 2.0555294386,
    27: 2.0518305165,
    28: 2.0484071418,
    29: 2.0452296421,
    30: 2.0422724563,
    31: 2.0395134464,
    32: 2.0369333435,
    33: 2.0345152974,
    34: 2.0322445093,
    35: 2.0301079283,
    36: 2.0280940010,
    37: 2.0261924630,
    38: 2.0243941646,
    39: 2.0226909117,
    40: 2.0210753830,
    45: 2.0141033848,
    50: 2.0085591097,
    60: 2.0002978211,
    70: 1.9944371120,
    80: 1.9900634210,
    90: 1.9866745407,
    100: 1.9839715184,
    120: 1.9799304051,
}


def t_critico_95(gl: int) -> float:
    """Valor crítico t de Student (dos colas, 95 %) para ``gl`` grados de libertad."""
    if gl < 1:
        raise ValueError(f"Los grados de libertad deben ser >= 1 (recibido: {gl})")
    if gl in _T_CRIT_95:
        return _T_CRIT_95[gl]
    if gl > 120:
        # Expansión asintótica de Cornish-Fisher alrededor de z = 1.9599639845
        z = 1.959963984540054
        return z + (z**3 + z) / (4.0 * gl) + (5.0 * z**5 + 16.0 * z**3 + 3.0 * z) / (96.0 * gl * gl)
    # Interpolación lineal sobre 1/gl entre los dos nodos más cercanos de la tabla
    claves = sorted(_T_CRIT_95.keys())
    for a, b in zip(claves, claves[1:], strict=False):
        if a < gl < b:
            peso = (1.0 / gl - 1.0 / b) / (1.0 / a - 1.0 / b)
            return _T_CRIT_95[b] + peso * (_T_CRIT_95[a] - _T_CRIT_95[b])
    return 1.959963984540054


def ic95_t(valores: Sequence[float]) -> Tuple[float, float, float]:
    """Media e IC 95 % t de Student para una muestra: ``(media, li, ls)``."""
    arr = np.asarray(valores, dtype=float)
    n = int(arr.size)
    if n == 0:
        return 0.0, 0.0, 0.0
    media = float(np.mean(arr))
    if n == 1:
        return media, media, media
    sd = float(np.std(arr, ddof=1))
    if sd == 0.0:
        return media, media, media
    se = sd / math.sqrt(n)
    margen = t_critico_95(n - 1) * se
    return media, media - margen, media + margen


def ic95_emparejado(nuevo: Sequence[float], base: Sequence[float]) -> Tuple[float, float, float]:
    """Media e IC 95 % t de Student de ``nuevo - base``, emparejado elemento a elemento."""
    if len(nuevo) != len(base):
        raise ValueError(f"Longitudes distintas al emparejar: {len(nuevo)} vs {len(base)}")
    diffs = [float(a) - float(b) for a, b in zip(nuevo, base, strict=True)]
    return ic95_t(diffs)


def _medias_linaje_agregadas(
    por_tarea: Mapping[str, Mapping[str, Sequence[float]]],
    tareas: Sequence[str],
    grupos: Sequence[int],
) -> Tuple[List[float], Dict[int, List[float]]]:
    """Para cada linaje ``(grupo, i)``, media sobre ``tareas``."""
    todos: List[float] = []
    por_grupo: Dict[int, List[float]] = {}
    for g in grupos:
        g_key = str(g)
        n_linajes = len(por_tarea[tareas[0]][g_key])
        vals_g: List[float] = []
        for i in range(n_linajes):
            vals_g.append(sum(float(por_tarea[t][g_key][i]) for t in tareas) / len(tareas))
        por_grupo[g] = vals_g
        todos.extend(vals_g)
    return todos, por_grupo


def evaluar_veredicto(
    *,
    tipo: str,
    tareas_hito: Sequence[str],
    tareas_previas: Sequence[str],
    grupos: Sequence[int],
    actual: Mapping[str, Mapping[str, Sequence[float]]],
    mejor: Optional[Mapping[str, Mapping[str, Sequence[float]]]],
    umbrales_cumplidos: bool,
    sello_completo: bool,
    vueltas_gastadas: int,
    vueltas_max: int,
    reviertes_seguidos: int,
    sin_mejora_max: int,
    referencia_previas: Optional[Mapping[str, Mapping[str, Sequence[float]]]] = None,
) -> Dict[str, Any]:
    """Aplica la tabla de veredictos del encargo 67.

    ``actual`` y ``mejor`` tienen forma ``{tarea: {str(grupo): [media_linaje_1, ...]}}``.
    ``referencia_previas`` lleva las tareas confirmadas de hitos anteriores (si no se pasa, cae en ``mejor``).
    ``vueltas_gastadas`` es el total incluyendo la vuelta actual.
    ``reviertes_seguidos`` es el número de REVIERTE seguidos ANTES de esta vuelta.
    """
    if tipo not in ("mejora", "pieza"):
        raise ValueError(f"Tipo inválido: {tipo!r} (esperado 'mejora' o 'pieza')")

    detalle: Dict[str, Any] = {
        "regresiones": [],
        "diferencia_hito": None,
        "diferencia_por_grupo": {},
        "motivo": "",
    }

    # Comprobar siempre regresión en tareas de hitos anteriores (incluso en la primera medida del hito)
    base_previas = referencia_previas if referencia_previas is not None else mejor
    if base_previas is not None:
        for t in tareas_previas:
            if t not in actual or t not in base_previas:
                continue
            vals_act: List[float] = []
            vals_ref: List[float] = []
            for g in grupos:
                g_key = str(g)
                vals_act.extend(float(x) for x in actual[t][g_key])
                vals_ref.extend(float(x) for x in base_previas[t][g_key])
            media_d, li_d, ls_d = ic95_emparejado(vals_act, vals_ref)
            if media_d < -5.0 and ls_d < 0.0:
                detalle["regresiones"].append({"tarea": t, "media": round(media_d, 3), "ic95": [round(li_d, 3), round(ls_d, 3)]})

    # Caso 1: primera medida del hito (sin referencia previa de este hito)
    if mejor is None:
        if detalle["regresiones"]:
            nuevos_reviertes = reviertes_seguidos + 1
            if nuevos_reviertes >= sin_mejora_max:
                veredicto = "PARA"
                detalle["motivo"] = f"{nuevos_reviertes} REVIERTE seguidos (límite {sin_mejora_max})."
            elif vueltas_gastadas >= vueltas_max:
                veredicto = "PARA"
                detalle["motivo"] = f"Alcanzado el límite de {vueltas_max} vueltas."
            else:
                veredicto = "REVIERTE"
                detalle["motivo"] = "Regresión > 5 puntos con IC 95 % que excluye el cero en un hito anterior."
            return {
                "veredicto": veredicto,
                "codigo_salida": _codigo_salida(veredicto),
                "reviertes_seguidos": nuevos_reviertes,
                "actualiza_mejor": False,
                "detalle": detalle,
            }

        if umbrales_cumplidos:
            veredicto = "HITO" if sello_completo else "HITO PENDIENTE"
            detalle["motivo"] = "Primera medida cumple todos los umbrales del hito."
        else:
            veredicto = "REFERENCIA"
            detalle["motivo"] = "Primera medida del hito guardada como referencia."
        if veredicto == "REFERENCIA" and vueltas_gastadas >= vueltas_max:
            veredicto = "PARA"
            detalle["motivo"] = f"Alcanzado el límite de {vueltas_max} vueltas."
        return {
            "veredicto": veredicto,
            "codigo_salida": _codigo_salida(veredicto),
            "reviertes_seguidos": 0,
            "actualiza_mejor": veredicto in ("REFERENCIA", "HITO", "HITO PENDIENTE"),
            "detalle": detalle,
        }

    # Caso 2: hay mejor versión guardada -> diferencia emparejada en las tareas del hito actual
    act_todos, act_grupos = _medias_linaje_agregadas(actual, tareas_hito, grupos)
    mej_todos, mej_grupos = _medias_linaje_agregadas(mejor, tareas_hito, grupos)
    media_h, li_h, ls_h = ic95_emparejado(act_todos, mej_todos)
    detalle["diferencia_hito"] = {"media": round(media_h, 3), "ic95": [round(li_h, 3), round(ls_h, 3)]}

    diffs_grupo: Dict[int, float] = {}
    for g in grupos:
        mg, _, _ = ic95_emparejado(act_grupos[g], mej_grupos[g])
        diffs_grupo[g] = round(mg, 3)
        detalle["diferencia_por_grupo"][str(g)] = round(mg, 3)

    aceptado = False
    if detalle["regresiones"]:
        aceptado = False
        detalle["motivo"] = "Regresión > 5 puntos con IC 95 % que excluye el cero en un hito anterior."
    elif tipo == "mejora":
        aceptado = media_h > 0.0 and li_h > 0.0 and all(d > 0.0 for d in diffs_grupo.values())
        detalle["motivo"] = (
            "Mejora significativa (IC 95 % > 0 y positiva en cada grupo)."
            if aceptado
            else "No cumple mejora (requiere IC 95 % > 0 y diferencia positiva en cada grupo)."
        )
    else:  # pieza
        aceptado = li_h > -5.0
        detalle["motivo"] = (
            "Pieza aceptada (límite inferior del IC 95 % > -5 puntos)."
            if aceptado
            else "Pieza rechazada (límite inferior del IC 95 % <= -5 puntos)."
        )

    if aceptado:
        nuevos_reviertes = 0
        if umbrales_cumplidos:
            veredicto = "HITO" if sello_completo else "HITO PENDIENTE"
        else:
            veredicto = "ACEPTA"
            if vueltas_gastadas >= vueltas_max:
                veredicto = "PARA"
                detalle["motivo"] = f"Alcanzado el límite de {vueltas_max} vueltas sin cerrar el hito."
        return {
            "veredicto": veredicto,
            "codigo_salida": _codigo_salida(veredicto),
            "reviertes_seguidos": nuevos_reviertes,
            "actualiza_mejor": veredicto in ("ACEPTA", "HITO", "HITO PENDIENTE"),
            "detalle": detalle,
        }

    # No aceptado -> REVIERTE (o PARA si 3 seguidos o 8 vueltas)
    nuevos_reviertes = reviertes_seguidos + 1
    if nuevos_reviertes >= sin_mejora_max:
        veredicto = "PARA"
        detalle["motivo"] = f"{nuevos_reviertes} REVIERTE seguidos (límite {sin_mejora_max})."
    elif vueltas_gastadas >= vueltas_max:
        veredicto = "PARA"
        detalle["motivo"] = f"Alcanzado el límite de {vueltas_max} vueltas."
    else:
        veredicto = "REVIERTE"

    return {
        "veredicto": veredicto,
        "codigo_salida": _codigo_salida(veredicto),
        "reviertes_seguidos": nuevos_reviertes,
        "actualiza_mejor": False,
        "detalle": detalle,
    }


def _codigo_salida(veredicto: str) -> int:
    if veredicto in ("ACEPTA", "REFERENCIA", "HITO", "HITO PENDIENTE"):
        return 0
    if veredicto == "REVIERTE":
        return 1
    return 2
