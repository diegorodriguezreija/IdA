"""B.0 y B.1 sobre los datos de ``observa.py``: composición del almacén y calma. Solo lee.
Uso: python analiza_obs.py <fichero> [...]   (ficheros con el mismo número de vacíos)

Calma, dos lecturas: «E6», la condición de ``recuerdo.py:36-40`` tal como está (afecto CALMA, potencia libre >= 50 %, sin
piezas Recuerdo); «E6 sin operandos», además sin ningún operando a la vista (lo que suponía la simulación del paso 3).
Un «lote» son los sucesos nuevos que la consolidación tendría delante en el primer latido de calma tras ocurrir.
"""
import collections
import os
import statistics as st
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "herramientas"))
from datos_json import leer_json  # noqa: E402

TAU = 150
vidas = [(r, f) for r in sys.argv[1:] for f in leer_json(r)["vidas_filas"]]
print(f"{len(vidas)} vidas; latidos cortados {sum(f['latidos_cortados'] for _, f in vidas)}; latidos por vida {st.mean(f['latidos'] for _, f in vidas):.0f}")
q = lambda xs, p: sorted(xs)[min(len(xs) - 1, int(p * len(xs)))] if xs else None  # noqa: E731

tipos, verbos, fuera = collections.Counter(), collections.Counter(), collections.Counter()
afectos, pot = collections.Counter(), []
clave = lambda e: (e["k"], e["d"], "+" if e["con_sucesos"] else "0")  # noqa: E731
comp = collections.defaultdict(list)
calma = {d: collections.defaultdict(list) for d in ("E6", "E6 sin operandos")}
fases = {d: collections.defaultdict(lambda: [0, 0]) for d in calma}
lotes = {d: collections.defaultdict(list) for d in calma}
primera = {d: collections.defaultdict(list) for d in calma}
for _, f in vidas:
    ens = {e["ensayo"]: e for e in f["ensayos"]}
    for lat, verbo, clase, res, pid, en, fase in f["sucesos_mem"]:
        tipos[clase, res] += 1; verbos[verbo, res] += 1
    obs = f["latidos_obs"]
    for x in obs:
        afectos[x[3]] += 1
        if x[4] is not None:
            pot.append(x[4])
    for nombre in calma:
        es = {x[0]: x[3] == "CALMA" and (x[4] or 0) >= 0.5 and not x[8] and (nombre == "E6" or not x[6]) for x in obs}
        for x in obs:
            e = ens.get(x[1])
            if e is not None and not e["previo"]:
                c = fases[nombre][clave(e), x[2]]; c[0] += es[x[0]]; c[1] += 1
        # lotes: los sucesos se registran antes de que se mire la calma en el mismo latido
        por_lat = collections.defaultdict(list)
        for s in f["sucesos_mem"]:
            por_lat[s[0]].append(s)
        nuevos = []
        marca = {}
        for e in f["ensayos"]:
            if not e["previo"] and e.get("latido_respuesta"):
                marca[e["recogidas"][0]["latido"] - 60, e["latido_respuesta"]] = e
        for x in obs:
            nuevos += por_lat.get(x[0], [])
            if es[x[0]] and nuevos:
                e = next((v for (a, b), v in marca.items() if v["recogidas"][0]["latido"] <= nuevos[-1][0] <= b), None)
                lotes[nombre][clave(e) if e else "resto"].append(collections.Counter(s[3] for s in nuevos))
                for s in nuevos:
                    primera[nombre][clave(e) if e else "resto"].append(x[0] - s[0])
                nuevos = []
        for e in f["ensayos"]:
            if e["previo"] or not e.get("latido_respuesta") or e["anulado"]:
                continue
            a, b = e["recogidas"][-1]["latido"], e["latido_respuesta"]
            calma[nombre][clave(e)].append(sum(es.get(t, False) for t in range(a + 1, b)))
    for e in f["ensayos"]:
        if e["previo"] or not e.get("latido_respuesta") or e["anulado"]:
            continue
        a, b = e["recogidas"][0]["latido"], e["latido_respuesta"]
        comp[clave(e)].append((collections.Counter((s[2], s[3]) for s in f["sucesos_mem"] if a <= s[0] < b),
                               collections.Counter((s[2], s[3]) for s in f["sucesos_mem"] if b - TAU <= s[0] < b)))
print("sucesos que entran, por clase y resultado:", dict(tipos)); print("por verbo:", dict(verbos))
print("afecto al empezar el latido:", {str(k): round(v / sum(afectos.values()), 3) for k, v in afectos.most_common()},
      f"; potencia libre al llegar a Recuerdo: mínimo {min(pot)}, por debajo de 0,5 en {st.mean(p < .5 for p in pot):.4f}")
print("\nSucesos guardados por ensayo, media (entre la primera recogida y la respuesta | vivos sin repasos al abrirla)")
for c in sorted(comp):
    ks = sorted({k for x in comp[c] for y in x for k in y})
    print(f"  {c} n={len(comp[c])}: " + ", ".join(f"{k[0]} {k[1]} {st.mean(x[0][k] for x in comp[c]):.2f}|{st.mean(x[1][k] for x in comp[c]):.2f}" for k in ks))
for nombre in calma:
    print(f"\n== calma «{nombre}»")
    print("  latidos de calma entre la última recogida y la respuesta, por ensayo (mín, p10, p50, p90) y por episodio de la muestra")
    for c in sorted(calma[nombre]):
        x = calma[nombre][c]
        print(f"    {c} n={len(x)}: {min(x)}, {q(x, .1)}, {q(x, .5)}, {q(x, .9)}; ensayos con 0: {sum(v == 0 for v in x)}; por episodio p50 {q(x, .5) / c[0]:.1f}")
    print("  fracción de latidos en calma, por celda y fase")
    for c in sorted({k[0] for k in fases[nombre]}):
        print(f"    {c}: " + ", ".join(f"{p} {v[0] / v[1]:.2f} ({v[0]}/{v[1]})" for (cc, p), v in sorted(fases[nombre].items()) if cc == c))
    todos = [x for c, v in lotes[nombre].items() for x in v]
    n = len(todos)
    print(f"  lotes: {n}; tamaño medio {st.mean(sum(x.values()) for x in todos):.2f}; de un solo suceso {sum(sum(x.values()) == 1 for x in todos) / n:.3f}; "
          f"con valiosos y no valiosos a la vez {sum(x['valioso'] > 0 and sum(x.values()) > x['valioso'] for x in todos) / n:.3f}; "
          f"espera hasta la elección p50 {q([y for v in primera[nombre].values() for y in v], .5)}, p90 {q([y for v in primera[nombre].values() for y in v], .9)}")
    for c in sorted(lotes[nombre], key=str):
        v = lotes[nombre][c]
        print(f"    {c}: {len(v)} lotes, tamaño medio {st.mean(sum(x.values()) for x in v):.2f}, mixtos {st.mean(x['valioso'] > 0 and sum(x.values()) > x['valioso'] for x in v):.3f}")
