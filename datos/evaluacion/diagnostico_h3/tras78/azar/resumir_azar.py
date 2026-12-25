"""¿Muere más que el azar? Resumen de resultados de exito_linajes (vidas 81–100) y diferencias emparejadas por linaje.
Uso: python azar.py <carpeta con rm_a, rm_b, ...> [salida.md]"""
import json
import random
import sys
from pathlib import Path

V0, V1 = 81, 100
COND = {"a": "a) núcleo completo", "b": "b) sin aprender", "c": "c) azar de actos", "d": "d) azar de primitivas"}
TAREAS = {"rm": "Room-Monster-15x15", "kr": "KeyRoom-S5"}


def cargar(p: Path):
    return {d["linaje"]: d for d in map(json.loads, (p / "resultados.jsonl").read_text(encoding="utf-8").splitlines())}


def tramo(d):
    return d["vidas"][V0 - 1:V1]


def resumen(datos):
    vidas = [v for d in datos.values() for v in tramo(d)]
    n = len(vidas)
    muertes = sum(v["muerte"] for v in vidas)
    pasos = sum(v["pasos"] for v in vidas)
    return {"n": n, "exito": sum(v["exito"] for v in vidas), "muertes": muertes,
            "tiempo": sum(v["causa"] == "tiempo" for v in vidas), "pasos": pasos,
            "otras": sum(v["causa"] not in ("muerte", "tiempo", "meta") for v in vidas),
            "por1000": 1000 * muertes / pasos if pasos else float("nan"),
            "cortados": sum(d["latidos_cortados"] for d in datos.values())}


def dif_muertes(x, y, reps=10000):
    """(% muertes de x) − (% muertes de y), emparejado por linaje; bootstrap de linajes, IC 95 %."""
    ls = sorted(set(x) & set(y))
    mx = {l: sum(v["muerte"] for v in tramo(x[l])) for l in ls}
    my = {l: sum(v["muerte"] for v in tramo(y[l])) for l in ls}
    nv = {l: len(tramo(x[l])) for l in ls}
    f = lambda s: 100 * (sum(mx[l] for l in s) - sum(my[l] for l in s)) / sum(nv[l] for l in s)  # noqa: E731
    rng = random.Random(0)
    bs = sorted(f([rng.choice(ls) for _ in ls]) for _ in range(reps))
    return f(ls), bs[int(0.025 * reps)], bs[int(0.975 * reps) - 1]


def main():
    raiz = Path(sys.argv[1])
    out = []
    for t, nombre in TAREAS.items():
        datos = {c: cargar(raiz / f"{t}_{c}") for c in COND if (raiz / f"{t}_{c}" / "resultados.jsonl").exists()}
        if not datos:
            continue
        out += [f"### {nombre} (24 linajes, vidas {V0}–{V1})", "",
                "| Condición | Éxito | Mueren | Por tiempo | Otras | Pasos vividos (media) | Muertes / 1000 pasos | Latidos cortados |",
                "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
        for c, d in datos.items():
            r = resumen(d)
            pc = lambda k: f"{r[k]}/{r['n']} ({100 * r[k] / r['n']:.1f} %)"  # noqa: E731
            out.append(f"| {COND[c]} | {pc('exito')} | {pc('muertes')} | {pc('tiempo')} | {r['otras']} | "
                       f"{r['pasos'] / r['n']:.1f} | {r['por1000']:.2f} | {r['cortados']} |")
        out.append("")
        for c in ("c", "d", "b"):
            if "a" in datos and c in datos:
                m, lo, hi = dif_muertes(datos["a"], datos[c])
                out.append(f"- Muertes a) − {COND[c]}: {m:+.1f} puntos [{lo:+.1f}; {hi:+.1f}] (emparejado por linaje, IC 95 %).")
        out.append("")
    texto = "\n".join(out)
    print(texto)
    if len(sys.argv) > 2:
        Path(sys.argv[2]).write_text(texto + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
