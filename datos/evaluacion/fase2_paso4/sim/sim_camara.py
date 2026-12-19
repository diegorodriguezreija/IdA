"""La cámara en la simulación (paso 4, predicciones B.4a y B.4b): todo al alcance, sin distancia. Con las clases de
``sim_p4.py``. Un COMER por latido; se elige lo de más valor, v + (1 − v)·a, entre las 7 primeras ranuras a la vista
(``MAX_OBJETOS`` de ``ida/sistemas/piezas.py``); en el empate, la primera. El horario es el del paso 0b (``S.celdas('hito')``,
con la demora larga de 24). Uso: python sim_camara.py <réplicas> <vidas> [objetos atendidos]"""
import random
import statistics as st
import sys

import sim_p4 as P

S = P.S
CELDAS = [(1, 0), (1, 4), (1, 24), (2, 4), (4, 4), (6, 4)]


def vida(nombre, sem, atiende):
    rng, o = random.Random(sem), P.agente(nombre, random.Random(sem + 7919))
    previos, mk, plan = S.Mazo(rng), {}, []
    plan = [(1, 0, previos.dar(1), True) for _ in range(8)]
    for _ in range(4):
        b = CELDAS[:]; rng.shuffle(b)
        plan += [(k, d, mk.setdefault(k, S.Mazo(rng)).dar(k), False) for k, d in b]
    prev, kr, pi, n = [], {}, 0.0, 0

    def latido(presentes):
        vista = frozenset(range(S.N))                      # se ven las 9 ranuras, llenas o vacías
        o.aprender(P.W, presentes, vista)
        if isinstance(o.ep, P.Almacen):
            o.ep.fase = "operandos" if presentes else "demora"
            o.ep.tiempo(o.t, o.rng, not presentes)
            o.ep.fase = None
        r = None
        if presentes:
            foco = sorted(presentes)[:atiende]
            a, _ = o.activaciones(P.W, sorted(presentes))
            v = o.v(P.W)
            r = max(foco, key=lambda i: v + (1 - v) * a[i])
        o.t += 1
        return r

    for k, d, pos, previo in plan:
        for _ in range(rng.randint(2, 6) + 1):
            latido(set())
        pres = set(pos)
        while pres:
            r = latido(pres); pres.discard(r); o.pend.append((P.W, r, True))
        if previo:
            prev = list(pos)
            continue
        for _ in range(d + 1):
            latido(set())
        pres, el = set(range(S.N)), []
        while len(el) < k:
            r = latido(pres)
            if r not in pos:
                malas = [x for x in pres if x not in pos]
                pi += (r in prev) - sum(x in prev for x in malas) / len(malas); n += 1
            pres.discard(r); el.append(r); o.pend.append((P.W, r, r in pos))
        kr.setdefault((k, d), []).append(S.s.kr_de(next((j for j, x in enumerate(el) if x not in pos), k), k))
        prev = list(pos)
    return {c: st.mean(x) for c, x in kr.items()}, (pi / n if n else None)


if __name__ == "__main__":
    R, V, at = int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]) if len(sys.argv) > 3 else 7
    print(f"{R} réplicas × {V} vidas; atiende {at} de 9")
    for a in ("main", "p3", "p4", "p4_azar_almacen"):
        vs = [vida(a, (6500 + r) * 100000 + i, at) for r in range(R) for i in range(V)]
        m = {c: st.mean(v[0][c] for v in vs) for c in CELDAS}
        cc = st.mean((v[0][1, 4] + v[0][2, 4] / 2) / 2 - (v[0][4, 4] / 4 + v[0][6, 4] / 6) / 2 for v in vs)
        ps = [v[1] for v in vs if v[1] is not None]
        print(f"{a:16s} K_R " + " · ".join(f"{c} {x:.2f}" for c, x in m.items()) + f"; C_carga {cc:+.3f}; interferencia proactiva "
              + (f"{st.mean(ps):+.3f} ({len(ps)} vidas con errores)" if ps else "sin errores"))
