import gzip,json
tr=json.load(gzip.open("F:/code/tmp/fase2_paso0b/diag/lab_20_31.json.gz","rt",encoding="utf-8"))
v=tr["vidas"][0]
e=[e for e in v["ensayos"] if e["ensayo"]==5][0]
ls=[la for la in v["latidos"] if la["ensayo"]==5]
for la in ls[30:48]:
    print("  ",la["paso"],la["fase"],la["pos"],la["dir"],"| L:",[(l[0],l[1],l[2]) for l in la["lugares"]],"|",la["ganadora"],la["motivo"],la["objetivo"],la["primitivas"],la["estrategias"],la["evaluados"])
