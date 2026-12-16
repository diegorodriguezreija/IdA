"""Suma los t_segundos por vida de los JSON de unas carpetas (estimación del tiempo, DISENO.md, apartado 8).

Uso: suma_tiempos.py CARPETA [CARPETA ...]
"""
import gzip, json, glob, os, sys
def leer(r):
    op = gzip.open if r.endswith(".gz") else open
    with op(r, "rt", encoding="utf-8") as f: return json.load(f)
def ts(o, acc):
    if isinstance(o, dict):
        if "t_segundos" in o and isinstance(o["t_segundos"], (int,float)): acc.append(o["t_segundos"])
        for v in o.values(): ts(v, acc)
    elif isinstance(o, list):
        for v in o: ts(v, acc)
for d in sys.argv[1:]:
    for r in sorted(glob.glob(os.path.join(d, "*.json*"))):
        try: j = leer(r)
        except Exception as e: continue
        acc=[]; ts(j, acc)
        if acc: print(f"{os.path.basename(r):45s} n={len(acc):5d} suma={sum(acc)/60:7.1f} min")
