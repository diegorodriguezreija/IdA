"""Identidad por ejecución (regla a): compara vida a vida dos carpetas de datos del laboratorio (``laboratorio.py`` y
``laboratorio_rd.py``). SHA-256 de la fila entera de cada vida, sin ``t_segundos``.
Uso: python identidad.py <carpeta_a> <carpeta_b> [salida.txt]
"""
import glob
import hashlib
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402


def huellas(ruta):
    j, h, cortados = leer_json(ruta), {}, 0
    conds = j["condiciones"] if "condiciones" in j else {"": j["vidas_filas"]}
    for cond, filas in conds.items():
        for f in filas if isinstance(filas, list) else []:
            texto = json.dumps({k: v for k, v in f.items() if k != "t_segundos"}, sort_keys=True, default=str)
            h[cond, int(f["vida"])] = hashlib.sha256(texto.encode()).hexdigest()
            cortados += int(f.get("latidos_cortados", 0))
    return h, cortados, j.get("hash_especificacion")


if __name__ == "__main__":
    a, b = sys.argv[1:3]
    lineas, tot, ig = [], 0, 0
    for ruta in sorted(glob.glob(os.path.join(a, "*.json*"))):
        nombre = os.path.basename(ruta).split(".json")[0]
        par = glob.glob(os.path.join(b, nombre + ".json*"))
        if not par:
            lineas.append(f"{nombre}: falta en {b}")
            continue
        (ha, ca, ea), (hb, cb, eb) = huellas(ruta), huellas(par[0])
        comunes = set(ha) & set(hb)
        iguales = sum(ha[k] == hb[k] for k in comunes)
        por = {c: f"{sum(ha[k] == hb[k] for k in comunes if k[0] == c)}/{sum(k[0] == c for k in comunes)}" for c in sorted({k[0] for k in comunes})}
        tot += len(comunes); ig += iguales
        lineas.append(f"{nombre}: {iguales}/{len(comunes)} vidas idénticas; cortados {ca}, {cb}; misma especificación "
                      f"{ea == eb}" + (f"; por condición {por}" if len(por) > 1 and iguales < len(comunes) else ""))
    lineas.append(f"TOTAL: {ig}/{tot}")
    print("\n".join(lineas))
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
            f.write("\n".join(lineas) + "\n")
