"""Encargo 23, paso 5: identidad del piloto de P2c sobre el main nuevo.

Uso: python comparar_piloto.py <datos_p2c_rama> <datos_nuevos> <salida.json>
Para cada fichero de <datos_nuevos> (piloto_* y traza_*), compara vida a vida con el del mismo nombre en P2c (30 vidas),
solo las vidas que tiene el nuevo (10): hash SHA-256 (JSON canónico, sin ``t_segundos``) de la vida entera y, aparte, de
sus ensayos (el resumen por ensayo). En los pilotos, también la cabecera sin metadatos de la ejecución ni ``vidas``.
"""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, r"F:\code\IdA\herramientas")
from datos_json import leer_json  # noqa: E402

META = {"fecha", "commit", "arbol_limpio", "versiones", "herramienta", "ficheros_sin_confirmar", "vidas",
        "vidas_filas"}
RELOJ = {"t_segundos"}


def sin_reloj(x):
    if isinstance(x, dict):
        return {k: sin_reloj(v) for k, v in x.items() if k not in RELOJ}
    if isinstance(x, list):
        return [sin_reloj(v) for v in x]
    return x


def h(x) -> str:
    return hashlib.sha256(json.dumps(sin_reloj(x), ensure_ascii=False, sort_keys=True, separators=(",", ":"),
                                     default=str).encode("utf-8")).hexdigest()


def nombre(ruta: str) -> str:
    b = os.path.basename(ruta)
    return b[: -len(".json.gz")] if b.endswith(".json.gz") else b[: -len(".json")]


def vidas_de(d):
    return d["vidas_filas"] if "vidas_filas" in d else d["vidas"]


def main() -> None:
    dir_a, dir_b, salida = sys.argv[1:4]
    fa = {nombre(p): p for p in glob.glob(os.path.join(dir_a, "*.json*"))}
    fb = {nombre(p): p for p in glob.glob(os.path.join(dir_b, "*.json*"))}
    res = {"p2c": dir_a, "nuevo": dir_b, "faltan_en_p2c": sorted(set(fb) - set(fa)), "ficheros": {}}
    for n in sorted(fb):
        if n not in fa:
            continue
        a, b = leer_json(fa[n]), leer_json(fb[n])
        va, vb = vidas_de(a), vidas_de(b)
        filas = [{"vida": k + 1, "vida_igual": h(x) == h(y), "ensayos_igual": h(x.get("ensayos")) == h(y.get("ensayos")),
                  "cortados": int(y.get("latidos_cortados", 0)), "hash_vida": h(y)} for k, (x, y) in enumerate(zip(va, vb, strict=False))]  # P2c: 30 vidas; aquí, 10
        cab = {k: v for k, v in a.items() if k not in META} == {k: v for k, v in b.items() if k not in META}
        res["ficheros"][n] = {"vidas_nuevo": len(vb), "vidas_p2c": len(va),
                              "identicas": sum(f["vida_igual"] and f["ensayos_igual"] for f in filas),
                              "cabecera_igual": cab, "latidos_cortados": sum(f["cortados"] for f in filas), "filas": filas}
    res["todo_identico"] = (not res["faltan_en_p2c"] and bool(res["ficheros"])
                            and all(f["identicas"] == f["vidas_nuevo"] and f["cabecera_igual"]
                                    for f in res["ficheros"].values()))
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for n, f in res["ficheros"].items():
        print(f"{n}: {f['identicas']}/{f['vidas_nuevo']} vidas idénticas · cabecera igual {f['cabecera_igual']} · "
              f"latidos cortados {f['latidos_cortados']}")
    print(f"faltan en P2c: {res['faltan_en_p2c']} · TODO IDÉNTICO: {res['todo_identico']}")


if __name__ == "__main__":
    main()
