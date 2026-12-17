"""Simulación de sintéticos de la respuesta demorada (fase 2, paso 0b, diseño). Sin IdA y sin mundos: nivel de ensayo.

Aparato: N posiciones; muestra simultánea de k posiciones (todas de la misma clase); demora D; respuesta con como mucho
k elecciones sin reposición (cada elección retira esa cubierta). Celdas intercaladas al azar en bloques.
Uso: python sim_rd.py [replicas] [vidas]
"""
import math
import os
import random
import sys

sys.path.insert(0, os.environ.get("IDA_HERRAMIENTAS", "herramientas"))   # la carpeta herramientas/ del repositorio
from laboratorio_estadistica import comparar_medias  # noqa: E402

import os
N = int(os.environ.get("RD_N", 7))
CARGAS = [int(x) for x in os.environ.get("RD_CARGAS", "2,3,5").split(",")]
KMAX = CARGAS[-1]
CELDAS = [(1, 0), (1, 4), (1, 24)] + [(k, 4) for k in CARGAS]
REPS = 4
T_FIJO = 12          # pasos del ensayo fuera de la demora (intervalo, muestra, respuesta), para el envejecimiento
ALFA = 0.01


def programa(rng):
    ensayos = []
    for _ in range(REPS):
        b = CELDAS[:]
        rng.shuffle(b)
        ensayos += b
    return [(k, d, rng.sample(range(N), k)) for k, d in ensayos]


class SinMemoria:
    def __init__(self, rng): self.rng = rng
    def muestra(self, pos, k, d): pass
    def orden(self, k, d):
        o = list(range(N)); self.rng.shuffle(o); return o


class Busqueda(SinMemoria):
    """Búsqueda exhaustiva sin memoria de la muestra: barre las posiciones siempre en el mismo orden."""
    def orden(self, k, d): return list(range(N))


class BusquedaRotatoria(SinMemoria):
    """Barre empezando donde acabó el ensayo anterior (recuerda su recorrido, no la muestra)."""
    def __init__(self, rng): super().__init__(rng); self.i = 0
    def orden(self, k, d):
        o = [(self.i + j) % N for j in range(N)]; self.i = (self.i + k) % N; return o


class UnLugar(SinMemoria):
    """Un lugar por clase (como registrar_donde): guarda una de las k posiciones de la muestra, sin decaimiento."""
    def __init__(self, rng): super().__init__(rng); self.donde = None
    def muestra(self, pos, k, d): self.donde = self.rng.choice(pos)
    def orden(self, k, d):
        resto = [p for p in range(N) if p != self.donde]; self.rng.shuffle(resto)
        return ([self.donde] if self.donde is not None else []) + resto


class Interferencia(SinMemoria):
    """Responde primero a las posiciones del ensayo anterior (interferencia pura), luego al azar."""
    def __init__(self, rng): super().__init__(rng); self.prev, self.act = [], []
    def muestra(self, pos, k, d): self.prev, self.act = self.act, list(pos)
    def orden(self, k, d):
        p = self.prev[:]; self.rng.shuffle(p)
        resto = [x for x in range(N) if x not in p]; self.rng.shuffle(resto)
        return p + resto


class Perfecta(SinMemoria):
    """Memoria perfecta, sin límite y sin desplazamiento; ``lapso``: cada posición se pierde con esa probabilidad,
    igual a cualquier carga y demora."""
    def __init__(self, rng, lapso=0.0): super().__init__(rng); self.act, self.lapso = [], lapso
    def muestra(self, pos, k, d): self.act = [p for p in pos if self.rng.random() >= self.lapso]
    def orden(self, k, d):
        a = self.act[:]; self.rng.shuffle(a)
        resto = [x for x in range(N) if x not in a]; self.rng.shuffle(resto)
        return a + resto


class Capacidad(SinMemoria):
    """Almacén de capacidad c, sin etiqueta de ensayo. Codifica min(k, c) posiciones de la muestra (al azar); lo nuevo
    desplaza lo más antiguo; cada elemento sobrevive al paso del tiempo con exp(−Δt/tau) (desplazamiento por lo que pasa
    durante la espera). Responde por recencia: lo más reciente primero, luego lo viejo que quede, luego al azar."""
    def __init__(self, rng, c, tau=40.0):
        super().__init__(rng); self.c, self.tau, self.alm, self.t = c, tau, [], 0
    def _decaer(self, dt):
        self.alm = [(p, t) for p, t in self.alm if self.rng.random() < math.exp(-dt / self.tau)]
    def muestra(self, pos, k, d):
        self._decaer(T_FIJO)              # lo que pasó desde la respuesta anterior
        self.t += 1
        nuevos = self.rng.sample(pos, min(k, self.c))
        self.alm = [(p, t) for p, t in self.alm if p not in nuevos] + [(p, self.t) for p in nuevos]
        while len(self.alm) > self.c:
            self.alm.pop(0)                  # desplaza lo más antiguo
    def orden(self, k, d):
        self._decaer(d + 2)
        a = sorted(self.alm, key=lambda x: -x[1]); vistos, o = set(), []
        grupos = {}
        for p, t in a: grupos.setdefault(t, []).append(p)
        for t in sorted(grupos, reverse=True):
            g = grupos[t][:]; self.rng.shuffle(g); o += [p for p in g if p not in vistos]; vistos.update(g)
        resto = [x for x in range(N) if x not in vistos]; self.rng.shuffle(resto)
        return o + resto


def vida(agente, rng, omision=0.0):
    """Devuelve la lista de ensayos: (k, d, H, r, errores_PI, esperados_PI, errores)."""
    filas, prev = [], []
    for k, d, pos in programa(rng):
        agente.muestra(pos, k, d)
        orden = agente.orden(k, d)
        restantes, H, r, o_pi, e_pi, err = set(range(N)), 0, 0, 0, 0.0, 0
        for p in orden[:k]:
            if rng.random() < omision:
                break
            r += 1
            if p in pos:
                H += 1
            else:
                err += 1
                malas = [x for x in restantes if x not in pos]
                previas = [x for x in malas if x in prev]
                e_pi += len(previas) / len(malas)
                o_pi += p in prev
            restantes.discard(p)
        filas.append((k, d, H, r, o_pi, e_pi, err))
        prev = pos
    return filas


def esperado_h(m, r, k):
    return min(m, r) + max(r - m, 0) * (k - m) / (N - m) if m < N else min(m, r)


def k_estimado(filas, k):
    """Posiciones recordadas de la carga k: el m (en [0, k]) cuyo H esperado, con lo recordado primero y el resto al
    azar entre lo que queda, iguala la suma de aciertos."""
    xs = [(f[2], f[3]) for f in filas if f[0] == k]
    h = sum(x[0] for x in xs)
    if not xs:
        return None
    lo, hi = -float(k), float(k)        # sin recortar en 0: sin sesgo para el que no recuerda
    if sum(esperado_h(lo, r, k) for _, r in xs) >= h:
        return lo
    if sum(esperado_h(hi, r, k) for _, r in xs) <= h:
        return float(k)
    for _ in range(40):
        mid = (lo + hi) / 2
        if sum(esperado_h(mid, r, k) for _, r in xs) < h:
            lo = mid
        else:
            hi = mid
    return (lo + hi) / 2


def medidas(filas):
    kk = {k: k_estimado(filas, k) for k in CARGAS}
    k_med = sum(kk.values()) / len(kk)
    acc = {k: kk[k] / k for k in kk}
    a1 = {d: sum(f[2] for f in filas if f[0] == 1 and f[1] == d) / REPS for d in (0, 4, 24)}
    k1 = {d: (a1[d] - 1 / N) / (1 - 1 / N) for d in a1}            # posiciones recordadas con carga 1
    acc_baja = (k1[4] + acc[CARGAS[0]]) / 2
    c_firma = acc_baja - acc[KMAX]
    errores = sum(f[6] for f in filas)
    pi = (sum(f[4] for f in filas) - sum(f[5] for f in filas)) / errores if errores else 0.0
    return {"k_med": k_med, "k1_d0": k1[0], "demora": k1[0] - k1[24], "carga": c_firma, "pi": pi,
            "r_medio": sum(f[3] for f in filas) / len(filas)}


AGENTES = {
    "sin_memoria": lambda r: SinMemoria(r),
    "busqueda": lambda r: Busqueda(r),
    "busqueda_rotatoria": lambda r: BusquedaRotatoria(r),
    "un_lugar": lambda r: UnLugar(r),
    "interferencia": lambda r: Interferencia(r),
    "perfecta": lambda r: Perfecta(r),
    "perfecta_lapsos": lambda r: Perfecta(r, 0.1),
    "capacidad_2": lambda r: Capacidad(r, 2),
    "capacidad_4": lambda r: Capacidad(r, 4),
}


def lote(nombre, vidas, semilla, omision=0.0):
    out = []
    for i in range(vidas):
        rng_prog = random.Random(semilla * 100000 + i)          # mismo programa para todos los agentes (pareado)
        rng_ag = random.Random(semilla * 100000 + i + 7919 * (list(AGENTES).index(nombre) + 1))
        ag = AGENTES[nombre](rng_ag)
        # el programa usa su propio rng: lo pasamos a vida, y el agente tiene el suyo
        out.append(medidas(vida(ag, rng_prog, omision)))
    return out


def veredicto(c, margen_ok=True):
    if c["p"] < ALFA and c["media"] > 0:
        return "aparece"
    if c["dentro_margen"] or (c["p"] < ALFA and c["media"] < 0):
        return "no"
    return "sinpot"


if __name__ == "__main__":
    R = int(sys.argv[1]) if len(sys.argv) > 1 else 50
    V = int(sys.argv[2]) if len(sys.argv) > 2 else 60
    OM = float(sys.argv[3]) if len(sys.argv) > 3 else 0.0
    U = float(os.environ.get("RD_U", 1.0))
    res = {a: {"b_pasa": 0, "carga": {}, "pi": {}, "a": {}, "kmed": [], "b_media": [], "carga_media": [], "pi_media": []}
           for a in AGENTES}
    for rep in range(R):
        base = lote("sin_memoria", V, 1000 + rep, OM)        # el «main» pareado: sin memoria
        for a in AGENTES:
            m = lote(a, V, 1000 + rep, OM) if a != "sin_memoria" else lote("sin_memoria", V, 50000 + rep, OM)
            # (b): K_med(agente) − K_med(base), pareado; pasa si el límite inferior del IC 95 % > U
            db = [x["k_med"] - y["k_med"] for x, y in zip(m, base)]
            cb = comparar_medias(db, ALFA, 0.25)
            cu = comparar_medias([x - U for x in db], ALFA, 0.25)     # (b): ΔK − U > 0, Wilcoxon, alfa 0,01
            res[a]["b_pasa"] += cu["p"] < ALFA and cu["media"] > 0
            res[a]["b_media"].append(cb["media"])
            # (c): firma de carga, una muestra (margen 0,10)
            cc = comparar_medias([x["carga"] for x in m], ALFA, 0.10)
            v = veredicto(cc); res[a]["carga"][v] = res[a]["carga"].get(v, 0) + 1; res[a]["carga_media"].append(cc["media"])
            # PI: (O − E)/errores por vida (margen 0,10)
            cp = comparar_medias([x["pi"] for x in m], ALFA, 0.10)
            v = veredicto(cp); res[a]["pi"][v] = res[a]["pi"].get(v, 0) + 1; res[a]["pi_media"].append(cp["media"])
            # (a): K1 con demora 0, frente a la base pareada (margen 0,15)
            ca = comparar_medias([x["k1_d0"] - y["k1_d0"] for x, y in zip(m, base)], ALFA, 0.15)
            v = veredicto(ca); res[a]["a"][v] = res[a]["a"].get(v, 0) + 1
            res[a]["kmed"].append(sum(x["k_med"] for x in m) / V)
    print(f"cargas {CARGAS}; réplicas {R}, vidas {V}, omisión {OM}, N {N}, celdas {CELDAS}, reps {REPS}, umbral (b) {U}")
    for a, r in res.items():
        f = lambda xs: sum(xs) / len(xs)
        print(f"{a:20s} K_med {f(r['kmed']):.2f} | (b) ΔK {f(r['b_media']):+.2f} pasa {r['b_pasa']}/{R} | "
              f"(a) {r['a']} | carga {f(r['carga_media']):+.3f} {r['carga']} | PI {f(r['pi_media']):+.3f} {r['pi']}")
