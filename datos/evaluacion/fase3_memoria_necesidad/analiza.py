"""Encargo 54, parte C: aplica la puerta del DISENO (§3) a los datos de ``con_interruptor.py``.

Uso (desde la raíz): python datos/evaluacion/fase3_memoria_necesidad/analiza.py <carpeta con rama/ y main/> <salida.json>

- Pradera 1 (y 2, como información): diferencias pareadas por vida (rama − main) con IC 95 % normal (como
  ``fase3_huir/medir_huir._ic95_pareado_pp``): duración de la vida (pasos) y proporción de vueltas a lo recordado
  (vueltas / llegadas a arbustos con bayas, en las vidas con llegadas en las dos versiones).
- «Muerte por una necesidad conocida»: muerte por sed o hambre después de haber satisfecho esa necesidad al menos una vez
  (``muerte_necesidad.pasos_desde_ultimo`` distinto de «nunca»).
- Crafter: ``fase3_paso1b/fusion/analiza_fusion.crafter`` con 20 000 pasos (D17 con Holm, Hodges–Lehmann).
- Identidad: el resto de ficheros, comparados con ``herramientas/equivalencia.comparar_estructuras`` (sin tiempos).
"""
import json
import math
import os
import statistics
import sys
from collections import Counter
from typing import Any, Dict, List, Optional

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1b", "fusion"))
import analiza_fusion as af  # noqa: E402
from datos_json import leer_json  # noqa: E402
from equivalencia import comparar_estructuras  # noqa: E402

Z = 1.959963984540054


def ic(difs: List[float]) -> Dict[str, Any]:
    n = len(difs)
    m = statistics.mean(difs) if n else 0.0
    se = statistics.stdev(difs) / math.sqrt(n) if n > 1 else 0.0
    return {"n": n, "media": round(m, 4), "ic95": [round(m - Z * se, 4), round(m + Z * se, 4)]}


def conocida(v: Dict[str, Any]) -> bool:
    mn = v.get("muerte_necesidad")
    return v["causa"] in ("sed", "hambre") and isinstance(mn, dict) and mn.get("pasos_desde_ultimo") != "nunca"


def resumen(vidas: List[Dict[str, Any]], hogar: bool) -> Dict[str, Any]:
    pasos = [v["pasos"] for v in vidas]
    ll, vu = sum(v["llegadas"] for v in vidas), sum(v["vueltas"] for v in vidas)
    r: Dict[str, Any] = {
        "vidas": len(vidas), "vida_mediana": statistics.median(pasos), "vida_media": round(statistics.mean(pasos), 1),
        "causas": dict(Counter(v["causa"] for v in vidas).most_common()),
        "muertes_por_necesidad_conocida": sum(conocida(v) for v in vidas),
        "llegadas": ll, "vueltas_a_lo_recordado": vu, "prop_vueltas_global": round(vu / ll, 4) if ll else None,
        "cortados": sum(v["cortados"] for v in vidas),
        "contadores": {k: sum(v["contadores"][k] for v in vidas) for k in vidas[0]["contadores"]},
        "vidas_con_contador": {k: sum(v["contadores"][k] > 0 for v in vidas) for k in vidas[0]["contadores"]},
    }
    if hogar:
        e = [v["extra"] for v in vidas]
        a_tiempo = [x.get("paso_primer_bocado_otra_mancha") is not None and (
            x.get("paso_hogar_vacio") is None or x["paso_primer_bocado_otra_mancha"] < x["paso_hogar_vacio"]) for x in e]
        r["segunda_mancha_a_tiempo_pct"] = round(100.0 * sum(a_tiempo) / len(e), 2)
        r["vueltas_a_casa"] = sum(int(x.get("vueltas_a_casa") or 0) for x in e)
        r["vidas_con_vuelta_a_casa"] = sum(int(x.get("vueltas_a_casa") or 0) > 0 for x in e)
        r["_a_tiempo"] = a_tiempo
    return r


def pradera(base: str, nombre: str, hogar: bool) -> Optional[Dict[str, Any]]:
    filas = {}
    for v in ("rama", "main"):
        f = [os.path.join(base, v, f"{nombre}_{s}.json.gz") for s in (31, 32, 33)]
        if not all(os.path.exists(x) for x in f):
            return None
        filas[v] = [vida for x in f for vida in leer_json(x)["vidas"]]
    r, m = filas["rama"], filas["main"]
    assert [a["sem_vida"] for a in r] == [b["sem_vida"] for b in m]
    vida = ic([a["pasos"] - b["pasos"] for a, b in zip(r, m)])
    prop = ic([a["vueltas"] / a["llegadas"] - b["vueltas"] / b["llegadas"] for a, b in zip(r, m)
               if a["llegadas"] and b["llegadas"]])
    res: Dict[str, Any] = {"rama": resumen(r, hogar), "main": resumen(m, hogar), "dif_vida_pasos": vida,
                           "dif_prop_vueltas": prop,
                           "vidas_distintas": sum(a["pasos"] != b["pasos"] or a["causa"] != b["causa"] for a, b in zip(r, m))}
    res["puerta"] = {
        "contadores_activos": res["rama"]["contadores"]["rc_desbloqueadas_otra_necesidad"] > 0
        and res["rama"]["contadores"]["valoracion_recordadas_multinecesidad"] > 0,
        "vida_li_mayor_-25": vida["ic95"][0] > -25.0,
        "vueltas_li_mayor_-0.05": prop["ic95"][0] > -0.05,
        "cortados_0": res["rama"]["cortados"] == 0 and res["main"]["cortados"] == 0,
    }
    if hogar:
        at = [(a, b) for a, b in zip(res["rama"].pop("_a_tiempo"), res["main"].pop("_a_tiempo"))]
        res["segunda_mancha_a_tiempo_pareada"] = {"solo_rama": sum(a and not b for a, b in at),
                                                  "solo_main": sum(b and not a for a, b in at)}
        res["dif_vueltas_a_casa"] = ic([float((a["extra"].get("vueltas_a_casa") or 0) - (b["extra"].get("vueltas_a_casa") or 0))
                                        for a, b in zip(r, m)])
    return res


def identidad(base: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for f in sorted(os.listdir(os.path.join(base, "rama"))):
        if f.startswith(("pradera", "crafter_")) or f.endswith(".contadores.json"):
            continue
        a, b = leer_json(os.path.join(base, "rama", f)), leer_json(os.path.join(base, "main", f))
        a.pop("contadores", None)
        b.pop("contadores", None)
        d = comparar_estructuras(b, a)
        out[f] = {"identico": not d, "diferencias": d[:5], "n_diferencias": len(d)}
    return out


def contadores_crafter(base: str) -> Dict[str, Any]:
    tot: Dict[str, int] = {}
    for s in (31, 32, 33):
        p = os.path.join(base, "rama", f"crafter_{s}.json.contadores.json")
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8"))["contadores"].items():
                tot[k] = tot.get(k, 0) + int(v)
    return tot


def main() -> None:
    base, salida = sys.argv[1], sys.argv[2]
    original = af.logros_d17_conducta
    af.logros_d17_conducta = lambda pares, pasos_minimos: original(pares, pasos_minimos=20000)
    res: Dict[str, Any] = {"pradera1": pradera(base, "pradera1", False), "pradera2": pradera(base, "pradera2", True)}
    if all(os.path.exists(af._ruta(os.path.join(base, v), f"crafter_{s}")) for v in ("rama", "main") for s in (31, 32, 33)):
        cr = af.crafter(os.path.join(base, "rama"), os.path.join(base, "main"))
        cr["contadores_rama"] = contadores_crafter(base)
        cr["puerta"] = {"vida_hl_0.95": cr["vida"]["razon_hodges_lehmann"] >= 0.95, "ningun_logro_baja": not cr["bajan"]}
        res["crafter"] = cr
    res["identidad"] = identidad(base)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    corto = {k: v for k, v in res.items() if k != "crafter"}
    if "crafter" in res:
        corto["crafter"] = {k: res["crafter"].get(k) for k in ("vida", "score", "bajan", "cambios", "muertes",
                                                                "latidos_cortados", "contadores_rama", "puerta")}
    print(json.dumps(corto, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
