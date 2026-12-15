"""Puerta A2 (fase 2, paso 0b, encargo 16; copia de comparar_r0.py de la parte 1): compara, vida a vida, los registros del laboratorio de dos árboles.

Uso: python comparar_lab.py <datos_main> <datos_rama> <salida.json>
Para cada fichero de datos (mismo nombre en las dos carpetas) y cada condición: hash SHA-256 de los ensayos de cada vida
(JSON canónico) y, aparte, de la vida entera. Cuenta los latidos cortados. Los legados se comparan enteros, sin los
metadatos de la ejecución (fecha, commit, árbol limpio, versiones).
"""
import glob
import hashlib
import json
import os
import sys

sys.path.insert(0, r"F:\code\IdA\herramientas")
from datos_json import leer_json  # noqa: E402

META = {"fecha", "commit", "arbol_limpio", "versiones", "herramienta"}
RELOJ = {"t_segundos"}   # tiempo de reloj de pared de cada vida: cambia en cada ejecución


def sin_reloj(x):
    if isinstance(x, dict):
        return {k: sin_reloj(v) for k, v in x.items() if k not in RELOJ}
    if isinstance(x, list):
        return [sin_reloj(v) for v in x]
    return x


def h(x) -> str:
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")).hexdigest()


def vidas_de(cond):
    if isinstance(cond, list):
        return cond
    if isinstance(cond, dict):
        for k in ("vidas", "filas"):
            if isinstance(cond.get(k), list):
                return cond[k]
    return None


def nombre(ruta: str) -> str:
    b = os.path.basename(ruta)
    return b[: -len(".json.gz")] if b.endswith(".json.gz") else b[: -len(".json")]


def cortados(x) -> int:
    if isinstance(x, dict):
        return sum(int(v) if k == "latidos_cortados" and isinstance(v, (int, float)) else cortados(v) for k, v in x.items())
    if isinstance(x, list):
        return sum(cortados(v) for v in x)
    return 0


def primera_diferencia(a, b):
    ea, eb = a.get("ensayos"), b.get("ensayos")
    if isinstance(ea, list) and isinstance(eb, list):
        for i, (x, y) in enumerate(zip(ea, eb)):
            if h(x) != h(y):
                return {"ensayo": i + 1, "main": x, "rama": y}
        if len(ea) != len(eb):
            return {"ensayos_main": len(ea), "ensayos_rama": len(eb)}
    a, b = sin_reloj(a), sin_reloj(b)
    claves = sorted(set(a) | set(b))
    return {"claves_distintas": [k for k in claves if h(a.get(k)) != h(b.get(k))]}


def main() -> None:
    dir_a, dir_b, salida = sys.argv[1:4]
    fa = {nombre(p): p for p in glob.glob(os.path.join(dir_a, "*.json*"))}
    fb = {nombre(p): p for p in glob.glob(os.path.join(dir_b, "*.json*"))}
    res = {"main": dir_a, "rama": dir_b, "solo_main": sorted(set(fa) - set(fb)), "solo_rama": sorted(set(fb) - set(fa)),
           "ficheros": {}, "vidas_comparadas": 0, "vidas_identicas": 0, "latidos_cortados_main": 0, "latidos_cortados_rama": 0,
           "primeras_diferencias": []}
    for n in sorted(set(fa) & set(fb)):
        a, b = leer_json(fa[n]), leer_json(fb[n])
        reloj_distinto = h(a) != h(b)
        ca, cb = cortados(a), cortados(b)
        res["latidos_cortados_main"] += ca
        res["latidos_cortados_rama"] += cb
        if "condiciones" not in a:   # legados
            ia = h({k: v for k, v in a.items() if k not in META})
            ib = h({k: v for k, v in b.items() if k not in META})
            res["ficheros"][n] = {"tipo": "legados", "identico": ia == ib, "hash_main": ia, "hash_rama": ib}
            continue
        info = {"tipo": "datos", "condiciones": {}, "identico": True, "cortados_main": ca, "cortados_rama": cb,
                "cabecera_igual": h({k: v for k, v in a.items() if k not in META | {"condiciones"}})
                == h({k: v for k, v in b.items() if k not in META | {"condiciones"}})}
        for cond in sorted(set(a["condiciones"]) | set(b["condiciones"])):
            va, vb = vidas_de(a["condiciones"].get(cond)), vidas_de(b["condiciones"].get(cond))
            if va is None or vb is None:
                igual = h(a["condiciones"].get(cond)) == h(b["condiciones"].get(cond))
                info["condiciones"][cond] = {"sin_vidas": True, "identico": igual}
                info["identico"] &= igual
                continue
            filas = []
            for k, (x, y) in enumerate(zip(va, vb)):
                he_a, he_b = h(sin_reloj(x.get("ensayos", x))), h(sin_reloj(y.get("ensayos", y)))
                hv_a, hv_b = h(sin_reloj(x)), h(sin_reloj(y))
                filas.append({"vida": k + 1, "ensayos_igual": he_a == he_b, "vida_igual": hv_a == hv_b, "hash_ensayos": he_a})
                res["vidas_comparadas"] += 1
                if he_a == he_b and hv_a == hv_b:
                    res["vidas_identicas"] += 1
                elif len(res["primeras_diferencias"]) < 5:
                    res["primeras_diferencias"].append({"fichero": n, "condicion": cond, "vida": k + 1,
                                                        **primera_diferencia(x, y)})
            iguales = len(va) == len(vb) and all(f["ensayos_igual"] and f["vida_igual"] for f in filas)
            info["condiciones"][cond] = {"vidas": len(va), "vidas_rama": len(vb), "identicas": sum(f["ensayos_igual"] and f["vida_igual"] for f in filas),
                                         "hashes_ensayos": [f["hash_ensayos"] for f in filas]}
            info["identico"] &= iguales
        info["identico"] &= info["cabecera_igual"]
        res["ficheros"][n] = info
    res["todo_identico"] = (not res["solo_main"] and not res["solo_rama"]
                            and all(f["identico"] for f in res["ficheros"].values()))
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"ficheros: {len(res['ficheros'])} · vidas: {res['vidas_identicas']}/{res['vidas_comparadas']} idénticas · "
          f"latidos cortados: main {res['latidos_cortados_main']}, rama {res['latidos_cortados_rama']} · "
          f"solo main: {res['solo_main']} · solo rama: {res['solo_rama']} · TODO IDÉNTICO: {res['todo_identico']}")
    for d in res["primeras_diferencias"]:
        print("DIFERENCIA:", json.dumps(d, ensure_ascii=False, default=str)[:600])


if __name__ == "__main__":
    main()
