"""Medición del prototipo 80. Uso, desde la raíz del repositorio con el parche aplicado: python medir_80.py SALIDA.json [procesos]"""
import collections, dataclasses, json, os, sys, time
from concurrent.futures import ProcessPoolExecutor
sys.path.insert(0, os.getcwd())
AZAR = ("s1", "s2", "s3", "aprender", "peligro")
COND = {"ida": {}, "sin_aprender": dict(sin=("aprender",)), "azar": dict(sin=AZAR, exp=False, her=False), "anterior": dict(nucleo="actual"),
        "sin_rastro": dict(sin=("rastro",)), "sin_relaciones": dict(sin=("relaciones",)), "sin_herencia": dict(her=False)}
BASE, LINAJES, VIDAS, TOPE = 7010, 16, 60, 1000

def linaje(a):
    from ida.core.latido import Organismo
    from ida.mundos.minimo import MundoMinimo
    from ida.mundos.snake import MundoSnake
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas
    mundo, cond, l = a
    c = COND[cond]
    m = MundoMinimo() if mundo == "minimo" else MundoSnake(simulado=True)
    m.perfil = dataclasses.replace(m.perfil, nucleo=c.get("nucleo", "v2"), nucleo_sin=c.get("sin", ()))
    base, legado, filas = Azar(BASE).derivar(l), {}, []
    for g in range(1, VIDAS + 1):
        az = base.derivar(g)
        m.reiniciar(az.semilla)
        mem = Memoria(m.perfil.memoria)
        if legado:
            mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
        o = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), mem, az, con_experiencia=c.get("exp", True))
        o.ops_por_ms = 40.0
        actos = collections.Counter()
        n = o.vivir(TOPE, lambda _, w: actos.update([w.notas.get("elegido") or w.ef("Accion")["Accion"].carga["verbo"].value]))
        filas.append(dict(vida=g, latidos=n, puntos=m.puntuacion().get("puntos", m.puntuacion().get("bayas")), actos=dict(actos),
                          setas=m.puntuacion().get("setas"), causa=o.causa_muerte or getattr(m, "causa_muerte", None),
                          ali=o.soma.alimentacion, cortados=o.contadores["guillotinas"]))
        legado = mem.legado(o.ciclo) if c.get("her", True) else {}
    return dict(mundo=mundo, cond=cond, linaje=l, vidas=filas, legado=legado if l <= 3 else None)

if __name__ == "__main__":
    t = time.time()
    J = [(w, c, l) for c in sorted(COND, key=lambda c: c == "anterior") for w in ("minimo", "snake") for l in range(1, LINAJES + 1)]
    with ProcessPoolExecutor(int(sys.argv[2]) if len(sys.argv) > 2 else 2) as p:
        R = []
        for r in p.map(linaje, J):
            R.append(r)
            json.dump(R, open(sys.argv[1], "w"))
            print(r["mundo"], r["cond"], r["linaje"], f"{time.time() - t:.0f} s", flush=True)
    print(f"{len(R)} linajes, {time.time() - t:.0f} s, cortados {sum(v['cortados'] for r in R for v in r['vidas'])}")
