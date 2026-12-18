"""Fase 2, paso 2 (encargo 27): identidad (regla a) de los registros de la respuesta demorada, sin los campos de solo
lectura añadidos en la implementación (``valor_W_muestra`` y ``entrada_viva_muestra``, DISENO, D6).

Uso: python identidad_rd.py <referencia.json[.gz]> <candidato.json[.gz]> [vidas]

SHA-256 de ``ensayos`` (sin esos campos) y ``pasos`` vida a vida, como ``b/identidad.py``.
"""
import hashlib
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

NUEVOS = {"valor_W_muestra", "entrada_viva_muestra"}


def huellas(ruta: str, n: int) -> dict:
    j = leer_json(ruta)
    out, cortados, nuevos = {}, 0, 0
    for f in j["vidas_filas"]:
        if n and int(f["vida"]) > n:
            continue
        ensayos = [{k: v for k, v in e.items() if k not in NUEVOS} for e in f["ensayos"]]
        nuevos += sum(1 for e in f["ensayos"] for k in e if k in NUEVOS)
        texto = json.dumps({"ensayos": ensayos, "pasos": f.get("pasos")}, sort_keys=True, ensure_ascii=False, default=str)
        out[int(f["vida"])] = hashlib.sha256(texto.encode("utf-8")).hexdigest()
        cortados += int(f.get("latidos_cortados", 0))
    return {"semilla": j.get("semilla"), "hash_especificacion": j.get("hash_especificacion"), "h": out,
            "cortados": cortados, "campos_nuevos": nuevos, "commit": j.get("commit")}


ref, cand = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 0
a, b = huellas(ref, n), huellas(cand, n)
comunes = sorted(set(a["h"]) & set(b["h"]))
iguales = [v for v in comunes if a["h"][v] == b["h"][v]]
res = {"referencia": os.path.basename(ref), "candidato": os.path.basename(cand), "semilla": [a["semilla"], b["semilla"]],
       "misma_especificacion": a["hash_especificacion"] == b["hash_especificacion"], "vidas": len(comunes),
       "identicas": len(iguales), "distintas": [v for v in comunes if v not in iguales],
       "cortados": [a["cortados"], b["cortados"]], "campos_nuevos": [a["campos_nuevos"], b["campos_nuevos"]],
       "commit": [a["commit"], b["commit"]],
       "identico": len(comunes) > 0 and len(iguales) == len(comunes) and set(a["h"]) == set(b["h"])}
print(json.dumps(res, ensure_ascii=False))
