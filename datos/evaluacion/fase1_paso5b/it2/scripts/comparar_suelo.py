"""Compara las pruebas animales de la rama (datos/animales) con la variante del suelo (datos/suelo_resumen):
veredictos y medias de las firmas de los agentes ida*. Uso: python comparar_suelo.py"""
import json

PARES = [("extincion_lab", "animales/resumen_extincion_lab.json", "suelo_resumen/resumen_extincion_minigrid.json"),
         ("extincion_camara", "animales/resumen_extincion_camara.json", "suelo_resumen/resumen_extincion_camara.json"),
         ("instinto_lab", "animales/resumen_instinto_lab.json", "suelo_resumen/resumen_instinto_minigrid.json"),
         ("olvido_lab", "animales/resumen_olvido_lab.json", "suelo_resumen/resumen_olvido_minigrid.json"),
         ("olvido_camara", "animales/resumen_olvido_camara.json", "suelo_resumen/resumen_olvido_camara.json"),
         ("apetito_camara", "animales/resumen_apetito_camara.json", "suelo_resumen/resumen_apetito_especifico_camara.json")]


def firmas(x):
    x = x.get("sin_asistir", x)
    out = {}
    for k, v in x.get("firmas", {}).items():
        if isinstance(v, dict) and "veredicto" in v:
            out[k] = (v.get("media", v.get("proporcion")), v["veredicto"])
    return out


res = {}
for nombre, fr, fs in PARES:
    r = json.load(open("datos/" + fr, encoding="utf-8"))
    s = json.load(open("datos/" + fs, encoding="utf-8"))
    print(f"== {nombre}  instrumento rama {r['instrumento_valido']} suelo {s['instrumento_valido']} "
          f"cortados {r['latidos_cortados']} / {s['latidos_cortados']}")
    for ag in r["agentes"]:
        if not ag.startswith("ida"):
            continue
        a, b = firmas(r["agentes"][ag]), firmas(s["agentes"][ag])
        res[f"{nombre}|{ag}"] = {"rama": a, "suelo": b}
        cambios = [k for k in a if a[k][1] != b.get(k, (None, None))[1]]
        print(f"  {ag}: " + "; ".join(f"{k} {a[k][0]} ({a[k][1]}) -> {b[k][0]} ({b[k][1]})" for k in a)
              + (f"   CAMBIA: {cambios}" if cambios else ""))
json.dump(res, open("datos/suelo_resumen/comparacion_rama_suelo.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
