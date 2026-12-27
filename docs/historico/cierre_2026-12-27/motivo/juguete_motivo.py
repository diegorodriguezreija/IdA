"""Juguete de A2 para el motivo general. Desde la raíz del repositorio con el parche: python juguete_motivo.py SALIDA.json REGLA,REGLA  (nada | raiz | primera)"""
import collections, dataclasses, json, os, random, sys   # DESDE=20 mide los linajes 21-40
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.getcwd())
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import ValorActos
from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.minihack.perfil import PERFIL_MINIHACK
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Observacion, Registro
from ida.nucleo.vocabulario import Verbo
from ida.sistemas import crear_sistemas
MUEVE = {"move_up": (0, -1), "move_down": (0, 1), "move_left": (-1, 0), "move_right": (1, 0)}
SETAS = os.environ.get("SETAS") == "1"   # el juguete de las setas (semilla 7043)
REPITE = int(os.environ.get("REPITE", 0))   # setas de clases que vuelven en cada vida (0: siempre nuevas)
LUZ = os.environ.get("LUZ") == "1"       # el dado pasa a ser una luz que cambia sola y no responde a nada
FRUTA = os.environ.get("FRUTA") or ""    # con SETAS, semilla 7062: desde la vida 31, "si" (fruta) o "hambruna" (fruta y sin la comida conocida)
SIN_HERENCIA = os.environ.get("SIN_HERENCIA") == "1"   # con FRUTA: individuos sin herencia que solo viven las vidas 31-40
ValorActos.MOTIVO_CAUSA = os.environ.get("CAUSA", "1") == "1"
DESDE = int(os.environ.get("DESDE", 0))
BASE, LINAJES, VIDAS, PASOS, LADO, CARAS = 7041, 20, 30, 300, 7, 5

class Juguete(Mundo):
    """Sala a la vista: comida (siempre alimenta), algo inerte, un botón de dos estados y un dado que cae en otra de 5 caras."""
    nombre = "juguete"
    perfil = PERFIL_MINIHACK
    def reiniciar(self, s):
        self.r = random.Random(s)
        libres = [(x, y) for x in range(1, LADO + 1) for y in range(1, LADO + 1)]
        self.p, *sitios = self.r.sample(libres, 5)
        self.cosas = dict(zip(sitios, ("comida", "inerte", "boton_0", f"dado_{self.r.randrange(CARAS)}"), strict=True))
        self.t, self.o, self.hambre, self.salud, self.av = 0, (0, 1), 100.0, 100.0, None
    def _vit(self):
        return dict(vitalidad=self.salud, comida=self.hambre, alimentacion=self.hambre, energia=100.0, descanso=100.0)
    def observar(self):
        d = lambda q: abs(q[0] - self.p[0]) + abs(q[1] - self.p[1])
        es = [Entidad(f"{c}_{q[0]}_{q[1]}", c, {"proximidad": 1.0 if d(q) <= 1 else 0.89 * (1 - d(q) / 14)}, {"pos": q}) for q, c in self.cosas.items()]
        for dx, dy in MUEVE.values():
            q = (self.p[0] + dx, self.p[1] + dy)
            if 1 <= q[0] <= LADO and 1 <= q[1] <= LADO and q not in self.cosas:
                es.append(Entidad(f"celda_{q[0]}_{q[1]}", "suelo", {"lugar": 1.0, "proximidad": 1.0}, {"pos": q}))
        cas = {(x, y): self.cosas.get((x, y)) or ("suelo" if 1 <= x <= LADO and 1 <= y <= LADO else "pared")
               for x in range(LADO + 2) for y in range(LADO + 2) if (x, y) != self.p}
        return Observacion(f"celda_{self.p[0]}_{self.p[1]}", es, vitales=self._vit(), inventario={},
                           cuerpo={"orientacion": self.o, "delante": None, "casillas": cas, "avance": self.av})
    def registro(self):
        return Registro(cuerpo=Cuadricula())
    def verbos(self):
        return {Verbo.MOVER, Verbo.COMER, Verbo.COGER, Verbo.ESPERAR}
    def primitivas(self):
        return [*MUEVE, "do", "noop"]
    def delante(self):
        q = (self.p[0] + self.o[0], self.p[1] + self.o[1])
        return {"clase": self.cosas[q]} if q in self.cosas else None
    def ejecutar_primitivas(self, ps):
        a, self.av = self._vit(), None
        for p in ps:
            antes = self.delante()
            self.o = MUEVE.get(p, self.o)
            q = (self.p[0] + self.o[0], self.p[1] + self.o[1])
            c = self.cosas.get(q)
            if p in MUEVE:
                self.av = c is None and 1 <= q[0] <= LADO and 1 <= q[1] <= LADO
                self.p = q if self.av else self.p
            elif p == "do" and c == "comida":
                self.hambre = min(100.0, self.hambre + 20)
            elif p == "do" and c and c.startswith("boton"):
                self.cosas[q] = "boton_1" if c == "boton_0" else "boton_0"
            elif p == "do" and c and c.startswith("dado") and not LUZ:
                self.cosas[q] = f"dado_{self.r.choice([k for k in range(CARAS) if f'dado_{k}' != c])}"
            if LUZ and self.r.random() < 0.1:
                self.cosas = {z: f"dado_{(int(k[5:]) + self.r.randrange(1, CARAS)) % CARAS}" if k.startswith("dado") else k for z, k in self.cosas.items()}
            self.t += 1
            self.hambre = max(0.0, self.hambre - 0.5)
            self.salud = max(0.0, self.salud - 2) if self.hambre <= 0 else min(100.0, self.salud + 0.5)
        b = self._vit()
        return Efecto(True, {k: b[k] - a[k] for k in ("vitalidad", "comida", "alimentacion") if a[k] != b[k]}, muerte=self.salud <= 0,
                      medidas=dict(inventario_antes={}, inventario_despues={}, objetos=[], avance=self.av, delante_antes=antes, delante_despues=self.delante()))
    def terminado(self):
        return self.t >= PASOS

class Setas(Juguete):
    """La misma sala con comida y tres setas venenosas; cada seta es de una clase que el linaje nunca ha visto."""
    nombre = "setas"
    def reiniciar(self, s):
        super().reiniciar(s)
        self.n = getattr(self, "n", 0)
        self.comidas = 0
        self.cosas = {q: c if c == "comida" else self._seta() for q, c in self.cosas.items()}
        if FRUTA == "hambruna" and self.vida > 30:
            self.cosas = {q: c for q, c in self.cosas.items() if c != "comida"}
    def _seta(self):
        if FRUTA and self.vida > 30:
            return "fruta"
        self.n += 1
        return f"seta_{(self.n - 1) % REPITE if REPITE else self.n - 1}"
    def verbos(self):
        return {Verbo.MOVER, Verbo.COMER, Verbo.ESPERAR}
    def ejecutar_primitivas(self, ps):
        salud, q = self.salud, None
        for p in ps:
            self.o = MUEVE.get(p, self.o)
            if p == "do":
                q = (self.p[0] + self.o[0], self.p[1] + self.o[1])
        ef = super().ejecutar_primitivas(ps)
        if q is not None and self.cosas.get(q, "").startswith(("seta", "fruta")):
            mala = self.cosas[q].startswith("seta")
            del self.cosas[q]
            libres = [(x, y) for x in range(1, LADO + 1) for y in range(1, LADO + 1) if (x, y) not in self.cosas and (x, y) not in (self.p, q)]
            self.cosas[self.r.choice(libres)] = self._seta()
            self.comidas += 1
            ef.medidas["delante_despues"] = self.delante()
            if mala:
                self.salud = max(0.0, self.salud - 12)
                ef.delta["vitalidad"], ef.muerte = self.salud - salud, self.salud <= 0
            else:
                antes = self.hambre
                self.hambre = min(100.0, antes + 20)
                ef.delta["comida"] = ef.delta["alimentacion"] = ef.delta.get("comida", 0.0) + self.hambre - antes
        return ef

def linaje(a, base=None, vidas=VIDAS):
    base = base or (7062 if FRUTA else 7043 if SETAS else BASE)
    vidas = 40 if FRUTA else vidas
    regla, l = a
    ValorActos.MOTIVO = "" if regla == "nada" else regla
    m, b, legado, filas = Setas() if SETAS else Juguete(), Azar(base).derivar(l), {}, []
    m.perfil = dataclasses.replace(PERFIL_MINIHACK, nucleo="v2", nucleo_sin=("familiaridad",))
    for g in range(31 if SIN_HERENCIA else 1, vidas + 1):
        az = b.derivar(g)
        m.vida = g
        m.reiniciar(az.semilla)
        mem = Memoria(m.perfil.memoria)
        if legado:
            mem.heredar(legado, 1.0)
        o = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), mem, az)
        o.ops_por_ms = 40.0
        c = collections.Counter()
        pagos = collections.Counter()
        def f(_, w):
            q = w.notas.get("motivo")
            if q and q["n"] == 0 and q["acto"]:
                pagos["luz" if LUZ and any("dado" in e for e in q["efectos"]) else "propio"] += q["extra"]
            acto, _, cl = (w.notas.get("elegido") or "nada:").partition(":")
            grupo = cl.split("_")[0]
            c[("accionar " if acto in ("comer", "coger") else "ir " if acto == "ir" else "otro ") + grupo if grupo else acto] += 1
        n = o.vivir(PASOS + 5, f)
        filas.append(dict(vida=g, latidos=n, pasos=m.t, viva=o.soma.esta_vivo, actos=dict(c), cortados=o.contadores["guillotinas"],
                          setas=getattr(m, "comidas", 0), hambre=m.hambre, pagos=dict(pagos), veneno=not o.soma.esta_vivo and m.hambre > 0))
        legado = {} if SIN_HERENCIA else mem.legado(o.ciclo)
    return dict(regla=regla, linaje=l, vidas=filas, legado=legado if l <= 2 else None)

if __name__ == "__main__":
    with ProcessPoolExecutor(2) as p:
        R = list(p.map(linaje, [(r, l) for r in sys.argv[2].split(",") for l in range(1 + DESDE, LINAJES + 1 + DESDE)]))
    json.dump(R, open(sys.argv[1], "w"))
    def ic(d):
        r = random.Random(0)
        m = sorted(sum(r.choice(d) for _ in d) / len(d) for _ in range(4000))
        return f"{sum(d) / len(d):.1f} [{m[100]:.1f}; {m[3899]:.1f}]"
    for regla in sys.argv[2].split(","):
        L = [r["vidas"] for r in R if r["regla"] == regla]
        def pct(k, a, z):
            return ic([100 * sum(v["actos"].get(k, 0) for v in vs[a - 1:z]) / sum(sum(v["actos"].values()) for v in vs[a - 1:z]) for vs in L])
        print("==", regla, "| cortados", sum(v["cortados"] for vs in L for v in vs))
        for a, z in (((1, 1), (1, 10)) if SIN_HERENCIA else ((21, 30), (31, 31), (31, 35), (36, 40), (31, 40)) if FRUTA else ((1, 5), (21, 30))):
            print(f"  vidas {a}-{z}:", {k: pct(k, a, z) for k in ("accionar dado", "accionar boton", "accionar inerte", "accionar comida", "accionar seta", "accionar fruta", "ir dado", "ir boton", "ir inerte", "ir comida", "ir seta", "ir fruta")},
                  "botón probado %", ic([100 * sum(v["actos"].get("accionar boton", 0) > 0 for v in vs[a - 1:z]) / (z - a + 1) for vs in L]),
                  "pagos de la luz %", ic([100 * sum(v["pagos"].get("luz", 0) for v in vs[a - 1:z]) / max(1e-9, sum(sum(v["pagos"].values()) for v in vs[a - 1:z])) for vs in L]),
                  "prueba setas o fruta %", ic([100 * sum(v["setas"] > 0 for v in vs[a - 1:z]) / (z - a + 1) for vs in L]),
                  "setas por vida", ic([sum(v["setas"] for v in vs[a - 1:z]) / (z - a + 1) for vs in L]),
                  "muertes por veneno %", ic([100 * sum(v["veneno"] for v in vs[a - 1:z]) / (z - a + 1) for vs in L]),
                  "vivas %", ic([100 * sum(v["viva"] for v in vs[a - 1:z]) / (z - a + 1) for vs in L]))
