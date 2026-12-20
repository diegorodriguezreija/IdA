"""Respuestas que agotan la ventana (censuradas) por grupo y celda, y su K_R (paso 4; exploratorio). Uso: censuradas.py <carpeta con rama, azar, paso3>"""
import glob,gzip,json,sys,statistics as st
from collections import Counter,defaultdict
import os
sys.path[:0]=[os.getcwd(),"herramientas"]
from laboratorio_estadistica import rd_kr
first=True
for g in ("rama","azar","paso3"):
    A=defaultdict(list);B=defaultdict(list);W=defaultdict(list);npos=Counter();ens=Counter();lat=defaultdict(list);strat={0:Counter(),1:Counter()};nv=set();rep=defaultdict(list)
    for f in sorted(glob.glob(f"{sys.argv[1]}/{g}/rds_*.json.gz")):
        for v in json.load(gzip.open(f))["vidas_filas"]:
            for e in v["ensayos"]:
                if e["previo"] or e["anulado"] or not e["m"]: continue
                c=f'{e["k"]},{e["d"]},{"+" if e["con_sucesos"] else 0}'
                kr=rd_kr(e["R"],e["k"],9); z=bool(e["censurada"])
                (A if z else B)[c].append(kr)
                npos[(c,z,len(e["elecciones"]))]+=1; ens[(z,(e["ensayo"]-1)//6)]+=1
                for x in e["elecciones"]: lat[(z,)].append(x["latencia"])
                for k,n in ((e.get("latidos_respuesta") or {}).get("estrategia") or {}).items(): strat[z][k]+=n
                if z:
                    nv.add((v["semilla"]))
                    if g=="rama" and first and e["k"]==2 and e["con_sucesos"]: print(json.dumps(e)); first=False
    print("==",g,"vidas con censura",len(nv))
    for c in sorted(B): print(c,"censuradas",len(A[c]),"K_R %.3f"%(st.mean(A[c]) if A[c] else float('nan')),"| no cens.",len(B[c]),"K_R %.3f"%st.mean(B[c]),"| elecciones en las cens.",{k[2]:n for k,n in npos.items() if k[0]==c and k[1]})
    print("por tramo",sorted(ens.items())); print({k:(round(st.mean(x),1)) for k,x in lat.items()})
    for z in (0,1):
        s=sum(strat[z].values()) or 1; print(z,{k:round(n/s,3) for k,n in strat[z].most_common(8)})
