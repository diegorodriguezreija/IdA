"""Cuánto pesan las respuestas censuradas en (b) largas (paso 4; posterior y exploratorio). Cada K_R de un ensayo censurado se
sustituye por: la media de los no censurados de su celda que empiezan con los mismos aciertos (imputación), o por el máximo
alcanzable (cota superior). Uso: efecto_censura.py <carpeta con rama y paso3>"""
import collections, glob, gzip, json, os, statistics as st, sys
sys.path[:0] = [os.getcwd(), "herramientas"]
from scipy.stats import wilcoxon
from laboratorio_estadistica import rd_kr
L = ("2,330,+", "4,330,+")
def carga(g):
    r = {}
    for f in sorted(glob.glob(f"{sys.argv[1]}/{g}/rds_*.json.gz")):
        j = json.load(gzip.open(f))
        for v in j["vidas_filas"]:
            r[j["semilla"], v["vida"]] = [(f'{e["k"]},{e["d"]},{"+" if e["con_sucesos"] else 0}', e) for e in v["ensayos"] if not e["previo"] and not e["anulado"] and e["m"]]
    return r
R, P = carga("rama"), carga("paso3")
no = collections.defaultdict(list)
pat = lambda e, n=None: tuple(x["acierto"] for x in e["elecciones"][:n])
for es in R.values():
    for c, e in es:
        if not e["censurada"]:
            for n in range(1, e["k"]): no[c, pat(e, n)].append(rd_kr(e["R"], e["k"], 9))
fs = {"medido": lambda c, e: rd_kr(e["R"], e["k"], 9),
      "imputado": lambda c, e: st.mean(no[c, pat(e)]) if e["censurada"] else rd_kr(e["R"], e["k"], 9),
      "cota superior": lambda c, e: rd_kr(e["R"] + (e["k"] - len(e["elecciones"]) if all(pat(e)) else 0), e["k"], 9) if e["censurada"] else rd_kr(e["R"], e["k"], 9),
      "sin los censurados": lambda c, e: None if e["censurada"] else rd_kr(e["R"], e["k"], 9)}
def med(es, f):
    m = []
    for c in L:
        x = [y for cc, e in es if cc == c and (y := f(c, e)) is not None]
        if not x: return None
        m.append(st.mean(x))
    return st.mean(m)
for n, f in fs.items():
    for s in ((31, 32), (31,), (32,)):
        d = [a - b for k in R if k[0] in s and (a := med(R[k], f)) is not None and (b := med(P[k], fs["medido"])) is not None]
        print(f"{n:20s} semillas {s}: {len(d)} vidas, {st.mean(d):+.4f}, mediana {st.median(d):+.3f}, p (1,25) {wilcoxon([x - 1.25 for x in d]).pvalue:.3g}")
