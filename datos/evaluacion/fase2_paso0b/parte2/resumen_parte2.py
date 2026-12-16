"""Resúmenes de las mediciones del encargo 16 (fase 2, paso 0b, parte 2).

Uso:
    python resumen_parte2.py a3 <raiz_repo> <carpeta_a3> <salida.json>     # A3: revalidación de la versión S, 5 réplicas
    python resumen_parte2.py b2 <raiz_repo> <carpeta_b2> <salida.json>     # B2: F1-14, 5 réplicas del positivo
    python resumen_parte2.py c2 <raiz_repo> <carpeta_c2> <salida.json>     # C2: línea base de Crafter

A3 y B2 usan ``herramientas/laboratorio.py resumir`` en cada réplica (``--ahorro-s``; ``--eleccion --acceso-objeto``).
Puerta (encargo 16): el veredicto esperado en al menos 4 de 5 réplicas, en cada latencia de contacto.
C2: la duración de la vida en pasos del entorno (sin la última vida de cada ejecución, censurada por el presupuesto),
la Score con su IC (bootstrap de episodios, la función de evaluar_crafter.py), las causas de muerte, los diagnósticos
de §6.4 y la potencia recalculada con la desviación medida (fórmula de §6.3).
"""
import glob
import json
import math
import os
import statistics
import sys
from typing import Any, Dict, List

RAIZ = sys.argv[2]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))

MINIMO = 4
UMBRAL_DMD = 0.05      # si la diferencia mínima detectable pasa de aquí, se proponen pasos por semilla para el 4 %
OBJETIVO_DMD = 0.04


def _replicas(carpeta: str) -> List[str]:
    return sorted(d for d in glob.glob(os.path.join(carpeta, "r*")) if os.path.isdir(d))


def a3(carpeta: str) -> Dict[str, Any]:
    import laboratorio as lab
    import laboratorio_estadistica as est
    salida: Dict[str, Any] = {}
    for mundo in ("camara", "minigrid"):
        reps = _replicas(os.path.join(carpeta, mundo))
        espec = lab.leer_espec("olvido", mundo, ahorro_s=True)
        por_agente: Dict[str, Any] = {}
        pool: Dict[str, Dict[str, List[Any]]] = {}
        cortados = 0
        for d in reps:
            res = lab.resumir("olvido", d, mundo, ahorro_s=True)
            cortados += int(res["latidos_cortados"])
            for ag, x in res["agentes"].items():
                y = por_agente.setdefault(ag, {"replicas": 0, "cumplen": 0, "olvido": {}, "ahorro": {}, "S_media": [],
                                               "ahorro_L_informacion": {}, "fallos": []})
                y["replicas"] += 1
                y["cumplen"] += int(x.get("criterio_instrumento", {}).get("cumple", False))
                for firma in ("olvido", "ahorro"):
                    v = x["veredictos"][firma]
                    y[firma][v] = y[firma].get(v, 0) + 1
                y["S_media"].append(x["firmas"]["ahorro"]["media"])
                vl = x["firmas"]["ahorro_L_informacion"]["veredicto"]
                y["ahorro_L_informacion"][vl] = y["ahorro_L_informacion"].get(vl, 0) + 1
                y["fallos"] += x.get("criterio_instrumento", {}).get("fallos", [])
            for ag, conds in lab._por_agente(lab._leer_datos("olvido", d, mundo, ahorro_s=True)).items():
                for c, filas in conds.items():
                    pool.setdefault(ag, {}).setdefault(c, []).extend(f["ensayos"] for f in filas)
        for ag, y in por_agente.items():
            y["puerta"] = y["cumplen"] >= MINIMO
            xs = [s for s in y.pop("S_media") if s is not None]
            y["S_media_de_replicas"] = round(sum(xs) / len(xs), 4) if xs else None
            exc = est.excluidas_ahorro_s(pool[ag], int(espec["firmas"]["ahorro_S"]["H"]))
            y["excluidas_juntas"] = exc
        esperados = set(lab.SINTETICOS["olvido"]) | set(lab.sinteticos_contacto_forzado(espec))
        salida[mundo] = {"replicas": len(reps), "latidos_cortados": cortados, "agentes": dict(sorted(por_agente.items())),
                         "faltan": sorted(esperados - set(por_agente)),
                         "puerta_a3": set(por_agente) >= esperados and all(y["puerta"] for y in por_agente.values()),
                         "hash_especificacion": lab.hash_json(espec)}
    return salida


def b2(carpeta: str) -> Dict[str, Any]:
    import laboratorio as lab
    reps = _replicas(carpeta)
    filas = []
    for d in reps:
        res = lab.resumir("extincion", d, "minigrid", eleccion=True, acceso_objeto=True)
        x = res["agentes"]["positivo"]["sin_asistir"]
        f = x["firmas"]
        filas.append({"replica": os.path.basename(d), "latidos_cortados": res["latidos_cortados"],
                      "veredictos": x["veredictos"], "recuperacion": f["recuperacion"],
                      "recuperacion_sin_filtro_veredicto": f["recuperacion_sin_filtro_informacion"]["veredicto"],
                      "recuperacion_sin_filtro": f["recuperacion_sin_filtro_informacion"]})
    aparece = sum(1 for r in filas if r["veredictos"]["recuperacion"] == "aparece")
    sin_filtro = sum(1 for r in filas if r["recuperacion_sin_filtro_veredicto"] == "aparece")
    return {"replicas": len(filas), "recuperacion_aparece": aparece, "recuperacion_sin_filtro_aparece": sin_filtro,
            "f1_14_resuelto": len(filas) == 5 and aparece >= MINIMO, "por_replica": filas}


def _cuantil(xs: List[float], q: float) -> float:
    ys = sorted(xs)
    i = q * (len(ys) - 1)
    lo, hi = math.floor(i), math.ceil(i)
    return ys[lo] + (ys[hi] - ys[lo]) * (i - lo)


def c2(carpeta: str) -> Dict[str, Any]:
    from scipy.stats import norm
    sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
    import evaluar_crafter as ec
    from datos_json import leer_json
    rutas = sorted(glob.glob(os.path.join(carpeta, "crafter_main_sh_*.json.gz")) + glob.glob(os.path.join(carpeta, "crafter_main_sh_*.json")))
    datos = [leer_json(r) for r in rutas]
    por_semilla, durs, censuradas, eps_todos = {}, [], [], []
    causas: Dict[str, int] = {}
    for j in datos:
        eps = j["por_episodio"]
        ultima = eps[-1]
        completas = eps[:-1] if ultima["vivo"] else eps
        cens = [e for e in eps if e["vivo"]]
        d = [float(e["pasos_entorno"]) for e in completas]
        durs += d
        censuradas += [{"semilla": j["semilla_base"], "pasos_entorno": e["pasos_entorno"]} for e in cens]
        eps_todos += eps
        for e in eps:
            c = e["causa_muerte"] if e["causa_muerte"] is not None else ("cortado por presupuesto" if e["vivo"] else "desconocida")
            causas[c] = causas.get(c, 0) + 1
        por_semilla[str(j["semilla_base"])] = {
            "pasos_entorno": j["pasos_entorno"], "episodios": j["episodios"], "score": j["score"],
            "score_ci_95": j["score_ci_95"], "latidos_cortados": j["latidos_cortados"], "ms_por_paso": j["ms_por_paso"],
            "tiempo_segundos": j["tiempo_segundos"], "duracion_media": round(statistics.mean(d), 2) if d else None,
            "plazo_logico": j["plazo_logico"], "vista": j["vista"], "manual": j["manual"], "perfil": j["perfil"],
            "sin_herencia": j["sin_herencia"], "commit": j.get("commit")}
    logs = [math.log(x) for x in durs]
    sd_log = statistics.stdev(logs)
    n = len(durs)
    z = float(norm.ppf(0.995) + norm.ppf(0.8))
    are = math.sqrt(3 / math.pi)
    dmd_log = z * sd_log * math.sqrt(2 / n) / are
    potencia = {}
    for efecto in (0.03, 0.04, 0.05):
        dz = math.log(1 + efecto) / (sd_log * math.sqrt(2 / n))
        potencia[f"{int(efecto * 100)}%"] = round(float(norm.cdf(dz * are - norm.ppf(0.995))), 3)
    res_pot: Dict[str, Any] = {"vidas_por_version": n, "sd_log": round(sd_log, 4),
                               "dmd_log": round(dmd_log, 5), "dmd_multiplicativa_pct": round(100 * (math.exp(dmd_log) - 1), 2),
                               "potencia": potencia,
                               "formula": "(z_0,995 + z_0,8)·sd_log·√(2/n)/√(3/π), en logaritmo; exp(·) − 1 (§6.3)"}
    if math.exp(dmd_log) - 1 > UMBRAL_DMD:
        n_obj = 2 * (z * sd_log / (are * math.log(1 + OBJETIVO_DMD))) ** 2
        media = statistics.mean(durs)
        res_pot["propuesta_4pct"] = {"vidas_necesarias": math.ceil(n_obj), "duracion_media": round(media, 2),
                                     "pasos_por_semilla": math.ceil(n_obj * media / 3)}
    tasas = {}
    import crafter.constants
    logros = sorted(crafter.constants.achievements)
    for lg in logros:
        tasas[lg] = round(100.0 * sum(1 for e in eps_todos if lg in e["logros"]) / len(eps_todos), 2)
    score = ec.calcular_crafter_score(tasas)
    lo, hi = ec.bootstrap_ci([{**e, "logros": set(e["logros"])} for e in eps_todos], logros, n_boot=2000, semilla=31)
    return {
        "por_semilla": por_semilla,
        "latidos_cortados": sum(v["latidos_cortados"] for v in por_semilla.values()),
        "duracion": {"vidas": n, "media": round(statistics.mean(durs), 2), "sd": round(statistics.stdev(durs), 2),
                     "mediana": _cuantil(durs, 0.5), "p10": _cuantil(durs, 0.1), "p25": _cuantil(durs, 0.25),
                     "p75": _cuantil(durs, 0.75), "p90": _cuantil(durs, 0.9), "min": min(durs), "max": max(durs),
                     "sd_log": round(sd_log, 4)},
        "censuradas": censuradas,
        "vidas_en_el_limite_de_10000": sum(1 for e in eps_todos if e["pasos_entorno"] >= 10000),
        "score_juntas": {"score": round(score, 2), "ic95": [round(lo, 2), round(hi, 2)], "episodios": len(eps_todos)},
        "causas_muerte": dict(sorted(causas.items(), key=lambda kv: -kv[1])),
        "diagnosticos": ec.agregar_diagnosticos(eps_todos),
        "potencia": res_pot,
    }


def main() -> None:
    orden, carpeta, salida = sys.argv[1], sys.argv[3], sys.argv[4]
    res = {"a3": a3, "b2": b2, "c2": c2}[orden](carpeta)
    os.makedirs(os.path.dirname(os.path.abspath(salida)), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1, default=str)
    print(json.dumps(res, ensure_ascii=False, default=str)[:3000])


if __name__ == "__main__":
    main()
