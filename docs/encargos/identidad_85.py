"""Encargo 85, prueba 1: identidad acto a acto y en el legado frente a la base (``origin/nucleo/sueno-ineludible``).

Dos vidas cortas por tarea y núcleo (semilla 3 y la 4 con la herencia de la 3): los actos elegidos, los ofrecidos en cada
latido y el legado. Se ejecuta desde la raíz de cada árbol y se comparan los dos JSON:

    python docs/encargos/identidad_85.py rama.json            # MiniGrid (KeyCorridorS3R2, UnlockPickup) y la pradera
    python docs/encargos/identidad_85.py rama_nh.json minihack  # Room-Monster-15x15 (hace falta minihack)
"""
import dataclasses, json, sys, time
sys.path.insert(0, ".")
from ida.core.latido import Organismo
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas

def mundo(n):
    if n.startswith("MiniGrid"):
        from ida.mundos.minigrid.adaptador import MundoMiniGrid
        return MundoMiniGrid(entorno=n, contrato=2)
    if n.startswith("MiniHack"):
        from ida.mundos.minihack import MundoMiniHack
        return MundoMiniHack(entorno=n, contrato=2)
    from ida.mundos.pradera import MundoPradera
    return MundoPradera(manual=False)

def vida(n, nucleo, semilla, latidos, legado=None):
    m = mundo(n)
    m.perfil = dataclasses.replace(m.perfil, nucleo=nucleo)
    m.reiniciar(semilla)
    mem = Memoria(m.perfil.memoria)
    if legado:
        mem.heredar(legado, m.perfil.mecanismos.tasa_herencia)
    org = Organismo(m, crear_sistemas(m.perfil), Arquetipo(), mem, Azar(semilla))
    org.ops_por_ms = 40.0
    t = []
    def anotar(o, onda):
        d = onda.reactiva.ef.get("Accion", {}).get("Accion")
        rep = onda.ev("Repertorio").get("repertorio")
        t.append([str(d.carga["verbo"]), str(d.carga["objetivo"]), repr(sorted((d.carga.get("origen") or {}).items()))] if d else None)
        t.append(sorted(a["clave"] for a in rep.carga["actos"]) if rep is not None else None)
    org.vivir(latidos, al_latir=anotar)
    return t, org.memoria.legado(org.ciclo)

out = {}
for n, lat in (("MiniGrid-KeyCorridorS3R2-v0", 150), ("MiniGrid-UnlockPickup-v0", 150),
               ("pradera", 300)) if len(sys.argv) < 3 else (("MiniHack-Room-Monster-15x15-v0", 150),):
    for nucleo in ("v2", "actual"):
        a = time.time()
        t1, leg = vida(n, nucleo, 3, lat)
        t2, leg2 = vida(n, nucleo, 4, lat, leg)   # segunda vida con la herencia de la primera
        out[f"{n}|{nucleo}"] = json.loads(json.dumps({"t": [t1, t2], "legado": [leg, leg2]}, default=repr, sort_keys=True))
        print(n, nucleo, len(t1) // 2, len(t2) // 2, round(time.time() - a, 1), "s", flush=True)
json.dump(out, open(sys.argv[1], "w"), sort_keys=True)
