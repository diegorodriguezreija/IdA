"""Tasas de los sintéticos de R2 (fase 2, paso 3; DISENO.md, B.2) antes de pasarlos por el aparato: los modelos reales de
``herramientas/laboratorio_sinteticos_rd.py`` sobre el horario real (``Protocolo``), sin geometría. Los tiempos son
aproximados: 8 pasos por recogida de la muestra y 12 por suceso (traslado incluido); la demora, la de la celda.
Uso: python sinteticos_rds.py [réplicas] [vidas] [variante]
"""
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
    p = Protocolo(traslado=True, **{k: cfg[k] for k in ("demora_larga", "ventana", "intervalo", "previos", "bloques",
                  "celdas_sucesos", "sucesos", "min_valiosos", "demora_tras_sucesos", "mantenimiento", "previos_x")})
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
            if comida and ok:
                m.suceso(pos, t)
        if f["con_sucesos"]:
            t += 4
        t = max(t, fin + e["d"]) + 4
        if not m.responde():
            continue
        el = []
        for c in m.orden(t):
            if len(el) == e["k"]:
                break
            t += POR_W
            ok = c in e["cebadas"]
            el.append({"pos": c, "acierto": ok})
            if ok:
                m.comer(c, t)
            else:
                m.error()
                if not m.sigue_tras_error():
                    break
        R = next((j for j, x in enumerate(el) if not x["acierto"]), len(el))
        f.update(elecciones=el, m=len(el), R=R, omision=not el, censurada=R == len(el) < e["k"])
    return filas


if __name__ == "__main__":
    R, V = int(sys.argv[1]) if len(sys.argv) > 1 else 100, int(sys.argv[2]) if len(sys.argv) > 2 else 120
    espec = lrd.leer_espec("minigrid", lrd.PRUEBA_SUCESOS)
    if len(sys.argv) > 3:
        espec = lrd.aplicar_variante(espec)
    celdas, e = espec["mundo"]["config"]["celdas_sucesos"], espec["estadistica"]
    print(f"{R} réplicas × {V} vidas; (b) frente a la base sin memoria; celdas {celdas}")
    for a in espec["sinteticos"]["agentes"]:
        n = {"b_cortas": 0, "b_largas": 0}
        d = {"b_cortas": [], "b_largas": []}
        for r in range(R):
            v, b = ([est.rds_vida(vida(x, espec, r * 1000 + i, random.Random(f"{x}{r}.{i}")), celdas) for i in range(V)]
                    for x in (a, rd.BASE_RD))
            res = est.rds_resumen(v, b, celdas, e)
            for m in n:
                n[m] += res[m]["pasa"]
                d[m].append(res[m]["delta_media"])
        print(f"{a:16s} " + " | ".join(f"{m}: ΔK_R {sum(d[m]) / R:+.2f}, pasa {n[m]}/{R}, esperado "
              f"{'sí' if espec['esperado'][m][a] else 'no'}" for m in n))
