"""Motivo general en Crafter y la pradera. Desde la raíz del repositorio con el parche:
PYTHONPATH=<carpeta de crafter> python medir_motivo_general.py SALIDA.json MUNDO:REGLA:LINAJES:VIDAS ...   (crafter | pradera; nada | raiz | primera | necesidad)"""
import collections, dataclasses, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.getcwd())
from ida.core.latido import Organismo
from ida.core.memoria.valor_actos import ValorActos
from ida.mundos.pradera import MundoPradera
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas
BASE = 7041
MOTIVO = ValorActos.motivo
S = {}
SIN_PAGO = os.environ.get("SIN_PAGO") == "1"   # diagnóstico: la necesidad se siente y no paga
if os.environ.get("SIN_SENTIR") == "1":        # diagnóstico: paga y no se siente
    ValorActos.MOTIVO_SE_SIENTE = False

def motivo(self, ctx, sec, acto, accion, despues):
    """Cuenta los efectos y lo pagado; con «nada» se cuentan igual y no se paga."""
    ctx.onda.notas.pop("motivo", None)
    extra = MOTIVO(self, ctx, sec, acto, accion, despues)
    q = ctx.onda.notas.get("motivo")
    if q:
        util = any(float(v) > 0 for v in (accion.carga.get("delta") or {}).values())
        S["nuevos" if q["n"] == 0 else "utiles" if util else "inutiles"] += 1
        if q["n"] == 0:
            S["cuales"][acto, "+".join(q["efectos"])] += 1
        S["que"]["nuevo" if q["n"] == 0 else "repite", acto] += 1
        S["pago"] += 0.0 if S["nada"] else extra
    return 0.0 if S["nada"] or SIN_PAGO else extra

def linaje(a, base=BASE):
    mundo, regla, l, vidas = a
    ValorActos.motivo, ValorActos.MOTIVO = motivo, "primera" if regla == "nada" else regla
    if mundo == "crafter":
        from ida.mundos.crafter import MundoCrafter
        m, tope = MundoCrafter(vista="oficial", longitud=10000), 1000
    else:
        m, tope = MundoPradera(manual=False), 60000
    m.perfil = dataclasses.replace(m.perfil, nucleo="v2", nucleo_sin=("familiaridad",))
    b, legado, filas = Azar(base).derivar(l), {}, []
    for g in range(1, vidas + 1):
        az = b.derivar(g)
        m.reiniciar(az.semilla % (2 ** 31 - 1))
        mem = Memoria(m.perfil.memoria)
        if legado:
            mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
        o = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), mem, az)
        o.ops_por_ms = 40.0
        S.update(nada=regla == "nada", nuevos=0, utiles=0, inutiles=0, pago=0.0, que=collections.Counter(), cuales=collections.Counter())
        actos, z = collections.Counter(), collections.Counter()
        def ver(_, w):
            e = w.notas.get("elegido")
            actos[e or "sin acto"] += 1
            z["ineludible"] += bool(w.notas.get("ineludible"))
            if mundo == "crafter":
                rep, inv = w.ev("Repertorio")["repertorio"].carga, S["inv"]
                con = "con" if inv["wood_sword"] or inv["stone_sword"] else "sin"
                if "junto:zombi" in rep["rasgos"] and e:
                    z["zombi_" + con] += 1
                    z["golpe_" + con] += e in ("atacar:zombi", "coger:zombi", "comer:zombi")
                z["latidos_" + con] += 1
                S["inv"], S["dormia"] = dict(m.jugador.inventory), S["duerme"]   # si dormía al empezar el último latido
                S["duerme"] = bool(m.jugador.sleeping)
                if m.jugador.sleeping:
                    z["dormida"] += 1
        S["duerme"] = S["dormia"] = False
        S["inv"] = dict(m.jugador.inventory) if mundo == "crafter" else None
        n = o.vivir(tope, ver)
        f = dict(vida=g, latidos=n, pasos=m.t, viva=o.soma.esta_vivo, actos=dict(actos), cortados=o.contadores["guillotinas"], z=dict(z),
                 **{k: S[k] for k in ("nuevos", "utiles", "inutiles", "pago")}, que=[[*k, v] for k, v in S["que"].most_common(12)], cuales=[[*k, v] for k, v in S["cuales"].items()])
        if mundo == "crafter":
            f.update(logros=m.logros(), causa=m.causa_diagnostico(), matados=int(m.jugador.achievements["defeat_zombie"]),
                     muere_dormida=S["dormia"], energia=int(m.jugador.inventory["energy"]))
        filas.append(f)
        legado = mem.legado(o.ciclo)
    return dict(mundo=mundo, regla=regla, linaje=l, vidas=filas, legado=legado if l <= 2 else None)

if __name__ == "__main__":
    t, R = time.time(), []
    T = [(m, r, l, int(v)) for m, r, n, v in (x.split(":") for x in sys.argv[2:]) for l in range(1, int(n) + 1)]
    with ProcessPoolExecutor(2) as p:
        for r in p.map(linaje, T):
            R.append(r)
            json.dump(R, open(sys.argv[1], "w"))
            print(r["mundo"], r["regla"], r["linaje"], f"{time.time() - t:.0f} s", flush=True)
    print("FIN cortados", sum(v["cortados"] for r in R for v in r["vidas"]))
