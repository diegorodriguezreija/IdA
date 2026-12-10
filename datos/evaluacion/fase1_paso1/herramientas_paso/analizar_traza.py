"""Fase 1, paso 1: tablas de la traza del laboratorio de extinción (solo lee las trazas y los JSON de laboratorio.py).

1. Por modo, condición y fase: respuestas (toggles sobre el comedero) durante el aviso y durante la ventana, y las
   confirmaciones y refutaciones de «caja NUTRITIVO» que produce el latido de cada respuesta.
2. En la asistida, «caja NUTRITIVO» en cada oportunidad de B (media por número de oportunidad): c_exp, c_aut, w_exp,
   w_aut y confianza.
3. Adquisición y extinción (firmas de laboratorio_estadistica) con todas las vidas y excluyendo las vidas afectadas
   por el aviso (una vida está afectada si alguna respuesta durante el aviso produjo una refutación); la exclusión se
   hace por índice de vida en todas las condiciones y en la referencia, para conservar el emparejamiento.

Uso: python analizar_traza.py RAIZ_ARBOL CARPETA_TRAZAS CARPETA_DATOS_LAB SALIDA.md
"""
import gzip
import json
import os
import sys
from collections import defaultdict

RAIZ, TRAZAS, LAB, SALIDA = sys.argv[1:5]
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, RAIZ)
import laboratorio as L  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402

espec = L.leer_espec("extincion")
SEMILLAS = (31, 32)
lineas = []
p = lineas.append


def leer(ruta):
    with (gzip.open if ruta.endswith(".gz") else open)(ruta, "rt", encoding="utf-8") as f:
        return json.load(f)


ref = []
for s in SEMILLAS:
    ref += [f["ensayos"] for f in leer(os.path.join(LAB, f"extincion_referencia_azar_{s}.json.gz"))["condiciones"]["normal"]]

for modo, sufijo in (("sin_asistir", ""), ("asistida", "_asistida")):
    trazas = [leer(os.path.join(TRAZAS, f"traza_{modo}_{s}.json")) for s in SEMILLAS]
    conds = list(trazas[0]["condiciones"])
    vidas = {c: [v for t in trazas for v in t["condiciones"][c]] for c in conds}
    p(f"\n## {modo}\n")
    p("### Respuestas al comedero y lo que producen en «caja NUTRITIVO»\n")
    p("| Condición | Fase | Tramo | Respuestas | Latidos con refutación | Refutaciones | Confirmaciones | Vidas |")
    p("|---|---|---|---|---|---|---|---|")
    afectada = {c: [] for c in conds}
    juicios = defaultdict(lambda: defaultdict(int))
    sin_ev = defaultdict(lambda: defaultdict(int))
    for c in conds:
        tab = defaultdict(lambda: [0, 0, 0, 0, set()])
        for i, v in enumerate(vidas[c]):
            af = False
            for e in v["eventos"]:
                for tg in e["toggles"]:
                    x = tab[(tg["fase"], tg["tramo"])]
                    x[0] += 1
                    x[4].add(i)
                if e["toggles"]:   # el aprendizaje del latido se atribuye al tramo de su (primera) respuesta
                    tg = e["toggles"][0]
                    x = tab[(tg["fase"], tg["tramo"])]
                    x[1] += bool(e["refuta"])
                    x[2] += e["refuta"]
                    x[3] += e["confirma"]
                    if tg["tramo"] == "aviso" and e["refuta"]:
                        af = True
            afectada[c].append(af)
            for j, n in v["juicios"].items():
                juicios[c][j] += n
            for j, n in v["sin_evidencia"].items():
                sin_ev[c][j] += n
        for (fase, tramo) in sorted(tab):
            x = tab[(fase, tramo)]
            p(f"| {c} | {fase} | {tramo} | {x[0]} | {x[1]} | {x[2]} | {x[3]} | {len(x[4])} |")
    p("\n### Juicio de las acciones sobre la caja y COMER sin evidencia (suma de vidas)\n")
    p("| Condición | no ejecutada | sin efecto | con efecto | saciado | agente | Vidas afectadas por el aviso |")
    p("|---|---|---|---|---|---|---|")
    for c in conds:
        j, s = juicios[c], sin_ev[c]
        p(f"| {c} | {j['no_ejecutada']} | {j['sin_efecto']} | {j['con_efecto']} | {s['saciado']} | {s['agente']} | "
          f"{sum(afectada[c])}/{len(afectada[c])} |")

    if modo == "asistida":
        p("\n### «caja NUTRITIVO» en cada oportunidad de B (media de las vidas; c_aut y w_aut, los del manual)\n")
        p("| Condición | Oportunidad de B | Vidas | c_exp | c_aut | w_exp | w_aut | Confianza | Refutaciones acumuladas |")
        p("|---|---|---|---|---|---|---|---|---|")
        for c in conds:
            por = defaultdict(list)
            for v in vidas[c]:
                for o in v["oportunidades_B"]:
                    if o["caja"] is not None:
                        por[o["ensayo_fase"]].append(o["caja"])
            for k in sorted(por):
                xs = por[k]
                m = {kk: sum(x[kk] for x in xs) / len(xs) for kk in ("c_exp", "w_exp", "w_aut", "confianza", "refutaciones")}
                caut = sorted({x["c_aut"] for x in xs})
                p(f"| {c} | {k} | {len(xs)} | {m['c_exp']:.3f} | {', '.join(str(a) for a in caut)} | {m['w_exp']:.2f} | "
                  f"{m['w_aut']:.2f} | {m['confianza']:.3f} | {m['refutaciones']:.2f} |")

    p("\n### Adquisición y extinción, con todas las vidas y sin las vidas afectadas por el aviso\n")
    p("| Vidas | n | Adquisición (media, IC 95 %, veredicto) | Extinción (media, IC 95 %, veredicto) | Recuperación | "
      "A_fin / B_fin / D_ini en «normal» |")
    p("|---|---|---|---|---|---|")
    ens = {c: [v["ensayos"] for v in vidas[c]] for c in conds}
    n = min(len(x) for x in ens.values())
    for nombre, idx in (("todas", list(range(n))),
                        ("sin afectadas", [i for i in range(n) if not any(afectada[c][i] for c in conds)])):
        if not idx:
            p(f"| {nombre} | 0 | — | — | — | — |")
            continue
        sub = {c: [ens[c][i] for i in idx] for c in conds}
        f = est.firmas_extincion(sub, [ref[i] for i in idx], espec, sufijo)
        a, e = f["adquisicion"], f["extincion"]
        t = f["tasas_medias"]["normal" + sufijo]
        p(f"| {nombre} | {len(idx)} | {a['media']} {a['ic95']} {a['veredicto']} | {e['media']} {e['ic95']} {e['veredicto']} | "
          f"{f['recuperacion']['veredicto']} | {t['A_fin']} / {t['B_fin']} / {t['D_ini']} |")

with open(SALIDA, "w", encoding="utf-8") as fh:
    fh.write("\n".join(lineas) + "\n")
print("\n".join(lineas))
