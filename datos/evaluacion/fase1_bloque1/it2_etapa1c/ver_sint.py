import json,sys,subprocess
d=sys.argv[1]
for w in ("minigrid","camara"):
    subprocess.run([sys.executable,"F:/code/tmp/ida-b1/herramientas/laboratorio.py","resumen","--mundo",w,"--prueba","extincion","--datos",d,"--salida",f"{d}/resumen_{w}.json"],capture_output=True,check=True)
    r=json.load(open(f"{d}/resumen_{w}.json",encoding="utf-8"))
    print("==",w,r["hash_especificacion"][:12],"iter",r["iteracion_diseno"],"valido",r["instrumento_valido"],"cortados",r["latidos_cortados"])
    for a,x in r["agentes"].items():
        dd=x.get("sin_asistir",x); fi=dd["firmas"]; ad=fi["adquisicion"]
        m=lambda z: f'{z["media"]} [{z["ic95"][0]};{z["ic95"][1]}] p{z.get("p_holm",z.get("p"))}'
        adq=m(ad) if "media" in ad else f'disc {m(ad["dispensador_frente_a_control"])} sub {m(ad["subida_en_A"])}'
        rc=fi["recuperacion"]
        print(f' {a}: {dd["veredictos"]} {x.get("criterio_instrumento")}\n   adq {adq}\n   ext {m(fi["extincion"])} LC {m(rc["pausa_larga_frente_a_corta"])} NS {m(rc["normal_frente_a_sin_efecto"])}')
        print("     tasas", {c:(t["A_fin"],t["B_fin"],t["D_ini"]) for c,t in fi["tasas_medias"].items()})
        if "asistida" in x:
            dd=x["asistida"]; print("   asistida", dd["veredictos"])
