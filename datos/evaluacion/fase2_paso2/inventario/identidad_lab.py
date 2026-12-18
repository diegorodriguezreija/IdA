"""Fase 2, paso 2 (encargo 27), implementación, paso 3: inventario por ejecución (regla a) de las pruebas animales de la
fase 1, rama (MemoriaTrabajo encendida) frente a main.

Uso:
    python identidad_lab.py <carpeta_main> <carpeta_rama> [salida.json]

Para cada fichero de la carpeta de main con su pareja en la de la rama, compara vida a vida, por condición, el SHA-256 de
la fila entera de la vida (``ensayos``, ``acciones``, ``pasos``, ``latidos``, ``saber_final``...) sin ``t_segundos`` (el
tiempo de reloj). Imprime una línea por fichero y, con ``salida``, guarda el resultado.
"""
import glob
import hashlib
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

FUERA = {"t_segundos"}


def huellas(ruta: str) -> dict:
    j = leer_json(ruta)
    h, cortados = {}, 0
    for cond, filas in j["condiciones"].items():
        for f in filas:
            texto = json.dumps({k: v for k, v in f.items() if k not in FUERA}, sort_keys=True, ensure_ascii=False, default=str)
            h[(cond, int(f["vida"]))] = hashlib.sha256(texto.encode("utf-8")).hexdigest()
            cortados += int(f.get("latidos_cortados", 0))
    return {"h": h, "cortados": cortados, "hash_especificacion": j.get("hash_especificacion"), "commit": j.get("commit")}


def main() -> int:
    dir_main, dir_rama = sys.argv[1], sys.argv[2]
    res = {}
    for ruta in sorted(glob.glob(os.path.join(dir_main, "*.json*"))):
        nombre = os.path.basename(ruta).split(".json")[0]
        par = glob.glob(os.path.join(dir_rama, nombre + ".json*"))
        if not par:
            print(f"{nombre}: FALTA en la rama")
            continue
        a, b = huellas(ruta), huellas(par[0])
        comunes = sorted(set(a["h"]) & set(b["h"]))
        distintas = [f"{c}/{v}" for c, v in comunes if a["h"][(c, v)] != b["h"][(c, v)]]
        conds = sorted({c for c, _ in comunes})
        por_cond = {c: sum(1 for cc, v in comunes if cc == c and a["h"][(cc, v)] != b["h"][(cc, v)]) for c in conds}
        r = {"vidas": len(comunes), "distintas": len(distintas), "por_condicion": por_cond,
             "misma_especificacion": a["hash_especificacion"] == b["hash_especificacion"],
             "mismas_vidas": set(a["h"]) == set(b["h"]), "cortados": [a["cortados"], b["cortados"]],
             "commit": [a["commit"], b["commit"]]}
        r["identico"] = r["mismas_vidas"] and r["distintas"] == 0 and r["vidas"] > 0
        res[nombre] = r
        print(f"{nombre}: {'IDÉNTICO' if r['identico'] else 'CAMBIA'} {r['vidas'] - r['distintas']}/{r['vidas']} iguales; "
              f"por condición {por_cond}; cortados {r['cortados']}; misma especificación {r['misma_especificacion']}")
    if len(sys.argv) > 3:
        with open(sys.argv[3], "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
