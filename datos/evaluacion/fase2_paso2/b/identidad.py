"""Fase 2, paso 2 (encargo 27), parte B: identidad por ejecución (regla a) de los registros del aparato.

Uso:
    python identidad.py <referencia.json[.gz]> <candidato.json[.gz]> [vidas]

Compara, vida a vida (por el número de vida), el SHA-256 de ``ensayos`` (todo lo que registra el aparato por ensayo:
cebadas, recogidas, anulación, elecciones, latencias, valor de W, latidos de muestra por estrategia y primitiva...) y de
``pasos``. Con ``vidas``, solo las vidas 1..vidas de los dos ficheros. Imprime una línea JSON con el resultado.
"""
import hashlib
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402


def huellas(ruta: str, n: int) -> dict:
    j = leer_json(ruta)
    out = {}
    for f in j["vidas_filas"]:
        if n and int(f["vida"]) > n:
            continue
        texto = json.dumps({"ensayos": f["ensayos"], "pasos": f.get("pasos")}, sort_keys=True, ensure_ascii=False, default=str)
        out[int(f["vida"])] = hashlib.sha256(texto.encode("utf-8")).hexdigest()
    return {"semilla": j.get("semilla"), "hash_especificacion": j.get("hash_especificacion"), "h": out,
            "cortados": sum(int(f.get("latidos_cortados", 0)) for f in j["vidas_filas"] if not n or int(f["vida"]) <= n)}


ref, cand = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
a, b = huellas(ref, n), huellas(cand, n)
comunes = sorted(set(a["h"]) & set(b["h"]))
iguales = [v for v in comunes if a["h"][v] == b["h"][v]]
res = {"referencia": os.path.basename(ref), "candidato": os.path.basename(cand), "semilla": [a["semilla"], b["semilla"]],
       "misma_especificacion": a["hash_especificacion"] == b["hash_especificacion"], "vidas": len(comunes),
       "identicas": len(iguales), "distintas": [v for v in comunes if v not in iguales],
       "cortados": [a["cortados"], b["cortados"]],
       "identico": len(comunes) > 0 and len(iguales) == len(comunes) and set(a["h"]) == set(b["h"])}
print(json.dumps(res, ensure_ascii=False))
