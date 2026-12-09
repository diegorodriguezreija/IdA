"""Paso 0b: cada env.step del latido decisivo, primitiva a primitiva (vidas 31/1 y 32/22, condición normal)."""
import json, sys
RAIZ = sys.argv[1]
sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/herramientas")
import laboratorio as L
from ida.nucleo.azar import Azar
from ida.mundos.minigrid.adaptador import clase_de_objeto

def celda(env, pos):
    o = env.grid.get(*pos)
    return clase_de_objeto(o) if o is not None else "vacio"

espec = L.leer_espec("extincion")
salida = {}
for semilla, k, lat in ((31, 1, 63), (32, 22, 40)):
    m = L.mundo_extincion(espec, "normal")
    pasos = []
    orig_reiniciar = m.reiniciar
    def reiniciar(s, m=m, pasos=pasos, orig=orig_reiniciar):
        orig(s)
        b = m._base
        step0 = b.step
        def step(accion, b=b, step0=step0):
            r = {"step_count": int(b.step_count), "accion": int(accion), "pos": list(map(int, b.agent_pos)), "dir": int(b.agent_dir),
                 "delante_pos": list(map(int, b.front_pos)), "delante_antes": celda(b, b.front_pos), "nivel_antes": round(b.nivel, 3)}
            out = step0(accion)
            r.update({"pos_despues": list(map(int, b.agent_pos)), "dir_despues": int(b.agent_dir), "delante_pos_despues": list(map(int, b.front_pos)),
                      "delante_despues": celda(b, b.front_pos), "comedero_antes_de_accion": None, "nivel_despues": round(b.nivel, 3)})
            pasos.append(r)
            return out
        b.step = step
    m.reiniciar = reiniciar
    eventos = []
    def al_latir(o, onda):
        a = onda.ef("Accion").get("Accion")
        if a is not None and o.ciclo in (lat - 1, lat):
            c = a.carga
            eventos.append({"latido": o.ciclo, "verbo": c["verbo"].value, "objetivo": c["objetivo"], "sobre": c.get("sobre"),
                            "primitivas": c.get("primitivas"), "delta": c.get("delta"), "pasos_hasta_ahora": len(pasos)})
    L.vida_ida(m, Azar(semilla).derivar(k), espec, plazo=40.0, al_latir=al_latir)
    ens = [e for e in m._base.ensayos if e["respondio"]]
    ventanas = m._base.ventanas[:12]
    m.cerrar()
    fin = eventos[-1]["pasos_hasta_ahora"]
    salida[f"{semilla}_{k}"] = {"eventos": eventos, "pasos_del_latido": pasos[fin - len(eventos[-1]["primitivas"]):fin],
                                "paso_previo": pasos[fin - len(eventos[-1]["primitivas"]) - 1], "ensayos_respondidos": ens, "ventanas": ventanas}
print(json.dumps(salida, ensure_ascii=False, indent=1, default=str))
json.dump(salida, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
