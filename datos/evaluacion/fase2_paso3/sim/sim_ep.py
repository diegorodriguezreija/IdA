"""Fase 2, pasos 3 y 4 (encargo 30): simulación a nivel de latido del laboratorio, SIN IdA y sin mundos, con el código real
de la memoria de trabajo (``ida.nucleo.memoria.activo.Activo``: capacidad 4, desplazamiento, marca, decaimiento) y de la
creencia (``Proposicion``: R2 y R10). Geometría, vista y medidas: ``fase2_paso2/iter2/sim_mt2.py`` y ``sim_rd2.py``.

Lo que corrige de ``iter3/sim_mt3.py`` (B.6):
1. El almacén se lee al decidir, después de ``aprender`` (DISENO del paso 2, H.14.4): la comida del latido t está
   registrada al decidir en t+1. ``sim_mt3`` la registraba dos latidos después y, además, no avanzaba ese registro en el
   traslado: con demora 0 la respuesta se abría sin la entrada.
2. La creencia es la ``Proposicion`` real. ``sim_mt2`` no tenía el ahorro de R10 y la dejaba por debajo de 0,5 en el 18 %
   de las respuestas de la rama.
3. Con v = 0 (el hábito), lo que está al alcance también se elige con el orden (``alimentarse.py``, COMER: ``orden_cosa``).
4. FIJ=1: el defecto del aparato del 0b. La última elección, si es un error, cierra la respuesta, y la fijación de la
   alimentación del ensayo siguiente cae en ese mismo paso (``ida/mundos/respuesta_demorada.py``: solo espera si hubo
   comida). Si la sube 0,08 o más, IdA percibe un efecto valioso (``fijacion_como_comida.py``, datos del hito). Con el
   aparato ``hito`` va encendido; con ``ep``, apagado (el aparato propuesto espera también tras un error).

Aparatos: ``hito`` (las celdas del paso 2; validación) y ``ep`` (el propuesto: sucesos interpuestos).
Uso: python sim_ep.py <hito|ep> <réplicas> <vidas> <agente[,agente...]> [clave=valor ...]
Claves: L (latidos de la demora larga, 400), EV (sucesos interpuestos, 5), P_MISS (0), U (1.25).
"""
import collections
import math
import os
import random
import statistics as st
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "iter2"))
import sim_mt2 as g  # noqa: E402  (geometría y vista)
from ida.nucleo.memoria.activo import Activo  # noqa: E402
from ida.nucleo.memoria.proposiciones import Proposicion  # noqa: E402
from ida.nucleo.vocabulario import EstadoSaber, Relacion  # noqa: E402

s, dist, POS, N = g.s, g.dist, g.POS, g.N
NUT = Relacion.NUTRITIVO
W, X = "caja", "bola"                        # W: el operando de la prueba; X: la clase de los sucesos interpuestos
PAR = {"L": 400, "EV": 5, "U": 1.25, "P_MISS": 0.0, "FIJ": None, "NU": 0}
CADUCA = 150                                 # latidos: el horizonte de ``_olvidar_hipotesis`` y TAU_OLVIDO


class Inmortal(Activo):
    """Lo activo sin decaimiento (memoria de trabajo de τ muy largo)."""
    def _a(self, rango, latido, ahora):
        return (self.capacidad - rango) / self.capacidad


class Episodios:
    """El almacén propuesto (D1): id -> [latido, vista de nuevo, repasos]. Con ``caduca``, dura 150·(1 + repasos)."""
    def __init__(self, recencia="razon", con_que=True, caduca=False, elige="valioso", consolida=False, codifica=1.0, rng=None, p_calma=0.5,
                 nulos=False):
        self.nulos = nulos                   # el almacén guarda también los sucesos sin valor (director, 19/12/2026)
        self.d = {}
        self.recencia, self.con_que, self.caduca, self.consolida = recencia, con_que, caduca, consolida
        self.elige, self.d_nulos, self.nuevos, self.elegidos = elige, {}, [], set()
        self.p_calma, self.codifica, self.rng = p_calma, codifica, rng

    def clave(self, clase, p): return (clase if self.con_que else "", p)
    def registrar(self, clase, p, t):
        if self.codifica >= 1.0 or self.rng.random() < self.codifica:
            self.d[self.clave(clase, p)] = [t, False, 0, True]
            self.nuevo(self.clave(clase, p), True)

    def nuevo(self, k, valioso):
        """Un suceso nuevo sustituye al anterior de la misma pieza; aún no se ha decidido si se consolida."""
        if valioso:
            self.d_nulos.pop(k, None)
        self.elegidos.discard(k)
        self.nuevos = [(q, v) for q, v in self.nuevos if q != k] + [(k, valioso)]

    def borrar(self, clase, p, t):           # efecto nulo: el episodio valioso se va y queda uno no valioso (no atrae)
        if self.nulos:                       # el más reciente de la pieza: no promueve, pero compite y caduca como los demás
            if self.codifica >= 1.0 or self.rng.random() < self.codifica:
                self.d[self.clave(clase, p)] = [t, False, 0, False]
            return
        self.d.pop(self.clave(clase, p), None)
        self.d_nulos[self.clave(clase, p)] = True
        self.nuevo(self.clave(clase, p), False)

    def tiempo(self, t, rng, sin_w):
        if self.consolida and sin_w and rng.random() < self.p_calma:     # repaso en calma: uno por latido, el que antes caduca
            if self.nuevos:                  # lo que se consolida de los sucesos nuevos: los n valiosos o n al azar de todos
                val = [k for k, v in self.nuevos if v]
                self.elegidos |= set(val if self.elige == "valioso" else rng.sample([k for k, _ in self.nuevos], len(val)))
                self.nuevos = []
            # repasar lo no valioso no cambia nada que se lea: solo cuentan los elegidos que son valiosos
            rep = [e for k, e in self.d.items() if k in self.elegidos]
            if rep:
                min(rep, key=lambda e: e[0] + CADUCA * (1 + e[2]))[2] += 1
        if self.caduca:
            for k in [k for k, e in self.d.items() if t - e[0] > CADUCA * (1 + e[2])]:
                del self.d[k]


class Organismo:
    def __init__(self, rng, activo=None, ep=None, un_lugar=False, azar_puro=False, resta=0):
        self.rng, self.act, self.ep, self.un_lugar = rng, activo, ep, un_lugar
        self.azar_puro, self.resta = azar_puro, resta
        self.t = 0
        self.aqui, self.mira = g.INICIO, g.NORTE
        self.cre = {c: Proposicion(c, NUT) for c in (W, X)}
        self.pend = []                      # efectos por juzgar: (clase, posición, valioso)
        self.donde = None
        self.xs = set()                     # posiciones de los sucesos del ensayo (para los agentes tramposos)

    def v(self, c):
        if c not in self.cre:
            return 0.0
        p = self.cre[c]
        return g.V if p.confianza_en(self.t) >= 0.5 and p.estado(self.t) != EstadoSaber.REFUTADA else 0.0

    # -- aprender (antes de decidir): marca y borrado reaferente con lo que se ve ahora; después, el efecto anterior
    def aprender(self, clase, presentes, vista):
        if self.act is not None:
            vistos = {f"{clase}_{i}" for i in presentes if i in vista}
            for i in presentes:
                if i in vista:
                    self.act.ver(f"{clase}_{i}", POS[i])
            for id in self.act.ausentes({POS[i] for i in vista}, vistos):
                self.act.borrar(id)
        if self.ep is not None:
            for (c, i), e in self.ep.d.items():
                if i in vista:              # vista de nuevo (marca) o vacía (deja de atraer; el episodio se queda)
                    e[1] = i in presentes and (c == clase or not self.ep.con_que)
        for c, i, ok in self.pend:
            if ok:
                self.cre[c].efecto_valioso(self.t)
                if self.act is not None:
                    self.act.registrar(f"{c}_{i}", c, NUT, self.t)
                if self.ep is not None:
                    self.ep.registrar(c, i, self.t)
                if c == W:
                    self.donde = i
            else:
                self.cre[c].sin_efecto_valioso(self.t)
                if self.act is not None:
                    self.act.borrar(f"{c}_{i}")
                if self.ep is not None:
                    self.ep.borrar(c, i, self.t)
                if self.donde == i:
                    self.donde = None
        self.pend = []

    def activaciones(self, clase, vis):
        """{posición: a} de las fuentes en competición (las W a la vista y lo recordado fuera de la vista y marcado)."""
        a = collections.defaultdict(float)
        fuera = set()
        if self.act is not None:
            for i in vis:
                x = self.act.activacion(f"{clase}_{i}", clase, NUT, self.t)
                if x:
                    a[i] = x
            for id, (c, x, _) in self.act.recordadas(NUT, {f"{clase}_{i}" for i in vis}, self.t).items():
                i = int(id.rsplit("_", 1)[1])
                if c == clase and self.v(c) > g.DESEABLE:
                    a[i] = max(a[i], x); fuera.add(i)
        if self.ep is not None:
            ed, sin_valor = {}, set()
            for (c, i), e in self.ep.d.items():
                if c not in (clase, ""):
                    continue
                if i in vis or (e[1] and self.v(clase) > g.DESEABLE):
                    ed[i] = max(1, self.t - e[0])
                    if i not in vis and e[3]:
                        fuera.add(i)
                    if not e[3]:
                        sin_valor.add(i)
            if ed:
                m = min(ed.values())
                # la competición en la recuperación: compiten todos los episodios de la clase (la clave), se vean o no
                todos = [max(1, self.t - e[0]) for (c, _), e in self.ep.d.items() if c in (clase, "")]
                if self.ep.recencia.endswith("_c"):       # solo lo que aún puede ser respuesta (las fuentes que compiten)
                    todos = list(ed.values())
                suma = sum(1 / y for y in todos)
                for i, x in ed.items():
                    if i in sin_valor:       # un suceso nulo compite (está en la suma) y no promueve su pieza
                        continue
                    if self.ep.recencia.startswith("cuota"):       # la misma fuerza (1/edad), repartida: fuerza / suma de fuerzas
                        b = (1 / x) / suma
                    elif self.ep.recencia.startswith("distinto"):  # distintividad temporal (SIMPLE con c = 1): 1 / suma de parecidos
                        b = 1 / sum(min(x, y) / max(x, y) for y in todos)
                    else:
                        b = {"razon": m / x, "exp": math.exp(-x / CADUCA), "sin": 1.0}[self.ep.recencia]
                    a[i] = max(a[i], b)
        if self.un_lugar and self.donde in vis:
            a[self.donde] = 1.0
        if self.resta:                      # tramposo: usa las posiciones de los sucesos (+1 las prefiere; −1 las evita)
            for i in vis:
                a[i] = 1.0 if (i in self.xs) == (self.resta > 0) else 0.0
        return a, fuera

    def ver(self, inicio=False): return frozenset(range(N)) if inicio else g.en_vista(self.aqui, self.mira)

    def latido(self, clase, presentes, inicio=False):
        vista = self.ver(inicio)
        self.aprender(clase, presentes, vista)
        if self.ep is not None:
            self.ep.tiempo(self.t, self.rng, not presentes)
        v = self.v(clase)
        vis = [i for i in sorted(presentes) if i in vista]
        if not vis:
            return self.vagar()
        a, fuera = self.activaciones(clase, vis)
        b = lambda i, u=v: u + (1 - u) * a[i] if a[i] > 0 else u
        alcance = [i for i in vis if dist(self.aqui, POS[i]) == 1]
        fuentes = (vis + sorted(fuera)) if v > g.DESEABLE else []
        ordena = len(fuentes) >= 2 and any(a[i] > 0 for i in fuentes)
        mejor, lug = 0.0, []
        for lugar in g.vecinas(self.aqui):
            o = 0.0
            for i in fuentes:
                dl = dist(lugar, POS[i])
                if dl < dist(self.aqui, POS[i]):
                    o = max(o, (b(i) if ordena else v) * (1 - dl / g.ALCANCE))
            if o > mejor + 1e-12:
                mejor, lug = o, [lugar]
            elif o > 0 and abs(o - mejor) <= 1e-12:
                lug.append(lugar)
        if alcance:
            mx = max(b(i) for i in alcance)
            r = self.rng.choice([i for i in alcance if b(i) >= mx - 1e-12])
            if not (lug and mejor > b(r) * (1 - 1 / g.ALCANCE) + 1e-12):
                d = (POS[r][0] - self.aqui[0], POS[r][1] - self.aqui[1])
                self.mira = d
                return r
        if lug:
            return self.mover(self.rng.choice(lug))
        cerca = min(dist(self.aqui, POS[i]) for i in vis)          # el hábito: hacia la más cercana
        q = POS[self.rng.choice([i for i in vis if dist(self.aqui, POS[i]) == cerca])]
        op = [c for c in g.vecinas(self.aqui) if dist(c, q) < dist(self.aqui, q)]
        return self.mover(self.rng.choice(op)) if op else self.vagar()

    def vagar(self):
        delante = (self.aqui[0] + self.mira[0], self.aqui[1] + self.mira[1])
        if delante in g.CELDAS and self.rng.random() < 0.7:
            self.aqui = delante
        else:
            self.mira = self.rng.choice([d for d in g.DIRS if g.giros(self.mira, d) == 1])
        return None

    def mover(self, c):
        d = (c[0] - self.aqui[0], c[1] - self.aqui[1])
        if d == self.mira:
            self.aqui = c
        elif g.giros(self.mira, d) == 2:
            self.mira = self.rng.choice([x for x in g.DIRS if g.giros(self.mira, x) == 1])
        else:
            self.mira = d
        return None

    def pasivo(self):
        """Un latido sin W y sin decidir (traslado)."""
        self.aprender("", (), self.ver())
        if self.ep is not None:
            self.ep.tiempo(self.t, self.rng, False)
        self.t += 1

    def al_inicio(self):
        while self.aqui != g.INICIO:
            x, y = self.aqui
            self.aqui = (x - (x > 0) + (x < 0), y) if x else (x, y + 1)
            self.pasivo()
        self.mira = g.NORTE

    def esperar(self, n):
        """n latidos sin W; tras 40 (marcas y efectos resueltos), el resto se salta en el tiempo, salvo el repaso."""
        for j in range(n):
            if j >= 40 and not (self.ep is not None and self.ep.consolida):
                self.t += n - j
                break
            self.latido("", set())
            self.t += 1
        if self.ep is not None:
            self.ep.tiempo(self.t, self.rng, False)


# ------------------------------------------------------------------------------------------------ programa y vida
def celdas(ap):
    """(carga, demora, sucesos). Demora en latidos desde la última recogida; con sucesos, como mínimo lo que duran."""
    if ap == "hito":
        return [(k, d, 0) for k, d in ((1, 0), (1, 4), (1, 48), (2, 4), (4, 4), (6, 4))]
    L, e = int(PAR["L"]), int(PAR["EV"])
    return [(2, 4, 0), (2, L, 0), (2, 4, e), (2, L, e), (4, 4, e), (4, L, e)]


class Mazo:
    def __init__(self, rng): self.rng, self.c = rng, []

    def dar(self, k):
        m = []
        while len(m) < k:
            if not [x for x in self.c if x not in m]:
                self.c = list(range(N)); self.rng.shuffle(self.c)
            x = next(x for x in self.c if x not in m)
            m.append(x); self.c.remove(x)
        return m


def programa(rng, ap):
    pre = [(1, 0, 0, W, Mazo(rng).dar(1), []) for _ in range(8)]
    if ap == "ep":
        pre += [(1, 0, 0, X, Mazo(rng).dar(1), []) for _ in range(8)]
        rng.shuffle(pre)
    mk, mx, pr = {}, Mazo(rng), []
    for _ in range(4):
        b = celdas(ap)[:]; rng.shuffle(b)
        for k, d, e in b:
            pr.append((k, d, e, W, mk.setdefault(k, Mazo(rng)).dar(k), [(p, j < e) for j, p in enumerate(mx.dar(e + int(PAR["NU"])))] if e else []))
            rng.shuffle(pr[-1][5])
    return pre, pr


def recoger(o, clase, pos, k, valioso=True):
    """Muestra forzada: True si se recogen las k en la ventana."""
    pres, com, t0, pri = set(pos), [], o.t, True
    while pres and o.t - t0 < g.ventana(k):
        r = o.latido(clase, pres, inicio=pri); pri = False
        if r is not None:
            pres.discard(r); o.pend.append((clase, r, valioso)); com.append((r, o.t))
        o.t += 1
    return com


def vida(o, rng, ap):
    filas, prev = [], []
    pre, pr = programa(rng, ap)
    for previo, (k, d, e, clase, pos, sucesos) in [(True, x) for x in pre] + [(False, x) for x in pr]:
        o.esperar(4); o.al_inicio(); o.xs = {p for p, ok in sucesos if ok}
        ini = o.t
        com = recoger(o, clase, pos, k)
        if previo:
            continue
        f = {"c": (k, d, e), "anulado": len(com) < k, "ini": ini}
        filas.append(f)
        if f["anulado"]:
            continue
        fin, hechos = o.t, 0
        for p, ok in sucesos:
            o.al_inicio()
            if rng.random() >= PAR["P_MISS"]:
                hechos += len(recoger(o, X, [p], 1, ok)) * ok
        f["sucesos"] = hechos
        f["anulado"] = bool(e) and hechos < min(e, 4)
        if f["anulado"]:
            continue
        o.esperar(max(4 if e else 0, d - (o.t - fin)) if d != 0 else 0)
        o.al_inicio()
        f["v"], f["guardada"] = o.v(W), o.cre[W].confianza
        f["dem"] = o.t - st.mean(t for _, t in com)
        f["dem_max"] = o.t - min(t for _, t in com)
        f["viva"] = sum(1 for p in pos if o.act is not None and f"{W}_{p}" in o.act.entradas) / k
        pres, t0, pri, el = set(range(N)), o.t, True, []
        opi = epi = err = 0
        while len(el) < k and o.t - t0 < g.ventana(k):
            r = o.latido(W, pres, inicio=pri); pri = False
            if r is not None:
                if r not in pos:
                    malas = [x for x in pres if x not in pos]
                    epi += sum(x in prev for x in malas) / len(malas); opi += r in prev; err += 1
                pres.discard(r); o.pend.append((W, r, r in pos)); el.append(r)
            o.t += 1
        pasos = 1.1 * (o.t - t0)                                    # pasos por latido, medido en el hito
        sube = 0.04 * pasos - 0.32 * sum(x in pos for x in el)
        fij = PAR["FIJ"] if PAR["FIJ"] is not None else ap == "hito"
        if fij and len(el) == k and el[-1] not in pos and sube >= 0.06:
            o.pend[-1] = (W, el[-1], True)
        f["m"] = len(el)
        if el:
            R = next((j for j, x in enumerate(el) if x not in pos), len(el))
            f.update(KR=s.kr_de(R, k), err=err, opi=opi, epi=epi, orden=[p in el for p, _ in com],
                     en_x=[x in o.xs for x in el])
            malas = [p for p in range(N) if p not in pos]
            if e and err:
                f["sesgo_x"] = st.mean(x in o.xs for x in el if x not in pos) - st.mean(x in o.xs for x in malas)
        prev = list(pos)
    filas.append({"c": None, "latidos": o.t})
    return filas


AGENTES = {
    "azar": lambda r: Organismo(r),
    "main": lambda r: Organismo(r, Activo(4)),
    "mt_tau_largo": lambda r: Organismo(r, Inmortal(4)),
    "mt_cap_12": lambda r: Organismo(r, Activo(12)),
    "un_lugar": lambda r: Organismo(r, un_lugar=True),
    "p3_cuota": lambda r: Organismo(r, Activo(4), Episodios("cuota", caduca=True)),
    "p4_cuota": lambda r: Organismo(r, Activo(4), Episodios("cuota", caduca=True, consolida=True)),
    "p3_cuota_c": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True)),
    "p4_cuota_c": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, consolida=True)),
    "p3_distinto_c": lambda r: Organismo(r, Activo(4), Episodios("distinto_c", caduca=True)),
    "p4_distinto_c": lambda r: Organismo(r, Activo(4), Episodios("distinto_c", caduca=True, consolida=True)),
    "p3_todo": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, nulos=True)),
    "p3_todo_070": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, nulos=True, codifica=0.7, rng=r)),
    "p3_todo_sin_que": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", con_que=False, caduca=True, nulos=True)),
    "p3_todo_sin_cuando": lambda r: Organismo(r, Activo(4), Episodios("sin", caduca=True, nulos=True)),
    "p3_sin_cuando": lambda r: Organismo(r, Activo(4), Episodios("sin", caduca=True)),
    "p3_sin_que": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", con_que=False, caduca=True)),
    "p3_070": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, codifica=0.7, rng=r)),
    "p4_070": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, consolida=True, codifica=0.7, rng=r)),
    "p4_sin_cuando": lambda r: Organismo(r, Activo(4), Episodios("sin", caduca=True, consolida=True)),
    "p4_al_azar": lambda r: Organismo(r, Activo(4), Episodios("cuota_c", caduca=True, consolida=True, elige="azar")),
    "p3_distinto": lambda r: Organismo(r, Activo(4), Episodios("distinto", caduca=True)),
    "p4_distinto": lambda r: Organismo(r, Activo(4), Episodios("distinto", caduca=True, consolida=True)),
    "prefiere_sucesos": lambda r: Organismo(r, resta=1),
    "evita_sucesos": lambda r: Organismo(r, resta=-1),
    "ep": lambda r: Organismo(r, Activo(4), Episodios()),
    "ep_exp": lambda r: Organismo(r, Activo(4), Episodios("exp")),
    "ep_sin_cuando": lambda r: Organismo(r, Activo(4), Episodios("sin")),
    "ep_sin_que": lambda r: Organismo(r, Activo(4), Episodios(con_que=False)),
    "ep_070": lambda r: Organismo(r, Activo(4), Episodios(codifica=0.7, rng=r)),
    "ep_050": lambda r: Organismo(r, Activo(4), Episodios(codifica=0.5, rng=r)),
    "p4": lambda r: Organismo(r, Activo(4), Episodios(caduca=True, consolida=True)),
    "p4_lesion": lambda r: Organismo(r, Activo(4), Episodios(caduca=True, consolida=False)),
}


def por_celda(fs, c, q="KR"):
    xs = [f[q] for f in fs if f["c"] == c and not f["anulado"] and q in f]
    return st.mean(xs) if xs else None


def lote(ap, R, V, nombres):
    C = celdas(ap)
    kc = {"hito": [(2, 4, 0), (4, 4, 0), (6, 4, 0)]}.get(ap) or [C[3], C[5]]
    print(f"aparato {ap}; réplicas {R}; vidas {V}; celdas {C}; {PAR}; K_med sobre {kc}")
    for n in nombres:
        res = collections.defaultdict(list); cu = collections.Counter(); dm = []
        for rep in range(R):
            sem = (7000 + rep) * 100000
            A = [vida(AGENTES[n](random.Random(sem + i + 7919)), random.Random(sem + i), ap) for i in range(V)]
            base = "azar" if ap == "hito" else "main"
            B = [vida(AGENTES[base](random.Random(sem + i + 31337)), random.Random(sem + i), ap) for i in range(V)]
            med = lambda fs, cs: (lambda xs: None if None in xs else st.mean(xs))([por_celda(fs, c) for c in cs])
            par = [(med(a, kc), med(b, kc)) for a, b in zip(A, B)]
            dif = [x - y for x, y in par if x is not None and y is not None]
            z = s.cm([x - PAR["U"] for x in dif], 0.25)
            cu["b"] += z["p"] < s.ALFA and z["media"] > 0
            res["dK"].append(st.mean(dif))
            if ap == "ep":
                kk = [C[2], C[4]]
                dc = [x - y for x, y in ((med(a, kk), med(b, kk)) for a, b in zip(A, B)) if x is not None and y is not None]
                zc = s.cm([x - PAR["U"] for x in dc], 0.25)
                res["dKc"].append(st.mean(dc)); cu["bc"] += zc["p"] < s.ALFA and zc["media"] > 0
            for c in C:
                xs = [f["KR"] for a in A for f in a if f["c"] == c and "KR" in f and not f["anulado"]]
                res[c].append(st.mean(xs))
                ens = [f for a in A for f in a if f["c"] == c]
                res["anul", c].append(st.mean(f["anulado"] for f in ens))
                val = [f for f in ens if not f["anulado"]]
                res["v0", c].append(st.mean(f["v"] == 0 for f in val))
                res["dem", c].append(st.mean(f["dem"] for f in val))
                res["viva", c].append(st.mean(f["viva"] for f in val))
                dm += [(c, f["dem_max"]) for f in val]
            er = [(sum(f.get("opi", 0) for f in a) - sum(f.get("epi", 0) for f in a), sum(f.get("err", 0) for f in a)) for a in A]
            zp = s.cm([x / y for x, y in er if y], 0.10)
            res["pi"].append(zp["media"]); cu["pi"] += s.ver(zp) == "ap"
            if ap == "hito":
                cc = [(por_celda(a, C[1]) + por_celda(a, C[3]) / 2) / 2 - (por_celda(a, C[4]) / 4 + por_celda(a, C[5]) / 6) / 2
                      for a in A if None not in [por_celda(a, c) for c in C]]
                cdm = [por_celda(a, C[2]) - (por_celda(a, C[4]) / 4 + por_celda(a, C[5]) / 6) / 2
                       for a in A if None not in [por_celda(a, c) for c in C]]
                # la puerta de la herramienta (``rd_resumen``): C_carga y C_demora en K_R/k, margen 0,10; (c), los dos
                zc, zm = s.cm(cc, 0.10), s.cm(cdm, 0.10)
                c2 = [por_celda(a, C[3]) / 2 - (por_celda(a, C[4]) / 4 + por_celda(a, C[5]) / 6) / 2
                      for a in A if None not in [por_celda(a, c) for c in C]]
                z2 = s.cm(c2, 0.10); res["c2"].append(z2["media"]); cu["c2", s.ver(z2)] += 1
                res["cc"].append(zc["media"]); res["cdm"].append(zm["media"])
                vs = (s.ver(zc), s.ver(zm))
                cu["cc", vs[0]] += 1; cu["cdm", vs[1]] += 1
                cu["c", "ap" if vs == ("ap", "ap") else "no" if "no" in vs else "sp"] += 1
                o6 = [f["orden"] for a in A for f in a if f["c"] == C[5] and "orden" in f]
                res["o6"].append([st.mean(x[j] for x in o6) for j in range(6)])
            else:
                # disociación (paso 4): (corta − larga) en K/k, con sucesos
                di = [st.mean([(por_celda(a, C[i]) - por_celda(a, C[i + 1])) / C[i][0] for i in (2, 4)])
                      for a in A if None not in [por_celda(a, c) for c in C]]
                zd = s.cm(di, 0.10); res["dis"].append(zd["media"]); cu["dis"] += s.ver(zd) == "ap"; cu["nodis"] += s.ver(zd) == "no"
            sx = [f["sesgo_x"] for a in A for f in a if "sesgo_x" in f]
            res["sx"].append(st.mean(sx) if sx else 0.0)
            res["lat"].append(st.mean(a[-1]["latidos"] for a in A))
        f = lambda k: st.mean(res[k])
        print(f"\n{n}: ΔK_R frente a {'azar' if ap == 'hito' else 'main'} {f('dK'):+.3f}; (b) pasa {cu['b']}/{R}; "
              f"PI {f('pi'):+.3f} aparece {cu['pi']}/{R}; latidos por vida {f('lat'):.0f}")
        print("  K_R       " + " · ".join(f"{c}: {f(c):.2f}" for c in C))
        print("  anulados  " + " · ".join(f"{f(('anul', c)):.3f}" for c in C) + " | v=0 " + " · ".join(f"{f(('v0', c)):.2f}" for c in C))
        print("  demora efectiva media (latidos) " + " · ".join(f"{f(('dem', c)):.0f}" for c in C) +
              " | W de la muestra aún en lo activo " + " · ".join(f"{f(('viva', c)):.2f}" for c in C))
        if ap == "hito":
            vv = lambda k: f"aparece {cu[k, 'ap']}, no aparece {cu[k, 'no']}, sin potencia {cu[k, 'sp']}"
            print("  K_R/k     " + " · ".join(f"{c}: {f(c) / c[0]:.3f}" for c in C))
            print(f"  C_carga {f('cc'):+.3f} ({vv('cc')}); C_demora {f('cdm'):+.3f} ({vv('cdm')}); (c): {vv('c')}")
            print(f"  C_carga sin la carga 1 (2 frente a 4 y 6) {f('c2'):+.3f} ({vv('c2')})")
            print("  carga 6 por orden de recogida " + " ".join(f"{st.mean(x[j] for x in res['o6']):.2f}" for j in range(6)))
        else:
            print(f"  disociación K/k corta − larga {f('dis'):+.3f}; aparece {cu['dis']}/{R}, no aparece {cu['nodis']}/{R}; errores hacia posiciones de sucesos, frente al azar {f('sx'):+.3f}")
            print(f"  celdas cortas con sucesos: ΔK_R {f('dKc'):+.3f}; (b) pasa {cu['bc']}/{R}")
            for c in (C[2], C[4]):
                xs = sorted(x for cc_, x in dm if cc_ == c)
                print(f"  edad de la recogida más antigua en {c}: p50 {xs[len(xs) // 2]}, p95 {xs[int(.95 * len(xs))]}, "
                      f"máx {xs[-1]}, > {CADUCA}: {st.mean(x > CADUCA for x in xs):.3f}")


def pareja(a, b, R, V):
    """La firma de la selección: K_R/k medio de las celdas largas con sucesos, ``a`` menos ``b``, pareado por vida."""
    C, cu, m = celdas("ep"), collections.Counter(), []
    for rep in range(R):
        sem = (7000 + rep) * 100000
        x, y = ([vida(AGENTES[n](random.Random(sem + i + d)), random.Random(sem + i), "ep") for i in range(V)]
                for n, d in ((a, 7919), (b, 31337)))
        dif = []
        for u, v in zip(x, y, strict=True):
            q = [[por_celda(w, c) for c in (C[3], C[5])] for w in (u, v)]
            if None not in q[0] + q[1]:
                dif.append(sum((q[0][j] - q[1][j]) / C[3 + 2 * j][0] for j in (0, 1)) / 2)
        z = s.cm(dif, 0.10); m.append(z["media"]); cu[s.ver(z)] += 1
    print(f"{a} − {b}, K_R/k en las celdas largas con sucesos; {R} réplicas × {V} vidas; {PAR}")
    print(f"  diferencia {st.mean(m):+.3f}; aparece {cu['ap']}, no aparece {cu['no']}, sin potencia {cu['sp']}")


if __name__ == "__main__":
    for x in sys.argv[5:]:
        a, b = x.split("="); PAR[a] = float(b)
    if sys.argv[1] == "par":
        pareja(*sys.argv[4].split(","), int(sys.argv[2]), int(sys.argv[3]))
        sys.exit()
    lote(sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4].split(",") if sys.argv[4] != "todos" else list(AGENTES))
