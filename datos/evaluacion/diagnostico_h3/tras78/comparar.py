"""Encargo 77: comparación emparejada por linaje (antes, después) de dos resultados de diagnostico_h3.
Uso: python comparar.py antes.jsonl despues.jsonl [salida.md]"""
import json, random, sys

ESL = ["ve_llave", "coge_llave", "ve_puerta_con_llave", "abre_puerta", "suelta_llave", "ve_objeto", "coge_objeto"]
NOMBRE = {"ve_llave": "ve la llave", "coge_llave": "la coge", "ve_puerta_con_llave": "ve la puerta con llave llevándola",
          "abre_puerta": "la abre", "suelta_llave": "suelta la llave", "ve_objeto": "ve el objeto de la meta",
          "coge_objeto": "lo coge"}


def cargar(r):
    return {d["linaje"]: d for d in map(json.loads, open(r, encoding="utf-8"))}


def metricas(vidas):
    """Numerador y denominador de cada cantidad sobre una lista de vidas."""
    m = {"éxito": (sum(v["exito"] for v in vidas), len(vidas))}
    prev = len(vidas)
    for k in ESL:
        n = sum(v["eslabones"].get(k) is not None and all(v["eslabones"].get(j) is not None for j in ESL[:ESL.index(k)]) for v in vidas)
        m[k] = (n, prev)
        prev = n
    abren = [v for v in vidas if v["eslabones"].get("abre_puerta") is not None]
    fallan = [v for v in abren if not v["exito"]]
    se = lambda vs: sum(sum((v.get("tras_abrir") or {}).get("sin_efecto", {}).values()) for v in vs)
    sue = lambda vs: sum((v.get("tras_abrir") or {}).get("sueltas", 0) for v in vs)
    m["sin efecto tras abrir, por vida que abre"] = (se(abren), len(abren))
    m["sin efecto tras abrir, por vida que abre y falla"] = (se(fallan), len(fallan))
    m["soltar con efecto tras abrir, por vida que abre"] = (sue(abren), len(abren))
    m["vuelven a coger la llave (de las que abren y fallan)"] = (sum((v.get("tras_abrir") or {}).get("recoge", 0) > 0 for v in fallan), len(fallan))
    m["vuelven a coger la llave (de las que abren)"] = (sum((v.get("tras_abrir") or {}).get("recoge", 0) > 0 for v in abren), len(abren))
    m["sueltan la llave antes de abrir"] = (sum(v["eslabones"].get("suelta_llave_antes") is not None for v in vidas), len(vidas))
    return m


def razon(lista):
    n = sum(a for a, _ in lista); d = sum(b for _, b in lista)
    return n / d if d else float("nan")


def comparar(antes, despues, ventana):
    linajes = sorted(set(antes) & set(despues))
    a0, a1 = ventana
    porl = {l: (metricas(antes[l]["vidas"][a0 - 1:a1]), metricas(despues[l]["vidas"][a0 - 1:a1])) for l in linajes}
    claves = list(next(iter(porl.values()))[0])
    rng = random.Random(0)
    muestras = [[rng.choice(linajes) for _ in linajes] for _ in range(10000)]
    filas = []
    for k in claves:
        A = razon([porl[l][0][k] for l in linajes]); D = razon([porl[l][1][k] for l in linajes])
        difs = sorted(razon([porl[l][1][k] for l in s]) - razon([porl[l][0][k] for l in s]) for s in muestras)
        difs = [x for x in difs if x == x]
        lo, hi = (difs[int(0.025 * len(difs))], difs[int(0.975 * len(difs)) - 1]) if difs else (float("nan"), float("nan"))
        na = (sum(porl[l][0][k][0] for l in linajes), sum(porl[l][0][k][1] for l in linajes))
        nd = (sum(porl[l][1][k][0] for l in linajes), sum(porl[l][1][k][1] for l in linajes))
        filas.append((NOMBRE.get(k, k), na, A, nd, D, D - A, lo, hi))
    return filas


def fmt(x, pct):
    return f"{100 * x:+.1f}" if pct else f"{x:+.2f}"


if __name__ == "__main__":
    antes, despues = cargar(sys.argv[1]), cargar(sys.argv[2])
    corte = {l: (antes[l]["latidos_cortados"], despues[l]["latidos_cortados"]) for l in antes}
    out = [f"Linajes: {len(set(antes) & set(despues))}; latidos cortados antes {sum(a for a, _ in corte.values())}, después {sum(b for _, b in corte.values())}.", ""]
    for ventana in ((1, 20), (81, 100)):
        out += [f"### Vidas {ventana[0]}–{ventana[1]}", "",
                "| Cantidad | Antes | Después | Diferencia | IC 95 % (bootstrap emparejado por linaje) |",
                "| --- | ---: | ---: | ---: | --- |"]
        for nombre, na, A, nd, D, dif, lo, hi in comparar(antes, despues, ventana):
            pct = not nombre.startswith(("sin efecto", "soltar con efecto"))
            va = f"{na[0]}/{na[1]} ({100 * A:.1f} %)" if pct else f"{na[0]} en {na[1]} ({A:.2f})"
            vd = f"{nd[0]}/{nd[1]} ({100 * D:.1f} %)" if pct else f"{nd[0]} en {nd[1]} ({D:.2f})"
            u = " pp" if pct else ""
            out.append(f"| {nombre} | {va} | {vd} | {fmt(dif, pct)}{u} | [{fmt(lo, pct)}; {fmt(hi, pct)}]{u} |")
        out.append("")
    texto = "\n".join(out)
    print(texto)
    if len(sys.argv) > 3:
        open(sys.argv[3], "w", encoding="utf-8").write(texto + "\n")
