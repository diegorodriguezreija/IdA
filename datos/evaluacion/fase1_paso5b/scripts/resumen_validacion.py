"""Resumen de la validación del paso 5b (puertas P1-P4 fijadas en el encargo antes de medir). Uso:
    python resumen_validacion.py <carpeta_datos> <salida.json>

P1. DoorKey-5x5 sin manual, 61-62, 200 episodios por semilla, la rama: tasa conjunta ≥ 65 %.
P2. Lo mismo con la regla apagada (INCENTIVO = False): tasa conjunta ≤ 58 %.
P3. Humo MiniGrid, niveles 1-3, 50 episodios, con y sin manual, semillas 31 y 32: ninguna tarea baja más de 20 pp frente
    a main en ninguna de las dos semillas. DoorKey-8x8 y Unlock sin manual: información si bajan ≤ 20 pp (se marca si
    bajan más de 5 pp); fallo si bajan más de 20 pp.
P4. Crafter sin herencia 31-33, 20 000 pasos: Score de la rama ≥ 80 % del de main por semilla; ningún logro que main
    consigue en ≥ 3 episodios desaparece en la rama (la lectura del humo del paso 4); se informa además, por logro, la
    diferencia de episodios. Con herencia: solo información.
Todas: 0 latidos cortados."""
import gzip
import json
import os
import sys

B, SAL = sys.argv[1], sys.argv[2]


def leer(base):
    for p in (base + ".json.gz", base + ".json"):
        if os.path.exists(p):
            return json.load(gzip.open(p, "rt", encoding="utf-8")) if p.endswith(".gz") else json.load(open(p, encoding="utf-8"))
    raise FileNotFoundError(base)


out = {}
# ---- P1 y P2
def conjunta(ficheros):
    ex = n = cort = 0
    por = {}
    for f in ficheros:
        d = leer(f)
        e = d["entornos"][0] if "entornos" in d else d
        ex += e["exitos"]; n += e["episodios"]; cort += e["latidos_cortados"]
        por[os.path.basename(f)] = [e["exitos"], e["episodios"], e["tasa_exito"], e.get("latidos_cortados")]
    return {"exitos": ex, "episodios": n, "tasa": round(100 * ex / n, 1), "cortados": cort, "por_semilla": por}


p1 = conjunta([f"{B}/p1/dk5_rama_{s}" for s in (61, 62)])
p1_main = conjunta([f"{B}/p1/dk5_main_{s}" for s in (61, 62)])
p1["cumple"] = p1["tasa"] >= 65.0 and p1["cortados"] == 0
out["P1"] = {"rama": p1, "main_info": p1_main, "umbral": "≥ 65 %"}
print(f"P1 rama 61-62: {p1['tasa']} % ({p1['exitos']}/{p1['episodios']}), cortados {p1['cortados']} -> "
      f"{'CUMPLE' if p1['cumple'] else 'NO CUMPLE'}; main (info) {p1_main['tasa']} %")
if os.path.isdir(f"{B}/p2"):
    p2 = conjunta([f"{B}/p2/dk5_rama_sin_regla_{s}" for s in (61, 62)])
    p2["cumple"] = p2["tasa"] <= 58.0 and p2["cortados"] == 0
    out["P2"] = {"rama_sin_regla": p2, "umbral": "≤ 58 %"}
    print(f"P2 rama sin la regla 61-62: {p2['tasa']} % -> {'CUMPLE' if p2['cumple'] else 'NO CUMPLE'}")

# ---- P3
p3 = {"tareas": {}, "cortados": 0}
peor = {}
for s in (31, 32):
    if not os.path.exists(f"{B}/humo_mg_{s}"):
        continue
    for n in (1, 2, 3):
        for c in ("con", "sin"):
            m = leer(f"{B}/humo_mg_{s}/mg_main_n{n}_{c}_{s}")
            r = leer(f"{B}/humo_mg_{s}/mg_rama_n{n}_{c}_{s}")
            for em, er in zip(m["entornos"], r["entornos"], strict=True):
                assert em["entorno"] == er["entorno"]
                p3["cortados"] += int(em["latidos_cortados"]) + int(er["latidos_cortados"])
                d = round(float(er["tasa_exito"]) - float(em["tasa_exito"]), 1)
                p3["tareas"][f"{s}|{c}|{em['entorno']}"] = [float(em["tasa_exito"]), float(er["tasa_exito"]), d]
                peor[s] = min(peor.get(s, 0.0), d)
p3["peor_por_semilla"] = peor
info = {k: v for k, v in p3["tareas"].items() if "|sin|" in k and ("DoorKey-8x8" in k or "Unlock-v0" in k)}
p3["doorkey8_unlock_sin"] = info
p3["marcadas_mas_de_5pp"] = [k for k, v in info.items() if v[2] < -5.0]
p3["cumple"] = bool(peor) and all(v >= -20.0 for v in peor.values()) and p3["cortados"] == 0
out["P3"] = p3
print(f"P3 peor diferencia por semilla {peor}, cortados {p3['cortados']} -> {'CUMPLE' if p3['cumple'] else 'NO CUMPLE'}")
for k, v in info.items():
    print(f"   {k}: main {v[0]} rama {v[1]} ({v[2]:+})")

# ---- P4
def crafter(et_m, et_r, carpeta):
    res, ok = {}, True
    for s in (31, 32, 33):
        m = leer(f"{B}/{carpeta}/crafter_{et_m}_{s}")
        r = leer(f"{B}/{carpeta}/crafter_{et_r}_{s}")
        em, er = m["episodios"], r["episodios"]
        dif_ep = {k: round(r["tasas_logros"].get(k, 0) / 100 * er - t / 100 * em, 1) for k, t in m["tasas_logros"].items()}
        perd = [k for k, t in m["tasas_logros"].items() if t / 100 * em >= 3 - 1e-6 and r["tasas_logros"].get(k, 0) == 0]
        ratio = round(r["score"] / m["score"], 3) if m["score"] else None
        c_ok = ratio is not None and ratio >= 0.8 and not perd and r["latidos_cortados"] == 0 and m["latidos_cortados"] == 0
        ok &= c_ok
        res[s] = {"score_main": m["score"], "score_rama": r["score"], "ratio": ratio, "episodios": [em, er],
                  "logros_desaparecidos": perd, "dif_episodios_por_logro": dif_ep,
                  "logros_con_3_o_mas_episodios_menos": [k for k, v in dif_ep.items() if v <= -3],
                  "muertes_main": m.get("causas_muerte"), "muertes_rama": r.get("causas_muerte"),
                  "cortados": [m["latidos_cortados"], r["latidos_cortados"]], "commits": [m["commit"][:7], r["commit"][:7]],
                  "cumple": c_ok}
        print(f"   {carpeta} {s}: {m['score']:.2f} -> {r['score']:.2f} ({ratio}) ep {[em, er]} desaparecidos {perd} "
              f"≥3 ep menos {res[s]['logros_con_3_o_mas_episodios_menos']} cortados {res[s]['cortados']}")
    return res, ok


if os.path.isdir(f"{B}/humo_crafter_sh"):
    print("P4 Crafter sin herencia:")
    r4, ok4 = crafter("main_sh", "rama_sh", "humo_crafter_sh")
    out["P4"] = {"sin_herencia": r4, "cumple": ok4}
    print(f"P4 -> {'CUMPLE' if ok4 else 'NO CUMPLE'}")
if os.path.isdir(f"{B}/humo_crafter_ch"):
    print("Crafter con herencia (información):")
    rch, _ = crafter("main_ch", "rama_ch", "humo_crafter_ch")
    out["P4_con_herencia_info"] = rch
json.dump(out, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
