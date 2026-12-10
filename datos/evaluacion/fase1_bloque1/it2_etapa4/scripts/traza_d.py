"""Traza de diagnóstico (no cambia IdA): estado de la creencia y del valor de la acción en las fases B, C y D."""
import sys, json
sys.path.insert(0, ".")
from herramientas import laboratorio as lab
from ida.nucleo.azar import Azar
from ida.nucleo.memoria.proposiciones import decaer
from ida.nucleo.vocabulario import Relacion, Verbo

mundo, cond, semilla, vidas = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
clase = {"camara": "dispensador", "minigrid": "caja"}[mundo]
espec = lab.leer_espec("extincion", mundo)
m = lab.mundo_extincion(espec, cond, mundo)
salida = []
for k in range(1, vidas + 1):
    az = Azar(semilla).derivar(k)
    marcas = {}
    def al_latir(o, onda):
        d = m.diagnostico()
        ens = d["ensayos"]
        fase = ens[-1]["fase"] if ens else "-"
        n_fase = sum(1 for e in ens if e["fase"] == fase)
        clave = (fase, n_fase)
        mem = o.memoria
        p = mem.saber.get((clase, Relacion.NUTRITIVO)) if hasattr(mem, "saber") else None
        if p is None:
            p = next((q for q in mem.saber.values() if q.sujeto == clase and q.relacion == Relacion.NUTRITIVO), None)
        if p is None or clave in marcas:
            return
        reloj = mem.reloj
        inh_dec, _ = decaer(p.inhibicion, p.t_inhibicion, reloj)
        cre = onda.ei("Creencia").get(f"{clase}|NUTRITIVO")
        marcas[clave] = {"paso": d["pasos"], "reloj": reloj, "c_exp": round(p.c_exp, 3), "inhib_guardada": round(p.inhibicion, 3),
                         "inhib_si_decayera": round(inh_dec, 4), "confianza": round(p.confianza, 3),
                         "estado": p.estado(0).name, "estado_onda": getattr(cre.carga.get("estado"), "name", None) if cre else None,
                         "valor_comer": round(mem.valor_accion(Verbo.COMER, clase), 3),
                         "respondio_ultimo": ens[-1]["respondio"] if ens else None}
    fila, org, mem = lab.vida_ida(m, az, espec, al_latir=al_latir, linaje=lab.MUNDOS_LAB[mundo][3])
    resp = "".join(("1" if e["respondio"] else "0") for e in m.diagnostico()["ensayos"])
    sel = {f"{f}{n}": v for (f, n), v in marcas.items() if (f, n) in {("A", 1), ("B", 1), ("B", 2), ("B", 3), ("B", 6), ("B", 16), ("D", 1), ("D", 2)} or f == "C"}
    salida.append({"vida": k, "respuestas": resp, "marcas": sel})
m.cerrar()
print(json.dumps(salida, indent=1, ensure_ascii=False))
