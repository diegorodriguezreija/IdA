"""Parte D del encargo 39 (DISENO.md, §7): la potencia de (b) en las largas del paso 4 con el giro arreglado. Sin IdA y sin
semillas nuevas: el simulador del paso 4 (``sim_p4.py``, tal como está en ``conducta/consolidacion``, ``8243a7b5``) con sus
mismas 10 series de semillas de simulación.

Entradas, medidas en la prueba del paso 4 (``m/paso4``), sin ajustar nada a +1,267:
- codificación: sucesos valiosos registrados / comidas que alimentaron;
- calma: latidos de calma / latidos. Las tres probabilidades por situación del simulador se escalan por un mismo factor, el
  que iguala la fracción simulada a la medida;
- giro: probabilidad de quedarse girando tras la elección j de una respuesta sin errores, por celda y j, en la rama y en el
  paso 3. Las 472 respuestas que agotan la ventana iban sin ningún error. Quien gira no hace más elecciones.

Uso: potencia_giro.py mide <copia del paso 4> <entradas.json>
     potencia_giro.py simula <copia del paso 4> <entradas.json> <réplica 0-9> <vidas> <salida.json>
     potencia_giro.py resume <entradas.json> <carpeta de salidas> <salida.json>"""
import collections
import glob
import gzip
import inspect
import json
import os
import random
import statistics as st
import sys

LARGAS = ("2,300,5", "4,300,5")
MEDIDO = 1.267


def mide(copia, sal):
    out = {}
    for g in ("rama", "paso3"):
        lat, com, gira, llega = 0, 0, collections.Counter(), collections.Counter()
        for s in (31, 32):
            with gzip.open(os.path.join(copia, "datos/evaluacion/fase2_paso4/m/paso4", g, f"rds_ida_{s}.json.gz")) as f:
                vidas = json.load(f)["vidas_filas"]
            for v in vidas:
                lat += v["latidos"]
                for e in v["ensayos"]:
                    com += len(e["recogidas"]) + sum(x["acierto"] for x in e["elecciones"]) + sum(
                        bool(x["comida"]) and x["valioso"] for x in e.get("sucesos") or [])
                    if e["previo"] or e["anulado"] or not e["m"]:
                        continue
                    c = f"{e['k']},{300 if e['d'] > 100 else e['d']},{5 if e['con_sucesos'] else 0}"
                    for j in range(1, len(e["elecciones"]) + 1):
                        if not all(x["acierto"] for x in e["elecciones"][:j]) or j == e["k"]:
                            break
                        llega[f"{c};{j}"] += 1
                        gira[f"{c};{j}"] += bool(e["censurada"]) and j == len(e["elecciones"])
                    if e["censurada"]:
                        assert all(x["acierto"] for x in e["elecciones"]), "una respuesta que gira llevaba un error"
        cont = [json.load(open(os.path.join(copia, "datos/evaluacion/fase2_paso4/m/paso4", g, f"cont_{s}.json"), encoding="utf-8")) for s in (31, 32)]
        out[g] = {"latidos": lat, "codificacion": sum(x["sucesos_valioso"] for x in cont) / com, "calma": sum(x.get("latidos_de_calma", 0) for x in cont) / lat,
                  "giros": sum(gira.values()), "giro": {k: gira[k] / n for k, n in sorted(llega.items())}}
    with open(sal, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


def simulador(copia):
    sys.path.insert(0, os.path.join(copia, "datos/evaluacion/fase2_paso4/sim"))
    import sim_p4 as P
    fuente = inspect.getsource(P.vida)
    viejo = "            r = o.latido(W, pres, inicio=pri); pri = False\n            if r is not None:\n                if r not in pos:"
    assert fuente.count(viejo) == 1
    nuevo = ("            if len(el) > mirado:\n                mirado = len(el)\n"
             "                if GIRO and all(x in pos for x in el) and azar_giro.random() < GIRO.get(f\"{k},{d:g},{e};{len(el)}\", 0.0):\n"
             "                    o.situacion = 'operandos'; o.esperar(max(0, S.g.ventana(k) - (o.t - t0))); o.situacion = None\n"
             "                    f['gira'] = True\n                    break\n")
    fuente = fuente.replace(viejo, nuevo + viejo)
    inicio = "        pres, t0, pri, el, opi, epi, err = set(range(S.N)), o.t, True, [], 0, 0.0, 0\n"
    assert fuente.count(inicio) == 1
    fuente = fuente.replace(inicio, inicio + "        mirado = 0\n")
    fuente = fuente.replace("    filas, prev, (pre, pr)", "    azar_giro = random.Random(f'{sem}.giro')\n    filas, prev, (pre, pr)", 1)
    fin = "    out[\"latidos\"] = o.t\n"
    assert fuente.count(fin) == 1
    fuente = fuente.replace(fin, fin + "    out['giran'] = sum(bool(f.get('gira')) for f in filas)\n"
                            "    out['sin_acabar'] = sum('KR' in f and f.get('n_el', f['c'][0]) < f['c'][0] and not f.get('gira') for f in filas)\n"
                            "    out['validas'] = sum('KR' in f for f in filas)\n")
    fuente = fuente.replace("opi=opi, epi=epi, err=err)", "opi=opi, epi=epi, err=err, n_el=len(el))", 1)
    P.GIRO = None
    exec(compile(fuente, "sim_p4.vida con giro", "exec"), P.__dict__)
    return P


def cuenta_calma(P):
    """Latidos en que el simulador da calma, sin tocar su azar: se deduce de los repasos y de lo que espera por repasar."""
    n = [0.0, 0]
    tiempo = P.Almacen.tiempo

    def t(self, ahora, rng, sin_w):
        if self.fase is not None:
            n[0] += self.calma[self.fase]; n[1] += 1
        tiempo(self, ahora, rng, sin_w)
    P.Almacen.tiempo = t
    return n


def simula(copia, ent, r, V, sal):
    P = simulador(copia)
    with open(ent, encoding="utf-8") as f:
        E = json.load(f)
    P.PAR["NU"] = 2
    cal = P.CAL[2]["calma"]
    base = dict(cal)
    n = cuenta_calma(P)                                   # la calma del simulador sin recalibrar, en 20 vidas
    for i in range(20):
        P.vida("p4", (7000 + r) * 100000 + i, "ep")
    factor = E["rama"]["calma"] / (n[0] / n[1])
    cal.update({k: v * factor for k, v in base.items()})
    cod = E["rama"]["codificacion"]
    assert cod == 1.0, "con menos del 100 % hay que pasar codifica al almacén"
    res = {"factor_calma": factor, "calma_sim_antes": n[0] / n[1]}
    for a in ("p3", "p4"):
        for con in (False, True):
            P.GIRO = E["paso3" if a == "p3" else "rama"]["giro"] if con else None
            vs = [P.vida(a, (7000 + r) * 100000 + i, "ep") for i in range(V)]
            res[f"{a}_{'con' if con else 'sin'}"] = [{"KR": v["KR"], "giran": v["giran"], "sin_acabar": v["sin_acabar"], "validas": v["validas"],
                                                      "pi": v["pi"], "latidos": v["latidos"]} for v in vs]
    with open(sal, "w", encoding="utf-8") as f:
        json.dump(res, f)


def resume(ent, carpeta, sal):
    from scipy.stats import wilcoxon
    with open(ent, encoding="utf-8") as f:
        E = json.load(f)
    js = [json.load(open(f, encoding="utf-8")) for f in sorted(glob.glob(os.path.join(carpeta, "sim_*.json")))]
    b = {}
    for con in ("con", "sin"):
        b[con] = [st.mean(x["KR"][c] - y["KR"][c] for c in LARGAS) for j in js for x, y in zip(j["p4_" + con], j["p3_" + con], strict=True)
                  if None not in [z["KR"][c] for z in (x, y) for c in LARGAS]]
    P1, P0 = st.mean(b["con"]), st.mean(b["sin"])
    R = max(0.0, P1 - MEDIDO)
    ee = st.stdev(b["sin"]) / len(b["sin"]) ** 0.5
    rng = random.Random(0)                               # solo para remuestrear las vidas ya simuladas

    def potencia(resta, n=360, B=2000):
        uni = ins = 0
        for _ in range(B):
            d = [x - resta - 1.25 for x in rng.choices(b["sin"], k=n)]
            m = st.mean(d)
            uni += int(m > 0 and wilcoxon(d, alternative="greater").pvalue < 0.01)
            ins += int(m > 0 and wilcoxon(d).pvalue < 0.01)
        return {"unilateral": uni / B, "regla_del_instrumento": ins / B}
    out = {"medido": MEDIDO, "vidas_simuladas": len(b["sin"]), "factor_calma": [round(j["factor_calma"], 4) for j in js],
           "P1_con_giro": P1, "P0_sin_giro": P0, "error_estandar": ee, "R_no_explicado": R, "prediccion_conservadora": P0 - R, "dt_por_vida": st.stdev(b["sin"]),
           "K_R": {a: {c: st.mean(v["KR"][c] for j in js for v in j[a] if v["KR"][c] is not None) for c in js[0]["p4_con"][0]["KR"]} for a in ("p4_con", "p4_sin", "p3_con", "p3_sin")},
           "tasa_de_giro_simulada": {a: sum(v["giran"] for j in js for v in j[a]) / sum(v["validas"] for j in js for v in j[a]) for a in ("p4_con", "p3_con")},
           "sin_acabar_por_otra_causa": {a: sum(v["sin_acabar"] for j in js for v in j[a]) / sum(v["validas"] for j in js for v in j[a]) for a in ("p4_sin", "p3_sin")},
           "potencia_conservadora": potencia(R), "potencia_sin_restar": potencia(0.0)}
    out["sensibilidad"] = {f"{P0 - R + x:+.3f}": potencia(R - x, B=1000) for x in (-0.02, -0.01, 0.01, 0.02, 0.03, 0.04)}
    out["llega_al_80"] = bool(out["potencia_conservadora"]["unilateral"] >= 0.80)
    print(json.dumps(out, indent=1, ensure_ascii=False)); print("medidas:", {g: {k: v for k, v in E[g].items() if k != "giro"} for g in E})
    with open(sal, "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, ensure_ascii=False)


if __name__ == "__main__":
    a = sys.argv[2:]
    if sys.argv[1] == "mide":
        mide(*a)
    elif sys.argv[1] == "simula":
        simula(a[0], a[1], int(a[2]), int(a[3]), a[4])
    else:
        resume(*a)
