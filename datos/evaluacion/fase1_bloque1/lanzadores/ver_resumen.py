import json,sys,subprocess
d=sys.argv[1]
for w,f in (("minigrid","resumen_mg.json"),("camara","resumen_cam.json")):
    subprocess.run([sys.executable,"laboratorio.py","resumen","--mundo",w,"--prueba","extincion","--datos",d,"--salida",f"{d}/{f}"],cwd="F:/code/tmp/ida-b1/herramientas",capture_output=True,check=True)
    r=json.load(open(f"{d}/{f}",encoding="utf-8"))
    print("==",w,"instrumento",r["instrumento_valido"],"cortados",r["latidos_cortados"])
    for a,x in r["agentes"].items():
        if not a.startswith("ida"): continue
        for k in ("sin_asistir","asistida"):
            if k not in x: continue
            f_=x[k]["firmas"]; ad=f_["adquisicion"]
            s=f"{a:24s}{k:12s} {x[k]['veredictos']}\n   "
            if "dispensador_frente_a_control" in ad:
                s+=f"disc={ad['dispensador_frente_a_control']['media']} p{ad['dispensador_frente_a_control']['p_holm']} sub={ad['subida_en_A']['media']} p{ad['subida_en_A']['p_holm']} azar={ad['frente_al_azar_informacion']['media']}"
            else: s+=f"adq={ad['media']} {ad['ic95']} p{ad['p']}"
            e=f_['extincion']; r1=f_['recuperacion']['pausa_larga_frente_a_corta']; r2=f_['recuperacion']['normal_frente_a_sin_efecto']
            s+=f" | ext={e['media']} {e['ic95']} p{e['p']} | recLC={r1['media']} {r1['ic95']} pH{r1['p_holm']} recNS={r2['media']} {r2['ic95']} pH{r2['p_holm']}"
            print(s); print("   ",f_["tasas_medias"])
            pc=x[k].get("primer_contacto")
            if pc: print("    contacto normal:",{kk:pc[c][kk] for c in pc if c.startswith("normal") for kk in ("vidas","con_contacto","paso_medio","nivel_medio","acto")})
