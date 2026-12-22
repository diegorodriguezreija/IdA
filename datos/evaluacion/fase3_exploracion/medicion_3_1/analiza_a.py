"""Encargo 61, parte A: aplica la puerta del subpaso 3.1 (``DISENO_3_1.md`` §3) como fija ``APLICACION_PUERTA_3_1.md``.

Uso (desde la raíz de un árbol con origin/main):
    python analiza_a.py <carpeta a/ con a_on/, main/ y celdas/> <carpeta main/ de Crafter> <salida.json>
"""
import json
import math
import os
import random
import statistics as st
import sys
from typing import Any, Dict, List, Sequence, Tuple

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crafter_comun as cc  # noqa: E402
from datos_json import leer_json  # noqa: E402  (herramientas/, puesto en sys.path por crafter_comun)
from equivalencia import comparar_estructuras  # noqa: E402
from laboratorio_estadistica import ic_media  # noqa: E402

SEM_MG = (31, 32)


# --- celdas M y ARS --------------------------------------------------------------------------------------------------
def celdas(d: str, v: str, celda: str, cond: str) -> Dict[Tuple[int, int], Dict[str, Any]]:
    out = {}
    for s in (31, 32, 33):
        p = os.path.join(d, f"{v}_{celda}_{cond}_{s}.jsonl")
        with open(p, encoding="utf-8") as f:
            for linea in f:
                x = json.loads(linea)
                out[(x["semilla"], x["k"])] = x
    return out


def contraste(a: Dict[Any, Dict[str, Any]], b: Dict[Any, Dict[str, Any]], campo: str, margen: float) -> Dict[str, Any]:
    claves = sorted(set(a) & set(b))
    d = [float(a[k][campo]) - float(b[k][campo]) for k in claves]
    m, lo, hi = ic_media(d, 0.99)
    return {"n": len(d), "media": round(m, 3), "ic99": [round(lo, 3), round(hi, 3)], "margen": margen,
            "cumple": lo > margen, "ic99_contiene_0": lo <= 0 <= hi,
            "medias": [round(st.mean(float(a[k][campo]) for k in claves), 3), round(st.mean(float(b[k][campo]) for k in claves), 3)]}


def puerta_celdas(d: str) -> Dict[str, Any]:
    res: Dict[str, Any] = {}
    for v in ("a_on", "a_off"):
        M = {c: celdas(d, v, "M", c) for c in ("saciado", "moderada", "alta")}
        A = {c: celdas(d, v, "ARS", c) for c in ("con_hallazgo", "sin_hallazgo")}
        cortados = sum(int(x.get("cortados", x.get("latidos_cortados", 0)) or 0) for g in list(M.values()) + list(A.values()) for x in g.values())
        res[v] = {
            "M_alta_menos_moderada": contraste(M["alta"], M["moderada"], "desplazamiento_max", 3.0),
            "M_moderada_menos_saciado": contraste(M["moderada"], M["saciado"], "desplazamiento_max", 3.0),
            "ARS_hallazgos": {"con_hallazgo": sum(x["hallazgo_en"] is not None for x in A["con_hallazgo"].values()),
                              "de": len(A["con_hallazgo"])},
            "ARS_desplazamiento_sin_menos_con": contraste(A["sin_hallazgo"], A["con_hallazgo"], "desplazamiento_20", 2.0),
            "ARS_giros_con_menos_sin": contraste(A["con_hallazgo"], A["sin_hallazgo"], "tasa_giros", 0.10),
            "cortados": cortados,
        }
    on, off = res["a_on"], res["a_off"]
    claves = ("M_alta_menos_moderada", "M_moderada_menos_saciado", "ARS_desplazamiento_sin_menos_con", "ARS_giros_con_menos_sin")
    res["puerta"] = {
        "M": on["M_alta_menos_moderada"]["cumple"] and on["M_moderada_menos_saciado"]["cumple"],
        "M_desaparece": not off["M_alta_menos_moderada"]["cumple"] and not off["M_moderada_menos_saciado"]["cumple"],
        "ARS_100_hallazgos": on["ARS_hallazgos"]["con_hallazgo"] == on["ARS_hallazgos"]["de"],
        "ARS": on["ARS_desplazamiento_sin_menos_con"]["cumple"] and on["ARS_giros_con_menos_sin"]["cumple"],
        "ARS_desaparece": not off["ARS_desplazamiento_sin_menos_con"]["cumple"] and not off["ARS_giros_con_menos_sin"]["cumple"],
        "por_contraste": {k: {"rama": on[k]["cumple"], "apagado": off[k]["cumple"]} for k in claves},
    }
    return res


# --- MiniGrid -------------------------------------------------------------------------------------------------------
def mg(d: str, nombre: str) -> Dict[str, Any]:
    return leer_json(os.path.join(d, nombre))


def eps_mg(d: str, tarea: str, sems: Sequence[int], suf: str = "") -> List[Dict[str, Any]]:
    return [e for s in sems for e in mg(d, f"mg_{tarea}{suf}_{s}.json")["entornos"][0]["por_episodio"]]


def ic_par(d: List[float], nivel: float = 0.95) -> Dict[str, Any]:
    if not d:
        return {"n": 0}
    m, lo, hi = ic_media(d, nivel)
    return {"n": len(d), "media": round(m, 3), f"ic{int(nivel * 100)}": [round(lo, 3), round(hi, 3)], "total": round(sum(d), 3)}


def exitos(r: List[Dict[str, Any]], m: List[Dict[str, Any]]) -> Dict[str, Any]:
    assert [e["semilla"] for e in r] == [e["semilla"] for e in m], "episodios no pareados"
    d = [int(a["exito"]) - int(b["exito"]) for a, b in zip(r, m)]
    er, em = sum(e["exito"] for e in r), sum(e["exito"] for e in m)
    b = sum(1 for a, c in zip(r, m) if a["exito"] and not c["exito"])
    c = sum(1 for a, cc_ in zip(r, m) if not a["exito"] and cc_["exito"])
    out = {"rama": er, "main": em, "episodios": len(r), "diferencia": er - em, "mcnemar_b_c": [b, c],
           "pareada": ic_par([float(x) for x in d]), "no_inferior": er >= em,
           "cortados": [sum(int(e.get("latidos_cortados", 0)) for e in r), sum(int(e.get("latidos_cortados", 0)) for e in m)]}
    lo = out["pareada"].get("ic95", [0, 0])[0] * len(r)
    hi = out["pareada"].get("ic95", [0, 0])[1] * len(r)
    out["ic95_diferencia_absoluta"] = [round(lo, 2), round(hi, 2)]
    return out


def puerta_keycorridor(r: List[Dict[str, Any]], m: List[Dict[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {"exitos": exitos(r, m)}
    out["casillas_visitadas"] = {"rama": sum(e["casillas_visitadas"] for e in r), "main": sum(e["casillas_visitadas"] for e in m),
                                 "pareada": ic_par([float(a["casillas_visitadas"] - b["casillas_visitadas"]) for a, b in zip(r, m)])}
    for pref in ("tras_puerta", "tras_llave"):
        for k in ("pasos", "nuevas", "repetidos"):
            c = f"{pref}_{k}"
            out[c] = {"rama": sum(e.get(c) or 0 for e in r), "main": sum(e.get(c) or 0 for e in m),
                      "episodios_con_dato": [sum(e.get(c) is not None for e in r), sum(e.get(c) is not None for e in m)],
                      "pareada_ambos_con_dato": ic_par([float(a[c] - b[c]) for a, b in zip(r, m) if a.get(c) is not None and b.get(c) is not None])}
        # repetidos por paso tras la puerta (tiempo tras abrir)
        pr = [e for e in r if e.get(f"{pref}_pasos")]
        pm = [e for e in m if e.get(f"{pref}_pasos")]
        out[f"{pref}_repetidos_por_paso"] = {"rama": round(sum(e[f"{pref}_repetidos"] for e in pr) / max(1, sum(e[f"{pref}_pasos"] for e in pr)), 4),
                                             "main": round(sum(e[f"{pref}_repetidos"] for e in pm) / max(1, sum(e[f"{pref}_pasos"] for e in pm)), 4)}
    out["puerta"] = {"mas_casillas_nuevas_tras_puerta": out["tras_puerta_nuevas"]["rama"] > out["tras_puerta_nuevas"]["main"],
                     "menos_repetidos_tras_puerta": out["tras_puerta_repetidos"]["rama"] < out["tras_puerta_repetidos"]["main"],
                     "exitos_no_inferiores": out["exitos"]["no_inferior"]}
    return out


# --- pradera ----------------------------------------------------------------------------------------------------------
def pradera(d: str, n: int) -> List[Dict[str, Any]]:
    return [v for s in (31, 32, 33) for v in leer_json(os.path.join(d, f"pradera{n}_{s}.json.gz"))["vidas"]]


def boot_dif(a: List[float], b: List[float], n_boot: int = 2000, semilla: int = 42) -> List[float]:
    """IC 95 % de la diferencia de totales (a − b) por bootstrap de vidas (cada versión con su número de vidas)."""
    rnd = random.Random(semilla)
    difs = sorted(sum(rnd.choice(a) for _ in a) - sum(rnd.choice(b) for _ in b) for _ in range(n_boot))
    return [round(difs[int(0.025 * n_boot)], 3), round(difs[int(0.975 * n_boot) - 1], 3)]


def puerta_pradera(r: List[Dict[str, Any]], m: List[Dict[str, Any]]) -> Dict[str, Any]:
    def tot(vs: List[Dict[str, Any]], f: Any) -> float:
        return sum(f(v) for v in vs)
    seg_r, seg_m = [float(v["come_segunda_mancha"]) for v in r], [float(v["come_segunda_mancha"]) for v in m]
    noop_r, noop_m = [float(v["contadores"]["noop_con_necesidad"]) for v in r], [float(v["contadores"]["noop_con_necesidad"]) for v in m]
    nec_r = tot(r, lambda v: v["contadores"]["despierta_con_necesidad"])
    nec_m = tot(m, lambda v: v["contadores"]["despierta_con_necesidad"])
    out = {
        "vidas": [len(r), len(m)],
        "come_segunda_mancha": {"rama": int(sum(seg_r)), "main": int(sum(seg_m)), "ic95_diferencia": boot_dif(seg_r, seg_m)},
        "noop_con_necesidad": {"rama": int(sum(noop_r)), "main": int(sum(noop_m)), "ic95_diferencia": boot_dif(noop_r, noop_m),
                               "cambio_relativo": round((sum(noop_r) - sum(noop_m)) / sum(noop_m), 4) if sum(noop_m) else None,
                               "por_100_pasos_con_necesidad": [round(100 * sum(noop_r) / max(1, nec_r), 2), round(100 * sum(noop_m) / max(1, nec_m), 2)]},
        "pasos_despierta_con_necesidad": [int(nec_r), int(nec_m)],
        "vida_mediana": [st.median(v["pasos"] for v in r), st.median(v["pasos"] for v in m)],
        "vida_media": [round(st.mean(v["pasos"] for v in r), 1), round(st.mean(v["pasos"] for v in m), 1)],
        "causas": [dict(sorted(_cuenta(v["causa"] for v in r).items())), dict(sorted(_cuenta(v["causa"] for v in m).items()))],
        "bayas": [tot(r, lambda v: v["bayas"]), tot(m, lambda v: v["bayas"])],
        "cortados": [tot(r, lambda v: v["cortados"]), tot(m, lambda v: v["cortados"])],
    }
    n = out["noop_con_necesidad"]
    out["puerta"] = {"mas_vidas_segunda_mancha": out["come_segunda_mancha"]["rama"] > out["come_segunda_mancha"]["main"],
                     "noop_fuerte_caida": bool(n["ic95_diferencia"][1] < 0 and n["cambio_relativo"] is not None and n["cambio_relativo"] <= -0.30),
                     "noop_por_tiempo_baja": n["por_100_pasos_con_necesidad"][0] < n["por_100_pasos_con_necesidad"][1]}
    return out


def _cuenta(xs: Any) -> Dict[str, int]:
    c: Dict[str, int] = {}
    for x in xs:
        c[str(x)] = c.get(str(x), 0) + 1
    return c


def identidad(a_path: str, b_path: str) -> Dict[str, Any]:
    a, b = leer_json(a_path), leer_json(b_path)
    for x in (a, b):
        for k in ("perfil", "interruptores", "contadores"):
            x.pop(k, None)
    d = comparar_estructuras(b, a)
    return {"identico": not d, "n_diferencias": len(d), "diferencias": d[:5]}


def main() -> None:
    da, dcm, salida = sys.argv[1], sys.argv[2], sys.argv[3]
    R, M = os.path.join(da, "a_on"), os.path.join(da, "main")
    res: Dict[str, Any] = {"celdas": puerta_celdas(os.path.join(da, "celdas"))}
    fr = {}
    for suf, nombre in (("", "con_manual"), ("_sm", "sin_manual")):
        fr[nombre] = exitos(eps_mg(R, "FourRooms-v0", SEM_MG, suf), eps_mg(M, "FourRooms-v0", SEM_MG, suf))
    res["fourrooms"] = fr
    res["keycorridor_s3r2"] = puerta_keycorridor(eps_mg(R, "KeyCorridorS3R2-v0", SEM_MG), eps_mg(M, "KeyCorridorS3R2-v0", SEM_MG))
    res["reservadas_informacion"] = {t: puerta_keycorridor(eps_mg(R, t, SEM_MG), eps_mg(M, t, SEM_MG))
                                     for t in ("KeyCorridorS3R3-v0", "BlockedUnlockPickup-v0")}
    res["resto_minigrid"] = {t: exitos(eps_mg(R, t, SEM_MG), eps_mg(M, t, SEM_MG))
                             for t in ("Dynamic-Obstacles-8x8-v0", "LavaGapS7-v0", "UnlockPickup-v0")}
    res["pradera2"] = puerta_pradera(pradera(R, 2), pradera(M, 2))
    p1r, p1m = pradera(R, 1), pradera(M, 1)
    res["pradera1_informacion"] = {
        "vida_mediana": [st.median(v["pasos"] for v in p1r), st.median(v["pasos"] for v in p1m)],
        "vida_media": [round(st.mean(v["pasos"] for v in p1r), 1), round(st.mean(v["pasos"] for v in p1m), 1)],
        "causas": [_cuenta(v["causa"] for v in p1r), _cuenta(v["causa"] for v in p1m)],
        "noop_con_necesidad": [sum(v["contadores"]["noop_con_necesidad"] for v in p1r),
                               sum(v["contadores"]["noop_con_necesidad"] for v in p1m)],
        "cortados": [sum(v["cortados"] for v in p1r), sum(v["cortados"] for v in p1m)]}
    lab = {}
    for f in sorted(os.listdir(R)):
        if f.startswith(("ext_", "rd_", "ajedrez_", "snake")):
            lab[f] = identidad(os.path.join(R, f), os.path.join(M, f))
    res["identidad_y_laboratorio"] = lab
    res["crafter"] = {"rama": cc.resumen(R),
                      "main": cc.resumen(dcm), "rama_frente_a_main": cc.comparar(R, dcm)}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    corto = {"celdas": res["celdas"]["puerta"], "fourrooms": {k: {kk: v[kk] for kk in ("rama", "main", "diferencia", "ic95_diferencia_absoluta", "no_inferior")} for k, v in fr.items()},
             "keycorridor_s3r2": res["keycorridor_s3r2"]["puerta"], "pradera2": res["pradera2"]["puerta"],
             "crafter": {"vida": {k: res["crafter"]["rama_frente_a_main"]["vida"][k] for k in ("razon_hl", "ic95_razon_hl")},
                         "bajan": res["crafter"]["rama_frente_a_main"]["bajan"], "cambios": res["crafter"]["rama_frente_a_main"]["cambios"],
                         "score": {"rama": res["crafter"]["rama"]["score_conjunto"], "main": res["crafter"]["main"]["score_conjunto"],
                                   "diferencia": res["crafter"]["rama_frente_a_main"]["score_diferencia"]}},
             "identidad": {k: v["identico"] for k, v in lab.items()}}
    print(json.dumps(corto, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
