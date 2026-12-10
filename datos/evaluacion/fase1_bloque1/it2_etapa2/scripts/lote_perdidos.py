import json,gzip,subprocess,sys
from collections import Counter
H="F:/code/tmp/ida-b1/datos/evaluacion/fase1_bloque1/humo"
L=lambda p: json.load(gzip.open(p,"rt",encoding="utf-8"))
casos=[("n3_manual","MiniGrid-Dynamic-Obstacles-8x8-v0",[]),("n3_sinmanual","MiniGrid-Dynamic-Obstacles-8x8-v0",["--sin-manual"]),
       ("n2_sinmanual","MiniGrid-Unlock-v0",["--sin-manual"]),("n2_manual","MiniGrid-KeyCorridorS3R1-v0",[])]
res={}
for f,env,extra in casos:
    a=[e for e in L(f"{H}/main/{f}.json.gz")["entornos"] if e["entorno"]==env][0]["por_episodio"]
    b=[e for e in L(f"{H}/rama/{f}.json.gz")["entornos"] if e["entorno"]==env][0]["por_episodio"]
    perdidos=[y["episodio"] for x,y in zip(a,b) if x["exito"] and not y["exito"]]
    filas=[]
    for ep in perdidos:
        out=subprocess.run([sys.executable,"traza_minigrid.py","F:/code/tmp/ida-b1",env,str(ep)]+extra,capture_output=True,text=True,check=True).stdout
        d=json.loads(out)
        open(f"traza_{f}_{env.split('-')[1]}_{ep}.json","w",encoding="utf-8").write(out)
        probes=[r for r in d["filas"] if (r["motivo"] or "").startswith("probar")]
        ult=d["filas"][-1]
        filas.append({"ep":ep,"causa":d["causa"],"pasos":d["pasos"],"probes":[(r["latido"],r["clase"],r["ejecutado"]["prims"] if r["ejecutado"] else None, r["ejecutado"]["juicio"] if r["ejecutado"] else None) for r in probes],
                      "ultimo":(ult["origen"],ult["clase"],ult["motivo"],ult["ejecutado"]["prims"] if ult["ejecutado"] else None),
                      "sin_candidatos":sum(1 for r in d["filas"] if r["origen"]=="sin candidatos"),
                      "saber":d["saber"]})
    res[f+" "+env]=filas
json.dump(res,open("perdidos.json","w",encoding="utf-8"),ensure_ascii=False,indent=1)
for k,fs in res.items():
    print("==",k,len(fs))
    print("  clases probadas:",Counter(c for f in fs for (_,c,_,_) in f["probes"]))
    print("  nº probes por episodio:",Counter(len(f["probes"]) for f in fs))
    print("  último acto:",Counter((f["ultimo"][0],f["ultimo"][2][:20] if f["ultimo"][2] else None) for f in fs).most_common(5))
    print("  sin candidatos >0:",sum(1 for f in fs if f["sin_candidatos"]>0))
    print("  ejemplo:",fs[0]["probes"][:4],fs[0]["ultimo"])
