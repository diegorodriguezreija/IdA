import gzip,json,collections
def cargar(n,s): return {v["vida"]:v for v in json.load(gzip.open(f"F:/code/tmp/fase2_paso0b/diag/cam_{n}_{s}.json.gz","rt",encoding="utf-8"))["vidas"]}
res=collections.Counter()
for s in (31,32):
    a,b=cargar(50,s),cargar(20,s)
    for k in a:
        la,lb=a[k]["latidos"],b[k]["latidos"]
        ka=[(x["latido"],x["ensayo"],x["ganadora"],x["primitiva"],json.dumps(x["sorteos_del_latido"],sort_keys=True)) for x in la]
        kb=[(x["latido"],x["ensayo"],x["ganadora"],x["primitiva"],json.dumps(x["sorteos_del_latido"],sort_keys=True)) for x in lb]
        if ka==kb: continue
        i=next(i for i,(x,y) in enumerate(zip(ka,kb)) if x!=y)
        # previous latido with S3 activity in level 50?
        prev50=[(x["latido"],x["ensayo"],x["ganadora"],x["primitiva"]) for x in la[:i] if x["ganadora"]!=lb[la.index(x)]["ganadora"] ] if False else None
        s3=[x["latido"] for x in la[:i+1] if x["ganadora"]=="perseguir_metas"]
        print(s,k,"primera diferencia en el latido trazado",ka[i][:2],"| 50:",ka[i][2:],"| 20:",kb[i][2:],"| perseguir_metas ganó antes en 50:",len(s3))
        res["con_perseguir_metas_antes" if s3 else "sin"]+=1
print(res)
