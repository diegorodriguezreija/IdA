"""Etapa 2b: detalle por latido alrededor del principio de D (una vida). Uso: RAIZ SEMILLA VIDA COND VENTANA SALIDA"""
import json, sys
raiz, semilla, vida, cond, ventana, salida = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4], int(sys.argv[5]), sys.argv[6]
sys.path.insert(0, raiz); sys.path.insert(0, raiz + "/herramientas")
import laboratorio as lab
from evaluar_minigrid import _origen
from ida.nucleo.azar import Azar
espec = lab.leer_espec("extincion"); espec["mundo"]["config"]["ventana"] = ventana
lab.aplicar_ablacion("sin_r2")
m = lab.mundo_extincion(espec, cond)
filas = []
def hook(o, onda):
    a = onda.ef("Accion").get("Accion")
    if a is None or a.carga.get("verbo") is None:
        return
    d = m.diagnostico(); c = a.carga
    env = m.env.unwrapped
    ali = [p.carga for p in onda.ei("Estado").values()] if hasattr(onda, "ei") else []
    filas.append({"paso": d["pasos"], "pos": list(map(int, env.agent_pos)), "dir": int(env.agent_dir), "nivel": round(env.nivel, 2),
                  "comedero": env._abierta is not None, "origen": _origen(onda, a), "clase": c.get("clase"),
                  "motivo": str(c.get("motivo", ""))[:70], "hambre": round(float(o.soma.hambre()) if hasattr(o, "soma") else -1, 3),
                  "ensayos": len(d["ensayos"]),
                  "propuestas": sorted({_origen(onda, x) + " " + str(round(float(x.fuerza if hasattr(x, "fuerza") else 0), 2)) for k, x in onda.ef("Accion").items() if k != "Accion" and x.carga.get("verbo") is not None}),
                  "estrategias": sorted({str(x.carga.get("nombre")) for x in onda.ei("Estrategia").values()}), "fase": d["ensayos"][-1]["fase"] if d["ensayos"] else None})
fila, org, mem = lab.vida_ida(m, Azar(semilla).derivar(vida), espec, plazo=40, al_latir=hook)
json.dump(filas, open(salida, "w", encoding="utf-8"), ensure_ascii=False, indent=0)
print("".join("1" if e["respondio"] else "0" for e in m.diagnostico()["ensayos"]))
