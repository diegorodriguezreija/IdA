"""Encargo 54b: lista las firmas y veredictos de los agentes ida* de uno o varios resúmenes del laboratorio.

Uso: python tabla.py <resumen.json> [...]
"""
import json
import sys

VEREDICTOS = ("aparece", "no aparece", "sin potencia", "no evaluable")


def recorre(x, ruta, out):
    if not isinstance(x, dict):
        return
    if "veredicto" in x:
        out.append(f"{ruta}: {x['veredicto']} media={x.get('media')} ic={x.get('ic95')} n={x.get('n')}")
    for k, v in x.items():
        if k != "veredicto" and isinstance(v, str) and v in VEREDICTOS:
            out.append(f"{ruta}.{k}: {v}")
        recorre(v, f"{ruta}.{k}", out)


def main() -> None:
    for f in sys.argv[1:]:
        with open(f, encoding="utf-8") as h:
            d = json.load(h)
        out: list = []
        for ag, a in d.get("agentes", {}).items():
            if ag.startswith("ida"):
                recorre(a, ag, out)
        print("##", f.replace("\\", "/").split("/")[-2:], "instrumento", d.get("instrumento_valido"))
        for o in out:
            print("  ", o)


if __name__ == "__main__":
    main()
