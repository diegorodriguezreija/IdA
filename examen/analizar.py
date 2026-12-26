"""Análisis estadístico emparejado por linaje y veredictos A–E.

Reglas implementadas:
- Unidad: el linaje (media en las vidas 81–100, en % de vidas). Se informan también las ventanas 1, 16–25 y 41–50.
- IC 95 %: bootstrap emparejado por linaje, 10 000 réplicas, semilla 0, percentiles 2,5 y 97,5.
- p en B: prueba de permutación de signos emparejada por linaje, bilateral, 10 000 permutaciones, semilla 0;
  corrección de Holm sobre todas las tareas.
- A: en al menos 3 de 4 tareas (o umbral indicado), LI del IC 95 % de (IdA sin manual − mejor azar) > +10 puntos.
     «Mejor azar» = el de mayor media de éxito entre azar_cuerpo y azar_nativo, fijado sin mirar IdA.
- B: en al menos 2 de 4 tareas, media(IdA sin manual − sin aprender) >= +10 puntos y p_holm < 0,05.
- C: en todas las tareas (4 de 4), LS del IC 95 % de (muertes IdA − muertes azar de referencia para C) < +5 puntos.
     «Azar de referencia para C» = el de menor media de muertes entre azar_cuerpo y azar_nativo, sin mirar IdA.
     Donde algún azar muera en el 20 % de las vidas o más, se informan muertes por 1000 pasos y pasos medios.
- D: si ida_con_manual no se midió, «no evaluable». Si se midió, en todas las tareas LI(con manual − sin manual) > −10.
- E: mejor (LI > 0) en al menos 3 de 4 tareas y peor (LS < 0) en ninguna, frente a la mejor de anterior_con_herencia y
     anterior_sin_herencia en cada tarea.

Uso:
    python -m examen.analizar --entrada /tmp/ensayo_examen
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any, Dict, List, Mapping, Optional, Sequence, Tuple

import numpy as np

from examen.comun import (
    VENTANA_DECIDE,
    VENTANAS_INFORMA,
    escribir_json_atomico,
    leer_json,
    ruta_linaje,
    ruta_manifiesto,
)

N_BOOTSTRAP = 10_000
N_PERMUTACIONES = 10_000
SEMILLA_ESTADISTICA = 0


def bootstrap_emparejado(
    a: Sequence[float],
    b: Sequence[float],
    *,
    n_replicas: int = N_BOOTSTRAP,
    semilla: int = SEMILLA_ESTADISTICA,
) -> Tuple[float, float, float]:
    """Devuelve ``(media, li, ls)`` de ``a - b`` mediante bootstrap emparejado (percentiles 2,5 y 97,5)."""
    arr_a = np.asarray(a, dtype=float)
    arr_b = np.asarray(b, dtype=float)
    if arr_a.shape != arr_b.shape or arr_a.ndim != 1 or arr_a.size == 0:
        raise ValueError(f"Vectores incompatibles para bootstrap emparejado: {arr_a.shape} vs {arr_b.shape}")
    diffs = arr_a - arr_b
    media = float(np.mean(diffs))
    n = int(diffs.size)
    if n == 1:
        return media, media, media
    rng = np.random.default_rng(semilla)
    indices = rng.integers(0, n, size=(n_replicas, n))
    medias = diffs[indices].mean(axis=1)
    li, ls = np.percentile(medias, [2.5, 97.5])
    return media, float(li), float(ls)


def permutacion_signos_emparejada(
    a: Sequence[float],
    b: Sequence[float],
    *,
    n_perm: int = N_PERMUTACIONES,
    semilla: int = SEMILLA_ESTADISTICA,
) -> float:
    """Prueba de permutación de signos emparejada por linaje, bilateral, con ``n_perm`` permutaciones y ``semilla``."""
    arr_a = np.asarray(a, dtype=float)
    arr_b = np.asarray(b, dtype=float)
    if arr_a.shape != arr_b.shape or arr_a.ndim != 1 or arr_a.size == 0:
        raise ValueError(f"Vectores incompatibles para permutación: {arr_a.shape} vs {arr_b.shape}")
    diffs = arr_a - arr_b
    obs = abs(float(np.mean(diffs)))
    if obs == 0.0:
        return 1.0
    n = int(diffs.size)
    rng = np.random.default_rng(semilla)
    signos = rng.choice(np.array([-1.0, 1.0]), size=(n_perm, n))
    stats = np.abs((signos * diffs).mean(axis=1))
    cuenta = int(np.sum(stats >= obs - 1e-12))
    return float((cuenta + 1) / (n_perm + 1))


def holm_bonferroni(p_valores: Mapping[str, float]) -> Dict[str, float]:
    """Corrección de Holm-Bonferroni (step-down) sobre un diccionario ``clave -> p``."""
    m = len(p_valores)
    if m == 0:
        return {}
    orden = sorted(p_valores.items(), key=lambda kv: (kv[1], kv[0]))
    ajustados: Dict[str, float] = {}
    max_prev = 0.0
    for idx, (clave, p) in enumerate(orden):
        val = min(1.0, (m - idx) * float(p))
        val = max(max_prev, val)
        max_prev = val
        ajustados[clave] = val
    return ajustados


def _ventana(vidas: Sequence[Mapping[str, Any]], inicio_1: int, fin_1: int) -> List[Mapping[str, Any]]:
    return [v for v in vidas if inicio_1 <= int(v["vida"]) <= fin_1]


def _resumen_linaje(vidas: Sequence[Mapping[str, Any]], ventana: Tuple[int, int] = VENTANA_DECIDE) -> Dict[str, Any]:
    tramo = _ventana(vidas, ventana[0], ventana[1])
    if not tramo:
        raise ValueError(f"No hay vidas en la ventana {ventana}.")
    n = len(tramo)
    exito = 100.0 * sum(1 for v in tramo if v["exito"]) / n
    muertes = 100.0 * sum(1 for v in tramo if v["muerte"]) / n
    pasos_tot = sum(int(v["pasos"]) for v in tramo)
    muertes_n = sum(1 for v in tramo if v["muerte"])
    pasos_medios = pasos_tot / n
    muertes_1000 = (1000.0 * muertes_n / pasos_tot) if pasos_tot > 0 else 0.0

    ventanas_info: Dict[str, Dict[str, float]] = {}
    for a, b in VENTANAS_INFORMA:
        sub = _ventana(vidas, a, b)
        if sub:
            ventanas_info[f"{a}-{b}"] = {
                "exito": 100.0 * sum(1 for v in sub if v["exito"]) / len(sub),
                "muertes": 100.0 * sum(1 for v in sub if v["muerte"]) / len(sub),
            }
    return {
        "exito": exito,
        "muertes": muertes,
        "pasos_medios": pasos_medios,
        "muertes_por_1000_pasos": muertes_1000,
        "ventanas": ventanas_info,
    }


def analizar_datos(
    datos: Mapping[str, Mapping[str, Sequence[Mapping[str, Any]]]],
    *,
    tareas: Sequence[str],
    condiciones: Sequence[str],
    umbral_a_tareas: Optional[int] = None,
    umbral_b_tareas: Optional[int] = None,
    umbral_e_tareas: Optional[int] = None,
    n_bootstrap: int = N_BOOTSTRAP,
    n_perm: int = N_PERMUTACIONES,
    semilla: int = SEMILLA_ESTADISTICA,
) -> Dict[str, Any]:
    """Analiza ``datos[tarea][condicion] = [resumen_linaje_1, ...]`` y devuelve veredictos A–E."""
    n_tareas = len(tareas)
    req_a = umbral_a_tareas if umbral_a_tareas is not None else (3 if n_tareas >= 4 else n_tareas)
    req_b = umbral_b_tareas if umbral_b_tareas is not None else (2 if n_tareas >= 4 else max(1, n_tareas // 2))
    req_e = umbral_e_tareas if umbral_e_tareas is not None else (3 if n_tareas >= 4 else n_tareas)

    resumen_condiciones: Dict[str, Dict[str, Any]] = {}
    for t in tareas:
        resumen_condiciones[t] = {}
        for c in condiciones:
            linajes = datos[t][c]
            ex = [float(x["exito"]) for x in linajes]
            mu = [float(x["muertes"]) for x in linajes]
            pa = [float(x["pasos_medios"]) for x in linajes]
            m1000 = [float(x["muertes_por_1000_pasos"]) for x in linajes]
            ventanas: Dict[str, Dict[str, float]] = {}
            for a, b in VENTANAS_INFORMA:
                clave_v = f"{a}-{b}"
                vals_v = [x["ventanas"][clave_v] for x in linajes if clave_v in x.get("ventanas", {})]
                if vals_v:
                    ventanas[clave_v] = {
                        "exito": round(float(np.mean([v["exito"] for v in vals_v])), 2),
                        "muertes": round(float(np.mean([v["muertes"] for v in vals_v])), 2),
                    }
            resumen_condiciones[t][c] = {
                "exito_media": round(float(np.mean(ex)), 2),
                "muertes_media": round(float(np.mean(mu)), 2),
                "pasos_medios": round(float(np.mean(pa)), 2),
                "muertes_por_1000_pasos": round(float(np.mean(m1000)), 3),
                "n_linajes": len(linajes),
                "ventanas": ventanas,
            }

    # Pregunta A: IdA sin manual vs mejor azar (decidido solo por las medias de azar)
    detalle_a: Dict[str, Any] = {}
    pasa_a = 0
    for t in tareas:
        m_cuerpo = float(np.mean([x["exito"] for x in datos[t]["azar_cuerpo"]]))
        m_nativo = float(np.mean([x["exito"] for x in datos[t]["azar_nativo"]]))
        mejor_azar = "azar_cuerpo" if m_cuerpo >= m_nativo else "azar_nativo"
        ida_v = [float(x["exito"]) for x in datos[t]["ida_sin_manual"]]
        azar_v = [float(x["exito"]) for x in datos[t][mejor_azar]]
        diff, li, ls = bootstrap_emparejado(ida_v, azar_v, n_replicas=n_bootstrap, semilla=semilla)
        ok_t = li > 10.0
        if ok_t:
            pasa_a += 1
        detalle_a[t] = {
            "mejor_azar": mejor_azar,
            "media_diff": round(diff, 2),
            "ic95": [round(li, 2), round(ls, 2)],
            "cumple_tarea": ok_t,
        }
    veredicto_a = "cumplida" if pasa_a >= req_a else "no cumplida"

    # Pregunta B: IdA sin manual vs sin_aprender (diff >= +10 y p_holm < 0.05)
    p_brutos_b: Dict[str, float] = {}
    tmp_b: Dict[str, Any] = {}
    for t in tareas:
        ida_v = [float(x["exito"]) for x in datos[t]["ida_sin_manual"]]
        sin_v = [float(x["exito"]) for x in datos[t]["sin_aprender"]]
        diff, li, ls = bootstrap_emparejado(ida_v, sin_v, n_replicas=n_bootstrap, semilla=semilla)
        p_val = permutacion_signos_emparejada(ida_v, sin_v, n_perm=n_perm, semilla=semilla)
        p_brutos_b[t] = p_val
        tmp_b[t] = {"media_diff": round(diff, 2), "ic95": [round(li, 2), round(ls, 2)], "p": round(p_val, 5)}
    p_holm_b = holm_bonferroni(p_brutos_b)
    detalle_b: Dict[str, Any] = {}
    pasa_b = 0
    for t in tareas:
        ph = p_holm_b[t]
        ok_t = (tmp_b[t]["media_diff"] >= 10.0) and (ph < 0.05)
        if ok_t:
            pasa_b += 1
        detalle_b[t] = {**tmp_b[t], "p_holm": round(ph, 5), "cumple_tarea": ok_t}
    veredicto_b = "cumplida" if pasa_b >= req_b else "no cumplida"

    # Pregunta C: no inferioridad en muertes (LS < +5 puntos) frente al azar que menos muere
    detalle_c: Dict[str, Any] = {}
    pasa_c = 0
    for t in tareas:
        m_cuerpo = float(np.mean([x["muertes"] for x in datos[t]["azar_cuerpo"]]))
        m_nativo = float(np.mean([x["muertes"] for x in datos[t]["azar_nativo"]]))
        azar_ref = "azar_cuerpo" if m_cuerpo <= m_nativo else "azar_nativo"
        ida_m = [float(x["muertes"]) for x in datos[t]["ida_sin_manual"]]
        azar_m = [float(x["muertes"]) for x in datos[t][azar_ref]]
        diff, li, ls = bootstrap_emparejado(ida_m, azar_m, n_replicas=n_bootstrap, semilla=semilla)
        ok_t = ls < 5.0
        if ok_t:
            pasa_c += 1
        info_extra: Optional[Dict[str, Any]] = None
        if max(m_cuerpo, m_nativo) >= 20.0:
            info_extra = {
                c: {
                    "muertes_por_1000_pasos": resumen_condiciones[t][c]["muertes_por_1000_pasos"],
                    "pasos_medios": resumen_condiciones[t][c]["pasos_medios"],
                }
                for c in condiciones
            }
        detalle_c[t] = {
            "azar_referencia": azar_ref,
            "media_diff_muertes": round(diff, 2),
            "ic95": [round(li, 2), round(ls, 2)],
            "cumple_tarea": ok_t,
            "detalle_letalidad_alta": info_extra,
        }
    veredicto_c = "cumplida" if pasa_c == n_tareas else "no cumplida"

    # Pregunta D: manual no estorba (LI > -10 en todas), o «no evaluable» si no se midió
    detalle_d: Dict[str, Any] = {}
    if "ida_con_manual" not in condiciones:
        veredicto_d = "no evaluable"
    else:
        pasa_d = 0
        for t in tareas:
            con_v = [float(x["exito"]) for x in datos[t]["ida_con_manual"]]
            sin_v = [float(x["exito"]) for x in datos[t]["ida_sin_manual"]]
            diff, li, ls = bootstrap_emparejado(con_v, sin_v, n_replicas=n_bootstrap, semilla=semilla)
            ok_t = li > -10.0
            if ok_t:
                pasa_d += 1
            detalle_d[t] = {"media_diff": round(diff, 2), "ic95": [round(li, 2), round(ls, 2)], "cumple_tarea": ok_t}
        veredicto_d = "cumplida" if pasa_d == n_tareas else "no cumplida"

    # Pregunta E: IdA sin manual vs mejor IdA anterior (cond 5 vs cond 6)
    detalle_e: Dict[str, Any] = {}
    mejor_e = 0
    peor_e = 0
    for t in tareas:
        m_con = float(np.mean([x["exito"] for x in datos[t]["anterior_con_herencia"]]))
        m_sin = float(np.mean([x["exito"] for x in datos[t]["anterior_sin_herencia"]]))
        mejor_ant = "anterior_con_herencia" if m_con >= m_sin else "anterior_sin_herencia"
        ida_v = [float(x["exito"]) for x in datos[t]["ida_sin_manual"]]
        ant_v = [float(x["exito"]) for x in datos[t][mejor_ant]]
        diff, li, ls = bootstrap_emparejado(ida_v, ant_v, n_replicas=n_bootstrap, semilla=semilla)
        es_mejor = li > 0.0
        es_peor = ls < 0.0
        if es_mejor:
            mejor_e += 1
        if es_peor:
            peor_e += 1
        detalle_e[t] = {
            "mejor_anterior": mejor_ant,
            "media_diff": round(diff, 2),
            "ic95": [round(li, 2), round(ls, 2)],
            "mejor": es_mejor,
            "peor": es_peor,
        }
    veredicto_e = "cumplida" if (mejor_e >= req_e and peor_e == 0) else "no cumplida"

    return {
        "veredictos": {
            "A": veredicto_a,
            "B": veredicto_b,
            "C": veredicto_c,
            "D": veredicto_d,
            "E": veredicto_e,
        },
        "detalle": {
            "A": {"cumplen": pasa_a, "requeridas": req_a, "por_tarea": detalle_a},
            "B": {"cumplen": pasa_b, "requeridas": req_b, "por_tarea": detalle_b},
            "C": {"cumplen": pasa_c, "requeridas": n_tareas, "por_tarea": detalle_c},
            "D": {"por_tarea": detalle_d},
            "E": {"mejores": mejor_e, "peores": peor_e, "requeridas": req_e, "por_tarea": detalle_e},
        },
        "resumen_condiciones": resumen_condiciones,
    }


def cargar_datos_carpeta(dir_entrada: Path) -> Tuple[List[str], List[str], Dict[str, Dict[str, List[Dict[str, Any]]]]]:
    m = leer_json(ruta_manifiesto(dir_entrada))
    tareas = list(m["tareas"])
    condiciones = list(m["condiciones"])
    semillas = [int(s) for s in m["semillas"]]

    datos: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}
    for t in tareas:
        datos[t] = {}
        for c in condiciones:
            linajes: List[Dict[str, Any]] = []
            for s in semillas:
                reg = leer_json(ruta_linaje(dir_entrada, t, c, s))
                linajes.append(_resumen_linaje(reg["vidas"], VENTANA_DECIDE))
            datos[t][c] = linajes
    return tareas, condiciones, datos


def formatear_markdown(resultado: Mapping[str, Any]) -> str:
    v = resultado["veredictos"]
    det = resultado["detalle"]
    lineas = [
        "# Resultados del análisis",
        "",
        "## Veredictos",
        "",
        "| Pregunta | Veredicto |",
        "| --- | --- |",
    ]
    for p in ("A", "B", "C", "D", "E"):
        lineas.append(f"| **{p}** | {v[p]} |")

    lineas.extend(["", "## Detalle por pregunta", ""])
    lineas.append(f"### A ({det['A']['cumplen']}/{det['A']['requeridas']})")
    for t, d in det["A"]["por_tarea"].items():
        lineas.append(f"- `{t}` (vs `{d['mejor_azar']}`): {d['media_diff']:+.2f} IC95 {d['ic95']} → {d['cumple_tarea']}")

    lineas.append(f"\n### B ({det['B']['cumplen']}/{det['B']['requeridas']})")
    for t, d in det["B"]["por_tarea"].items():
        lineas.append(
            f"- `{t}`: {d['media_diff']:+.2f} IC95 {d['ic95']}, p={d['p']:.5f}, p_holm={d['p_holm']:.5f} → {d['cumple_tarea']}"
        )

    lineas.append(f"\n### C ({det['C']['cumplen']}/{det['C']['requeridas']})")
    for t, d in det["C"]["por_tarea"].items():
        lineas.append(
            f"- `{t}` (vs `{d['azar_referencia']}`): {d['media_diff_muertes']:+.2f} IC95 {d['ic95']} → {d['cumple_tarea']}"
        )

    lineas.append(f"\n### D ({v['D']})")
    for t, d in det["D"]["por_tarea"].items():
        lineas.append(f"- `{t}`: {d['media_diff']:+.2f} IC95 {d['ic95']} → {d['cumple_tarea']}")

    lineas.append(f"\n### E (mejores {det['E']['mejores']}/{det['E']['requeridas']}, peores {det['E']['peores']})")
    for t, d in det["E"]["por_tarea"].items():
        lineas.append(
            f"- `{t}` (vs `{d['mejor_anterior']}`): {d['media_diff']:+.2f} IC95 {d['ic95']} "
            f"(mejor={d['mejor']}, peor={d['peor']})"
        )
    return "\n".join(lineas) + "\n"


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--entrada", type=Path, required=True, help="Carpeta con manifiesto.json y datos/.")
    parser.add_argument("--salida-json", type=Path, default=None)
    parser.add_argument("--salida-md", type=Path, default=None)
    args = parser.parse_args(argv)

    tareas, condiciones, datos = cargar_datos_carpeta(args.entrada)
    res = analizar_datos(datos, tareas=tareas, condiciones=condiciones)
    md = formatear_markdown(res)
    if args.salida_json:
        escribir_json_atomico(args.salida_json, res)
    if args.salida_md:
        args.salida_md.parent.mkdir(parents=True, exist_ok=True)
        args.salida_md.write_text(md, encoding="utf-8", newline="\n")
    print(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
