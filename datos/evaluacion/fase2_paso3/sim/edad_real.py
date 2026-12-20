"""El paso 3 con la duración real de los sucesos (R1, 15 vidas de IdA: edad mediana de las recogidas 141 latidos, no 104).
Cada suceso se alarga con probabilidad ``p`` en 5–25 latidos (la creencia baja en X), y falla con P_MISS. Compara con
``main``. Uso: python edad_real.py <p> <P_MISS> <réplicas> <agente> [vacías]"""
import random
import statistics as st
import sys

import sim_ep as S

p, S.PAR["P_MISS"], R, agente = float(sys.argv[1]), float(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
S.PAR.update(L=300, NU=int(sys.argv[5]) if len(sys.argv) > 5 else 4)
base = S.recoger


def lento(o, clase, pos, k, valioso=True):
    if clase == S.X and o.rng.random() < p:
        o.esperar(o.rng.randint(5, 25))
    return base(o, clase, pos, k, valioso)


S.recoger = lento
C, V, pasa, d, kr, ed = S.celdas("ep"), 120, 0, [], {}, []
for rep in range(R):
    sem = (8000 + rep) * 100000
    x, y = ([S.vida(S.AGENTES[n](random.Random(sem + i + z)), random.Random(sem + i), "ep") for i in range(V)]
            for n, z in ((agente, 7919), ("main", 31337)))
    dif = []
    for u, v in zip(x, y, strict=True):
        q = [[S.por_celda(w, c) for c in (C[2], C[4])] for w in (u, v)]
        if None not in q[0] + q[1]:
            dif.append(st.mean(q[0]) - st.mean(q[1]))
    z = S.s.cm([t - 1.25 for t in dif], 0.25)
    pasa += z["p"] < S.s.ALFA and z["media"] > 0
    d.append(st.mean(dif))
    for c in (C[2], C[4]):
        kr.setdefault(c, []).extend(f["KR"] for a in x for f in a if f["c"] == c and "KR" in f and not f["anulado"])
    ed += [f["dem"] for a in x for f in a if f["c"] in (C[2], C[4]) and "dem" in f]
ed.sort()
print(f"{agente}, {int(S.PAR['NU'])} vacías, p={p} P_MISS={S.PAR['P_MISS']}: edad media de la muestra p10 {ed[len(ed) // 10]:.0f}, p50 {ed[len(ed) // 2]:.0f}, "
      f"p90 {ed[int(.9 * len(ed))]:.0f}; K_R " + ", ".join(f"{c} {st.mean(v):.2f}" for c, v in kr.items()) +
      f"; ΔK_R {st.mean(d):+.2f}; (b) pasa {pasa}/{R}")
