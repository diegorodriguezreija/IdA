"""Análisis de los pilotos de main en KeyCorridorS3R2 y KeyCorridorS3R3 (encargo 41).

Aplica literalmente las reglas fijadas antes de medir en ``DISENO_PILOTOS.md``.
Lee los JSON de ``evaluar_minigrid.py`` y los de contadores de ``ejecutar_piloto.py`` desde una carpeta dada.

Uso:
    python datos/evaluacion/fase2_panel/analizar_piloto.py <carpeta_datos> [--salida resumen_piloto.json]
"""
import argparse
import gzip
import json
import math
import os
import statistics
from typing import Any, Dict, List, Optional, Tuple

Z_POT80 = 1.960 + 0.8416212335729143  # z_0.975 + z_0.80 = 2.8016
Z_95 = 1.959963984540054


def cargar_json(ruta: str) -> Dict[str, Any]:
    if not os.path.exists(ruta) and os.path.exists(ruta + ".gz"):
        ruta = ruta + ".gz"
    if ruta.endswith(".gz"):
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            return dict(json.load(f))
    with open(ruta, encoding="utf-8") as f:
        return dict(json.load(f))


def episodios_de(datos: Dict[str, Any], entorno: str) -> List[Dict[str, Any]]:
    for t in datos["entornos"]:
        if t["entorno"] == entorno:
            return list(t["por_episodio"])
    raise KeyError(f"entorno no encontrado: {entorno}")


def resumen_continuo(xs: List[float]) -> Dict[str, Any]:
    if not xs:
        return {"n": 0, "media": None, "sd": None, "mediana": None, "iqr": None}
    n = len(xs)
    s = sorted(xs)
    media = sum(xs) / n
    sd = statistics.stdev(xs) if n > 1 else 0.0
    med = statistics.median(s)
    q1 = s[int(0.25 * (n - 1))]
    q3 = s[int(0.75 * (n - 1))]
    return {
        "n": n,
        "media": round(media, 4),
        "sd": round(sd, 4),
        "mediana": round(med, 4),
        "iqr": [round(q1, 4), round(q3, 4)],
    }


def wilson(exitos: int, n: int) -> Tuple[float, float]:
    if n == 0:
        return 0.0, 0.0
    p = exitos / n
    z = Z_95
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    m = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return round(100.0 * max(0.0, c - m), 2), round(100.0 * min(1.0, c + m), 2)


def mmd_continua(sd: float, n: int) -> float:
    return round(Z_POT80 * sd / math.sqrt(n), 4)


def n_para_delta(sd: float, delta: float) -> Optional[int]:
    if delta <= 0 or sd <= 0:
        return None
    return int(math.ceil((Z_POT80 * sd / delta) ** 2))


def semiamplitud_prop(p: float, n: int, rho: float) -> float:
    """Semiamplitud del IC 95 % para diferencia de proporciones pareadas (en pp) bajo tasa p y correlación rho."""
    se = math.sqrt(2.0 * p * (1.0 - p) * (1.0 - rho) / n)
    return round(100.0 * Z_95 * se, 2)


def n_no_inferior_prop(p: float, margen_pp: float, rho: float) -> int:
    """N necesario para potencia 80 % en no inferioridad unilateral 2,5 % con margen ``margen_pp`` (en pp)."""
    var_d = 2.0 * p * (1.0 - p) * (1.0 - rho)
    delta = margen_pp / 100.0
    if var_d <= 0:
        return 0
    return int(math.ceil((Z_POT80 ** 2) * var_d / (delta ** 2)))


def extraer_medidas(filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    revisita = [f["pasos"] / max(1, f["casillas_visitadas"]) for f in filas]
    cas_vis = [float(f["casillas_visitadas"]) for f in filas]
    cas_60 = [float(f["casillas_ultimas_60"]) for f in filas]
    pasos_llave_cens = [float(f["primera_llave"]) if f["primera_llave"] is not None else float(f["max_pasos"]) for f in filas]
    pasos_llave = [float(f["primera_llave"]) for f in filas if f["primera_llave"] is not None]
    pasos_tras_llave = [float(f["pasos"] - f["primera_llave"]) for f in filas if f["primera_llave"] is not None]
    pasos_tras_llave_exito = [float(f["pasos"] - f["primera_llave"]) for f in filas if f["primera_llave"] is not None and f["exito"]]
    exitos = sum(1 for f in filas if f["exito"])
    agotados = sum(1 for f in filas if f["pasos"] >= f["max_pasos"])
    n = len(filas)
    return {
        "n": n,
        "latidos_totales": sum(int(f["latidos"]) for f in filas),
        "latidos_cortados": sum(int(f["latidos_cortados"]) for f in filas),
        "tasa_exito_pct": round(100.0 * exitos / max(1, n), 2),
        "exitos": exitos,
        "ic95_exito": list(wilson(exitos, n)),
        "tasa_llave_pct": round(100.0 * len(pasos_llave) / max(1, n), 2),
        "con_llave": len(pasos_llave),
        "pct_agotados": round(100.0 * agotados / max(1, n), 2),
        "pct_revisita_le_2_5": round(100.0 * sum(1 for x in revisita if x <= 2.5) / max(1, n), 2),
        "revisita": resumen_continuo(revisita),
        "casillas_visitadas": resumen_continuo(cas_vis),
        "casillas_ultimas_60": resumen_continuo(cas_60),
        "pasos_a_llave_cens": resumen_continuo(pasos_llave_cens),
        "pasos_a_llave": resumen_continuo(pasos_llave),
        "pasos_tras_llave": resumen_continuo(pasos_tras_llave),
        "pasos_tras_llave_exito": resumen_continuo(pasos_tras_llave_exito),
    }


def evaluar_techo_suelo(m: Dict[str, Any]) -> Dict[str, str]:
    ver: Dict[str, str] = {}
    # M1: revisita
    rev = m["revisita"]
    cv = m["casillas_visitadas"]
    if cv["mediana"] <= 3.0 or (m["pct_agotados"] >= 90.0 and rev["sd"] < 0.05 * rev["media"]):
        ver["M1_revisita"] = "SUELO"
    elif rev["media"] <= 2.5 or m["pct_revisita_le_2_5"] >= 90.0:
        ver["M1_revisita"] = "TECHO"
    else:
        ver["M1_revisita"] = "OK"
    # M2: pasos_a_llave_cens
    pl = m["pasos_a_llave"]
    if m["tasa_llave_pct"] <= 5.0:
        ver["M2_pasos_a_llave_cens"] = "SUELO"
    elif m["tasa_llave_pct"] >= 95.0 and pl["media"] is not None and pl["media"] <= 15.0:
        ver["M2_pasos_a_llave_cens"] = "TECHO"
    else:
        ver["M2_pasos_a_llave_cens"] = "OK"
    # M2 comp: pasos_tras_llave
    ptl = m["pasos_tras_llave"]
    if m["con_llave"] < 15:
        ver["M2_pasos_tras_llave"] = "SUELO"
    elif ptl["media"] is not None and ptl["media"] <= 15.0 and m["tasa_exito_pct"] >= 95.0:
        ver["M2_pasos_tras_llave"] = "TECHO"
    else:
        ver["M2_pasos_tras_llave"] = "OK"
    # Secundaria: tasa_exito
    if m["tasa_exito_pct"] <= 5.0:
        ver["exito"] = "SUELO"
    elif m["tasa_exito_pct"] >= 95.0:
        ver["exito"] = "TECHO"
    else:
        ver["exito"] = "OK"
    return ver


def sumar_contadores(lista: List[Dict[str, Any]]) -> Dict[str, Any]:
    res: Dict[str, Any] = {}
    for d in lista:
        for k, v in d.items():
            if k == "pct_latidos_efecto":
                continue
            if k == "maximo_guardados":
                res[k] = max(res.get(k, 0), int(v))
            else:
                res[k] = res.get(k, 0) + int(v)
    res["pct_latidos_efecto"] = round(100.0 * res.get("latidos_efecto", 0) / max(1, res.get("latidos", 0)), 6)
    return res


def comparar_pareado(filas_main: List[Dict[str, Any]], filas_ap: List[Dict[str, Any]]) -> Dict[str, Any]:
    assert len(filas_main) == len(filas_ap), "distinto número de episodios"
    distintos = 0
    for a, b in zip(filas_main, filas_ap):
        assert a["semilla"] == b["semilla"], "semillas desalineadas"
        if (a["pasos"] != b["pasos"] or a["exito"] != b["exito"]
                or a["casillas_visitadas"] != b["casillas_visitadas"]
                or a["primera_llave"] != b["primera_llave"]):
            distintos += 1
    return {"n_pareados": len(filas_main), "ep_distintos": distintos,
            "pct_ep_distintos": round(100.0 * distintos / max(1, len(filas_main)), 2)}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("carpeta")
    parser.add_argument("--salida", default=None)
    args = parser.parse_args()

    resumen: Dict[str, Any] = {}
    for corto, entorno in (("s3r2", "MiniGrid-KeyCorridorS3R2-v0"), ("s3r3", "MiniGrid-KeyCorridorS3R3-v0")):
        fm_31 = episodios_de(cargar_json(os.path.join(args.carpeta, f"{corto}_main_31.json")), entorno)
        fm_32 = episodios_de(cargar_json(os.path.join(args.carpeta, f"{corto}_main_32.json")), entorno)
        fa_31 = episodios_de(cargar_json(os.path.join(args.carpeta, f"{corto}_apagado_31.json")), entorno)
        fa_32 = episodios_de(cargar_json(os.path.join(args.carpeta, f"{corto}_apagado_32.json")), entorno)
        c_31 = cargar_json(os.path.join(args.carpeta, f"{corto}_contadores_31.json"))
        c_32 = cargar_json(os.path.join(args.carpeta, f"{corto}_contadores_32.json"))

        fm = fm_31 + fm_32
        fa = fa_31 + fa_32
        m_31 = extraer_medidas(fm_31)
        m_32 = extraer_medidas(fm_32)
        m_all = extraer_medidas(fm)
        a_all = extraer_medidas(fa)
        cont = sumar_contadores([c_31, c_32])
        comp = comparar_pareado(fm, fa)
        ts = evaluar_techo_suelo(m_all)

        casi_no_actua = (cont["pct_latidos_efecto"] < 0.1) or (comp["ep_distintos"] < 3)
        rol_panel = "no inferior" if casi_no_actua else "mejora"

        p = m_all["tasa_exito_pct"] / 100.0
        diseno_cierre = {
            "M1_revisita": {
                "sd": m_all["revisita"]["sd"],
                "mmd_n400": mmd_continua(m_all["revisita"]["sd"], 400),
                "mmd_n800": mmd_continua(m_all["revisita"]["sd"], 800),
                "n_10pct": n_para_delta(m_all["revisita"]["sd"], 0.10 * m_all["revisita"]["media"]),
            },
            "M2_pasos_a_llave_cens": {
                "sd": m_all["pasos_a_llave_cens"]["sd"],
                "mmd_n400": mmd_continua(m_all["pasos_a_llave_cens"]["sd"], 400),
                "mmd_n800": mmd_continua(m_all["pasos_a_llave_cens"]["sd"], 800),
                "n_10pct": n_para_delta(m_all["pasos_a_llave_cens"]["sd"], 0.10 * m_all["pasos_a_llave_cens"]["media"]),
            },
            "exito_no_inferior_5pp": {
                "p_main": round(p, 4),
                "semiamplitud_ic95_n400_rho0": semiamplitud_prop(p, 400, 0.0),
                "semiamplitud_ic95_n800_rho0": semiamplitud_prop(p, 800, 0.0),
                "semiamplitud_ic95_n800_rho05": semiamplitud_prop(p, 800, 0.5),
                "n_pot80_rho0": n_no_inferior_prop(p, 5.0, 0.0),
                "n_pot80_rho05": n_no_inferior_prop(p, 5.0, 0.5),
            },
        }
        resumen[entorno] = {
            "main_31": m_31,
            "main_32": m_32,
            "main_total": m_all,
            "apagado_total": a_all,
            "techo_suelo": ts,
            "contadores": cont,
            "comparacion_pareada": comp,
            "casi_no_actua": casi_no_actua,
            "rol_panel": rol_panel,
            "diseno_cierre": diseno_cierre,
        }

    texto = json.dumps(resumen, ensure_ascii=False, indent=2)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto + "\n")
    print(texto)


if __name__ == "__main__":
    main()
