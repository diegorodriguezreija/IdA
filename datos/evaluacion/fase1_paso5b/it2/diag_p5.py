"""Paso 5b, iteración 2, tarea 1: diagnóstico de P5 sobre los datos ya medidos (sin medir de nuevo).

Uso: python diag_p5.py <carpeta_rama> <carpeta_main> <salida.json>
(rama: datos/evaluacion/fase1_paso5b/animales; main: .../extincion_main; los sintéticos «azar» de la rama sirven para los
dos, porque no pasan por Alimentarse).

Hambre de un ensayo: ``Soma.hambre()`` = max(0, (70 − alimentación) / 70) (ida/nucleo/soma.py:47), con la alimentación al
abrirse la ventana (``alimentacion_inicio``) o al responder (``alimentacion_respuesta``). En la prueba de extinción hay una
sola necesidad, así que el primer contacto usa ``Soma.hambre()`` (no la intensidad de un impulso).

CRITERIO DE 2b, FIJADO ANTES DE EJECUTAR ESTE SCRIPT (commit propio antes de correrlo):
- Adquisición con el hambre igualada (laboratorio, la firma del instrumento es A_fin(normal) − A_fin(azar)): regresión
  lineal por ensayo sobre los 4 últimos ensayos de A de la condición normal, agentes X y azar juntos:
      respondio = a + b · [agente es X] + c · hambre_inicio.
  b es la adquisición con el hambre como covariable. IC 99 % (el alfa de la especificación, 0,01) por bootstrap de
  conglomerados: se remuestrean las vidas (las 60, emparejadas por semilla e índice entre X y el azar), 2000 réplicas,
  semilla 20261212, percentiles.
- «Desaparece con el hambre igualada» ⇔ el IC 99 % de b de ``ida_sin_r11`` en la rama contiene el 0 (o queda por debajo).
  Si desaparece: rama A del árbol del director. Si no: rama B (parar).
- Información (no decide): la misma diferencia por estratos de hambre (quintiles de los ensayos juntos, media de las
  diferencias por estrato ponderada por la media armónica de los tamaños) y la correlación respuesta–hambre dentro de la
  vida (ensayos de A de la condición normal, centrados por vida). En la cámara, además, la subida A_fin − A_ini con el
  hambre como covariable (respondio = a + b · [ensayo de A_fin] + c · hambre, ensayos de A_ini y A_fin de X).
- 1c: por vida de la condición normal, el paso del primer contacto con el comedero/dispensador y la tasa de respuesta en los
  ensayos de A que empiezan después de él.
"""
import gzip
import json
import os
import random
import statistics as st
import sys

R, M, SAL = sys.argv[1], sys.argv[2], sys.argv[3]
B, SEMILLA, Z = 2000, 20261212, 0.99


def hambre(a):
    return None if a is None else max(0.0, (70.0 - float(a)) / 70.0)


def vidas(carpeta, nombre, cond="normal"):
    out = []
    for s in (31, 32):
        d = json.load(gzip.open(os.path.join(carpeta, f"{nombre}_{s}.json.gz"), "rt", encoding="utf-8"))
        for k, v in enumerate(d["condiciones"][cond]):
            out.append({"id": (s, k), "ensayos": v["ensayos"], "primer_contacto": v.get("primer_contacto")})
    return out


def ensayos_A(v):
    return [e for e in v["ensayos"] if e["fase"] == "A"]


def ols(filas):
    """Mínimos cuadrados con numpy si está; si no, ecuaciones normales a mano (3 coeficientes)."""
    import numpy as np
    X = np.array([f[0] for f in filas], dtype=float)
    y = np.array([f[1] for f in filas], dtype=float)
    beta, *_ = np.linalg.lstsq(X, y, rcond=None)
    return beta


def ic(valores):
    v = sorted(valores)
    lo, hi = v[int((1 - Z) / 2 * len(v))], v[int((1 + Z) / 2 * len(v)) - 1]
    return [round(lo, 4), round(hi, 4)]


def adq_ajustada(vx, va):
    """b de respondio ~ [X] + hambre en los 4 últimos ensayos de A; y bootstrap por vidas emparejadas."""
    ia = {v["id"]: v for v in va}
    pares = [(v, ia[v["id"]]) for v in vx if v["id"] in ia]

    def filas(ps):
        f = []
        for x, a in ps:
            for e in ensayos_A(x)[-4:]:
                f.append(([1.0, 1.0, hambre(e["alimentacion_inicio"])], 1.0 if e["respondio"] else 0.0))
            for e in ensayos_A(a)[-4:]:
                f.append(([1.0, 0.0, hambre(e["alimentacion_inicio"])], 1.0 if e["respondio"] else 0.0))
        return f

    b = ols(filas(pares))
    rnd = random.Random(SEMILLA)
    bs = [ols(filas([rnd.choice(pares) for _ in pares]))[1] for _ in range(B)]
    sin_ajuste = st.mean(sum(e["respondio"] for e in ensayos_A(x)[-4:]) / 4 - sum(e["respondio"] for e in ensayos_A(a)[-4:]) / 4
                         for x, a in pares)
    return {"b_agente": round(float(b[1]), 4), "c_hambre": round(float(b[2]), 4), "ic99_b": ic([float(x) for x in bs]),
            "sin_ajuste_A_fin_menos_azar": round(sin_ajuste, 4), "desaparece": ic([float(x) for x in bs])[0] <= 0.0}


def estratos(vx, va, n=5):
    xs = [(hambre(e["alimentacion_inicio"]), e["respondio"]) for v in vx for e in ensayos_A(v)[-4:]]
    az = [(hambre(e["alimentacion_inicio"]), e["respondio"]) for v in va for e in ensayos_A(v)[-4:]]
    todos = sorted(h for h, _ in xs + az)
    cortes = [todos[int(i * len(todos) / n)] for i in range(1, n)]

    def q(h):
        return sum(h > c for c in cortes)
    num = den = 0.0
    por = []
    for i in range(n):
        a = [r for h, r in xs if q(h) == i]
        b = [r for h, r in az if q(h) == i]
        if a and b:
            w = 2 / (1 / len(a) + 1 / len(b))
            d = sum(a) / len(a) - sum(b) / len(b)
            num += w * d
            den += w
            por.append({"estrato": i, "n_x": len(a), "n_azar": len(b), "tasa_x": round(sum(a) / len(a), 3),
                        "tasa_azar": round(sum(b) / len(b), 3)})
        else:
            por.append({"estrato": i, "n_x": len(a), "n_azar": len(b)})
    return {"diferencia_ponderada": round(num / den, 4) if den else None, "cortes_hambre": [round(c, 3) for c in cortes],
            "por_estrato": por}


def correlacion_intra(vx):
    """Correlación respuesta–hambre en los ensayos de A, con ambas variables centradas por vida."""
    hs, rs = [], []
    for v in vx:
        e = ensayos_A(v)
        h = [hambre(x["alimentacion_inicio"]) for x in e]
        r = [1.0 if x["respondio"] else 0.0 for x in e]
        mh, mr = st.mean(h), st.mean(r)
        hs += [x - mh for x in h]
        rs += [x - mr for x in r]
    sh, sr = sum(x * x for x in hs) ** 0.5, sum(x * x for x in rs) ** 0.5
    return round(sum(a * b for a, b in zip(hs, rs)) / (sh * sr), 4) if sh and sr else None


def subida_ajustada(vx):
    f = []
    for v in vx:
        e = ensayos_A(v)
        for x in e[:4]:
            f.append(([1.0, 0.0, hambre(x["alimentacion_inicio"])], 1.0 if x["respondio"] else 0.0))
        for x in e[-4:]:
            f.append(([1.0, 1.0, hambre(x["alimentacion_inicio"])], 1.0 if x["respondio"] else 0.0))
    b = ols(f)
    rnd = random.Random(SEMILLA)
    bs = []
    for _ in range(B):
        mu = [rnd.choice(vx) for _ in vx]
        g = []
        for v in mu:
            e = ensayos_A(v)
            g += [([1.0, 0.0, hambre(x["alimentacion_inicio"])], 1.0 if x["respondio"] else 0.0) for x in e[:4]]
            g += [([1.0, 1.0, hambre(x["alimentacion_inicio"])], 1.0 if x["respondio"] else 0.0) for x in e[-4:]]
        bs.append(float(ols(g)[1]))
    return {"b_fin": round(float(b[1]), 4), "c_hambre": round(float(b[2]), 4), "ic99_b": ic(bs)}


def hambre_por_fase(vs):
    out = {}
    for nombre, sel in (("A_ini", lambda e: e[:4]), ("A_fin", lambda e: e[-4:])):
        h = [hambre(x["alimentacion_inicio"]) for v in vs for x in sel(ensayos_A(v))]
        r = [x["respondio"] for v in vs for x in sel(ensayos_A(v))]
        out[nombre] = {"hambre_media": round(st.mean(h), 4), "tasa": round(sum(r) / len(r), 4)}
    for fase in ("B", "D"):
        es = [x for v in vs for x in v["ensayos"] if x["fase"] == fase]
        out[fase] = {"hambre_media": round(st.mean(hambre(x["alimentacion_inicio"]) for x in es), 4),
                     "tasa": round(sum(x["respondio"] for x in es) / len(es), 4)}
    resp = [hambre(x["alimentacion_respuesta"]) for v in vs for x in v["ensayos"] if x["respondio"]]
    out["al_responder"] = {"n": len(resp), "hambre_media": round(st.mean(resp), 4) if resp else None,
                           "hambre_mediana": round(st.median(resp), 4) if resp else None}
    curva = []
    for i in range(12):
        es = [ensayos_A(v)[i] for v in vs if len(ensayos_A(v)) > i]
        curva.append([i + 1, round(st.mean(hambre(x["alimentacion_inicio"]) for x in es), 3),
                      round(sum(x["respondio"] for x in es) / len(es), 3)])
    out["curva_A_ensayo_hambre_tasa"] = curva
    return out


def primer_contacto(vs):
    pasos = [v["primer_contacto"]["paso"] for v in vs if v.get("primer_contacto")]
    niveles = [hambre(v["primer_contacto"].get("nivel")) for v in vs if v.get("primer_contacto") and v["primer_contacto"].get("nivel") is not None]
    tras = []
    for v in vs:
        pc = v.get("primer_contacto")
        if not pc:
            continue
        e = [x for x in ensayos_A(v) if x["inicio"] > pc["paso"]]
        if e:
            tras.append(sum(x["respondio"] for x in e) / len(e))
    ens = []
    for v in vs:
        pc = v.get("primer_contacto")
        ens.append(next((x["ensayo"] for x in v["ensayos"] if pc and x["inicio"] <= pc["paso"] and
                         (x["ensayo"] == len(v["ensayos"]) or v["ensayos"][x["ensayo"]]["inicio"] > pc["paso"])), None))
    return {"vidas": len(vs), "con_contacto": len(pasos), "paso_mediano": st.median(pasos) if pasos else None,
            "paso_medio": round(st.mean(pasos), 1) if pasos else None,
            "ensayo_mediano_del_contacto": st.median([e for e in ens if e]) if any(ens) else None,
            "hambre_mediana_al_contacto": round(st.median(niveles), 4) if niveles else None,
            "tasa_A_tras_el_contacto_media": round(st.mean(tras), 4) if tras else None, "vidas_con_ensayos_tras": len(tras)}


res = {}
for mundo, pref in (("laboratorio", ""), ("camara", "camara_")):
    azar = vidas(R, f"{pref}extincion_azar")
    for version, carpeta in (("main", M), ("rama", R)):
        for agente in ("ida", "ida_sin_r11"):
            vx = vidas(carpeta, f"{pref}extincion_{agente}")
            r = {"hambre": hambre_por_fase(vx), "correlacion_intra_A": correlacion_intra(vx),
                 "primer_contacto": primer_contacto(vx)}
            if mundo == "laboratorio":
                r["adquisicion_hambre_igualada"] = adq_ajustada(vx, azar)
                r["adquisicion_por_estratos"] = estratos(vx, azar)
            else:
                r["subida_A_hambre_igualada"] = subida_ajustada(vx)
            res[f"{mundo}|{version}|{agente}"] = r
            print(f"{mundo} {version} {agente}: corr {r['correlacion_intra_A']} "
                  f"{r.get('adquisicion_hambre_igualada') or r.get('subida_A_hambre_igualada')} "
                  f"PC {r['primer_contacto']}")
    res[f"{mundo}|azar"] = {"hambre": hambre_por_fase(azar)}
decision = res["laboratorio|rama|ida_sin_r11"]["adquisicion_hambre_igualada"]["desaparece"]
res["decision_2b"] = {"desaparece": decision, "rama_del_arbol": "A" if decision else "B"}
print("2b: la adquisición de sin_r11 (rama, laboratorio) con el hambre igualada",
      "DESAPARECE -> rama A" if decision else "NO DESAPARECE -> rama B")
json.dump(res, open(SAL, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
