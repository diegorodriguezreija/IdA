"""Fase 2, paso 4 (encargo 36): el simulador del paso 3 (``sim_ep.py``: clases reales ``Activo`` y ``Proposicion``, geometría y
vista del laboratorio) con lo que se ha medido después. Sin IdA y sin mundos. Cambia cuatro cosas:

1. **La calma** sale de vidas reales (``calibracion.json``): una probabilidad por latido según haya operandos, traslado o
   nada. Antes era 0,5 y solo sin operandos, y nunca entre suceso y suceso.
2. **La devaluación de «bola»**: con la confianza guardada por debajo de 0,5, recoger un suceso tarda lo que tarda IdA
   (muestreo de las latencias reales) y a veces no se recoge.
3. **El almacén** guarda cada suceso, también los nulos, y lo elegido se repasa sea valioso o no: un nulo repasado dura más,
   compite y gasta repasos.
4. **Tres reglas de elección**: ``valioso`` (la rama), ``azar_lote`` (el control de B.4: n al azar entre los sucesos nuevos
   en el primer latido de calma) y ``azar_almacen`` (el control propuesto: los mismos n, en el mismo latido, al azar entre los
   sucesos guardados que aún no se han elegido, incluidos los nuevos).

Uso: python sim_p4.py corre <ep|hito|camara> <vacíos> <réplicas> <vidas> <agente> <carpeta>   (guarda las medidas por vida)
Claves opcionales al final: L=300, LENTO=1.
"""
import json
import os
import random
import statistics as st
import sys
import zlib

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "fase2_paso3", "sim"))
import sim_ep as S  # noqa: E402

W, X, CAD = S.W, S.X, S.CADUCA
PAR = S.PAR
PAR.update(L=300, NU=0, LENTO=1)
with open(os.path.join(AQUI, "calibracion.json"), encoding="utf-8") as _f:
    CAL = {int(k): v for k, v in json.load(_f).items()}


class Almacen(S.Episodios):
    """Un episodio por pieza, el último (los anteriores no se leen): [latido, vista de nuevo, repasos, valioso]."""
    def __init__(self, elige="valioso", consolida=True, codifica=1.0, recencia="cuota_c", con_que=True, caduca=True, calma=None, rng=None):
        super().__init__(recencia, con_que=con_que, caduca=caduca, consolida=consolida, codifica=codifica, rng=rng, nulos=True)
        self.elige, self.calma, self.fase = elige, calma, None
        self.n_nuevos, self.maximo, self.eleg = [], 0, set()
        self.repasos = self.elegidos_n = self.elegidos_nulos = 0

    def _entra(self, clase, p, t, valioso):
        if self.codifica < 1.0 and self.rng.random() >= self.codifica:
            return
        k = self.clave(clase, p)
        self.d[k] = [t, False, 0, valioso]
        self.eleg.discard(k)
        self.n_nuevos = [q for q in self.n_nuevos if q != k] + [k]
        self.maximo = max(self.maximo, len(self.d))

    def registrar(self, clase, p, t): self._entra(clase, p, t, True)
    def borrar(self, clase, p, t): self._entra(clase, p, t, False)

    def tiempo(self, t, rng, sin_w):
        if self.caduca:
            for k in [k for k, e in self.d.items() if t - e[0] > CAD * (1 + e[2])]:
                del self.d[k]; self.eleg.discard(k)
        if not self.consolida or self.fase is None or rng.random() >= self.calma[self.fase]:
            return
        nuevos, self.n_nuevos = [k for k in self.n_nuevos if k in self.d], []
        if nuevos:
            val = [k for k in nuevos if self.d[k][3]]
            if self.elige != "valioso":
                de = nuevos if self.elige == "azar_lote" else [k for k in self.d if k not in self.eleg]
                val = rng.sample(de, len(val))
            self.eleg.update(val)
            self.elegidos_n += len(val); self.elegidos_nulos += sum(not self.d[k][3] for k in val)
        if self.eleg:
            min((self.d[k] for k in self.eleg), key=lambda e: e[0] + CAD * (1 + e[2]))[2] += 1
            self.repasos += 1


class Organismo(S.Organismo):
    """El de ``sim_ep`` diciéndole al almacén la situación de cada latido."""
    situacion = None

    def latido(self, clase, presentes, inicio=False):
        if isinstance(self.ep, Almacen):
            self.ep.fase = self.situacion or ("operandos" if presentes else "demora")
        r = super().latido(clase, presentes, inicio)
        if isinstance(self.ep, Almacen):
            self.ep.fase = None
        return r

    def pasivo(self):
        if isinstance(self.ep, Almacen):
            self.ep.fase = "traslado"
        super().pasivo()
        if isinstance(self.ep, Almacen):
            self.ep.fase = None


def agente(nombre, rng):
    calma = CAL[int(PAR["NU"])]["calma"]
    ep = lambda **kw: Organismo(rng, S.Activo(4), Almacen(calma=calma, rng=rng, **kw))  # noqa: E731
    return {
        "main": lambda: Organismo(rng, S.Activo(4)),                       # sin episódica: el ``main`` del paso 3
        "azar": lambda: Organismo(rng),
        "p3": lambda: ep(consolida=False),
        "p4": lambda: ep(),
        "p4_otra_vez": lambda: ep(),                                        # la rama contra sí misma
        "p4_azar_lote": lambda: ep(elige="azar_lote"),
        "p4_azar_almacen": lambda: ep(elige="azar_almacen"),
        "p3_070": lambda: ep(consolida=False, codifica=0.7),
        "p4_070": lambda: ep(codifica=0.7),
        "p4_085": lambda: ep(codifica=0.85),
        "p4_sin_cuando": lambda: ep(recencia="sin"),
        "p4_sin_que": lambda: ep(con_que=False),
        "mt_cap_12": lambda: Organismo(rng, S.Activo(12)),
        "mt_tau_largo": lambda: Organismo(rng, S.Inmortal(4)),
        "un_lugar": lambda: Organismo(rng, un_lugar=True),
    }[nombre]()


def suceso(o, p, ok):
    """Recoge un suceso; con la creencia en X por debajo de 0,5, con la lentitud y los fallos de IdA."""
    cal = CAL[int(PAR["NU"])]
    if PAR["LENTO"] and cal["baja"] and o.cre[X].confianza < 0.5:
        lat = o.rng.choice(cal["baja"])
        extra = round(max(0, lat - o.rng.choice(cal["alta"])) / 1.1)      # 1,1 pasos por latido
        o.situacion = "operandos"
        o.esperar(extra)
        o.situacion = None
        if lat >= 34:
            return []
    return S.recoger(o, X, [p], 1, ok)


def vida(nombre, sem, ap):
    """``sim_ep.vida`` con los sucesos de aquí y, al abrir la respuesta, qué recogidas siguen en el almacén."""
    rng, o = random.Random(sem), agente(nombre, random.Random(sem + zlib.crc32(nombre.encode()) % 10**6))
    filas, prev, (pre, pr) = [], [], S.programa(rng, ap)
    for previo, (k, d, e, clase, pos, sucesos) in [(True, x) for x in pre] + [(False, x) for x in pr]:
        o.esperar(4); o.al_inicio()
        com = S.recoger(o, clase, pos, k)
        if previo:
            continue
        f = {"c": (k, d, e), "anulado": len(com) < k}
        filas.append(f)
        if f["anulado"]:
            continue
        fin, hechos = o.t, 0
        for p, ok in sucesos:
            o.al_inicio()
            hechos += len(suceso(o, p, ok)) * ok
        f["anulado"] = bool(e) and hechos < min(e, 4)
        if f["anulado"]:
            continue
        o.esperar(max(4 if e else 0, d - (o.t - fin)) if d != 0 else 0)
        o.al_inicio()
        f["edad"] = [o.t - t for _, t in com]
        if isinstance(o.ep, Almacen):
            f["perdidas"] = sum(1 for p, t in com if (x := o.ep.d.get(o.ep.clave(W, p))) is None or x[0] < t) / k
            f["repasos"] = [o.ep.d[o.ep.clave(W, p)][2] for p, _ in com if o.ep.clave(W, p) in o.ep.d]
        pres, t0, pri, el, opi, epi, err = set(range(S.N)), o.t, True, [], 0, 0.0, 0
        while len(el) < k and o.t - t0 < S.g.ventana(k):
            r = o.latido(W, pres, inicio=pri); pri = False
            if r is not None:
                if r not in pos:
                    malas = [x for x in pres if x not in pos]
                    epi += sum(x in prev for x in malas) / len(malas); opi += r in prev; err += 1
                pres.discard(r); o.pend.append((W, r, r in pos)); el.append(r)
            o.t += 1
        sube = 0.04 * 1.1 * (o.t - t0) - 0.32 * sum(x in pos for x in el)
        if ap == "hito" and len(el) == k and el[-1] not in pos and sube >= 0.06:      # el defecto F2-10, solo en el paso 2
            o.pend[-1] = (W, el[-1], True)
        if el:
            f.update(KR=S.s.kr_de(next((j for j, x in enumerate(el) if x not in pos), len(el)), k), opi=opi, epi=epi, err=err)
        prev = list(pos)
    out = {"KR": {}, "anul": {}, "perd": {}, "edad150": {}, "rep": {}}
    for c in S.celdas(ap):
        fs = [f for f in filas if f["c"] == c]
        val = [f for f in fs if not f["anulado"]]
        n = f"{c[0]},{c[1]:g},{c[2]}"
        out["anul"][n] = st.mean(f["anulado"] for f in fs)
        for q, ok in (("KR", [f["KR"] for f in val if "KR" in f]), ("perd", [f["perdidas"] for f in val if "perdidas" in f]),
                      ("edad150", [st.mean(x > CAD for x in f["edad"]) for f in val]), ("rep", [x for f in val for x in f.get("repasos", [])])):
            out[q][n] = st.mean(ok) if ok else None
    err = sum(f.get("err", 0) for f in filas)
    out["pi"] = (sum(f.get("opi", 0) for f in filas) - sum(f.get("epi", 0) for f in filas)) / err if err else None
    out["latidos"] = o.t
    if isinstance(o.ep, Almacen):
        out.update(maximo=o.ep.maximo, elegidos=o.ep.elegidos_n, elegidos_nulos=o.ep.elegidos_nulos, total_repasos=o.ep.repasos)
    return out


if __name__ == "__main__":
    _, _, ap, nu, R, V, nombre, carpeta = sys.argv[:8]
    PAR["NU"] = int(nu)
    for x in sys.argv[8:]:
        a, b = x.split("="); PAR[a] = float(b)
    res = [[vida(nombre, (7000 + r) * 100000 + i, ap) for i in range(int(V))] for r in range(int(R))]
    os.makedirs(carpeta, exist_ok=True)
    with open(os.path.join(carpeta, f"{ap}_{nu}_{nombre}.json"), "w", encoding="utf-8") as f:
        json.dump(res, f)
