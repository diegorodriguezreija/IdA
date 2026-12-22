"""Encargo 54b: compara fichero a fichero antes, despues y main sin las claves de tiempo, commit y árbol.

Uso: python compara.py <carpeta con antes/, despues/ y main/> (en el repositorio: lab/datos).
"""
import gzip
import json
import os
import sys

IGNORADAS = {"commit", "fecha", "arbol_limpio", "duracion", "duracion_s", "ms_por_latido", "tiempo", "t_inicio", "t_fin",
             "ms_latido", "segundos", "rama", "maquina", "ms", "ms_medio", "hora", "version_python", "plataforma", "git",
             "mundo_hash_codigo"}


def ignorada(k: str) -> bool:
    return (k in IGNORADAS or k.startswith("ms") or k.startswith("t_seg") or "tiempo" in k or "duracion" in k
            or "segundos" in k or "latido_ms" in k)


def limpia(x):
    if isinstance(x, dict):
        return {k: limpia(v) for k, v in x.items() if not ignorada(k)}
    if isinstance(x, list):
        return [limpia(v) for v in x]
    return x


def dif(a, b, ruta="", out=None):
    out = [] if out is None else out
    if type(a) is not type(b):
        out.append(f"{ruta}: {str(a)[:60]} -> {str(b)[:60]}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a or k not in b:
                out.append(f"{ruta}.{k}: falta")
            else:
                dif(a[k], b[k], f"{ruta}.{k}", out)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{ruta}: longitud {len(a)} -> {len(b)}")
        for i, (x, y) in enumerate(zip(a, b, strict=False)):     # la diferencia de longitud ya está anotada
            dif(x, y, f"{ruta}[{i}]", out)
    elif a != b:
        out.append(f"{ruta}: {str(a)[:60]} -> {str(b)[:60]}")
    return out


def lee(ruta):
    with gzip.open(ruta, "rt", encoding="utf-8") as h:
        return limpia(json.load(h))


def main() -> None:
    base = sys.argv[1]
    for p in sorted(os.listdir(os.path.join(base, "antes"))):
        for f in sorted(os.listdir(os.path.join(base, "antes", p))):
            r = {v: lee(os.path.join(base, v, p, f)) for v in ("antes", "despues", "main")}
            d1, d2 = dif(r["antes"], r["despues"]), dif(r["antes"], r["main"])
            t1 = "IDÉNTICO" if not d1 else f"{len(d1)} dif"
            t2 = "IDÉNTICO" if not d2 else f"{len(d2)} dif"
            print(f"{p}/{f}: antes-despues {t1} | antes-main {t2}" + (f"  ej: {d1[0]}" if d1 else ""))


if __name__ == "__main__":
    main()
