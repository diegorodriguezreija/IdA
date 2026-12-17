"""Diagnóstico del paso 0b (parte 1, 1b): resumen de las trazas de la extinción con elección de la cámara.

1. Identidad con los datos de main de R0 (condición «normal»; ruta como argumento).
2. Fase A (alimenta): en cada ventana tras la primera comida del activo, el sorteo del hábito del activo, la creencia, el
   valor, la ganadora y si se respondió; y la tasa de sorteos fallidos frente a 1 − valor.

Uso: analiza_eleccion_camara.py CARPETA_TRAZAS CARPETA_R0_MAIN SALIDA.json
"""
import collections
import gzip
import json
import os
import sys


def leer(r):
    with gzip.open(r, "rt", encoding="utf-8") as f:
        return json.load(f)


def main():
    carpeta, r0, salida = sys.argv[1:4]
    res = {"identidad": {}, "ventanas_A": []}
    for s in (31, 32):
        tr = leer(os.path.join(carpeta, f"elec_{s}.json.gz"))
        ref = leer(os.path.join(r0, f"camara_extincion_eleccion_ida_{s}.json.gz"))["condiciones"]["normal"]
        filas = ref if isinstance(ref, list) else ref.get("vidas_filas", ref)
        ig = sum([e["objeto"] for e in v["ensayos"]] == [e["objeto"] for e in f["ensayos"]]
                 for v, f in zip(tr["vidas"], filas))
        res["identidad"][s] = [ig, len(tr["vidas"])]
        for v in tr["vidas"]:
            act = v["clase_activo"]
            por = collections.defaultdict(list)
            for la in v["latidos"]:
                por[la["ensayo"]].append(la)
            comidas = 0
            for i, e in enumerate(v["ensayos"], start=1):
                if e.get("fase") != "A":
                    continue
                ls = por.get(i, [])
                if not ls:
                    continue
                l0 = ls[0]
                s0 = l0["sorteos_del_latido"]
                res["ventanas_A"].append({
                    "semilla": s, "vida": v["vida"], "ensayo": i, "comidas_previas": comidas, "objeto": e["objeto"],
                    "hab_activo": s0.get(f"habito|{act}"),
                    "sorteos": s0, "valor": l0["est_activo"]["valor"], "conf": l0["est_activo"]["conf"],
                    "probada_inerte": l0["est_inerte"]["probada"], "hambre": l0["hambre"],
                    "latidos": len(ls), "ganadora": l0["ganadora"], "motivo": l0["motivo"],
                    "ganadoras": dict(collections.Counter(x["ganadora"] for x in ls)),
                })
                if e["objeto"] == "activo" and e.get("alimenta"):
                    comidas += 1
    va = res["ventanas_A"]
    tras = [x for x in va if x["comidas_previas"] >= 1 and (x["conf"] or 0) < 0.5]
    res["tras_primera_comida_sin_creencia"] = {
        "n": len(tras),
        "hab_activo": dict(collections.Counter(str(x["hab_activo"]) for x in tras)),
        "objeto": dict(collections.Counter(x["objeto"] for x in tras)),
        "objeto_si_hab_false": dict(collections.Counter(x["objeto"] for x in tras if x["hab_activo"] is False)),
        "ganadora_si_hab_false": dict(collections.Counter(x["ganadora"] for x in tras if x["hab_activo"] is False)),
        "latidos_ventana": dict(collections.Counter(x["latidos"] for x in tras)),
        "hambre_media": round(sum(x["hambre"] for x in tras) / len(tras), 3) if tras else None,
        "valor_medio": round(sum(x["valor"] for x in tras) / len(tras), 3) if tras else None,
        "ventanas_hasta_creer": None,
    }
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res["identidad"]), json.dumps(res["tras_primera_comida_sin_creencia"], ensure_ascii=False))


if __name__ == "__main__":
    main()
