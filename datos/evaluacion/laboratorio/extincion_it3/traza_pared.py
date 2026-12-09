"""Paso 0b: traza del latido en que se confirma «pared NUTRITIVO» (extinción, sin asistir, línea base)."""
import copy, json, sys
RAIZ = sys.argv[1]
sys.path.insert(0, RAIZ); sys.path.insert(0, RAIZ + "/herramientas")
import laboratorio as L
from ida.nucleo.azar import Azar
from ida.nucleo.vocabulario import Relacion
from ida.mundos.minigrid.adaptador import clase_de_objeto

def celda(env, pos):
    o = env.grid.get(*pos)
    return clase_de_objeto(o) if o is not None else "vacio"

espec = L.leer_espec("extincion")
salida = []
for semilla in (31, 32):
    for cond in ("normal", "efecto_continuo", "pausa_corta", "sin_efecto"):
        m = L.mundo_extincion(espec, cond)
        original = m.ejecutar_primitivas
        prim_log = []
        def envolver(primitivas, m=m, original=original, prim_log=prim_log):
            b = m._base
            regs = []
            antes_ef = None
            for p in primitivas:
                regs.append({"primitiva": p, "pos": list(map(int, b.agent_pos)), "dir": int(b.agent_dir),
                             "delante_pos": list(map(int, b.front_pos)), "delante_antes": celda(b, b.front_pos)})
            ef = original(primitivas)
            for r in regs:
                r["delante_despues_pos_inicial"] = celda(b, tuple(r["delante_pos"]))
            prim_log.clear(); prim_log.extend(regs)
            return ef
        m.ejecutar_primitivas = envolver
        for k in range(1, 31):
            eventos = []
            def al_latir(o, onda, eventos=eventos, prim_log=prim_log, m=m):
                a = onda.ef("Accion").get("Accion")
                if a is None:
                    return
                c = a.carga
                d = c.get("delta", {}).get("alimentacion", 0.0)
                if c.get("sobre") == "pared" or (d > 0 and c.get("verbo").value != "COMER"):
                    obj = str(c.get("objetivo", ""))
                    ubic = o.ctx.ubicacion() if hasattr(o, "ctx") else None
                    ext = onda.ev("Exterocepcion")
                    pieza = ext.get(obj)
                    pos_obj = (pieza.carga.get("datos", {}) or {}).get("pos") if pieza is not None else None
                    misma = [{"id": e.id, "clase": e.clase, "lugar": e.rasgo("lugar"), "pos": (e.carga.get("datos", {}) or {}).get("pos"),
                              "creada": e.creada, "actualizada": e.actualizada}
                             for e in ext.values() if pos_obj is not None and (e.carga.get("datos", {}) or {}).get("pos") == pos_obj]
                    eventos.append({"latido": o.ciclo, "paso_entorno": m.t, "verbo": c["verbo"].value, "objetivo": obj, "clase": c.get("clase"),
                                    "sobre": c.get("sobre"), "primitivas": c.get("primitivas"), "delta": c.get("delta"),
                                    "exito": c.get("exito"), "origen": c.get("origen"), "motivo": c.get("motivo"),
                                    "pieza_objetivo": None if pieza is None else {"id": pieza.id, "clase": pieza.clase, "lugar": pieza.rasgo("lugar"),
                                                                                  "pos": pos_obj, "creada": pieza.creada, "actualizada": pieza.actualizada},
                                    "en_la_onda_misma_pos": misma, "entorno": list(prim_log),
                                    "ensayos_respondidos": sum(1 for x in m._base.ensayos if x["respondio"])})
            fila, org, mem = L.vida_ida(m, Azar(semilla).derivar(k), espec, plazo=40.0, al_latir=al_latir)
            p = mem.proposicion("pared", Relacion.NUTRITIVO)
            if p is not None or any(e["sobre"] == "pared" and e["delta"].get("alimentacion", 0) > 0 for e in eventos):
                salida.append({"semilla": semilla, "condicion": cond, "vida": k, "latidos_cortados": fila["latidos_cortados"],
                               "pared_nutritivo": None if p is None else round(p.confianza, 3), "saber_final": fila["saber_final"],
                               "eventos": [e for e in eventos if e["delta"].get("alimentacion", 0) > 0 or e["sobre"] == "pared"][:12]})
                print(semilla, cond, k, salida[-1]["pared_nutritivo"], flush=True)
        m.cerrar()
json.dump(salida, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=str)
