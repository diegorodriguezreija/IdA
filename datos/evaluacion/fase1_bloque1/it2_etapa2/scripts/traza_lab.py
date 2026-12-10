"""Etapa 2b (opciones: --ventana N, la de la iteración 1 era 8; --lista 4,5; --conds normal,pausa_corta; --sin-recordar): qué produce las respuestas de IdA (sin R2) al empezar D en el laboratorio de MiniGrid.
Uso: python traza_lab.py RAIZ SEMILLA VIDAS SALIDA [--asistida] [--ablacion sin_r2]"""
import json, sys, collections
raiz, semilla, vidas, salida = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
asistida = "--asistida" in sys.argv
abl = sys.argv[sys.argv.index("--ablacion") + 1] if "--ablacion" in sys.argv else None
sys.path.insert(0, raiz); sys.path.insert(0, raiz + "/herramientas")
import laboratorio as lab
from evaluar_minigrid import _origen
from ida.nucleo.azar import Azar
espec = lab.leer_espec("extincion")
if "--ventana" in sys.argv:
    espec["mundo"]["config"]["ventana"] = int(sys.argv[sys.argv.index("--ventana") + 1])
lista = [int(x) for x in sys.argv[sys.argv.index("--lista") + 1].split(",")] if "--lista" in sys.argv else list(range(1, vidas + 1))
cambios = lab.aplicar_ablacion(abl)
if "--sin-recordar" in sys.argv:   # intervención de diagnóstico (no es una ablación del encargo)
    from ida.s2.reaccionar.estrategias.recordar_comida import RecordarComida
    RecordarComida.elegible = lambda self, ctx, impulso, intensidad: False
manual = lab.leer_manual_asistido(espec) if asistida else None
res = {"ablacion": abl, "asistida": asistida, "semilla": semilla, "condiciones": {}}
for cond in (sys.argv[sys.argv.index("--conds") + 1].split(",") if "--conds" in sys.argv else ("normal", "pausa_corta", "sin_efecto")):
    m = lab.mundo_extincion(espec, cond + ("_asistida" if asistida else ""))
    lab.aplicar_perfil(m, cambios)
    vidas_res = []
    for k in lista:
        estado = {"resp": 0, "ultimo": None, "respuestas": [], "inicioD": None, "D0": None}
        def hook(o, onda, estado=estado, m=m):
            a = onda.ef("Accion").get("Accion")
            if a is not None and a.carga.get("verbo") is not None:
                c = a.carga
                estado["ultimo"] = {"origen": _origen(onda, a), "clase": c.get("clase"), "motivo": str(c.get("motivo", ""))[:80]}
            ens = m.diagnostico()["ensayos"]
            n = sum(1 for e in ens if e["respondio"])
            if ens and ens[-1]["fase"] == "D" and estado["D0"] is None:
                mem = o.memoria
                saber = {f"{p.sujeto} {p.relacion.name}": [round(float(p.confianza), 3), round(float(getattr(p, "inhibicion", 0.0)), 3)]
                         for p in mem.saber.values() if p.sujeto == "caja"}
                env = m.env.unwrapped
                estado["D0"] = {"paso": m.diagnostico()["pasos"], "pos": [int(x) for x in env.agent_pos], "dir": int(env.agent_dir), "saber_caja": saber,
                                "ultimo": estado["ultimo"]}
            if ens and ens[-1]["fase"] == "D" and len(ens) != estado.get("n_ens"):
                env = m.env.unwrapped
                estado["n_ens"] = len(ens)
                estado.setdefault("aperturas", []).append([ens[-1]["ensayo_fase"], [int(x) for x in env.agent_pos], int(env.agent_dir)])
            if n > estado["resp"]:
                e = [x for x in ens if x["respondio"]][-1]
                estado["respuestas"].append({"fase": e["fase"], "ensayo_fase": e["ensayo_fase"], "latencia": e["latencia"],
                                             **(estado["ultimo"] or {}),
                                             "saber_caja": {f"{p.sujeto} {p.relacion.name}": round(float(p.confianza), 3)
                                                            for p in o.memoria.saber.values() if p.sujeto == "caja"}})
                estado["resp"] = n
        fila, org, mem = lab.vida_ida(m, Azar(semilla).derivar(k), espec, manual=manual, plazo=40, al_latir=hook)
        resp = "".join(("1" if e["respondio"] else "0") for e in m.diagnostico()["ensayos"])
        print(cond, k, resp, fila["latidos_cortados"], flush=True)
        vidas_res.append({"vida": k, "resp": resp, "cortados": fila["latidos_cortados"], "D0": estado["D0"],
                          "respuestas": estado["respuestas"], "aperturas": estado.get("aperturas", []), "acciones": fila["acciones"]})
    m.cerrar()
    res["condiciones"][cond] = vidas_res
with open(salida, "w", encoding="utf-8") as f:
    json.dump(res, f, ensure_ascii=False, indent=1)
