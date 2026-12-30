"""Encargo 96: las tablas del diagnóstico. ``python resumir_96.py --parte efecto|legado --carpeta CARPETA``.

IC del 95 % por remuestreo de linajes (10 000; pareados por sorteo entre grupos). Los mordiscos «después» son los de los 5 pasos
siguientes a cada decisión, por 1000 decisiones: un mordisco cuenta en todas las decisiones de los 5 pasos anteriores."""

import argparse
import collections
import json
import os
from typing import Any, Callable, Dict, List

import numpy as np
from medir_96 import PARTES

DESDE = 6
B = 10000
SIN_SABER = ("explorar", "estudiar", "seguir_en_movimiento")
BUSCAN = ("buscar_frontera", "buscar_recto", "buscar_pista")


def familia(quien: str) -> str:
    return "S3" if quien.startswith("S3|") else "explorar" if quien in SIN_SABER else "buscar" if quien in BUSCAN else "otros"


def cargar(parte: str, carpeta: str) -> Dict[str, List[List[Dict[str, Any]]]]:
    r: Dict[str, List[List[Dict[str, Any]]]] = {}
    for g in PARTES[parte]["grupos"]:
        r[g] = []
        for i in range(1, PARTES[parte]["linajes"] + 1):
            with open(os.path.join(carpeta, f"{parte}_{g}_{i:02d}.json"), encoding="utf-8") as f:
                r[g].append(json.load(f)["vidas"])
    return r


def ic(x: Any) -> List[float]:
    return [round(float(q), 3) for q in np.nanpercentile(x, [2.5, 97.5])]


def razon(num: Any, den: Any, m: Any, k: float = 1.0) -> Dict[str, Any]:
    """k · Σnum / Σden, con su IC por linaje."""
    num, den = np.asarray(num, float), np.asarray(den, float)
    if den.sum() == 0:
        return {"valor": None, "ic": None}
    with np.errstate(invalid="ignore", divide="ignore"):
        return {"valor": round(float(k * num.sum() / den.sum()), 3), "ic": ic(k * num[m].sum(1) / den[m].sum(1))}


def entre_y_dentro(x: Any) -> Any:
    """Desviación típica de las medias de linaje, y la que queda al quitar el azar de cada vida (componentes de varianza)."""
    medias, k = x.mean(-1), x.shape[-1]
    total, dentro = medias.var(-1, ddof=1), x.var(-1, ddof=1).mean(-1)
    return np.sqrt(total), np.sqrt(np.maximum(0.0, total - dentro / k)), np.sqrt(dentro)


def efecto(parte: str, r: Dict[str, List[List[Dict[str, Any]]]]) -> Dict[str, Any]:
    desde = DESDE if parte == "efecto" else 2
    v = {g: [[x for x in lin if x["vida"] >= desde] for lin in r[g]] for g in r}
    m = np.random.default_rng(0).integers(0, len(v["base"]), (B, len(v["base"])))
    x = {g: np.array([[y["pasos"] for y in lin] for lin in v[g]], float) for g in v}
    dif = x["S3"].mean(1) - x["base"].mean(1)
    sal: Dict[str, Any] = {"parte": parte, "latidos_cortados": sum(y["cortados"] for g in r for lin in r[g] for y in lin),
                           "dif_pasos": round(float(dif.mean()), 1), "ic95_dif": ic(dif[m].mean(1)), "mejoran": int((dif > 0).sum())}
    for g in v:
        todas = [y for lin in v[g] for y in lin]
        s = entre_y_dentro(x[g])
        b = entre_y_dentro(x[g][m])
        peores = np.sort(x[g].mean(1))
        q: Dict[str, Any] = {
            "pasos": round(float(x[g].mean()), 1), "ic95": ic(x[g].mean(1)[m].mean(1)), "mediana": float(np.median(x[g])),
            "causas": dict(collections.Counter(y["causa"] for y in todas).most_common()),
            "mordiscos_por_1000_pasos": razon([sum(y["mordiscos"] for y in lin) for lin in v[g]], x[g].sum(1), m, 1000.0),
            "encuentros_por_1000_pasos": razon([sum(y["encuentros"] for y in lin) for lin in v[g]], x[g].sum(1), m, 1000.0),
            "dt_medias_de_linaje": [round(float(s[0]), 1), ic(b[0])], "dt_propia_del_linaje": [round(float(s[1]), 1), ic(b[1])],
            "dt_entre_vidas": [round(float(s[2]), 1), ic(b[2])],
            "cuartiles_de_linaje": [round(float(z)) for z in np.percentile(peores, [0, 25, 50, 75, 100])],
        }
        for k in ("latidos", "con_peligro", "con_huida", "sin_lobo", "sin_posicion", "s3_pierde", "s3_cadena"):
            q[k] = sum(y.get(k, 0) for y in todas)
        q["clases"] = dict(sum((collections.Counter(y["clases"]) for y in todas), collections.Counter()))
        q["por_vida"] = [round(float(np.mean([lin[k]["pasos"] for lin in r[g]]))) for k in range(len(r[g][0]))]

        def suma(lin: List[Dict[str, Any]], campo: str, j: int, vale: Callable[[str], bool], clave: str = "") -> int:
            return sum(z[j] for y in lin for quien, dd in y[campo].items() if vale(quien) for t, z in dd.items() if clave in t)

        def filas(vale: Callable[[str], bool], v_g: Any = v[g]) -> Dict[str, Any]:
            n = [sum(y["todas"][k][0] for y in lin for k in y["todas"] if vale(k)) for lin in v_g]
            f: Dict[str, Any] = {"decisiones": int(sum(n)), "mordiscos_despues": razon(
                [sum(y["todas"][k][1] for y in lin for k in y["todas"] if vale(k)) for lin in v_g], n, m, 1000.0)}
            c = [[suma(lin, "cerca", j, vale) for lin in v_g] for j in range(6)]
            if sum(c[0]):
                f["con_peligro_sin_huida"] = {
                    "veces": sum(c[0]), "cambio_propio": razon(c[1], c[0], m), "cambio_total": razon(c[2], c[0], m),
                    "se_acerca_%": razon(c[3], c[0], m, 100.0), "se_aleja_%": razon(c[4], c[0], m, 100.0),
                    "mordiscos_despues": razon(c[5], c[0], m, 1000.0)}
            f["susto_recordado"] = {}
            for tramo in ("", "<20|<=8", "<20|>8", "20-99|<=8", "20-99|>8", "100+|<=8", "100+|>8"):
                c = [[suma(lin, "lejos", j, vale, tramo) for lin in v_g] for j in range(6)]
                if sum(c[0]):
                    f["susto_recordado"][tramo or "todo"] = {
                        "veces": sum(c[0]), "cambio_propio": razon(c[1], c[0], m), "se_acerca_%": razon(c[2], c[0], m, 100.0),
                        "se_aleja_%": razon(c[3], c[0], m, 100.0), "encuentros_despues": razon(c[4], c[0], m, 1000.0),
                        "mordiscos_despues": razon(c[5], c[0], m, 1000.0)}
            return f
        q["familias"] = {f: filas(lambda k, f=f: familia(k) == f) for f in ("S3", "explorar", "buscar", "otros")
                         if any(familia(k) == f for y in todas for k in y["todas"])}
        q["actos_S3"] = {a: filas(lambda k, a=a: k == a) for a in sorted({k for y in todas for k in y["todas"] if k.startswith("S3|")})}
        sal[g] = q
    a, b2 = entre_y_dentro(x["S3"][m]), entre_y_dentro(x["base"][m])
    sal["razon_dt_medias_S3_base"] = [round(float(x["S3"].mean(1).std(ddof=1) / x["base"].mean(1).std(ddof=1)), 2), ic(a[0] / b2[0])]
    return sal


def legado(parte: str, r: Dict[str, List[List[Dict[str, Any]]]]) -> Dict[str, Any]:
    n = len(r["veneno"])
    m = np.random.default_rng(0).integers(0, n, (B, n))
    sal: Dict[str, Any] = {"parte": parte, "latidos_cortados": sum(y["cortados"] for g in r for lin in r[g] for y in lin), "vidas": []}

    def cuentas(y: Dict[str, Any]) -> Any:
        return y["todas"].get("S3|esperar", [0])[0], sum(z[0] for k, z in y["todas"].items() if k.startswith("S3|"))
    for k in range(len(r["veneno"][0])):
        f: Dict[str, Any] = {"vida": k + 1}
        partes = {}
        for g in r:
            c = np.array([cuentas(lin[k]) for lin in r[g]], float)
            partes[g] = 100.0 * c[:, 0][m].sum(1) / np.maximum(1, c[:, 1][m].sum(1))
            por_linaje = 100.0 * c[:, 0] / np.maximum(1, c[:, 1])
            otros = [max((v for a, v in lin[k]["sesgo"].items() if a != "esperar"), default=0.0) for lin in r[g]]
            f[g] = {"esperar_%": razon(c[:, 0], c[:, 1], m, 100.0), "linajes_con_10_%_o_mas": int((por_linaje >= 10.0).sum()),
                    "peso_al_nacer": round(float(np.mean([lin[k]["peso_esperar"][0] for lin in r[g]])), 3),
                    "peso_al_morir": round(float(np.mean([lin[k]["peso_esperar"][1] for lin in r[g]])), 3),
                    "mayor_peso_de_otro_acto_al_morir": round(float(np.mean(otros)), 3),
                    "pasos": round(float(np.mean([lin[k]["pasos"] for lin in r[g]])), 1), "decisiones_S3": int(c[:, 1].sum())}
        f["ic95_dif_esperar"] = ic(partes["veneno"] - partes["limpio"])
        sal["vidas"].append(f)
    dif = np.array([np.mean([a["pasos"] - b["pasos"] for a, b in zip(x, y, strict=True)]) for x, y in zip(r["veneno"], r["limpio"], strict=True)])
    sal["dif_pasos_todas_las_vidas"] = [round(float(dif.mean()), 1), ic(dif[m].mean(1))]
    for g in r:
        sal[f"causas_{g}"] = dict(collections.Counter(y["causa"] for lin in r[g] for y in lin).most_common())
    return sal


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--parte", choices=sorted(PARTES), required=True)
    ap.add_argument("--carpeta", required=True)
    a = ap.parse_args()
    datos = cargar(a.parte, a.carpeta)
    print(json.dumps((legado if "legado" in a.parte else efecto)(a.parte, datos), ensure_ascii=False, indent=1))
