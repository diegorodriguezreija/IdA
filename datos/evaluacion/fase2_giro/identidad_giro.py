"""Identidad vida a vida entre ``main`` y la rama, y dónde empieza cada diferencia (DISENO.md, §5): en toda vida que cambie, la
decisión del primer latido distinto debe cumplir la condición del giro (la regla vieja y la nueva eligen distinto).
Uso: identidad_giro.py <carpeta main> <carpeta rama> [salida.txt]"""
import glob
import gzip
import json
import os
import sys

A, B = sys.argv[1:3]
lineas, tot, ig, mal = [], 0, 0, 0
leer = lambda r: json.load(gzip.open(r, "rt", encoding="utf-8"))  # noqa: E731
for ruta in sorted(glob.glob(os.path.join(A, "cont", "*.traza.json.gz"))):
    n = os.path.basename(ruta)[:-len(".traza.json.gz")]
    a, b = leer(ruta), leer(os.path.join(B, "cont", os.path.basename(ruta)))
    assert len(a) == len(b), (n, len(a), len(b))
    iguales = fuera = con = 0
    for i, (x, y) in enumerate(zip(a, b, strict=True), 1):
        con += bool(x["condicion"])
        if x["traza"] == y["traza"]:
            iguales += 1
            continue
        p = next((j for j, (u, w) in enumerate(zip(x["traza"], y["traza"])) if u != w), min(len(x["traza"]), len(y["traza"])))
        t = x["t0"] + p - 1                              # la acción que se lee en un latido se eligió en el anterior
        if t not in x["condicion"]:
            fuera += 1
            lineas.append(f"  {n}, vida {i}: cambia en el latido {t} SIN la condición ({x['traza'][p:p + 1]} y {y['traza'][p:p + 1]})")
    tot += len(a); ig += iguales; mal += fuera
    lineas.append(f"{n}: {iguales}/{len(a)} vidas idénticas; {con} con algún latido en la condición; {fuera} cambian fuera de ella")
lineas.append(f"TOTAL: {ig}/{tot} idénticas; {tot - ig} cambian, {mal} de ellas fuera de la condición del giro")
print("\n".join(lineas))
if len(sys.argv) > 3:
    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lineas) + "\n")
