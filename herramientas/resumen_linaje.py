"""Resumen de la evaluación reservada del linaje (``docs/PROTOCOLO_LINAJE.md``).

Lee los JSON de ``evaluar_minigrid.py`` (``{c1,c2}_{her,ctl}_{semilla}.json[.gz]``: condición, brazo con herencia o
control y semilla), comprueba la integridad y aplica el protocolo tal como está escrito:

- Por linaje, sobre las generaciones 2–20, E = éxitos con herencia − éxitos del control y L = muertes por lava del
  control − muertes por lava con herencia (``causa_fin == "lava"``).
- Wilcoxon de rangos con signo unilateral sobre los 10 linajes: ``scipy.stats.wilcoxon(d, zero_method="wilcox",
  alternative="greater")`` con ``method="auto"`` (el valor por defecto). El método que scipy usa se reconstruye con su
  misma regla: exacto si no hay ceros ni empates; si los hay y n ≤ 13, permutación exhaustiva de los 2ⁿ cambios de
  signo (exacta también); por encima, aproximación normal.
- Holm sobre cada familia (6 tareas para E en la condición 1, 3 tareas de lava para L en la condición 1 y 2 tareas para
  L en la condición 2), con m igual al tamaño de la familia. Una tarea sin ninguna diferencia distinta de 0 no tiene
  contraste: entra en Holm con p = 1.
- Mínimo de linajes no descartados: 7 en la familia de 6 tareas, 6 en las de 3 y 2. Por debajo, «sin potencia».
- Evitación asentada: límite superior del IC 95 % de Wilson de las muertes por lava con herencia en las generaciones
  11–20 (100 vidas) < 50 %.

Uso:
    python herramientas/resumen_linaje.py datos/evaluacion/minigrid/linaje/reservada [--json resumen.json]
"""

import argparse
import gzip
import json
import math
import os
from typing import Any, Dict, List, Optional, Sequence, Tuple

COMMIT_MEDIDO = "9ded71e1d8b9a9eb321b513a0876302c26096e10"
SEMILLAS = tuple(range(3100, 3110))
G = 20
TAREAS = {
    "c1": ("MiniGrid-LavaCrossingS9N2-v0", "MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0", "MiniGrid-FourRooms-v0",
           "MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0"),
    "c2": ("MiniGrid-LavaCrossingS9N2-v0", "MiniGrid-LavaGapS7-v0"),
}
CONFIGURACION = {"c1": "sin_manual", "c2": "ablacion_falso"}
LAVA_C1 = ("MiniGrid-LavaCrossingS9N2-v0", "MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0")
TRAMOS = (("g1", 1, 1), ("g2–5", 2, 5), ("g6–10", 6, 10), ("g11–20", 11, 20))
ALFA = 0.05


def leer(ruta: str) -> Dict[str, Any]:
    if os.path.exists(ruta):
        with open(ruta, encoding="utf-8") as f:
            return json.load(f)
    with gzip.open(ruta + ".gz", "rt", encoding="utf-8") as f:
        return json.load(f)


def wilson(k: int, n: int, z: float = 1.96) -> Tuple[float, float]:
    """IC 95 % de Wilson, en % (la misma fórmula que ``evaluar_minigrid.wilson``)."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return (round(100 * max(0.0, centro - margen), 1), round(100 * min(1.0, centro + margen), 1))


def holm(ps: Sequence[float]) -> List[float]:
    """p ajustados de Holm (paso a paso descendente, monótonos, recortados a 1)."""
    m = len(ps)
    orden = sorted(range(m), key=lambda i: ps[i])
    ajustados = [0.0] * m
    previo = 0.0
    for rango, i in enumerate(orden):
        previo = max(previo, min(1.0, (m - rango) * ps[i]))
        ajustados[i] = previo
    return ajustados


def metodo_scipy(d: Sequence[int]) -> str:
    """El método que ``scipy.stats.wilcoxon(method="auto")`` elige para ``d`` (scipy 1.18, ``_wilcoxon.py``)."""
    if len(d) > 50:
        return "aproximación normal (n > 50)"
    nz = [abs(x) for x in d if x != 0]
    ceros = len(d) - len(nz)
    empates = len(set(nz)) < len(nz)
    if not (empates or ceros):
        return "exacto"
    if len(d) <= 13:
        return f"exacto por permutación (2^{len(d)} cambios de signo)"
    return "aproximación normal"


def contraste(d: Sequence[int]) -> Dict[str, Any]:
    from scipy.stats import wilcoxon
    n = sum(1 for x in d if x != 0)
    if n == 0:
        return {"n_no_descartados": 0, "estadistico": None, "p": None, "metodo": "sin contraste (todas las diferencias 0)"}
    r = wilcoxon(list(d), zero_method="wilcox", alternative="greater")
    return {"n_no_descartados": n, "estadistico": float(r.statistic), "p": float(r.pvalue), "metodo": metodo_scipy(d)}


def cargar(directorio: str) -> Tuple[Dict[Tuple[str, str, str, int], List[Dict[str, Any]]],
                                     Dict[Tuple[str, str, str, int], Dict[str, Any]], List[str]]:
    """Filas por (condición, brazo, tarea, semilla), legado final y problemas de integridad."""
    filas: Dict[Tuple[str, str, str, int], List[Dict[str, Any]]] = {}
    legados: Dict[Tuple[str, str, str, int], Dict[str, Any]] = {}
    problemas: List[str] = []
    for c, tareas in TAREAS.items():
        for s in SEMILLAS:
            for b in ("her", "ctl"):
                d = leer(os.path.join(directorio, f"{c}_{b}_{s}.json"))
                cab = (d.get("commit"), d.get("semilla_reservada"), d.get("semilla"), d.get("generaciones"),
                       d.get("plazo_logico"), d.get("configuracion"), d.get("herencia"), d.get("herencia_control"))
                esperada = (COMMIT_MEDIDO, "linaje", s, G, 40.0, CONFIGURACION[c], b == "her", b == "ctl")
                if cab != esperada:
                    problemas.append(f"{c}_{b}_{s}: cabecera {cab} ≠ {esperada}")
                if [e["entorno"] for e in d["entornos"]] != list(tareas):
                    problemas.append(f"{c}_{b}_{s}: tareas {[e['entorno'] for e in d['entornos']]}")
                for e in d["entornos"]:
                    f = e["por_episodio"]
                    if e["latidos_cortados"] != 0:
                        problemas.append(f"{c}_{b}_{s} {e['entorno']}: {e['latidos_cortados']} latidos cortados")
                    if [x["generacion"] for x in f] != list(range(1, G + 1)):
                        problemas.append(f"{c}_{b}_{s} {e['entorno']}: generaciones incompletas")
                    if b == "ctl" and any(x["heredados"] for x in f):
                        problemas.append(f"{c}_{b}_{s} {e['entorno']}: el control recibió legado")
                    filas[(c, b, e["entorno"], s)] = f
                    legados[(c, b, e["entorno"], s)] = e.get("legado_final") or {}
            for t in tareas:
                sh = [x["semilla"] for x in filas[(c, "her", t, s)]]
                sc = [x["semilla"] for x in filas[(c, "ctl", t, s)]]
                if sh != sc:
                    problemas.append(f"{c} {t} {s}: semillas por generación distintas entre herencia y control")
    return filas, legados, problemas


def _cuenta(f: List[Dict[str, Any]], g0: int, g1: int, campo: str) -> int:
    if campo == "exito":
        return sum(1 for x in f if g0 <= x["generacion"] <= g1 and x["exito"])
    return sum(1 for x in f if g0 <= x["generacion"] <= g1 and x["causa_fin"] == "lava")


def resumir(directorio: str) -> Dict[str, Any]:
    filas, legados, problemas = cargar(directorio)
    if problemas:
        return {"integridad": problemas}
    tareas_res: Dict[str, Dict[str, Any]] = {}
    for c, tareas in TAREAS.items():
        for t in tareas:
            E = [_cuenta(filas[(c, "her", t, s)], 2, G, "exito") - _cuenta(filas[(c, "ctl", t, s)], 2, G, "exito")
                 for s in SEMILLAS]
            L = [_cuenta(filas[(c, "ctl", t, s)], 2, G, "lava") - _cuenta(filas[(c, "her", t, s)], 2, G, "lava")
                 for s in SEMILLAS]
            tramos: Dict[str, Any] = {}
            for nombre, g0, g1 in TRAMOS:
                n = len(SEMILLAS) * (g1 - g0 + 1)
                for b in ("her", "ctl"):
                    ex = sum(_cuenta(filas[(c, b, t, s)], g0, g1, "exito") for s in SEMILLAS)
                    lv = sum(_cuenta(filas[(c, b, t, s)], g0, g1, "lava") for s in SEMILLAS)
                    tramos[f"{nombre}/{b}"] = {"n": n, "exitos": ex, "ic_exito": wilson(ex, n), "lava": lv,
                                               "ic_lava": wilson(lv, n)}
            lava_her_11_20 = sum(_cuenta(filas[(c, "her", t, s)], 11, G, "lava") for s in SEMILLAS)
            props: Dict[str, Dict[str, Any]] = {}
            for s in SEMILLAS:
                leg = legados[(c, "her", t, s)]
                for p in list(leg.get("proposiciones", [])) + list(leg.get("previos", [])):
                    clave = f"{p.get('sujeto')} {p.get('relacion')}"
                    q = props.setdefault(clave, {"linajes": 0, "confianzas": [], "demostrada": 0})
                    q["linajes"] += 1
                    q["confianzas"].append(float(p.get("confianza", 0.0)))
                    q["demostrada"] += 1 if p.get("demostrada") else 0
            for q in props.values():
                cs = q.pop("confianzas")
                q["confianza_media"] = round(sum(cs) / len(cs), 3)
                q["confianza_min_max"] = [round(min(cs), 3), round(max(cs), 3)]
            tareas_res[f"{c}|{t}"] = {"E": E, "L": L, "E_total": sum(E), "L_total": sum(L),
                                      "contraste_E": contraste(E), "contraste_L": contraste(L), "tramos": tramos,
                                      "lava_her_11_20": lava_her_11_20,
                                      "ic_lava_her_11_20": wilson(lava_her_11_20, len(SEMILLAS) * 10),
                                      "legado_final": dict(sorted(props.items()))}

    def familia(clave: str, c: str, tareas: Sequence[str], minimo: int, wilson_requerido: bool) -> Dict[str, Any]:
        ps = [tareas_res[f"{c}|{t}"][clave]["p"] for t in tareas]
        aj = holm([1.0 if p is None else p for p in ps])
        reglas = {}
        for t, p_holm in zip(tareas, aj, strict=True):
            r = tareas_res[f"{c}|{t}"]
            n = r[clave]["n_no_descartados"]
            if n < minimo:
                veredicto = "sin potencia"
            else:
                cumple = p_holm < ALFA
                if wilson_requerido:
                    cumple = cumple and r["ic_lava_her_11_20"][1] < 50.0
                veredicto = "sí" if cumple else "no"
            reglas[t] = {"n_no_descartados": n, "minimo": minimo, "p": r[clave]["p"], "p_holm": round(p_holm, 6),
                         "metodo": r[clave]["metodo"], "veredicto": veredicto}
        return reglas

    reglas = {
        "aprende_la_tarea (c1, E, Holm m=6)": familia("contraste_E", "c1", TAREAS["c1"], 7, False),
        "evita_la_lava (c1, L, Holm m=3)": familia("contraste_L", "c1", LAVA_C1, 6, True),
        "corrige_el_hecho_falso (c2, L, Holm m=2)": familia("contraste_L", "c2", TAREAS["c2"], 6, True),
    }
    import scipy
    return {"integridad": [], "scipy": scipy.__version__, "tareas": tareas_res, "reglas": reglas}


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Resumen de la evaluación reservada del linaje (PROTOCOLO_LINAJE.md)")
    parser.add_argument("directorio")
    parser.add_argument("--json", default=None, help="Escribe el resumen completo en este JSON")
    args = parser.parse_args(argv)
    res = resumir(args.directorio)
    if res["integridad"]:
        print("INTEGRIDAD: FALLA")
        for p in res["integridad"]:
            print(" ", p)
        return 1
    print(f"INTEGRIDAD: OK · scipy {res['scipy']}")
    for nombre, fam in res["reglas"].items():
        print(nombre)
        for t, r in fam.items():
            print(f"  {t}: {r}")
    if args.json:
        with open(args.json, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
