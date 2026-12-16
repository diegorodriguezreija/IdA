import gzip,json,glob,collections
res={}
for nivel in ("50","20"):
    filas=[]
    for r in sorted(glob.glob(f"F:/code/tmp/fase2_paso0b/diag/cam_{nivel}_*.json.gz")):
        tr=json.load(gzip.open(r,"rt",encoding="utf-8"))
        for v in tr["vidas"]:
            pe={}
            for la in v["latidos"]: pe.setdefault(la["ensayo"],[]).append(la)
            for e in v["ensayos"]:
                if not e["previo"]: continue
                ls=[x for x in pe.get(e["ensayo"],[]) if x["W_vista"]]
                if not ls: continue
                l0=ls[0]; s=l0["sorteos_del_latido"]
                filas.append(dict(sem=tr["semilla"],vida=v["vida"],ens=e["ensayo"],anul=e["anulado"],hab=s.get("habito|cuenco"),olv=s.get("olvidado|cuenco"),
                   valor=l0["valor_accion_comer"],conf=l0["conf_nutritivo"] or 0.0,ref=l0["refuerzos"],gan=l0["ganadora"],prim=l0["primitiva"]))
    res[nivel]=filas
    C=collections.Counter((f["ens"] if f["ens"]<=5 else "6-8",f["anul"],"hab="+str(f["hab"]),"conf>=.5" if f["conf"]>=0.5 else "conf<.5") for f in filas)
    print("NIVEL",nivel)
    for k in sorted(C,key=str): print("  ",k,C[k])
    # sorteo del hábito: tasa de False frente a 1 - valor
    con=[f for f in filas if f["hab"] is not None]
    for lo,hi in ((0,.4),(.4,.45),(.45,.5),(.5,.7),(.7,.8),(.8,1.01)):
        sub=[f for f in con if lo<=f["valor"]<hi]
        if sub: print(f"   valor [{lo},{hi}): n={len(sub)} P(False)={sum(not f['hab'] for f in sub)/len(sub):.3f} 1-valor medio={1-sum(f['valor'] for f in sub)/len(sub):.3f}  anulados={sum(f['anul'] for f in sub)}")
    # anulados sin sorteo de hábito False
    print("   anulados con hab!=False:",[ (f['ens'],f['hab'],f['conf']) for f in filas if f['anul'] and f['hab'] is not False])
    print("   recogidos con hab False:",[(f['ens'],f['hab'],f['olv'],f['gan'],f['prim']) for f in filas if not f['anul'] and f['hab'] is False])
# emparejado 50 vs 20
d50={(f["sem"],f["vida"],f["ens"]):f for f in res["50"]}; d20={(f["sem"],f["vida"],f["ens"]):f for f in res["20"]}
vid50=collections.defaultdict(list); vid20=collections.defaultdict(list)
for k,f in d50.items(): vid50[k[:2]].append((k[2],f["anul"],f["hab"]))
for k,f in d20.items(): vid20[k[:2]].append((k[2],f["anul"],f["hab"]))
ig=sum(sorted(vid50[k])==sorted(vid20[k]) for k in vid50)
print("vidas con los mismos previos (anulados y sorteos) en 50 y 20:",ig,"de",len(vid50))
dif=[k for k in vid50 if sorted(vid50[k])!=sorted(vid20[k])]
print("primeras diferencias:",dif[:10])
json.dump(res,open("F:/code/tmp/fase2_paso0b/diag/encuentros_camara.json","w"))
