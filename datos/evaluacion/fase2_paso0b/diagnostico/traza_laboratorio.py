"""Diagnóstico del paso 0b (parte 2, H2): traza latido a latido de las vidas del piloto en el laboratorio de MiniGrid.

Solo lectura (como ``traza_camara.py``): no consume el azar. Se comprueba la identidad con ``encaje/piloto``.
Por latido de la muestra de los previos: posición y rumbo reales, W presentes, W vistas (posición, nutritivo, al
alcance), lugares contiguos con sus rasgos, estrategia ganadora, verbo, objetivo, motivo y primitivas, estrategias
activas, sorteos de ``Alimentarse`` y el estado de la memoria sobre la clase W.

Uso: traza_laboratorio.py NIVEL SEMILLA VIDAS SALIDA.json.gz
"""

import gzip
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import laboratorio as lab  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.vocabulario import Relacion, Verbo  # noqa: E402
from ida.sistemas.piezas import al_alcance, objetos  # noqa: E402
from traza_camara import catalogos  # noqa: E402


def main():
    nivel, semilla, vidas, salida = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
    espec = lrd.espec_piloto(lrd.leer_espec("minigrid"), nivel)
    m = lrd.crear_mundo(espec, "minigrid")
    clase = str(espec["mundo"]["clase_w"])
    out = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(semilla).derivar(k)
            lat = []
            est = {"alim": None}

            def al_latir(o, onda, lat=lat, est=est):
                if est["alim"] is None:
                    for cat in catalogos(o).values():
                        if cat.get("alimentarse") is not None:
                            est["alim"] = cat.get("alimentarse")
                base = m._base
                proto = base.protocolo
                if proto.fila is None or not proto.fila["previo"]:
                    return
                if proto.fase not in ("muestra", "cierre") and not (lat and lat[-1]["fase"] == "muestra"):
                    return
                ctx = o._ctx
                t = ctx.latido
                mem = ctx.memoria
                p = mem.proposicion(clase, Relacion.NUTRITIVO)
                reg = mem.registros.get((Verbo.COMER, clase))
                enc = est["alim"].__dict__.get("_encuentros", {})
                a = onda.ef("Accion").get("Accion")
                nombre, verbo = lrd.ganadora(onda)
                lugares = [x for x in ctx.onda.ev("Exterocepcion").values() if x.rasgo("lugar") >= 0.5]
                ws = [x for x in objetos(ctx) if x.clase == clase]
                lat.append({
                    "latido": t, "paso": proto.pasos, "fase": proto.fase, "ensayo": proto.fila["ensayo"],
                    "pos": [int(base.agent_pos[0]), int(base.agent_pos[1])], "dir": int(base.agent_dir),
                    "odo": list(m.odometria.posicion),
                    "w_presentes": [list(q) for q in base.w_presentes()],
                    "W_vista": [[x.id, list(x.carga.get("datos", {}).get("pos") or []), round(x.rasgo("proximidad"), 3),
                                 round(x.rasgo("nutritivo"), 3), al_alcance(x)] for x in ws],
                    "lugares": [[x.id, round(x.rasgo("nutritivo"), 3), round(x.rasgo("novedad"), 3),
                                 bool(x.carga.get("datos", {}).get("por_ver"))] for x in lugares],
                    "ganadora": nombre, "verbo": verbo,
                    "objetivo": a.carga.get("objetivo") if a is not None else None,
                    "motivo": a.carga.get("motivo") if a is not None else None,
                    "primitivas": list(a.carga.get("primitivas") or []) if a is not None else [],
                    "estrategias": [[e.sistema, e.carga["nombre"], str(e.carga.get("paso"))] for e in onda.estrategias.values()],
                    "sorteos_del_latido": {"|".join(map(str, kk)): v[1] for kk, v in enc.items() if v[0] == t},
                    "conf": round(p.confianza_en(t), 4) if p is not None else None,
                    "valor": round(mem.valor_accion(Verbo.COMER, clase, t), 4),
                    "refuerzos": reg.refuerzos if reg is not None else 0,
                    "hambre": round(ctx.soma.hambre(), 3),
                    "evaluados": [[e["motivo"], e["total"]] for e in onda.notas.get("evaluados", [])][:4],
                })

            fila, _, _ = lab.vida_ida(m, azar_k, espec, plazo=40.0, al_latir=al_latir, linaje=lab.MUNDOS_LAB["minigrid"][3])
            proto = m._base.protocolo
            out.append({"vida": k, "latidos": lat, "latidos_cortados": fila["latidos_cortados"],
                        "ensayos": [{kk: e.get(kk) for kk in ("ensayo", "previo", "cebadas", "recogidas", "anulado",
                                                              "dur_muestra", "inicio_muestra", "acceso_muestra",
                                                              "traslado_muestra")} for e in proto.ensayos],
                        "posiciones": [list(q) for q in m._base.posiciones], "inicio": list(m._base.inicio)})
            print(f"nivel {nivel} semilla {semilla} vida {k}: lat "
                  f"{[e['recogidas'][0]['latencia'] if e['recogidas'] else None for e in proto.ensayos]} "
                  f"cortados {fila['latidos_cortados']}", flush=True)
    finally:
        m.cerrar()
    with gzip.open(salida, "wt", encoding="utf-8") as f:
        json.dump({"nivel": nivel, "semilla": semilla, "vidas": out}, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
