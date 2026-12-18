"""Fase 2, paso 2 (encargo 27), parte C, D5: predicciones del mecanismo de memoria de trabajo propuesto, por simulación a
nivel de ensayo (sin IdA y sin mundos). Reutiliza el aparato, las medidas y la estadística de ``sim_rd2.py`` (DISENO del
0b, §3.1–3.3).

El mecanismo, con los valores fijados en el DISENO del paso 2 (C, D1–D4) ANTES de simular:
- Almacén de capacidad C = 4 (D2). Entra una entrada por cada COMER con éxito sobre una W, con la clave de la pieza que
  lo evocó (su posición). Si la clave ya está, se refresca (pasa a ser la más reciente). Si está lleno, sale la menos
  reciente (desplazamiento). Sin decaimiento en el tiempo (D3).
- Activación por recencia: a = (C − rango)/C, con rango 0 la más reciente (1; 0,75; 0,5; 0,25).
- Valor de una W para la elección (D4): v = V + (1 − V)·a si está en el almacén; V si no; V = 0,6 (``Valoracion.
  VALOR_NUTRITIVO``).
- Elección (D4): laboratorio, el gradiente de ``Valoracion``: se va a la W con máximo v·(1 − d/16) desde la posición
  actual (alcance 16, ``Escala.alcance_gradiente``), d de Manhattan en el semidiamante, empates por el orden de la
  percepción (índice menor); tras cada elección el agente queda en esa posición. Cámara: ``mejor`` sobre las W al alcance
  con clave v; empates por índice.
- La muestra se recoge con el mismo criterio con todas las W a V (las cebadas son las únicas W).
- La ablación (C = 0) es la conducta de ``main`` en este modelo: la W más cercana, o la primera ranura.

Cambio a) del director (17/12/2026): un efecto nulo (COMER sin ración) sobre una pieza borra su entrada
(``MT_NULO_BORRA``=1, por defecto). El sueño no se modela (el laboratorio y la cámara no duermen) y la regla de la misma
clase tampoco (en el aparato el id incluye la clase).

Uso: python sim_mt.py <camara|lab> <replicas> <vidas> [C] [motivado:0|1]
Variable: IDA_HERRAMIENTAS (carpeta herramientas/), RD_SIM (carpeta de sim_rd2.py).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get("RD_SIM", os.path.join("datos", "evaluacion", "fase2_paso0b", "simulaciones")))
import sim_rd2 as s  # noqa: E402

N = s.N
V = 0.6
ALCANCE = 16.0
NULO_BORRA = os.environ.get("MT_NULO_BORRA", "1") == "1"   # cambio a): 1 (por defecto) borra; 0, la v1 de D5
POS = [(i - 4, 4 - abs(i - 4)) for i in range(N)]   # semidiamante a distancia 4 de (0, 0)


def d(a, b): return abs(a[0] - b[0]) + abs(a[1] - b[1])


class MemoriaTrabajo(s.SinMemoria):
    def __init__(self, rng, c, mundo):
        super().__init__(rng); self.c, self.alm, self.geo = c, [], mundo == "lab"

    def comer(self, p, t):
        if self.c <= 0:
            return
        self.alm = [x for x in self.alm if x != p] + [p]
        del self.alm[:-self.c]

    def valor(self, p):
        if p in self.alm:
            rango = len(self.alm) - 1 - self.alm.index(p)
            return V + (1 - V) * (self.c - rango) / self.c
        return V

    def secuencia(self, disponibles, valor):
        disp, seq, aqui = list(disponibles), [], (0, 0)
        while disp:
            if self.geo:
                x = max(disp, key=lambda p: (valor(p) * (1 - d(aqui, POS[p]) / ALCANCE), -p))
                aqui = POS[x]
            else:
                x = max(disp, key=lambda p: (valor(p), -p))
            seq.append(x); disp.remove(x)
        return seq

    def nulo(self, p):
        """Cambio a) del director (17/12/2026): un efecto nulo sobre la pieza borra su entrada."""
        if NULO_BORRA:
            self.alm = [x for x in self.alm if x != p]

    def recogida(self, pos): return self.secuencia(pos, lambda p: V)
    def orden(self, t): return self.secuencia(range(N), self.valor)


def vida(ag, rng_prog, mundo):
    """``sim_rd2.vida`` sin el modo lento, y con el valor de W (motivado) al empezar cada respuesta."""
    sr, r, iv = mundo["s"], mundo["r"], mundo["intervalo"]
    t, filas, prev = 0.0, [], []
    for k, dd, pos, previo in s.programa(rng_prog, mundo):
        ag.nuevo_ensayo(); t += iv; comidas = {}; t_ini = t
        for p in ag.recogida(pos):
            t += sr
            if not ag.falla_muestra():
                ag.comer(p, t); comidas[p] = t
        fila = {"k": k, "d": dd, "previo": previo, "anulado": len(comidas) < k, "dur_muestra": t - t_ini}
        if previo or fila["anulado"]:
            filas.append(fila); prev = list(comidas); continue
        t_fin = t; t += dd
        fila["v"] = getattr(ag, "v", 1.0)
        if not ag.responde():
            fila.update(m=0); t += r * k; filas.append(fila); prev = list(pos); continue
        t_primera = t + r
        fila["dem_ef"] = sum(t_primera - comidas[p] for p in pos) / k
        orden_rec = sorted(pos, key=lambda p: comidas[p])
        orden = ag.orden(t_primera)
        disp = set(range(N)); H = m = err = o_pi = 0; e_pi = 0.0; R = None; elegidas = []
        for p in orden:
            if m == k:
                break
            if p not in disp:
                continue
            t += r; m += 1; disp.discard(p); elegidas.append(p)
            if p in pos:
                H += 1; ag.comer(p, t)
            else:
                malas = [x for x in disp | {p} if x not in pos]
                prev_m = [x for x in malas if x in prev]
                e_pi += len(prev_m) / len(malas); o_pi += p in prev; err += 1
                if R is None:
                    R = H
                ag.error()
                base_ag = getattr(ag, "b", ag)
                if hasattr(base_ag, "nulo"):
                    base_ag.nulo(p)
                if not ag.sigue_tras_error():
                    break
        if R is None:
            R = H
        fila.update(m=m, H=H, R=R, err=err, o_pi=o_pi, e_pi=e_pi, K=s.k_de(H, m, k), KR=s.kr_de(R, k),
                    por_orden=[p in elegidas for p in orden_rec], t_fin=t_fin)
        filas.append(fila); prev = list(pos)
    return filas


def agente(rng, c, mundo, motivado):
    a = MemoriaTrabajo(rng, c, mundo)
    return s.Motivado(a) if motivado else a


if __name__ == "__main__":
    nm = sys.argv[1]; mundo = s.MUNDOS[nm]
    R_, VID = int(sys.argv[2]), int(sys.argv[3])
    C = int(sys.argv[4]) if len(sys.argv) > 4 else 4
    MOT = len(sys.argv) > 5 and sys.argv[5] == "1"
    U = 1.25
    f = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    q99 = lambda xs: sorted(xs)[min(len(xs) - 1, int(math.ceil(0.99 * len(xs))) - 1)]
    tot = {"b": 0, "bm": [], "kmed": [], "kmed0": [], "c": {}, "cc": [], "cd": [], "pi": {}, "pim": [], "dA": [], "dO": [],
           "celdas": {c: [] for c in s.celdas(mundo)}, "celdas0": {c: [] for c in s.celdas(mundo)},
           "v": [], "v0": [], "anul": [], "anul0": [], "ord6": [], "pi0": {}}
    for rep in range(R_):
        sem = 3000 + rep
        rama, base, fr, fb = [], [], [], []
        for i in range(VID):
            semilla_ag = sem * 100000 + i + 7919
            fr.append(vida(agente(random.Random(semilla_ag), C, nm, MOT), random.Random(sem * 100000 + i), mundo))
            fb.append(vida(agente(random.Random(semilla_ag), 0, nm, MOT), random.Random(sem * 100000 + i), mundo))
            rama.append(s.medidas(fr[-1], mundo)); base.append(s.medidas(fb[-1], mundo))
        pares = [(x["KR_med"], y["KR_med"]) for x, y in zip(rama, base) if x["KR_med"] is not None and y["KR_med"] is not None]
        db = [x - y for x, y in pares]
        cu = s.cm([x - U for x in db], 0.25)
        tot["b"] += cu["p"] < s.ALFA and cu["media"] > 0
        tot["bm"].append(f(db)); tot["kmed"].append(f([x for x, _ in pares])); tot["kmed0"].append(f([y for _, y in pares]))
        c1 = s.cm([x["KR_cc"] for x in rama if x["KR_cc"] is not None], 0.10)
        c2 = s.cm([x["KR_cd"] for x in rama if x["KR_cd"] is not None], 0.10)
        v1, v2 = s.ver(c1), s.ver(c2)
        s.cuenta(tot["c"], "ap" if v1 == v2 == "ap" else ("no" if "no" in (v1, v2) else "sp"))
        tot["cc"].append(c1["media"]); tot["cd"].append(c2["media"])
        for clave, datos in (("pi", rama), ("pi0", base)):
            cp = s.cm([x["pi"] for x in datos if x["pi"] is not None], 0.10); s.cuenta(tot[clave], s.ver(cp))
            if clave == "pi":
                tot["pim"].append(cp["media"])
        tot["dA"].append(max(abs(s.tasa(rama, "anul", c) - s.tasa(base, "anul", c)) for c in s.celdas(mundo)))
        tot["dO"].append(max(abs(s.tasa(rama, "omis", c) - s.tasa(base, "omis", c)) for c in s.celdas(mundo)))
        tot["anul"].append(sum(s.tasa(rama, "anul", c) for c in s.celdas(mundo)) / 6)
        tot["anul0"].append(sum(s.tasa(base, "anul", c) for c in s.celdas(mundo)) / 6)
        for clave, filas in (("celdas", fr), ("celdas0", fb)):
            for c in s.celdas(mundo):
                xs = [x["KR"] for fl in filas for x in fl if not x["previo"] and not x["anulado"] and x.get("m", 0) >= 1
                      and (x["k"], x["d"]) == c]
                tot[clave][c].append(f(xs))
        tot["v"].append(f([x["v"] for fl in fr for x in fl if "v" in x]))
        tot["v0"].append(f([x["v"] for fl in fb for x in fl if "v" in x]))
        o6 = [o for v in rama for o in v["orden6"]]
        tot["ord6"].append([sum(o[j] for o in o6) / len(o6) for j in range(6)] if o6 else [0] * 6)
    print(f"nulo borra {NULO_BORRA}; mundo {nm}; C {C}; motivado {MOT}; réplicas {R_}; vidas {VID}; V {V}; alcance {ALCANCE}; U {U}")
    print(f"K_R,med rama {f(tot['kmed']):.2f} | ablación (≈ main) {f(tot['kmed0']):.2f} | (b) ΔK_R {f(tot['bm']):+.2f} "
          f"pasa {tot['b']}/{R_}")
    print("K_R por celda, rama:     " + " · ".join(f"{c}: {f(v):.2f}" for c, v in tot["celdas"].items()))
    print("K_R por celda, ablación: " + " · ".join(f"{c}: {f(v):.2f}" for c, v in tot["celdas0"].items()))
    print(f"(c) {tot['c']} | C_carga {f(tot['cc']):+.3f} | C_demora {f(tot['cd']):+.3f}")
    print(f"PI rama {f(tot['pim']):+.3f} {tot['pi']} | PI ablación {tot['pi0']}")
    print(f"anulados medios rama {f(tot['anul']):.3f} / ablación {f(tot['anul0']):.3f} | p99 máx Δ por celda: anulados "
          f"{q99(tot['dA']):.3f}, omisiones {q99(tot['dO']):.3f}")
    if MOT:
        print(f"valor de W al empezar la respuesta: rama {f(tot['v']):.3f} / ablación {f(tot['v0']):.3f}")
    o = [f([x[j] for x in tot["ord6"]]) for j in range(6)]
    print("carga 6, elegida según el orden de recogida (1.ª…6.ª): " + " ".join(f"{x:.2f}" for x in o))
