"""La puerta G1 y G2 y el giro de cada prueba (DISENO.md, §5). Uso: puerta.py <carpeta main> <carpeta rama> <salida.json>
Cada carpeta contiene los lotes ``paso3``, ``hito``, ``camara`` y ``crafter5k`` (los que haya), con su ``cont``."""
import glob
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

M, R, SAL = sys.argv[1:4]
sal = {"giro": {}}
for lote in ("paso3", "hito", "camara", "crafter5k"):
    for g, c in (("main", M), ("rama", R)):
        js = [leer_json(f) for f in sorted(glob.glob(os.path.join(c, lote, "cont", "*.json"))) if not f.endswith("traza.json")]
        if not js:
            continue
        x = {q: sum(j.get(q, 0) for j in js) for q in ("latidos", "latidos_con_la_condicion", "latidos_que_compiten", "regla_distinta_de_la_esperada")}
        x["regla"] = sorted({j["regla"] for j in js})
        if "respuestas" in js[0]:
            x["respuestas"] = {q: sum(j["respuestas"][q] for j in js) for q in js[0]["respuestas"]}
            x["tasa"] = x["respuestas"]["giran"] / x["respuestas"]["validas"]
            x["vidas_que_giran"] = sum(bool(v["giran"]) for j in js for v in j["vidas_respuestas"])
        ra = {}
        for j in js:
            for k, v in j["rachas"].items():
                ra[k] = max(ra.get(k, 0), v) if k.endswith("(la mayor)") else ra.get(k, 0) + v
        x["rachas"] = ra
        sal["giro"].setdefault(lote, {})[g] = x
        print(lote, g, json.dumps(x, ensure_ascii=False))
a, b = sal["giro"]["paso3"]["main"]["tasa"], sal["giro"]["paso3"]["rama"]["tasa"]
sal["G1"] = {"main": a, "rama": b, "pasa": b <= 0.001 and b < a}
a, b = sal["giro"]["hito"]["main"]["tasa"], sal["giro"]["hito"]["rama"]["tasa"]
sal["G1b"] = {"main": a, "rama": b, "pasa": b <= 0.001 and b < a}
espec = lrd.leer_espec("minigrid", lrd.PRUEBA_SUCESOS)
celdas, e = espec["mundo"]["config"]["celdas_sucesos"], espec["estadistica"]
d, kr, cortados = [], {"main": [], "rama": []}, 0
for s in (31, 32):
    f = {g: leer_json(glob.glob(os.path.join(c, "paso3", f"rds_ida_{s}.json*"))[0])["vidas_filas"] for g, c in (("main", M), ("rama", R))}
    assert len(f["main"]) == len(f["rama"]) == 60
    for x, y in zip(f["main"], f["rama"], strict=True):
        assert (x["vida"], x["semilla"]) == (y["vida"], y["semilla"])
        cortados += x["latidos_cortados"] + y["latidos_cortados"]
        v = [est.rds_vida(z["ensayos"], celdas)["cortas"] for z in (x, y)]
        if None not in v:
            d.append(v[1] - v[0]); kr["main"].append(v[0]); kr["rama"].append(v[1])
c = est.comparar_medias(d, e["alfa"], 0.10)
sal["G2"] = {"n": len(d), "KR_cortas": {g: sum(x) / len(x) for g, x in kr.items()}, "diferencia": c, "pasa": c["ic95"][0] > -0.10, "cortados": cortados}
print("G1", sal["G1"], "G1b", sal["G1b"]); print("G2", sal["G2"])
with open(SAL, "w", encoding="utf-8") as f:
    json.dump(sal, f, ensure_ascii=False, indent=1)
