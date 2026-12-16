import json,collections
res=json.load(open("F:/code/tmp/fase2_paso0b/diag/encuentros_camara.json"))
an={n:collections.Counter() for n in res}
vid={n:collections.defaultdict(list) for n in res}
for n,fs in res.items():
    for f in fs: vid[n][(f["sem"],f["vida"])].append((f["ens"],f["anul"]))
dif=[k for k in vid["50"] if sorted(vid["50"][k])!=sorted(vid["20"][k])]
a50=sum(a for k in dif for _,a in vid["50"][k]); a20=sum(a for k in dif for _,a in vid["20"][k])
ig=[k for k in vid["50"] if k not in dif]
print("vidas distintas",len(dif),"anulados 50:",a50,"20:",a20, "| vidas iguales",len(ig),"anulados:",sum(a for k in ig for _,a in vid["50"][k]))
print("por vida distinta (50,20):",[(k,sum(a for _,a in vid['50'][k]),sum(a for _,a in vid['20'][k])) for k in dif])
