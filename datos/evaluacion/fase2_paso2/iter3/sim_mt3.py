"""Fase 2, paso 2 (encargo 27), iteración 3, «opción B» (DISENO, H.14): la memoria SESGA LA COMPETICIÓN entre candidatos
y no sube el valor con el que se decide responder. Simulación del hito en el laboratorio, sobre ``iter2/sim_mt2.py``
(vista parcial, dinámica de v, COMER gira y come en el mismo latido; RD_SINERGIA=1 por defecto aquí). Sin IdA.

Lo que cambia respecto a ``iter2-reaf`` (la iteración con el lector que pasó el hito):
- **Umbral con v.** El gradiente que habilita un destino (el valor de los lugares, > 0) se calcula con v para todo, vistas
  y recordadas; COMER lo que está al alcance se decide como en ``main`` (y con la comparación, abajo).
- **Orden con v + (1 − v)·a.** Entre dos o más fuentes (W vistas y recordadas) y con alguna entrada activa, el lugar
  elegido es el de más valor ordenado: el máximo, sobre las fuentes que acerca, de (v + (1 − v)·a)·(1 − d/16). Con una
  sola fuente, o sin entradas, el orden es el del umbral (``main``). Entre las W al alcance se come la de más valor
  ordenado; la comparación usa los valores ordenados de los dos lados.
- **El lector, solo con algo a la vista.** Las entradas recordadas no vistas entran (en el umbral con v y en el orden)
  solo si hay alguna W a la vista que pase el umbral (v > 0,1). Sin nada a la vista decide RecordarComida: va (hambre ≥
  0,35, siempre en el laboratorio, y confianza ≥ 0,55, aquí neta ≥ 0,55) y, si hay entradas recordadas, la memoria la
  ordena hacia la mejor (con la distancia); sin entradas, la conducta de la base (``sim_mt2``: seguir en movimiento).
- **Decaimiento**, cota superior: a = (C − rango)/C · exp(−edad/150), con la edad en latidos desde el último efecto
  (``TAU_OLVIDO_LATIDOS``, ``ida/nucleo/memoria/proposiciones.py:378``).
- Lo demás, como ``iter2-reaf``: capacidad 4, el borrado reaferente con su marca, el borrado por efecto nulo.

El momento en que se lee el almacén: con RD_MARCA_TRAS=1 (por defecto aquí), la marca y el registro con el retraso de
la preatención (H.13, punto 4); con 0, sin retraso (lo que lee la cognición). Se informan los dos.

Uso: python sim_mt3.py <replicas> <vidas> [opcionB|opcionB+sin_decaimiento|opcionB+sin_rc]
"""
import math
import os
import random
import sys

os.environ.setdefault("RD_SINERGIA", "1")
os.environ.setdefault("RD_MARCA_TRAS", "1")
AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "iter2"))
import sim_mt2 as m2  # noqa: E402

TAU_OLVIDO = 150.0


class OrganismoB(m2.Organismo):
    def __init__(self, rng, c, esc):
        super().__init__(rng, c, "iter2-reaf" if c > 0 else "iter1")
        self.decae = "sin_decaimiento" not in esc
        self.con_rc = "sin_rc" not in esc
        self.treg = {}

    def _registrar(self, p):
        super()._registrar(p)
        self.treg[p] = self.t

    def a(self, p):
        base = super().a(p)
        if base is None:
            return None
        return base * math.exp(-(self.t - self.treg.get(p, self.t)) / TAU_OLVIDO) if self.decae else base

    def latido(self, presentes, inicio=False):
        if self.c <= 0:                     # la base: main (C = 0), la conducta de la iteración 1 sin memoria
            return super().latido(presentes, inicio)
        vista = self.ver(inicio)
        v = self.v()
        vis = [i for i in sorted(presentes) if i in vista]
        # el borrado reaferente y la marca, como iter2-reaf (con el retraso de la preatención si MARCA_TRAS)
        vv, pp = (self._antes if m2.MARCA_TRAS else (vista, presentes))
        for p in list(self.alm):
            if p in vv and p in pp:
                self.alm[p] = True
            elif p in vv and self.alm[p]:
                self.borrar(p)
        self._antes = (vista, frozenset(presentes))
        if m2.MARCA_TRAS:
            for p in self._reg_prev:
                self._registrar(p)
            self._reg_prev, self._reg_now = self._reg_now, []
        alcance = [i for i in vis if m2.dist(self.aqui, m2.POS[i]) == 1]
        vistas = [i for i in vis if v > m2.DESEABLE]                     # pasan el umbral con v
        recordadas = [p for p in self.alm if p not in vis and self.alm[p] and v > m2.DESEABLE]
        b = lambda i: self.nut(i, v)                                        # el valor ordenado: v + (1 − v)·a
        if vistas:
            fuentes = vistas + recordadas                                   # el lector, solo con algo a la vista
            ordena = len(fuentes) >= 2 and any(self.a(i) for i in fuentes)
            mejor_o, mejor_u, lug = 0.0, 0.0, []
            for L in m2.vecinas(self.aqui):
                u = o = 0.0
                for i in fuentes:
                    dl, da = m2.dist(L, m2.POS[i]), m2.dist(self.aqui, m2.POS[i])
                    if dl < da:
                        u = max(u, v * (1 - dl / m2.ALCANCE))
                        o = max(o, (b(i) if ordena else v) * (1 - dl / m2.ALCANCE))
                if u <= 0:
                    continue
                if o > mejor_o + 1e-12:
                    mejor_o, mejor_u, lug = o, u, [L]
                elif abs(o - mejor_o) <= 1e-12:
                    lug.append(L)
            if alcance:
                ordenadas = {i: (b(i) if len(alcance) >= 2 else v) for i in alcance}
                mx = max(ordenadas.values())
                r = self.rng.choice([i for i in alcance if ordenadas[i] == mx])
                cerca = b(r) if ordena else v
                if not (lug and mejor_o > cerca * (1 - 1 / m2.ALCANCE) + 1e-12):   # la comparación (órdenes)
                    return self.comer(r)
            if lug:
                return self.mover(self.rng.choice(lug))
        elif alcance:
            return self.comer(self.rng.choice(alcance))                    # el hábito, como en main
        elif self.con_rc and not vis and self.neta() >= 0.55:
            # RecordarComida decide ir; la memoria ordena entre su destino y las entradas recordadas
            rec = [p for p in self.alm if self.alm[p]]
            if rec:
                p = max(rec, key=lambda q: (b(q) * (1 - m2.dist(self.aqui, m2.POS[q]) / m2.ALCANCE), -q))
                opciones = [L for L in m2.vecinas(self.aqui) if m2.dist(L, m2.POS[p]) < m2.dist(self.aqui, m2.POS[p])]
                if opciones:
                    return self.mover(self.rng.choice(opciones))
        # el resto, como la base (el hábito hacia la W visible más cercana, o seguir en movimiento)
        if vis:
            cerca_d = min(m2.dist(self.aqui, m2.POS[i]) for i in vis)
            objetivo = [m2.POS[i] for i in vis if m2.dist(self.aqui, m2.POS[i]) == cerca_d]
            opciones = [L for L in m2.vecinas(self.aqui) if any(m2.dist(L, q) < m2.dist(self.aqui, q) for q in objetivo)]
            if opciones:
                return self.mover(self.rng.choice(opciones))
        delante = (self.aqui[0] + self.mira[0], self.aqui[1] + self.mira[1])
        if delante in m2.CELDAS and self.rng.random() < 0.7:
            return self.mover(delante)
        return self.girar(self.rng.choice([d for d in m2.DIRS if m2.giros(self.mira, d) == 1]))


if __name__ == "__main__":
    R_, VID = int(sys.argv[1]), int(sys.argv[2])
    esc = sys.argv[3] if len(sys.argv) > 3 else "opcionB"
    m2.Organismo = OrganismoB      # el lote construye Organismo(rng, C, esc); la base usa C = 0
    m2.lote("lab", R_, VID, esc, [])
