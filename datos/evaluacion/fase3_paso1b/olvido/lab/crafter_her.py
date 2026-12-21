"""Encargo 54b: Crafter con herencia (31-33, 20 000 pasos): D17/Holm, vida HL y muertes entre versiones.

Uso: python crafter_her.py <raíz de la rama> <carpeta con cr/{antes,despues,main}/crafter_<s>.json.gz>
(copias renombradas de lab/datos/<versión>/crafter_her/crafter_her_<s>.json.gz). Escribe <carpeta>/cr/crafter_her.json.
"""
import json
import sys

W, S = sys.argv[1], sys.argv[2]
for p in (W, W + "/herramientas", W + "/datos/evaluacion/fase3_paso1b/fusion"):
    sys.path.insert(0, p)
import analiza_fusion as af  # noqa: E402

original = af.logros_d17_conducta
af.logros_d17_conducta = lambda pares, pasos_minimos: original(pares, pasos_minimos=20000)
salida = {}
for base, ver in (("antes", "despues"), ("main", "despues"), ("main", "antes")):
    r = af.crafter(f"{S}/cr/{ver}", f"{S}/cr/{base}")      # en ``analiza_fusion`` la base se llama «main»
    salida[f"{ver}_frente_a_{base}"] = r
    v = r["vida"]
    print(f"== {ver} frente a {base}: score {base}={r['score']['main']} {ver}={r['score']['version']}")
    print(f"   vida HL {v['razon_hodges_lehmann']} mediana {v['mediana']} episodios {v['episodios']}")
    print(f"   bajan {r['bajan']} cambios {r['cambios']} cortados {r['latidos_cortados']}")
    print("   muertes", r["muertes"])
with open(f"{S}/cr/crafter_her.json", "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
