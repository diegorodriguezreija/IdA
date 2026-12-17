"""Fase 2, paso 2 (encargo 27), iteración de diseño 2: la simulación de D5 rehecha, por latidos y en el espacio, con la
VISTA PARCIAL sacada de trazas reales del laboratorio y la DINÁMICA DE v de IdA. Sin IdA y sin mundos. Ninguna cifra de
aquí vuelve al diseño (respuesta del director a la parada del hito, punto 5).

El laboratorio (``herramientas/laboratorio_rd.py``, espec. de MiniGrid): sala de 16 casillas interiores a distancia < 4
del inicio (0, 0), con y ≤ 0 (norte negativo); las 9 W en el semidiamante POS[i] = (i − 4, −(4 − |i − 4|)); se come desde
una casilla vecina (distancia 1). Ventana de muestra y de respuesta 26·k + 8; intervalo 4; traslado pasivo de una casilla
por latido hasta el inicio; la muestra y la respuesta empiezan en el inicio mirando al norte, con las 9 posiciones a la
vista. Un latido = una acción (la traza: el decaimiento de la inhibición entre un error y la siguiente confirmación cuadra
con los latidos de la traza y τ = 100).

La vista: la de MiniGrid (9 × 9 por delante, sin oclusión) con la orientación del cuerpo. Con las trazas reales
(``en_vista`` de ``traza_vista.py``, semillas 31 y 32, 10 vidas cada una) explica las 23 120 vistas, cada una con una sola
orientación (``comprobar_vista``; se imprime si se dan las trazas). Las primitivas, como en la traza: COMER come lo que
tiene delante y, si no, gira 90° hacia ello; MOVER avanza si mira hacia la casilla y, si no, gira (el 97 % de las
transiciones de la traza siguen esta regla).

La dinámica de v (``ida/nucleo/memoria/proposiciones.py``): excitatoria += 0,15·(1 − exc) por cada comida con ración
(``confirmar``); sin ración, con algo aprendido, inhibición += 0,5 × (1,5 − 0,5) × neta (``sin_efecto_valioso``,
persistencia 0,5 del Equilibrado), y si no, exc = 0,7·exc − 0,05 (``refutar``); la inhibición decae ×exp(−Δt/100) con Δt
en latidos; neta = max(0, exc − inh). v = 0,6 si neta ≥ 0,5 y no está refutada (``Valoracion.cree``), si no 0. Previo 0,3.

La conducta de la iteración 1 (``Alimentarse.paso``, rama sin necesidades, y el gradiente de ``Valoracion._lugares``):
1. si hay W a la vista al alcance (distancia 1): COMER la de más nutritivo (se acepta siempre: hábito);
2. si no, ACERCARSE a la casilla vecina con más gradiente: max sobre lo deseable (nutritivo > 0,1) de nut·(1 − d(L,q)/16)
   con d(L,q) < d(aquí,q);
3. si el gradiente es 0 y hay W a la vista, el hábito: la vecina que más acerca a la W más cercana;
4. si no se ve nada, seguir en movimiento (una vecina al azar).
nutritivo de una W = v + (1 − v)·a si su entrada está en el almacén (a = (C − rango)/C), si no v.

La iteración 2 (propuesta del DISENO, «Iteración de diseño 2»):
- un solo criterio: se COME lo que está al alcance solo si su valor neto, nut·(1 − 1/16), no es menor que el mejor valor
  de los lugares vecinos (el gradiente); si el gradiente es 0, como antes (hábito);
- el lector: las entradas del almacén cuya pieza NO está a la vista entran en el gradiente con su posición recordada;
- reglas de borrado por ausencia (``BORRADO``): ``literal`` (la del director: la posición está en la vista y no hay W),
  ``destino`` (llegar y no encontrar: es el destino del gradiente, está al alcance y en la vista, y no hay W),
  ``nulo`` (solo el efecto nulo, cambio a) de la iteración 1), ``reaf`` (la literal, pero solo para las entradas cuya pieza
  se ha vuelto a ver desde su último efecto: la desaparición de lo que uno mismo acaba de comer es reaferente, von Holst y
  Mittelstaedt, 1950; el lector solo lee esas mismas entradas), ``ninguno`` (sin lector: solo el criterio único).

Contrafactuales (descomposición del hueco entre +2,68 predicho y +1,01 medido): ``vista_total`` (las 9 a la vista
siempre), ``v_fija`` (v = 0,6 siempre), ``sin_distancia`` (se elige por el valor: el gradiente sin el factor de la
distancia, y COMER al alcance solo si es lo de más valor a la vista).

Decisión del director (17/12/2026): sin lector. ``iter2-reafsin``: la comparación y el borrado reaferente, sin lector;
``+base_comp``: la base es C = 0 con la comparación encendida (la ablación (e)), no la conducta de la iteración 1.

Uso: python sim_mt2.py lab <replicas> <vidas> <escenario> [traza.json.gz ...]
     python sim_mt2.py camara <replicas> <vidas> <v_fija:0|1>
Escenarios (lab): iter1, iter1+vista_total, iter1+v_fija, iter1+sin_distancia, iter1+vista_total+v_fija+sin_distancia,
iter2-ninguno, iter2-literal, iter2-destino, iter2-nulo (y combinaciones con +v_fija, +vista_total).
Variables: IDA_HERRAMIENTAS (carpeta herramientas/), RD_SIM (carpeta de sim_rd2.py).
"""
import collections
import gzip
import json
import math
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
os.environ.setdefault("IDA_HERRAMIENTAS", os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.environ.get("RD_SIM", os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso0b", "simulaciones")))
import sim_rd2 as s  # noqa: E402

N = 9
V = 0.6
ALCANCE = 16.0
DESEABLE = 0.1
TAU = 100.0
C_DEF = 4
# Tras el hito de la iteración 2 (17/12/2026): con RD_SINERGIA=1, COMER gira y come en el mismo latido, sin volver a
# decidir (lo que hace IdA: los 1069 COMER de la respuesta de las trazas comen en su latido, 358 de ellos con la W de lado).
SINERGIA = os.environ.get("RD_SINERGIA", "0") == "1"
# H.13: con RD_MARCA_TRAS=1, la marca reaferente y su borrado con un latido de retraso, como en IdA.
MARCA_TRAS = os.environ.get("RD_MARCA_TRAS", "0") == "1"
POS = [(i - 4, -(4 - abs(i - 4))) for i in range(N)]
CELDAS = {(x, y) for y in range(-3, 1) for x in range(-3, 4) if abs(x) + abs(y) <= 3}
DIRS = [(0, -1), (1, 0), (0, 1), (-1, 0)]
INICIO, NORTE = (0, 0), (0, -1)
VENTANA = (26, 8)
INTERVALO = 4
PREVIOS = 8


def dist(a, b): return abs(a[0] - b[0]) + abs(a[1] - b[1])


def vecinas(c): return [(c[0] + dx, c[1] + dy) for dx, dy in DIRS if (c[0] + dx, c[1] + dy) in CELDAS]


def giros(f, g):
    if f == g:
        return 0
    return 2 if (f[0] == -g[0] and f[1] == -g[1]) else 1


def celda(u):
    _, x, y = u.rsplit("_", 2)
    return int(x), int(y)


# ------------------------------------------------------------------------------------------------ la vista
def en_vista(c, mira):
    """La vista de MiniGrid (``agent_view_size`` = 9): 8 casillas hacia delante y 4 a cada lado, sin oclusión. Explica las
    23 120 vistas de las trazas (``traza_vista.py``, semillas 31 y 32, 10 vidas cada una) con una sola orientación cada
    una (``comprobar_vista``)."""
    out = set()
    for i, p in enumerate(POS):
        dx, dy = p[0] - c[0], p[1] - c[1]
        fw, lat = dx * mira[0] + dy * mira[1], dx * (-mira[1]) + dy * mira[0]
        if 0 <= fw <= 8 and -4 <= lat <= 4:
            out.add(i)
    return frozenset(out)


def comprobar_vista(rutas):
    tot = ok = amb = 0
    for ruta in rutas:
        d = json.load(gzip.open(ruta, "rt", encoding="utf-8"))
        for v in d["vidas"]:
            for lat in v["latidos"]:
                if not lat["ubicacion"] or lat["en_vista"] is None:
                    continue
                c, ev = celda(lat["ubicacion"]), frozenset(lat["en_vista"])
                m = [f for f in DIRS if en_vista(c, f) == ev]
                tot += 1; ok += bool(m); amb += len(m) > 1
    return tot, ok, amb


# ------------------------------------------------------------------------------------------------ el organismo simulado
class Organismo:
    def __init__(self, rng, c, esc):
        self.rng, self.c = rng, c
        self.vista_total = "vista_total" in esc
        self.v_fija = "v_fija" in esc
        self.sin_dist = "sin_distancia" in esc
        self.iter2 = esc.startswith("iter2")
        self.borrado = esc.split("+")[0].split("-")[1] if self.iter2 else "nulo"
        self.lector = self.iter2 and self.borrado != "ninguno" and not self.borrado.endswith("sin")
        self.borrado = self.borrado.removesuffix("sin")   # «reafsin»: el borrado reaferente sin el lector (decisión 2)
        self.exc, self.inh, self.t_inh, self.conf_n, self.t = 0.3, 0.0, 0, 0, 0
        self.alm = collections.OrderedDict()     # pos -> True, el más reciente al final
        self.aqui, self.mira = INICIO, NORTE
        self._antes = (frozenset(), frozenset())
        self._reg_prev, self._reg_now = [], []

    # -- la creencia (proposiciones.py)
    def neta(self):
        inh = self.inh * math.exp(-(self.t - self.t_inh) / TAU) if self.inh else 0.0
        return max(0.0, self.exc - inh)

    def v(self):
        if self.v_fija:
            return V
        n = self.neta()
        return V if n >= 0.5 else 0.0

    def _decaer(self):
        if self.inh:
            self.inh *= math.exp(-(self.t - self.t_inh) / TAU)
        self.t_inh = self.t

    def confirmar(self):
        self._decaer(); self.exc += 0.15 * (1 - self.exc); self.conf_n += 1

    def sin_efecto(self):
        if self.conf_n == 0:
            self.exc = max(0.0, self.exc * 0.7 - 0.05); return
        self._decaer(); self.inh += 0.5 * 1.0 * self.neta()

    # -- la memoria de trabajo
    def registrar(self, p):
        if self.c <= 0:
            return
        if MARCA_TRAS and self.borrado == "reaf":
            self._reg_now.append(p)     # como en IdA: el dueño registra en el latido siguiente, tras marcar
            return
        self._registrar(p)

    def _registrar(self, p):
        self.alm.pop(p, None); self.alm[p] = False      # False: su pieza no se ha vuelto a ver desde el efecto (reafer.)
        while len(self.alm) > self.c:
            self.alm.popitem(last=False)

    def borrar(self, p): self.alm.pop(p, None)

    def a(self, p):
        if p not in self.alm:
            return None
        rango = len(self.alm) - 1 - list(self.alm).index(p)
        return (self.c - rango) / self.c

    def nut(self, p, v):
        a = self.a(p)
        return v if a is None else v + (1 - v) * a

    def ver(self, inicio=False):
        return frozenset(range(N)) if (self.vista_total or inicio) else en_vista(self.aqui, self.mira)

    # -- un latido: decide y actúa (una primitiva: avanzar, girar o comer lo de delante). Devuelve la posición comida o None
    def latido(self, presentes, inicio=False):
        vista = self.ver(inicio)
        v = self.v()
        vis = [i for i in sorted(presentes) if i in vista]
        if self.lector and self.borrado == "literal":
            for p in list(self.alm):
                if p in vista and p not in presentes:
                    self.borrar(p)
        if self.borrado == "reaf":
            # RD_MARCA_TRAS=1, el orden del código para el gradiente (rama sin necesidades): Valoracion es preatentiva y
            # la preatención corre ANTES de «aprender» (latido.py, pasos 3b y 4), así que en t+2 lee lo que dejó el
            # aprender de t+1: marcas con la percepción de t+1 y la comida de t registrada tras marcar. Por defecto (0),
            # sin ese retraso: lo que leería un lector en la cognición, después de «aprender» (la rama por necesidad)
            vv, pp = (self._antes if MARCA_TRAS else (vista, presentes))
            for p in list(self.alm):
                if p in vv and p in pp:
                    self.alm[p] = True                    # vuelta a ver: lo que se espere de ella ya es exafer.
                elif p in vv and self.alm[p]:
                    self.borrar(p)                        # se esperaba y no está: la regla literal, sin lo reaferente
            self._antes = (vista, frozenset(presentes))
            if MARCA_TRAS:
                for p in self._reg_prev:
                    self._registrar(p)
                self._reg_prev, self._reg_now = self._reg_now, []
        alcance = [i for i in vis if dist(self.aqui, POS[i]) == 1]
        deseables = [(i, POS[i], self.nut(i, v)) for i in vis]
        if self.lector:
            deseables += [(p, POS[p], self.nut(p, v)) for p in self.alm if p not in vis
                          and (self.borrado != "reaf" or self.alm[p])]
        deseables = [x for x in deseables if x[2] > DESEABLE]
        mejor_l, lug, dest = 0.0, [], None
        for L in vecinas(self.aqui):
            val, q = 0.0, None
            for i, pq, nv in deseables:
                dl, da = dist(L, pq), dist(self.aqui, pq)
                if dl < da:
                    x = nv if self.sin_dist else nv * (1 - dl / ALCANCE)
                    if x > val:
                        val, q = x, i
            if val > mejor_l + 1e-12:
                mejor_l, lug, dest = val, [L], q
            elif val > 0 and abs(val - mejor_l) <= 1e-12:
                lug.append(L)
        if self.lector and self.borrado == "destino":
            for p in list(self.alm):
                if p not in presentes and p in vista and dist(self.aqui, POS[p]) == 1 and p not in vis:
                    # llegar y no encontrar: al alcance de lo que se buscaba, y vacío
                    if getattr(self, "_destino", None) == p:
                        self.borrar(p)
            self._destino = dest
        if alcance:
            nv = {i: self.nut(i, v) for i in alcance}
            mx = max(nv.values())
            r = self.rng.choice([i for i in alcance if nv[i] == mx])
            comer = True
            if self.sin_dist:
                comer = mx >= max([x[2] for x in deseables if x[0] in vis] + [0.0])
            elif self.iter2 and mejor_l > 0:
                comer = mx * (1 - 1 / ALCANCE) >= mejor_l - 1e-12
            if comer:
                return self.comer(r)
        if lug:
            return self.mover(self.rng.choice(lug))
        if vis:
            cerca = min(dist(self.aqui, POS[i]) for i in vis)
            objetivo = [POS[i] for i in vis if dist(self.aqui, POS[i]) == cerca]
            opciones = [L for L in vecinas(self.aqui) if any(dist(L, q) < dist(self.aqui, q) for q in objetivo)]
            if opciones:
                return self.mover(self.rng.choice(opciones))
        # seguir en movimiento: adelante si se puede, si no girar
        delante = (self.aqui[0] + self.mira[0], self.aqui[1] + self.mira[1])
        if delante in CELDAS and self.rng.random() < 0.7:
            return self.mover(delante)
        return self.girar(self.rng.choice([d for d in DIRS if giros(self.mira, d) == 1]))

    def girar(self, d):
        """Un giro de 90° hacia ``d`` (de espaldas, a un lado al azar)."""
        if giros(self.mira, d) == 2:
            d = self.rng.choice([x for x in DIRS if giros(self.mira, x) == 1])
        self.mira = d
        return None

    def mover(self, L):
        d = (L[0] - self.aqui[0], L[1] - self.aqui[1])
        if d != self.mira:
            return self.girar(d)
        self.aqui = L
        return None

    def comer(self, r):
        d = (POS[r][0] - self.aqui[0], POS[r][1] - self.aqui[1])
        if d != self.mira:
            if SINERGIA:            # tras el hito de la iteración 2: IdA gira y come en el mismo latido (la sinergia)
                self.mira = d
                return r
            return self.girar(d)
        return r


# ------------------------------------------------------------------------------------------------ una vida en el laboratorio
def ventana(k): return VENTANA[0] * k + VENTANA[1]


def vida_lab(org, rng_prog):
    filas, prev = [], []
    lab = dict(s.MUNDOS["lab"])
    for k, dd, pos, previo in s.programa(rng_prog, lab):
        # intervalo: deambula sin W
        for _ in range(INTERVALO):
            org.latido(set()); org.t += 1
        trasladar(org)
        org.aqui, org.mira = INICIO, NORTE
        fila = {"k": k, "d": dd, "previo": previo, "v_muestra": org.neta()}
        presentes, comidas, t0, primero = set(pos), {}, org.t, True
        while len(comidas) < k and org.t - t0 < ventana(k):
            r = org.latido(presentes, inicio=primero); primero = False
            if r is not None:
                presentes.discard(r); org.confirmar(); org.registrar(r); comidas[r] = org.t
            org.t += 1
        fila["anulado"] = len(comidas) < k
        fila["dur_muestra"] = org.t - t0
        if previo or fila["anulado"]:
            filas.append(fila); prev = list(comidas); continue
        for _ in range(dd):
            org.latido(set()); org.t += 1
        trasladar(org)
        org.aqui, org.mira = INICIO, NORTE
        fila["v"] = org.v()
        fila["neta"] = org.neta()
        presentes, t0, primero = set(range(N)), org.t, True
        H = m = err = o_pi = 0; e_pi = 0.0; R = None; elegidas = []; t_primera = None
        while m < k and org.t - t0 < ventana(k):
            r = org.latido(presentes, inicio=primero); primero = False
            if r is not None:
                presentes.discard(r); m += 1; elegidas.append(r)
                if t_primera is None:
                    t_primera = org.t
                if r in pos:
                    H += 1; org.confirmar(); org.registrar(r)
                else:
                    malas = [x for x in presentes | {r} if x not in pos]
                    e_pi += len([x for x in malas if x in prev]) / len(malas); o_pi += r in prev; err += 1
                    if R is None:
                        R = H
                    org.sin_efecto(); org.borrar(r)
            org.t += 1
        if m == 0:
            fila.update(m=0); filas.append(fila); prev = list(pos); continue
        if R is None:
            R = H
        orden_rec = sorted(pos, key=lambda p: comidas[p])
        fila.update(m=m, H=H, R=R, err=err, o_pi=o_pi, e_pi=e_pi, K=s.k_de(H, m, k), KR=s.kr_de(R, k),
                    por_orden=[p in elegidas for p in orden_rec], dem_ef=sum(t_primera - comidas[p] for p in pos) / k)
        filas.append(fila); prev = list(pos)
    return filas


def trasladar(org):
    """Traslado pasivo de una casilla por latido hasta el inicio (lo ve todo el camino; no decide)."""
    while org.aqui != INICIO:
        x, y = org.aqui
        paso = (x - (x > 0) + (x < 0), y) if x != 0 else (x, y + 1)
        org.aqui = paso
        ver = org.ver()
        if (org.lector and org.borrado == "literal") or org.borrado == "reaf":
            for p in list(org.alm):
                if p in ver and (org.borrado == "literal" or org.alm[p]):
                    org.borrar(p)
        org.t += 1


# ------------------------------------------------------------------------------------------------ la cámara
class Camara(s.SinMemoria):
    """La cámara sin espacio: ``mejor`` por nutritivo sobre las W al alcance, con la dinámica de v (o v fija)."""

    def __init__(self, rng, c, v_fija):
        super().__init__(rng); self.o = Organismo(rng, c, "iter1" + ("+v_fija" if v_fija else ""))

    def comer(self, p, t):
        self.o.t = int(t); self.o.confirmar(); self.o.registrar(p)

    def recogida(self, pos): return list(pos)

    def orden(self, t):
        self.o.t = int(t); v = self.o.v()
        return sorted(range(N), key=lambda p: (-self.o.nut(p, v), p))

    def error(self): self.o.sin_efecto()

    def nulo(self, p): self.o.borrar(p)


# ------------------------------------------------------------------------------------------------ el lote
def lote(nm, R_, VID, esc, rutas):
    U = 1.25
    f = lambda xs: sum(xs) / len(xs) if xs else float("nan")
    tot = collections.defaultdict(list)
    cuentas = {"b": 0, "c": {}, "pi": {}}
    celdas = s.celdas(s.MUNDOS[nm])
    for rep in range(R_):
        sem = 3000 + rep
        rama, base, fr, fb = [], [], [], []
        for i in range(VID):
            sa = sem * 100000 + i + 7919
            if nm == "lab":
                a = vida_lab(Organismo(random.Random(sa), C_DEF, esc), random.Random(sem * 100000 + i))
                # la base: C = 0 con la conducta de la iteración 1 (``main``); con «+base_comp», C = 0 con la comparación
                # encendida (la ablación (e) de la iteración 2: memoria apagada y comparación encendida)
                esc_b = esc if "base_comp" in esc else (esc.replace("iter2", "iter1").split("+")[0].split("-")[0]
                                                         + "".join("+" + x for x in esc.split("+")[1:]))
                b = vida_lab(Organismo(random.Random(sa), 0, esc_b), random.Random(sem * 100000 + i))
            else:
                import sim_mt  # noqa: E402  (la vida de la cámara de la iteración 1)
                vf = esc == "1"
                a = sim_mt.vida(Camara(random.Random(sa), C_DEF, vf), random.Random(sem * 100000 + i), s.MUNDOS[nm])
                b = sim_mt.vida(Camara(random.Random(sa), 0, vf), random.Random(sem * 100000 + i), s.MUNDOS[nm])
            fr.append(a); fb.append(b)
            rama.append(s.medidas(a, s.MUNDOS[nm])); base.append(s.medidas(b, s.MUNDOS[nm]))
        pares = [(x["KR_med"], y["KR_med"]) for x, y in zip(rama, base) if x["KR_med"] is not None and y["KR_med"] is not None]
        db = [x - y for x, y in pares]
        cu = s.cm([x - U for x in db], 0.25)
        cuentas["b"] += cu["p"] < s.ALFA and cu["media"] > 0
        tot["bm"].append(f(db)); tot["kmed"].append(f([x for x, _ in pares])); tot["kmed0"].append(f([y for _, y in pares]))
        c1 = s.cm([x["KR_cc"] for x in rama if x["KR_cc"] is not None], 0.10)
        c2 = s.cm([x["KR_cd"] for x in rama if x["KR_cd"] is not None], 0.10)
        v1, v2 = s.ver(c1), s.ver(c2)
        s.cuenta(cuentas["c"], "ap" if v1 == v2 == "ap" else ("no" if "no" in (v1, v2) else "sp"))
        tot["cc"].append(c1["media"]); tot["cd"].append(c2["media"])
        cp = s.cm([x["pi"] for x in rama if x["pi"] is not None], 0.10); s.cuenta(cuentas["pi"], s.ver(cp))
        tot["pim"].append(cp["media"])
        tot["anul"].append(f([s.tasa(rama, "anul", c) for c in celdas]))
        tot["anul0"].append(f([s.tasa(base, "anul", c) for c in celdas]))
        tot["dA"].append(max(abs(s.tasa(rama, "anul", c) - s.tasa(base, "anul", c)) for c in celdas))
        tot["dO"].append(max(abs(s.tasa(rama, "omis", c) - s.tasa(base, "omis", c)) for c in celdas))
        for clave, filas in (("cel", fr), ("cel0", fb)):
            for c in celdas:
                xs = [x["KR"] for fl in filas for x in fl if not x["previo"] and not x["anulado"] and x.get("m", 0) >= 1
                      and (x["k"], x["d"]) == c]
                tot[clave + str(c)].append(f(xs))
        for clave, filas in (("vb", fr), ("vb0", fb)):
            xs = [x["v"] for fl in filas for x in fl if "v" in x]
            if xs:
                tot[clave].append(sum(1 for x in xs if x == 0.0) / len(xs))
        xs = [x["dem_ef"] for fl in fr for x in fl if x.get("dem_ef") is not None]
        tot["dem"].append(f(xs))
    q99 = lambda xs: sorted(xs)[min(len(xs) - 1, int(math.ceil(0.99 * len(xs))) - 1)]
    print(f"{nm}; escenario {esc}; réplicas {R_}; vidas {VID}; C {C_DEF}; V {V}; alcance {ALCANCE}; U {U}")
    print(f"K_R,med rama {f(tot['kmed']):.3f} | base C=0 {f(tot['kmed0']):.3f} | (b) ΔK_R {f(tot['bm']):+.3f} "
          f"pasa {cuentas['b']}/{R_}")
    print("K_R por celda, rama: " + " · ".join(f"{c}: {f(tot['cel' + str(c)]):.2f}" for c in celdas))
    print("K_R por celda, base: " + " · ".join(f"{c}: {f(tot['cel0' + str(c)]):.2f}" for c in celdas))
    print(f"(c) {cuentas['c']} | C_carga {f(tot['cc']):+.3f} | C_demora {f(tot['cd']):+.3f} | PI {f(tot['pim']):+.3f} {cuentas['pi']}")
    print(f"anulados rama {f(tot['anul']):.3f} / base {f(tot['anul0']):.3f} | p99 máx Δ por celda: anulados {q99(tot['dA']):.3f}, "
          f"omisiones {q99(tot['dO']):.3f}")
    if tot["vb"]:
        print(f"respuestas con v = 0 al abrir: rama {f(tot['vb']):.3f} / base {f(tot['vb0']):.3f}")


if __name__ == "__main__":
    nm, R_, VID, esc = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    rutas = sys.argv[5:]
    if rutas:
        print("vista geométrica frente a las trazas (latidos, explicados, ambiguos):", comprobar_vista(rutas))
    if nm == "camara":
        sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "c"))
    lote(nm, R_, VID, esc, rutas)
