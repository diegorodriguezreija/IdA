"""Tablas del diseño del paso 4 a partir de las vidas simuladas (``sim_p4.py corre``). Uso: python resume_p4.py <carpeta>
Las puertas son las del instrumento: Wilcoxon, α = 0,01, umbral 1,25 en (b) y margen 0,10 en las firmas; pareado por vida."""
import collections
import glob
import json
import os
import statistics as st
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
import sim_p4 as P  # noqa: E402

s = P.S.s
D = {}
for r in glob.glob(os.path.join(sys.argv[1], "*_*.json")):
    ap, nu, a = os.path.basename(r)[:-5].split("_", 2)
    with open(r, encoding="utf-8") as f:
        D[ap, int(nu), a] = json.load(f)
CO, LA = ("2,4,5", "4,4,5"), ("2,300,5", "4,300,5")


def med(v, cs, por_k=False):
    xs = [None if v["KR"][c] is None else v["KR"][c] / (int(c[0]) if por_k else 1) for c in cs]
    return None if None in xs else st.mean(xs)


def dis(v):
    a, b = med(v, CO, True), med(v, LA, True)
    return None if a is None or b is None else a - b


def compara(A, B, f, umbral=None, n=None):
    m, cu = [], collections.Counter()
    for x, y in zip(A, B, strict=True):
        d = [p - q for p, q in ((f(u), f(v)) for u, v in zip(x[:n], y[:n], strict=True)) if p is not None and q is not None]
        m.append(st.mean(d))
        c = s.cm([z - (umbral or 0) for z in d], 0.25 if umbral else 0.10)
        cu[s.ver(c) if not umbral else ("ap" if c["p"] < s.ALFA and c["media"] > 0 else "no")] += 1
    R = len(m)
    return f"{st.mean(m):+.3f} [{min(m):+.3f}; {max(m):+.3f}] {'pasa' if umbral else 'aparece'} {cu['ap']}/{R}" + (f", sin potencia {cu['sp']}" if cu["sp"] else "")


media = lambda A, q, c: (lambda x: st.mean(x) if x else float("nan"))([v[q][c] for r in A for v in r if v[q][c] is not None])  # noqa: E731
for nu in (0, 2, 4):
    ag = sorted(a for ap, n, a in D if ap == "ep" and n == nu)
    if not ag:
        continue
    print(f"\n######## laboratorio con sucesos, 5 valiosos y {nu} vacíos; {len(D['ep', nu, ag[0]])} réplicas × {len(D['ep', nu, ag[0]][0])} vidas")
    for a in ag:
        A = D["ep", nu, a]
        ks = list(A[0][0]["KR"])
        print(f"{a:16s} K_R " + " · ".join(f"{c} {media(A, 'KR', c):.2f}" for c in ks) + f" | PI {st.mean(v['pi'] for r in A for v in r if v['pi'] is not None):+.3f}"
              + f" | anul. máx {max(media(A, 'anul', c) for c in ks):.3f}")
        if "maximo" in A[0][0]:
            print(f"{'':16s} recogidas caducadas " + " · ".join(f"{media(A, 'perd', c):.3f}" for c in ks) + " | > 150 latidos "
                  + " · ".join(f"{media(A, 'edad150', c):.3f}" for c in ks) + f" | piezas en el almacén, máx {max(v['maximo'] for r in A for v in r)}"
                  + f" | elegidos por vida {st.mean(v['elegidos'] for r in A for v in r):.0f}, nulos {sum(v['elegidos_nulos'] for r in A for v in r) / max(1, sum(v['elegidos'] for r in A for v in r)):.3f}"
                  + f"; repasos por recogida en las largas {media(A, 'rep', LA[0]):.1f}, {media(A, 'rep', LA[1]):.1f}")
    p3, m = D.get(("ep", nu, "p3")), D.get(("ep", nu, "main"))
    for a in ag:
        A = D["ep", nu, a]
        if a not in ("main", "p3") and p3 and m:
            for n in (120, 240):
                print(f"{a:16s} n={n}: (b) largas frente al paso 3 {compara(A, p3, lambda v: med(v, LA), 1.25, n)}; (b) cortas frente a main-sin-episódica "
                      f"{compara(A, m, lambda v: med(v, CO), 1.25, n)}; disociación (lesión − agente) {compara(p3, A, dis, None, n)}")
    if p3 and m:
        print("p3               (b) cortas frente a main-sin-episódica", compara(p3, m, lambda v: med(v, CO), 1.25, 240))
    p4 = D.get(("ep", nu, "p4"))
    for a in ("p4_azar_lote", "p4_azar_almacen", "p4_otra_vez"):
        if p4 and ("ep", nu, a) in D:
            for n in (120, 240):
                print(f"selección: p4 − {a}, K_R/k en las largas, n={n}: {compara(p4, D['ep', nu, a], lambda v: med(v, LA, True), None, n)}")
if ("hito", 0, "azar") in D:
    az = D["hito", 0, "azar"]
    print("\n######## el hito del paso 2")
    for a in ("main", "p3", "p4"):
        if ("hito", 0, a) not in D:
            continue
        A = D["hito", 0, a]
        K = lambda v, c: None if v["KR"][c] is None else v["KR"][c] / int(c[0])  # noqa: E731
        cero = [[0.0] * len(r) for r in A]

        def una(f):
            m, n = [], 0
            for r in A:
                d = [x for x in map(f, r) if x is not None]
                m.append(st.mean(d)); n += s.ver(s.cm(d, 0.10)) == "ap"
            return f"{st.mean(m):+.3f}, aparece {n}/{len(A)}"
        tot = lambda g: lambda v: None if None in v["KR"].values() else g(v)  # noqa: E731
        pe = [[(K(v, "6,4,0") - K(v, "2,4,0")) / 4 for v in r if None not in v["KR"].values()] for r in A]
        neg = sum((c := s.cm(x, 0.10))["p"] < s.ALFA and c["media"] < 0 for x in pe)
        print(f"{a:5s} K_R/k " + " · ".join(f"{c} {st.mean(K(v, c) for r in A for v in r if v['KR'][c] is not None):.2f}" for c in A[0][0]["KR"]))
        print(f"      (b) {compara(A, az, lambda v: med(v, ('2,4,0', '4,4,0', '6,4,0')), 1.25)}; C_carga "
              + una(tot(lambda v: (K(v, '1,4,0') + K(v, '2,4,0')) / 2 - (K(v, '4,4,0') + K(v, '6,4,0')) / 2)) + "; C_demora "
              + una(tot(lambda v: K(v, '1,48,0') - (K(v, '4,4,0') + K(v, '6,4,0')) / 2))
              + f"; pendiente {st.mean(map(st.mean, pe)):+.4f}, pasa {neg}/{len(A)}; PI {st.mean(v['pi'] for r in A for v in r if v['pi'] is not None):+.3f}")
