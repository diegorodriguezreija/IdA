"""Sintéticos de la respuesta demorada, v2 (fase 2, paso 0b, diseño, segunda iteración). Sin IdA y sin mundos.

Aparato v2: N posiciones; muestra = RECOGIDA FORZADA en las k posiciones cebadas (cada recogida alimenta y retira solo esa
W; si alguna no se recoge, el ensayo se anula); demora D desde el final de la muestra; respuesta con W en las N posiciones
y las mismas k cebadas de nuevo; como mucho k elecciones sin reposición; cada elección retira solo esa W.
Los agentes recuerdan donde COMIERON (no lo que vieron). Tiempo en pasos: s por recogida, r por elección.

Medidas (fijadas en DISENO.md §3.2 antes de simular): K = k(H/m − k/N)/(1 − k/N); K_R = (R(N−k+1) − k)/(N−k), con R la
racha de aciertos antes del primer error.

Uso: python sim_rd2.py <mundo: camara|lab> <replicas> <vidas> [lento]
Variables: IDA_HERRAMIENTAS (carpeta herramientas/ del repositorio), RD_U (umbral de (b), 1.25 por defecto).
"""
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get("IDA_HERRAMIENTAS", "herramientas"))
from laboratorio_estadistica import comparar_medias as _cmp  # noqa: E402
comparar_medias = lambda d, a, m: _cmp(d, a, m)

N = 9
ALFA = 0.01
MUNDOS = {   # s: pasos por recogida; r: pasos por elección; D_L: demora larga; tau_d: decaimiento del sintético
    "camara": {"s": 2, "r": 2, "D_L": 24, "intervalo": 4, "tau_d": 15.0, "criterio": "orden"},
    "lab": {"s": 6, "r": 6, "D_L": 48, "intervalo": 4, "tau_d": 60.0, "criterio": "cercania"},
}
P_FALLO = 0.01       # probabilidad de no recoger una posición de la muestra (igual para todos los agentes)
O0 = 0.05            # omisión de base al empezar la respuesta (igual para todos)
PREVIOS = 8
REPS = 4


def celdas(mundo):
    return [(1, 0), (1, 4), (1, mundo["D_L"]), (2, 4), (4, 4), (6, 4)]


def programa(rng, mundo):
    pre = [(1, 0, rng.sample(range(N), 1), True) for _ in range(PREVIOS)]
    pr = []
    for _ in range(REPS):
        b = celdas(mundo)[:]
        rng.shuffle(b)
        pr += b
    return pre + [(k, d, rng.sample(range(N), k), False) for k, d in pr]


# ---------------------------------------------------------------- agentes
class SinMemoria:
    motivado = False

    def __init__(self, rng):
        self.rng, self.v = rng, 1.0

    def nuevo_ensayo(self): pass
    def comer(self, p, t): pass
    def recogida(self, pos):
        o = list(pos); self.rng.shuffle(o); return o
    def falla_muestra(self): return self.rng.random() < P_FALLO
    def responde(self): return self.rng.random() >= O0
    def sigue_tras_error(self): return True
    def error(self): pass
    def recordadas(self, t): return []          # posiciones recordadas, la de más prioridad primero

    def orden(self, t):
        a = []
        for p in self.recordadas(t):
            if p not in a:
                a.append(p)
        resto = [x for x in range(N) if x not in a]; self.rng.shuffle(resto)
        return a + resto


class Busqueda(SinMemoria):
    def orden(self, t): return list(range(N))


class BusquedaRotatoria(SinMemoria):
    def __init__(self, rng): super().__init__(rng); self.i = 0
    def orden(self, t):
        o = [(self.i + j) % N for j in range(N)]; self.i = (self.i + 3) % N; return o


class UnLugar(SinMemoria):
    """Un lugar: la última posición donde comió (como registrar_donde con la comida consumida)."""
    def __init__(self, rng): super().__init__(rng); self.donde = None
    def comer(self, p, t): self.donde = p
    def recordadas(self, t): return [self.donde] if self.donde is not None else []


class Interferencia(SinMemoria):
    """Elige primero donde comió en el ensayo ANTERIOR."""
    def __init__(self, rng): super().__init__(rng); self.prev, self.act = [], []
    def nuevo_ensayo(self): self.prev, self.act = self.act, []
    def comer(self, p, t):
        if p not in self.act:
            self.act.append(p)
    def recordadas(self, t):
        a = self.prev[:]; self.rng.shuffle(a); return a


class Perfecta(SinMemoria):
    """Recuerda todas las posiciones donde comió en este ensayo; cada una se pierde con prob. ``lapso`` (independiente)."""
    def __init__(self, rng, lapso=0.0): super().__init__(rng); self.act, self.lapso = [], lapso
    def nuevo_ensayo(self): self.act = []
    def comer(self, p, t):
        if p not in self.act:
            self.act.append(p)
    def recordadas(self, t):
        a = [p for p in self.act if self.rng.random() >= self.lapso]; self.rng.shuffle(a); return a


class Capacidad(SinMemoria):
    """Almacén de c posiciones donde comió, por recencia, sin etiqueta de ensayo: lo nuevo desplaza lo más antiguo."""
    def __init__(self, rng, c): super().__init__(rng); self.c, self.alm = c, []
    def comer(self, p, t):
        self.alm = [x for x in self.alm if x != p] + [p]
        del self.alm[:-self.c]
    def recordadas(self, t): return list(reversed(self.alm))


class Decaimiento(SinMemoria):
    """Sin límite de capacidad; cada posición donde comió se recuerda con exp(−edad/tau) (solo el tiempo)."""
    def __init__(self, rng, tau): super().__init__(rng); self.tau, self.mem = tau, {}
    def comer(self, p, t): self.mem[p] = t
    def recordadas(self, t):
        vivos = [(tp, p) for p, tp in self.mem.items() if self.rng.random() < math.exp(-(t - tp) / self.tau)]
        return [p for tp, p in sorted(vivos, reverse=True)]


class CapacidadRuido(Capacidad):
    """Condición 0d de la aprobación: capacidad c que, antes de agotar lo que recuerda, intercala con probabilidad
    ``p`` elecciones por otro criterio: por cercanía (laboratorio: las posiciones son los índices del semidiamante, y la
    más cercana a la última elegida es la de índice más próximo; la primera, desde el inicio equidistante, al azar) o por
    el orden de las piezas (cámara: la ranura de menor índice). Agotado lo recordado, el resto al azar."""
    def __init__(self, rng, c, p, criterio):
        super().__init__(rng, c); self.p, self.criterio = p, criterio

    def orden(self, t):
        rec = list(reversed(self.alm))
        disp = list(range(N)); seq = []; ultima = None
        while disp:
            pend = [x for x in rec if x in disp]
            if pend and self.rng.random() >= self.p:
                x = pend[0]
            elif pend:
                if self.criterio == "orden":
                    x = min(disp)
                elif ultima is None:
                    x = self.rng.choice(disp)
                else:
                    dmin = min(abs(y - ultima) for y in disp)
                    x = self.rng.choice([y for y in disp if abs(y - ultima) == dmin])
            else:
                x = self.rng.choice(disp)
            seq.append(x); disp.remove(x); ultima = x
        return seq


class Motivado:
    """Envoltorio: el valor v de W baja con cada error (v ← v(1 − BETA)) y sube al comer (v ← v + ALFA_M(1 − v)).
    Con v bajo: más omisiones al empezar la respuesta, más paradas tras un error y más muestras sin recoger."""
    motivado = True
    BETA, ALFA_M = 0.25, 0.15

    def __init__(self, base): self.b, self.v = base, 1.0
    def nuevo_ensayo(self): self.b.nuevo_ensayo()
    def comer(self, p, t): self.b.comer(p, t); self.v += self.ALFA_M * (1 - self.v)
    def recogida(self, pos): return self.b.recogida(pos)
    def falla_muestra(self): return self.b.rng.random() < P_FALLO + 0.2 * (1 - self.v)
    def responde(self): return self.b.rng.random() >= O0 + (1 - O0) * (1 - self.v)
    def sigue_tras_error(self): return self.b.rng.random() < self.v
    def error(self): self.v *= 1 - self.BETA
    def orden(self, t): return self.b.orden(t)


# ---------------------------------------------------------------- una vida
def k_de(H, m, k): return k * (H / m - k / N) / (1 - k / N)
def kr_de(R, k): return (R * (N - k + 1) - k) / (N - k)


def vida(ag, rng_prog, mundo, lento=1.0):
    s, r, iv = mundo["s"] * lento, mundo["r"] * lento, mundo["intervalo"]
    t, filas, prev = 0.0, [], []
    for k, d, pos, previo in programa(rng_prog, mundo):
        ag.nuevo_ensayo()
        t += iv
        comidas = {}
        t_ini = t
        for p in ag.recogida(pos):
            t += s
            if not ag.falla_muestra():
                ag.comer(p, t); comidas[p] = t
        fila = {"k": k, "d": d, "previo": previo, "anulado": len(comidas) < k, "dur_muestra": t - t_ini}
        if previo or fila["anulado"]:
            filas.append(fila); prev = list(comidas); continue
        t_fin = t
        t += d
        if not ag.responde():
            fila.update(m=0); t += r * k; filas.append(fila); prev = list(pos); continue
        t_primera = t + r
        fila["dem_ef"] = sum(t_primera - comidas[p] for p in pos) / k
        orden_rec = sorted(pos, key=lambda p: comidas[p])           # orden de recogida
        orden = ag.orden(t_primera)
        disp = set(range(N))
        H = m = err = o_pi = 0; e_pi = 0.0; R = None; elegidas = []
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
                if not ag.sigue_tras_error():
                    break
        if R is None:
            R = H
        fila.update(m=m, H=H, R=R, err=err, o_pi=o_pi, e_pi=e_pi, K=k_de(H, m, k), KR=kr_de(R, k),
                    por_orden=[p in elegidas for p in orden_rec], t_fin=t_fin)
        filas.append(fila)
        prev = list(pos)
    return filas


# ---------------------------------------------------------------- medidas por vida
def medidas(filas, mundo):
    DL = mundo["D_L"]
    pr = [f for f in filas if not f["previo"]]
    val = [f for f in pr if not f["anulado"] and f.get("m", 0) >= 1]
    out = {}
    for med in ("K", "KR"):
        cel = {}
        for f in val:
            cel.setdefault((f["k"], f["d"]), []).append(f[med])
        kk = {c: sum(v) / len(v) for c, v in cel.items()}
        n = lambda c: kk[c] / c[0] if c in kk else None
        kmed = [kk.get((k, 4)) for k in (2, 4, 6)]
        out[med + "_med"] = sum(kmed) / 3 if None not in kmed else None
        out[med + "_a"] = kk.get((1, 0))
        alto = (n((4, 4)), n((6, 4)))
        if None in alto or n((1, 4)) is None or n((2, 4)) is None:
            out[med + "_cc"] = None
        else:
            out[med + "_cc"] = (n((1, 4)) + n((2, 4))) / 2 - sum(alto) / 2
        out[med + "_cd"] = None if None in alto or n((1, DL)) is None else n((1, DL)) - sum(alto) / 2
    errores = sum(f.get("err", 0) for f in val)
    out["pi"] = (sum(f["o_pi"] for f in val) - sum(f["e_pi"] for f in val)) / errores if errores else None
    out["anul"] = {c: [f["anulado"] for f in pr if (f["k"], f["d"]) == c] for c in celdas(mundo)}
    out["omis"] = {c: [f.get("m", 1) == 0 for f in pr if (f["k"], f["d"]) == c and not f["anulado"]]
                   for c in celdas(mundo)}
    out["m"] = {k: [f["m"] for f in val if f["k"] == k] for k in (1, 2, 4, 6)}
    out["dem_ef"] = {k: [f["dem_ef"] for f in val if f["k"] == k and f["d"] == 4] for k in (1, 2, 4, 6)}
    out["dur"] = {k: [f["dur_muestra"] for f in pr if f["k"] == k] for k in (1, 2, 4, 6)}
    out["orden6"] = [f["por_orden"] for f in val if f["k"] == 6]
    return out


def agentes(mundo):
    td = mundo["tau_d"]
    return {
        "sin_memoria": lambda r: SinMemoria(r),
        "busqueda": lambda r: Busqueda(r),
        "busqueda_rotatoria": lambda r: BusquedaRotatoria(r),
        "un_lugar": lambda r: UnLugar(r),
        "interferencia": lambda r: Interferencia(r),
        "perfecta": lambda r: Perfecta(r),
        "perfecta_lapsos": lambda r: Perfecta(r, 0.1),
        "decaimiento": lambda r: Decaimiento(r, td),
        "capacidad_2": lambda r: Capacidad(r, 2),
        "capacidad_4": lambda r: Capacidad(r, 4),
        "motiv_nulo": lambda r: Motivado(SinMemoria(r)),
        "motiv_cap2": lambda r: Motivado(Capacidad(r, 2)),
        "motiv_cap4": lambda r: Motivado(Capacidad(r, 4)),
        "ruido_cap2": lambda r: CapacidadRuido(r, 2, 0.3, mundo["criterio"]),
        "ruido_cap4": lambda r: CapacidadRuido(r, 4, 0.3, mundo["criterio"]),
    }


def lote(nombre, vidas, semilla, mundo, lento, idx):
    fab = agentes(mundo)[nombre]
    out = []
    for i in range(vidas):
        rp = random.Random(semilla * 100000 + i)                 # mismo programa para todos (pareado)
        ra = random.Random(semilla * 100000 + i + 7919 * (idx + 1))
        out.append(medidas(vida(fab(ra), rp, mundo, lento), mundo))
    return out


def cm(d, margen):
    d = list(d)
    if len(d) < 2 or max(d) == min(d) == 0:
        return {"p": 1.0, "media": (sum(d) / len(d)) if d else 0.0, "dentro_margen": True}
    return comparar_medias(d, ALFA, margen)


def ver(c):
    if c["p"] < ALFA and c["media"] > 0:
        return "ap"
    if c["dentro_margen"] or (c["p"] < ALFA and c["media"] < 0):
        return "no"
    return "sp"


def tasa(lista_vidas, clave, c):
    xs = [x for v in lista_vidas for x in v[clave][c]]
    return sum(xs) / len(xs) if xs else 0.0


def cuenta(d, v): d[v] = d.get(v, 0) + 1


if __name__ == "__main__":
    nombre_mundo = sys.argv[1]
    mundo = MUNDOS[nombre_mundo]
    R = int(sys.argv[2]); V = int(sys.argv[3])
    lento = float(sys.argv[4]) if len(sys.argv) > 4 else 1.0
    U = float(os.environ.get("RD_U", 1.25))
    AG = list(agentes(mundo))
    if os.environ.get("RD_AGENTES"):
        AG = [a for a in AG if a in os.environ["RD_AGENTES"].split(",")]
    res = {a: {"b": {"K": 0, "KR": 0}, "bm": {"K": [], "KR": []}, "a": {"K": {}, "KR": {}},
               "cc": {"K": {}, "KR": {}}, "cd": {"K": {}, "KR": {}}, "c": {"K": {}, "KR": {}},
               "ccm": {"K": [], "KR": []}, "cdm": {"K": [], "KR": []}, "kmed": {"K": [], "KR": []},
               "pi": {}, "pim": [], "dA": [], "dO": [], "anul": [], "omis": [], "m": {k: [] for k in (1, 2, 4, 6)},
               "dem": {k: [] for k in (1, 2, 4, 6)}, "dur": {k: [] for k in (1, 2, 4, 6)}, "ord6": [],
               "frente_mot": {"K": {}, "KR": {}}, "frente_motm": {"K": [], "KR": []}} for a in AG}
    for rep in range(R):
        sem = 1000 + rep
        TODOS = list(agentes(mundo)); datos = {a: lote(a, V, sem, mundo, lento, TODOS.index(a)) for a in AG}
        # la base pareada usa el mismo programa que los agentes: se recalcula con la semilla del programa
        base = [medidas(vida(SinMemoria(random.Random(77 * 100000 + rep * 1000 + i)),
                             random.Random(sem * 100000 + i), mundo, lento), mundo) for i in range(V)]
        for a in AG:
            m = datos[a]; rr = res[a]
            for med in ("K", "KR"):
                pares = [(x[med + "_med"], y[med + "_med"]) for x, y in zip(m, base)
                         if x[med + "_med"] is not None and y[med + "_med"] is not None]
                db = [x - y for x, y in pares]
                cu = cm([x - U for x in db], 0.25)
                rr["b"][med] += cu["p"] < ALFA and cu["media"] > 0
                rr["bm"][med].append(sum(db) / len(db))
                rr["kmed"][med].append(sum(x for x, _ in pares) / len(pares))
                pa = [x[med + "_a"] - y[med + "_a"] for x, y in zip(m, base)
                      if x[med + "_a"] is not None and y[med + "_a"] is not None]
                cuenta(rr["a"][med], ver(cm(pa, 0.15)))
                vcc = [x[med + "_cc"] for x in m if x[med + "_cc"] is not None]
                vcd = [x[med + "_cd"] for x in m if x[med + "_cd"] is not None]
                c1 = cm(vcc, 0.10); c2 = cm(vcd, 0.10)
                v1, v2 = ver(c1), ver(c2)
                cuenta(rr["cc"][med], v1); cuenta(rr["cd"][med], v2)
                cuenta(rr["c"][med], "ap" if v1 == v2 == "ap" else ("no" if "no" in (v1, v2) else "sp"))
                rr["ccm"][med].append(c1["media"]); rr["cdm"][med].append(c2["media"])
                if a.startswith("motiv_") and a != "motiv_nulo":
                    mn = datos["motiv_nulo"]
                    d2 = [x[med + "_med"] - y[med + "_med"] for x, y in zip(m, mn)
                          if x[med + "_med"] is not None and y[med + "_med"] is not None]
                    cu2 = cm([x - U for x in d2], 0.25)
                    cuenta(rr["frente_mot"][med], "pasa" if cu2["p"] < ALFA and cu2["media"] > 0 else "no")
                    rr["frente_motm"][med].append(sum(d2) / len(d2))
            vpi = [x["pi"] for x in m if x["pi"] is not None]
            cp = cm(vpi, 0.10); cuenta(rr["pi"], ver(cp)); rr["pim"].append(cp["media"])
            rr["dA"].append(max(abs(tasa(m, "anul", c) - tasa(base, "anul", c)) for c in celdas(mundo)))
            rr["dO"].append(max(abs(tasa(m, "omis", c) - tasa(base, "omis", c)) for c in celdas(mundo)))
            rr["anul"].append(sum(tasa(m, "anul", c) for c in celdas(mundo)) / 6)
            rr["omis"].append(sum(tasa(m, "omis", c) for c in celdas(mundo)) / 6)
            for k in (1, 2, 4, 6):
                xs = [x for v in m for x in v["m"][k]]; rr["m"][k].append(sum(xs) / len(xs) if xs else 0)
                xs = [x for v in m for x in v["dem_ef"][k]]; rr["dem"][k].append(sum(xs) / len(xs) if xs else 0)
                xs = [x for v in m for x in v["dur"][k]]; rr["dur"][k].append(sum(xs) / len(xs) if xs else 0)
            o6 = [f for v in m for f in v["orden6"]]
            rr["ord6"].append([sum(f[j] for f in o6) / len(o6) for j in range(6)] if o6 else [0] * 6)

    f = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    q99 = lambda xs: sorted(xs)[min(len(xs) - 1, int(math.ceil(0.99 * len(xs))) - 1)]
    print(f"mundo {nombre_mundo} {mundo}; lento {lento}; réplicas {R}; vidas {V}; N {N}; celdas {celdas(mundo)}; "
          f"U {U}; P_FALLO {P_FALLO}; O0 {O0}")
    print("margen de anulaciones M_A (p99 de la mayor diferencia por celda, sin_memoria frente a la base): "
          f"{q99(res['sin_memoria']['dA']):.3f}; de omisiones M_O: {q99(res['sin_memoria']['dO']):.3f}")
    for a in AG:
        rr = res[a]
        print(f"\n{a}")
        for med in ("K", "KR"):
            ex = ""
            if rr["frente_motm"][med]:
                ex = f" | frente a motiv_nulo ΔK {f(rr['frente_motm'][med]):+.2f} {rr['frente_mot'][med]}"
            print(f"  {med:2s}: K_med {f(rr['kmed'][med]):+.2f} | (b) ΔK {f(rr['bm'][med]):+.2f} pasa "
                  f"{rr['b'][med]}/{R} | (a) {rr['a'][med]} | C_carga {f(rr['ccm'][med]):+.3f} {rr['cc'][med]} | "
                  f"C_demora {f(rr['cdm'][med]):+.3f} {rr['cd'][med]} | (c) {rr['c'][med]}{ex}")
        print(f"  PI {f(rr['pim']):+.3f} {rr['pi']} | anul {f(rr['anul']):.3f} (máx Δ celda p99 {q99(rr['dA']):.3f}) | "
              f"omis {f(rr['omis']):.3f} (máx Δ celda p99 {q99(rr['dO']):.3f})")
        print("  m medio por carga " + " ".join(f"{k}:{f(rr['m'][k]):.2f}" for k in (1, 2, 4, 6)) +
              " | demora efectiva (D=4) " + " ".join(f"{k}:{f(rr['dem'][k]):.1f}" for k in (1, 2, 4, 6)) +
              " | muestra " + " ".join(f"{k}:{f(rr['dur'][k]):.1f}" for k in (1, 2, 4, 6)))
        o = [f([x[j] for x in rr["ord6"]]) for j in range(6)]
        print("  carga 6, elegida según el orden de recogida (1.ª…6.ª): " + " ".join(f"{x:.2f}" for x in o))
