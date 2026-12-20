"""Diagnóstico posterior (exploratorio) de la puerta (b) en las largas, solo con los datos ya medidos: destino de cada elección
por celda y grupo. Uso: destinos.py <carpeta con rama, paso3, azar>"""
import glob, gzip, json, sys
from collections import Counter, defaultdict
import statistics as st
for g in ("rama","azar","paso3"):
    C=defaultdict(Counter); n=Counter(); Rs=defaultdict(list); por=defaultdict(lambda:[0,0]); porEns=defaultdict(list); om=Counter(); ce=Counter()
    for f in sorted(glob.glob(f"{sys.argv[1]}/{g}/rds_*.json.gz")):
        for v in json.load(gzip.open(f))["vidas_filas"]:
            for e in v["ensayos"]:
                if e["previo"] or e["anulado"]: continue
                c=f'{e["k"]},{e["d"]},{"+" if e["con_sucesos"] else 0}'
                om[c]+=bool(e["omision"])
                if not e["m"]: continue
                n[c]+=1; ce[c]+=bool(e["censurada"]); ceb=set(e["cebadas"]); prev=set(e["previas"] or []); X={s["pos"] for s in e["sucesos"] if s["valioso"] and s["comida"]}; V={s["pos"] for s in e["sucesos"] if not s["valioso"] and s["comida"]}
                Rs[c].append(e["R"]/e["k"]); porEns[(c,e["ensayo"])].append(e["R"])
                hit=set()
                for x in e["elecciones"]:
                    p=x["pos"]
                    if x["acierto"]: C[c]["acierto"]+=1; hit.add(p)
                    else: C[c]["previa" if p in prev else "valioso" if p in X else "vacio" if p in V else "ninguno"]+=1
                for p in ceb:
                    k=(c,"vacio en la cebada" if p in V else "limpia"); por[k][1]+=1; por[k][0]+=p in hit
    print("==",g)
    for c in sorted(n): print(c,n[c],"omis",om[c],"cens",ce[c],"R/k %.3f"%st.mean(Rs[c]),{k:round(x/n[c],3) for k,x in C[c].most_common()})
    for k in sorted(por): print("   acierto",k,"%.3f"%(por[k][0]/por[k][1]),por[k][1])
