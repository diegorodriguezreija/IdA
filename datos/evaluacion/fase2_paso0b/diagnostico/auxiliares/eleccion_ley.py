import json,collections
r=json.load(open("F:/code/tmp/fase2_paso0b/diag/analisis_eleccion.json"))
va=[x for x in r["ventanas_A"] if x["hab_activo"] is not None]
for lo,hi in ((0,.45),(.45,.55),(.55,.8),(.8,1.01)):
    s=[x for x in va if lo<=x["valor"]<hi]
    if s: print(f"valor [{lo},{hi}) n={len(s)} P(False)={sum(not x['hab_activo'] for x in s)/len(s):.3f} 1-valor={1-sum(x['valor'] for x in s)/len(s):.3f}")
# ventanas A hasta creer (conf>=.5) por vida, y comidas por vida en A
vid=collections.defaultdict(list)
for x in r["ventanas_A"]: vid[(x["semilla"],x["vida"])].append(x)
hasta=[]; perdidas=[]
for k,xs in vid.items():
    xs.sort(key=lambda x:x["ensayo"])
    i=next((x["ensayo"] for x in xs if (x["conf"] or 0)>=0.5),None); hasta.append(i)
    perdidas.append(sum(1 for x in xs if x["comidas_previas"]>=1 and (x["conf"] or 0)<0.5 and x["hab_activo"] is False))
print("ventana A en la que ya cree (conf>=0.5):",collections.Counter(hasta))
print("ventanas con hábito fallido por vida:",collections.Counter(perdidas))
print("activo en las 4 últimas ventanas de A:", sum(x["objeto"]=="activo" for x in r["ventanas_A"] if x["ensayo"]>=11)/sum(1 for x in r["ventanas_A"] if x["ensayo"]>=11))
