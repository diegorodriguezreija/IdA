"""Encargo 25, paso 3: análisis de las trazas de B1 en la cámara (solo lectura).

Uso: python analiza_traza_b1.py <raiz_worktree> <carpeta_trazas> <carpeta_b1> <salida.json>

1. Identidad: los ensayos de cada vida trazada (cebadas, recogidas, anulado, elecciones) son los de B1.
2. Por celda, en los ensayos de prueba (no previos), anulados frente a muestras completas, en el primer latido de la
   muestra: la confianza neta de NUTRITIVO de W (< 0,5: el rasgo ``nutritivo`` percibido es 0), el valor de COMER, la
   inhibición, el sorteo del hábito y el de «olvidado» de ese encuentro, y si el sorteo del hábito se mantiene igual en
   toda la ventana. En todos los latidos de la muestra de los anulados: la estrategia ganadora y la primitiva.
3. La ley: P(hábito «no») frente a 1 − valor de COMER, por tramos.
"""
import glob
import gzip
import json
import os
import sys
from collections import Counter, defaultdict

RAIZ, TRAZAS, B1, SALIDA = sys.argv[1:5]
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

CAMPOS = ("cebadas", "recogidas", "anulado", "elecciones")


def media(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


identidad = {}
grupos = defaultdict(lambda: defaultdict(list))   # celda -> grupo -> filas del primer latido
ganadoras = defaultdict(Counter)
primitivas = defaultdict(Counter)
ley = defaultdict(lambda: [0, 0])
for ruta in sorted(glob.glob(os.path.join(TRAZAS, "cam_b1_*.json.gz"))):
    with gzip.open(ruta, "rt", encoding="utf-8") as f:
        t = json.load(f)
    s = int(t["semilla"])
    b1 = leer_json(os.path.join(B1, f"rd_camara_ida_b1_{s}.json.gz"))
    filas_b1 = {int(x["vida"]): x for x in b1["vidas_filas"]}
    iguales = 0
    for v in t["vidas"]:
        eb = filas_b1[int(v["vida"])]["ensayos"]
        if len(eb) == len(v["ensayos"]) and all(all(a.get(c) == b.get(c) for c in CAMPOS) for a, b in zip(v["ensayos"], eb)):
            iguales += 1
        por_ensayo = defaultdict(list)
        for x in v["latidos"]:
            if x["fase"] == "muestra":
                por_ensayo[x["ensayo"]].append(x)
        for e in v["ensayos"]:
            lat = por_ensayo.get(e["ensayo"], [])
            if e["previo"] or not lat:
                continue
            celda = f"{e['k']},{e['d']}"
            x0 = lat[0]
            habs = [x["sorteos_del_latido"].get("habito|cuenco") for x in lat if "habito|cuenco" in x["sorteos_del_latido"]]
            olv = [x["sorteos_del_latido"].get("olvidado|cuenco") for x in lat if "olvidado|cuenco" in x["sorteos_del_latido"]]
            fila = {"conf": x0["conf_nutritivo"], "valor": x0["valor_accion_comer"], "inhibicion": x0["inhibicion"],
                    "nutritivo_W": max((w[1] for w in x0["W_vista"]), default=0.0),
                    "habito": habs[0] if habs else None, "habito_constante": len(set(habs)) <= 1,
                    "olvidado": olv[0] if olv else None, "latidos": len(lat)}
            grupos[celda]["anulado" if e["anulado"] else "completa"].append(fila)
            if habs:
                tramo = min(int(x0["valor_accion_comer"] * 10), 9) / 10
                ley[tramo][0] += 1
                ley[tramo][1] += int(habs[0] is False)
            if e["anulado"]:
                for x in lat:
                    ganadoras[celda][x["ganadora"]] += 1
                    primitivas[celda][x["primitiva"]] += 1
    identidad[s] = {"vidas": len(t["vidas"]), "identicas": iguales,
                    "cortados": sum(int(v["latidos_cortados"]) for v in t["vidas"])}

resumen = {}
for celda in sorted(grupos, key=lambda c: tuple(int(x) for x in c.split(","))):
    r = {}
    for g, filas in grupos[celda].items():
        n = len(filas)
        con = [f for f in filas if f["habito"] is not None]
        r[g] = {"n": n,
                "conf_media": media([f["conf"] for f in filas]),
                "conf_menor_0_5": round(sum(1 for f in filas if f["conf"] is not None and f["conf"] < 0.5) / n, 4),
                "nutritivo_W_percibido_0": round(sum(1 for f in filas if f["nutritivo_W"] == 0.0) / n, 4),
                "valor_comer_media": media([f["valor"] for f in filas]),
                "inhibicion_media": media([f["inhibicion"] for f in filas]),
                "con_sorteo_habito": len(con),
                "habito_no": sum(1 for f in con if f["habito"] is False),
                "habito_constante_en_la_ventana": sum(1 for f in con if f["habito_constante"]),
                "olvidado_sorteado": sum(1 for f in filas if f["olvidado"] is not None),
                "olvidado_si": sum(1 for f in filas if f["olvidado"] is True),
                "latidos_muestra_media": media([f["latidos"] for f in filas])}
    tot = sum(ganadoras[celda].values()) or 1
    r["ganadoras_en_anulados"] = {k: round(v / tot, 4) for k, v in ganadoras[celda].most_common()}
    r["primitivas_en_anulados"] = {k: round(v / tot, 4) for k, v in primitivas[celda].most_common()}
    resumen[celda] = r

salida = {"identidad": identidad, "celdas": resumen,
          "ley_habito": {f"{k:.1f}-{k + 0.1:.1f}": {"encuentros": n, "p_no": round(no / n, 3), "1_menos_valor_centro": round(1 - (k + 0.05), 3)}
                         for k, (n, no) in sorted(ley.items())}}
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
print(json.dumps(salida, ensure_ascii=False, indent=1))
