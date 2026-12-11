"""Paso 3, etapa 1d: tabla de la ablación 2×2 (instinto, legados con contraste)."""
import json, sys, os
sys.path.insert(0, "F:/code/tmp/ida-p3/herramientas")
from datos_json import leer_json
car = sys.argv[1] if len(sys.argv) > 1 else "F:/code/tmp/paso3/diag"
salida = {}
for celda in ("base", "A", "B", "AB"):
    filas = {}
    cort = 0
    interr = None
    for s in (31, 32):
        d = leer_json(os.path.join(car, f"instinto_ida_{celda}_{s}.json"))
        interr = d.get("interruptores", [])
        for cond, vs in d["condiciones"].items():
            for v in vs:
                filas.setdefault(cond, []).append(v)
                cort += v["latidos_cortados"]
    salida[celda] = {"interruptores": interr, "cortados": cort, "condiciones": {}}
    for cond, vs in filas.items():
        lat = [v["puerta_abierta"] if v["puerta_abierta"] is not None else v["max_pasos"] + 1 for v in vs]
        abren = sum(v["puerta_abierta"] is not None for v in vs)
        medio = sum(v["primera_medio"] is not None for v in vs)
        usar_p = sum(v["acciones"].get("USAR puerta_con_llave", 0) > 0 for v in vs)
        coger_ll = sum(v["acciones"].get("COGER llave", 0) > 0 for v in vs)
        salida[celda]["condiciones"][cond] = {"n": len(vs), "abren": abren, "latencia_media": round(sum(lat) / len(lat), 1),
                                             "cogen_medio": medio, "vidas_con_USAR_puerta": usar_p, "vidas_con_COGER_llave": coger_ll}
print(json.dumps(salida, ensure_ascii=False, indent=1))
for celda, x in salida.items():
    print(celda, x["interruptores"], "cortados", x["cortados"])
    for cond, c in x["condiciones"].items():
        print(f"   {cond:10s} abren {c['abren']:2d}/{c['n']}  lat {c['latencia_media']:6.1f}  cogen medio {c['cogen_medio']:2d}  USAR puerta {c['vidas_con_USAR_puerta']:2d}  COGER llave {c['vidas_con_COGER_llave']:2d}", file=sys.stderr)
