import gzip, json, sys, statistics as st
from collections import Counter
def L(r):
    return json.load(gzip.open(r))["por_episodio"]
for etiqueta in sys.argv[1:]:
    filas = []
    for s in (31, 32):
        try: filas += [(s, f) for f in L(f"t1/{etiqueta}_{s}.json.gz")]
        except FileNotFoundError: pass
    n = len(filas); ex = sum(f["exito"] for _, f in filas)
    llave = [f for _, f in filas if f.get("primera_llave") is not None]
    print(f"== {etiqueta}: n={n} éxito {ex} ({100*ex/max(1,n):.1f} %), con llave {len(llave)} ({100*len(llave)/max(1,n):.1f} %),"
          f" éxitos sin llave? {sum(1 for _,f in filas if f['exito'] and f.get('primera_llave') is None)}")
    if llave:
        pl = [f["primera_llave"] for f in llave]
        print(f"   paso de la primera llave: mediana {st.median(pl)}, media {st.mean(pl):.1f}; >75 pasos: {sum(p>75 for p in pl)}")
    print("   causas:", Counter(f["causa_fin"] for _, f in filas))
    if "f18" not in filas[0][1]: continue
    g = [f["f18"] for _, f in filas]
    act_antes = [x["probar_actuaciones_antes_llave"] for x in g]
    lat_antes = [x["probar_latidos_antes_llave"] for x in g]
    print(f"   probar antes de la llave: actuaciones total {sum(act_antes)} (episodios con ≥1: {sum(a>0 for a in act_antes)}),"
          f" latidos {sum(lat_antes)}; propuesto (latidos) {sum(x['probar_propuesto_antes_llave'] for x in g)}")
    todas = [a for x in g for a in x["probar_actuaciones"]]
    print(f"   probar en total: actuaciones {len(todas)}; antes de la llave {sum(a['antes_llave'] for a in todas)}, después {sum(not a['antes_llave'] for a in todas)}")
    for cuando in (True, False):
        sel = [a for a in todas if a["antes_llave"] == cuando]
        if sel:
            al = [a["alim"] for a in sel]; hm = [a["hambre"] for a in sel]
            print(f"     {'antes' if cuando else 'después'}: alimentación mediana {st.median(al):.1f} [{min(al):.1f}; {max(al):.1f}],"
                  f" hambre (Soma) mediana {st.median(hm):.3f} [{min(hm):.3f}; {max(hm):.3f}], clases {Counter(a['clase'] for a in sel).most_common(5)}")
    # éxito según haya probado antes de la llave
    con = [f for _, f in filas if f["f18"]["probar_actuaciones_antes_llave"] > 0]
    sin = [f for _, f in filas if f["f18"]["probar_actuaciones_antes_llave"] == 0]
    print(f"   éxito con probar antes de la llave: {sum(f['exito'] for f in con)}/{len(con)}; sin: {sum(f['exito'] for f in sin)}/{len(sin)}")
    conT = [f for _, f in filas if f["f18"]["probar_actuaciones"]]
    print(f"   éxito con algún probar: {sum(f['exito'] for f in conT)}/{len(conT)}; sin ninguno: {sum(f['exito'] for _, f in filas if not f['f18']['probar_actuaciones'])}/{n-len(conT)}")
