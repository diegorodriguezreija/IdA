import gzip,json
tr=json.load(gzip.open("F:/code/tmp/fase2_paso0b/diag/lab_20_31.json.gz","rt",encoding="utf-8"))
v=tr["vidas"][0]
print(v["posiciones"], v["inicio"])
for e in v["ensayos"]:
    if e["cebadas"][0] in (1,2,3,5,6,7) and e["recogidas"]:
        ls=[la for la in v["latidos"] if la["ensayo"]==e["ensayo"]]
        print("ensayo",e["ensayo"],"pos",e["cebadas"],"lat",e["recogidas"][0]["latencia"])
        for la in ls[:16]:
            print("  ",la["paso"],la["fase"],la["pos"],la["dir"],la["odo"],"W:",la["W_vista"],"| L:",[(l[0],l[1],l[3]) for l in la["lugares"]],"|",la["ganadora"],la["motivo"],la["objetivo"],la["primitivas"],"conf",la["conf"],"val",la["valor"])
        break
