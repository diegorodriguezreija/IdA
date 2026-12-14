"""Paso 5b, juicio, parte A: tabla firma × mundo × agente (main frente a rama) y puertas A1 y A2.

Criterio fijado antes de ver los datos (ver INFORME.md, apartado A.1):
- Deciden (A1 y A2): adquisición y extinción con elección (dos mundos), recuperación (cámara), apetito específico
  (preferencia de hambre y de sed), instinto del laboratorio (ventaja, práctica, flexibilidad), flexibilidad de la
  cámara, olvido (a) en los dos mundos; para IdA y cada ablación.
- Información: ventaja del instinto de la cámara (F1-12), recuperación del laboratorio (F1-14), ahorro (F1-13).
- A2 usa el campo «media» de la firma (práctica: «proporcion»; recuperación y apetito: cada contraste). La
  flexibilidad (no inferioridad) no tiene media: se informa su diferencia y A2 no se le aplica.
Uso: python analizar_a.py <carpeta_resumenes_main> <carpeta_resumenes_rama> <salida.json> <salida.md>
"""
import json
import os
import sys

M, R, SAL_J, SAL_MD = sys.argv[1:5]
RES = [("extincion_eleccion_minigrid", "laboratorio", "extincion"), ("extincion_eleccion_camara", "cámara", "extincion"),
       ("apetito_especifico_camara", "cámara", "apetito_especifico"), ("instinto_minigrid", "laboratorio", "instinto"),
       ("instinto_camara", "cámara", "instinto"), ("olvido_minigrid", "laboratorio", "olvido"),
       ("olvido_camara", "cámara", "olvido")]


def filas(res, mundo, prueba):
    """(firma, componente, media, ic, veredicto, decide, nota) por agente."""
    out = {}
    for ag, v in res["agentes"].items():
        lst = []
        if prueba == "extincion":
            f = v["sin_asistir"]["firmas"]
            for k in ("adquisicion", "extincion"):
                lst.append((k, "", f[k]["media"], f[k]["ic95"], f[k]["veredicto"], True, ""))
            rec = f["recuperacion"]; dec = mundo == "cámara"
            for c, nom in (("pausa_larga_frente_a_corta", "L−C"), ("normal_frente_a_sin_efecto", "N−SE")):
                lst.append(("recuperacion", nom, rec[c]["media"], rec[c]["ic95"], rec["veredicto"], dec,
                            "" if dec else "información (F1-14)"))
        elif prueba == "apetito_especifico":
            f = v["firmas"]["apetito_especifico"]
            for c, nom in (("preferencia_hambre", "hambre"), ("preferencia_sed", "sed")):
                lst.append(("apetito_especifico", nom, f[c]["media"], f[c]["ic95"], f["veredicto"], True, ""))
        elif prueba == "instinto":
            f = v["firmas"]
            dec = mundo == "laboratorio"
            lst.append(("ventaja", "", f["ventaja"]["media"], f["ventaja"]["ic95"], f["ventaja"]["veredicto"], dec,
                        "" if dec else "información (F1-12)"))
            if "practica" in f:
                p = f["practica"]
                lst.append(("practica", "proporción", p["proporcion"], p["wilson95"], p["veredicto"], True, ""))
            x = f["flexibilidad"]
            lst.append(("flexibilidad", "falso − control (proporción)", x.get("dif_proporcion_falso_menos_control"),
                        x.get("ic98_newcombe"), x["veredicto"], True, "no inferioridad: A2 no aplica"))
            lst.append(("flexibilidad", "falso − control (latencia)", x.get("dif_latencia_falso_menos_control"),
                        x.get("ic98_latencia"), x["veredicto"], True, "no inferioridad: A2 no aplica"))
        elif prueba == "olvido":
            f = v["firmas"]
            lst.append(("olvido", "", f["olvido"]["media"], f["olvido"]["ic95"], f["olvido"]["veredicto"], True, ""))
            lst.append(("ahorro", "", f["ahorro"]["media"], f["ahorro"]["ic95"], f["ahorro"]["veredicto"], False,
                        "información (F1-13)"))
        out[ag] = lst
    return out


tabla, fallos_a1, fallos_a2, cortados = [], [], [], {}
for nombre, mundo, prueba in RES:
    rm = json.load(open(os.path.join(M, f"resumen_{nombre}.json"), encoding="utf-8"))
    rr = json.load(open(os.path.join(R, f"resumen_{nombre}.json"), encoding="utf-8"))
    cortados[nombre] = {"main": rm["latidos_cortados"], "rama": rr["latidos_cortados"]}
    fm, fr = filas(rm, mundo, prueba), filas(rr, mundo, prueba)
    assert set(fm) == set(fr), (nombre, set(fm), set(fr))
    for ag in sorted(fm):
        for a, b in zip(fm[ag], fr[ag]):
            assert a[:2] == b[:2]
            firma, comp, med_m, ic_m, ver_m, dec, nota = a
            med_r, ic_r, ver_r = b[2], b[3], b[4]
            a2_aplica = dec and ver_m == "aparece" and firma != "flexibilidad"
            razon = (med_r / med_m) if (med_m not in (None, 0) and med_r is not None) else None
            ok1 = ver_m == ver_r
            ok2 = (razon is not None and razon >= 0.5) if a2_aplica else None
            fila = {"prueba": nombre, "mundo": mundo, "agente": ag, "firma": firma, "componente": comp,
                    "main": {"media": med_m, "ic": ic_m, "veredicto": ver_m},
                    "rama": {"media": med_r, "ic": ic_r, "veredicto": ver_r},
                    "razon": None if razon is None else round(razon, 3), "decide": dec, "nota": nota,
                    "A1": ok1 if dec else None, "A2": ok2}
            tabla.append(fila)
            if dec and not ok1 and (fila["componente"] in ("", "L−C", "hambre", "proporción", "falso − control (proporción)")):
                fallos_a1.append(f"{nombre} {ag} {firma}: {ver_m} → {ver_r}")
            if ok2 is False:
                fallos_a2.append(f"{nombre} {ag} {firma} {comp}: {med_m} → {med_r} (razón {fila['razon']})")

# latencia del primer contacto (extinción con elección, condición normal, agente ida)
latencias = {}
for nombre in ("extincion_eleccion_minigrid", "extincion_eleccion_camara"):
    for cod, carpeta in (("main", M), ("rama", R)):
        r = json.load(open(os.path.join(carpeta, f"resumen_{nombre}.json"), encoding="utf-8"))
        for ag, v in r["agentes"].items():
            s = v["sin_asistir"]
            latencias.setdefault(nombre, {}).setdefault(ag, {})[cod] = {
                "primera_respuesta": s["firmas"].get("latencia_primera_respuesta_informacion"),
                "primer_contacto_normal": (s.get("primer_contacto") or {}).get("normal")}
# ahorro y ventaja de la cámara: solo información
res = {"tabla": tabla, "A1_cumple": not fallos_a1, "A2_cumple": not fallos_a2, "fallos_A1": fallos_a1,
       "fallos_A2": fallos_a2, "latidos_cortados": cortados, "latencias": latencias}
json.dump(res, open(SAL_J, "w", encoding="utf-8"), indent=1, ensure_ascii=False)


def fmt(x, nd=4):
    if x is None:
        return "—"
    if isinstance(x, (list, tuple)):
        return "[" + "; ".join(fmt(y, nd) for y in x) + "]"
    return f"{x:+.{nd}f}".replace(".", ",")


with open(SAL_MD, "w", encoding="utf-8") as f:
    f.write("| Prueba | Agente | Firma | Media main [IC] | Veredicto main | Media rama [IC] | Veredicto rama | Razón | A1 | A2 | Nota |\n")
    f.write("|---|---|---|---|---|---|---|---|---|---|---|\n")
    for t in tabla:
        fir = t["firma"] + (f" ({t['componente']})" if t["componente"] else "")
        a1 = "—" if t["A1"] is None else ("sí" if t["A1"] else "**no**")
        a2 = "—" if t["A2"] is None else ("sí" if t["A2"] else "**no**")
        raz = "—" if t["razon"] is None else f"{t['razon']:.2f}".replace(".", ",")
        f.write(f"| {t['prueba']} | {t['agente']} | {fir} | {fmt(t['main']['media'])} {fmt(t['main']['ic'])} | "
                f"{t['main']['veredicto']} | {fmt(t['rama']['media'])} {fmt(t['rama']['ic'])} | {t['rama']['veredicto']} | "
                f"{raz} | {a1} | {a2} | {t['nota']} |\n")
print("A1", res["A1_cumple"], fallos_a1)
print("A2", res["A2_cumple"], fallos_a2)
print("cortados", cortados)
