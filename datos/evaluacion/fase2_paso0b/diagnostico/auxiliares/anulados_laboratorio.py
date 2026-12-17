import gzip,json,collections,glob
# laboratorio: anulados de los previos y su sorteo de hábito / creencia
C=collections.Counter()
for r in glob.glob("F:/code/tmp/fase2_paso0b/diag/lab_*_3?.json.gz"):
    tr=json.load(gzip.open(r,"rt",encoding="utf-8")); n=str(int(tr["nivel"]))
    for v in tr["vidas"]:
        por=collections.defaultdict(list)
        for la in v["latidos"]: por[la["ensayo"]].append(la)
        for e in v["ensayos"]:
            if not e["previo"] or not e["anulado"]: continue
            ls=[la for la in por[e["ensayo"]] if la["W_vista"]]
            hab=set(str(la["sorteos_del_latido"].get("habito|caja")) for la in ls)
            creo=any((la["conf"] or 0)>=0.5 for la in ls)
            gan=collections.Counter(la["motivo"].split(" (")[0] if la["motivo"] else la["ganadora"] for la in ls).most_common(2)
            C[(n, e["ensayo"]<=5, "cree" if creo else "no cree", "|".join(sorted(hab)), e["cebadas"][0] in (0,4,8))]+=1
for k,v in sorted(C.items(),key=str): print(k,v)
