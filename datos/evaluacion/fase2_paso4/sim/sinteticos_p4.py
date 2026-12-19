"""Tasas de los sintéticos de R2 del paso 4 antes de pasarlos por el aparato: los modelos reales de
``herramientas/laboratorio_sinteticos_rd.py`` sobre el horario real, sin geometría (como ``fase2_paso3/sim/sinteticos_rds.py``,
con los mismos tiempos aproximados y con los sucesos vacíos y los errores avisados al modelo).
Uso: python sinteticos_p4.py [réplicas] [vidas]"""
import os
import random
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas")]
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
import laboratorio_sinteticos_rd as rd  # noqa: E402
from ida.mundos.respuesta_demorada import Protocolo  # noqa: E402

POR_W, POR_X = 8, 12


def vida(nombre, espec, semilla, rng):
    cfg, s = espec["mundo"]["config"], espec["sinteticos"]
    p = Protocolo(traslado=True, **{k: cfg[k] for k in ("demora_larga", "ventana", "intervalo", "previos", "bloques", "celdas_sucesos",
                                                        "sucesos", "min_valiosos", "demora_tras_sucesos", "mantenimiento", "previos_x")})
    p.reiniciar(semilla)
    m = rd.modelo(nombre, rng, float(s["tau_decaimiento"]), str(s["criterio"]), float(s["horizonte"]))
    t, filas, previas = 0, [], []
    for e in p.plan:
        t += 12
        if e["clase"] == "X":
            t += POR_X
            m.suceso(e["cebadas"][0], t)
            continue
        m.nuevo_ensayo()
        orden = list(e["cebadas"]); rng.shuffle(orden)
        anulado = False
        for c in orden:
            if m.falla_muestra():
                anulado = True
                continue
            t += POR_W
            m.comer(c, t)
        fin = t
        f = {"previo": e["previo"], "k": e["k"], "d": e["d"], "con_sucesos": e.get("con_sucesos", False), "cebadas": e["cebadas"],
             "previas": previas, "sucesos": [], "anulado": anulado, "m": 0, "omision": True, "censurada": False, "valor_W": None}
        previas = list(e["cebadas"])
        filas.append(f)
        if anulado or e["previo"]:
            continue
        for pos, ok in e.get("sucesos", []):
            t += POR_X
            comida = rng.random() >= rd.P_FALLO
            f["sucesos"].append({"pos": pos, "valioso": ok, "comida": comida})
            if comida:
                (m.suceso(pos, t) if ok else m.nulo(-1 - pos, t))
        t = max(t + 4 * f["con_sucesos"], fin + e["d"]) + 4
        if not m.responde():
            continue
        el = []
        for c in m.orden(t)[:e["k"]]:
            t += POR_W
            ok = c in e["cebadas"]
            el.append({"pos": c, "acierto": ok})
            if ok:
                m.comer(c, t)
            else:
                m.nulo(c, t); m.error()
        R = next((j for j, x in enumerate(el) if not x["acierto"]), len(el))
        f.update(elecciones=el, m=len(el), R=R, omision=not el, censurada=R == len(el) < e["k"])
    return filas


if __name__ == "__main__":
    R, V = int(sys.argv[1]) if len(sys.argv) > 1 else 50, int(sys.argv[2]) if len(sys.argv) > 2 else 120
    espec = lrd.leer_espec("minigrid", lrd.PRUEBA_CONSOLIDACION)
    celdas, e, papel = espec["mundo"]["config"]["celdas_sucesos"], espec["estadistica"], espec["firmas"]
    n, d = {}, {}
    for r in range(R):
        vs = {a: [est.rds_vida(vida(a, espec, r * 1000 + i, random.Random(f"{a}{r}.{i}")), celdas) for i in range(V)]
              for a in [*espec["sinteticos"]["agentes"], rd.BASE_RD]}
        for a in espec["sinteticos"]["agentes"]:
            res = est.rdc_resumen(vs[a], vs[papel["base"]], vs[papel["lesion"]], vs[papel["control"]], celdas, e)
            for m in est.RDC_VEREDICTOS:
                n[a, m] = n.get((a, m), 0) + res["veredictos"][m]
            for m in est.RDC_MEDIDAS:
                d.setdefault((a, m), []).append(res[m]["media"])
    print(f"{R} réplicas × {V} vidas; sucesos {espec['mundo']['config']['sucesos']}; lesión = {papel['lesion']}, control = {papel['control']}")
    for a in espec["sinteticos"]["agentes"]:
        print(f"{a:17s}" + " | ".join(f"{m} {sum(d[a, 'interaccion' if m == 'disociacion' else m]) / R:+.2f}, {n[a, m]}/{R} (esperado "
                                      f"{'sí' if espec['esperado'][m][a] else 'no'})" for m in est.RDC_VEREDICTOS))
