"""Diagnóstico del paso 0b (parte 1, H1): resumen de las trazas de la cámara (``traza_camara.py``).

1. Identidad: los ensayos de la traza (recogidas, anulado, duración) son los del piloto (``encaje/piloto``).
2. En cada ensayo previo 2..5: estado al abrirse la muestra y en sus latidos (sorteo del hábito, creencia, valor de la
   acción, probada, hambre, impulso, estrategias y ganadora), separado en anulados y recogidos.

Uso: analiza_camara.py CARPETA_TRAZAS SALIDA.json
"""

import glob
import gzip
import json
import os
import sys
from collections import Counter

AQUI = os.path.dirname(os.path.abspath(__file__))
PILOTO = os.path.join(AQUI, "..", "encaje", "piloto")


def leer(r):
    with gzip.open(r, "rt", encoding="utf-8") as f:
        return json.load(f)


def identidad(traza):
    nivel, semilla = int(traza["nivel"]), traza["semilla"]
    pil = leer(os.path.join(PILOTO, f"piloto_camara_{nivel}_{semilla}.json.gz"))
    iguales = 0
    for vt, vp in zip(traza["vidas"], pil["vidas_filas"], strict=True):
        a = [(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vt["ensayos"]]
        b = [(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vp["ensayos"]]
        iguales += a == b
    return iguales, len(traza["vidas"])


def media(xs):
    xs = [x for x in xs if x is not None]
    return round(sum(xs) / len(xs), 4) if xs else None


def main():
    carpeta, salida = sys.argv[1], sys.argv[2]
    res = {"identidad": {}, "por_nivel": {}}
    for r in sorted(glob.glob(os.path.join(carpeta, "cam_*.json.gz"))):
        tr = leer(r)
        nivel = str(int(tr["nivel"]))
        res["identidad"][os.path.basename(r)] = identidad(tr)
        acum = res["por_nivel"].setdefault(nivel, {"ensayos": []})
        for v in tr["vidas"]:
            por_ens = {}
            for la in v["latidos"]:
                por_ens.setdefault(la["ensayo"], []).append(la)
            for e in v["ensayos"]:
                if not e["previo"] or not 2 <= e["ensayo"] <= 5:
                    continue
                lats = [x for x in por_ens.get(e["ensayo"], []) if x["fase"] == "muestra"]
                if not lats:
                    continue
                l0 = lats[0]
                habito = [x["sorteos_del_latido"].get("habito|cuenco") for x in lats]
                acum["ensayos"].append({
                    "semilla": tr["semilla"], "vida": v["vida"], "ensayo": e["ensayo"], "anulado": e["anulado"],
                    "latidos_muestra": len(lats),
                    "hambre": l0["hambre"], "alimentacion": l0["alimentacion"],
                    "impulso_hambre": l0["impulsos"].get("hambre"),
                    "conf_nutritivo": l0["conf_nutritivo"], "valor_accion": l0["valor_accion_comer"],
                    "refuerzos": l0["refuerzos"], "probada": l0["probada"], "recuerdo_probada": l0["recuerdo_probada"],
                    "nutritivo_percibido": [w[1] for w in l0["W_vista"]], "W_vista": [w[0] for w in l0["W_vista"]],
                    "rechazada": [w[3] for w in l0["W_vista"]],
                    "sorteo_habito": sorted(set(str(h) for h in habito)),
                    "sorteos_l0": l0["sorteos_del_latido"],
                    "estrategias_l0": l0["estrategias"],
                    "ganadoras": dict(Counter(x["ganadora"] for x in lats)),
                    "primitivas": dict(Counter(x["primitiva"] for x in lats)),
                })
    for nivel, a in res["por_nivel"].items():
        ens = a["ensayos"]
        for etiqueta, sub in (("anulados", [e for e in ens if e["anulado"]]), ("recogidos", [e for e in ens if not e["anulado"]])):
            a[f"resumen_{etiqueta}"] = {
                "n": len(sub),
                "sorteo_habito": dict(Counter("|".join(e["sorteo_habito"]) for e in sub)),
                "conf_nutritivo_media": media([e["conf_nutritivo"] for e in sub]),
                "conf_nutritivo_max": max((e["conf_nutritivo"] or 0 for e in sub), default=None),
                "valor_accion_media": media([e["valor_accion"] for e in sub]),
                "refuerzos": dict(Counter(e["refuerzos"] for e in sub)),
                "probada": dict(Counter(e["probada"] for e in sub)),
                "nutritivo_percibido": dict(Counter(str(e["nutritivo_percibido"]) for e in sub)),
                "rechazada": dict(Counter(str(e["rechazada"]) for e in sub)),
                "hambre_media": media([e["hambre"] for e in sub]),
                "impulso_hambre": dict(Counter(str(e["impulso_hambre"]) for e in sub)),
                "estrategias_l0": dict(Counter(str(e["estrategias_l0"]) for e in sub)),
                "ganadoras": dict(sum((Counter(e["ganadoras"]) for e in sub), Counter())),
                "por_ensayo": dict(Counter(e["ensayo"] for e in sub)),
                "por_refuerzos_y_valor": dict(Counter(f"ref {e['refuerzos']} valor {e['valor_accion']}" for e in sub).most_common(12)),
            }
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res["identidad"]))
    for nivel, a in res["por_nivel"].items():
        for et in ("anulados", "recogidos"):
            print(nivel, et, json.dumps(a[f"resumen_{et}"], ensure_ascii=False))


if __name__ == "__main__":
    main()
