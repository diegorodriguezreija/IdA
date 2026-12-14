import json, os
B = r"F:\code\tmp\juicio5b"
trab = []
for cod in ("main", "rama"):
    wt = os.path.join(B, cod); D = os.path.join(B, "datos", "A", cod)
    def job(id_, args, salida, deps=()):
        trab.append({"id": f"{cod}:{id_}", "cwd": wt, "args": ["herramientas/laboratorio.py", *args],
                     "log": os.path.join(D, "logs", id_ + ".log"), "deps": [f"{cod}:{d}" for d in deps], "salida": salida})
    # legados (instinto): laboratorio con contraste (paso 3), cámara sin
    for s in (31, 32):
        sal = os.path.join(D, "legados", f"legados_contraste_{s}.json")
        job(f"leg_mg_{s}", ["legados", "--mundo", "minigrid", "--semilla", str(s), "--contraste", "--plazo-logico", "40", "--salida", sal, "--quiet"], sal)
        sal = os.path.join(D, "legados", f"legados_camara_{s}.json")
        job(f"leg_cam_{s}", ["legados", "--mundo", "camara", "--semilla", str(s), "--plazo-logico", "40", "--salida", sal, "--quiet"], sal)
    def ej(mundo, prueba, abl, s, extra=(), deps=()):
        pre = "camara_" if mundo == "camara" else ""
        carpeta = os.path.join(D, f"{prueba}{'_eleccion' if '--eleccion' in extra else ''}_{mundo}")
        nombre = f"{pre}{prueba}_ida{'_' + abl if abl else ''}_{s}.json"
        sal = os.path.join(carpeta, nombre)
        args = ["ejecutar", "--mundo", mundo, "--prueba", prueba, "--agente", "ida", "--semilla", str(s), "--plazo-logico", "40", *extra]
        if abl: args += ["--ablacion", abl]
        args += ["--salida", sal, "--quiet"]
        job(f"{mundo}_{prueba}{'_el' if '--eleccion' in extra else ''}_{abl or 'ida'}_{s}", args, sal, deps)
    for s in (31, 32):
        for mundo in ("minigrid", "camara"):
            for abl in (None, "sin_r11", "sin_r2", "sin_primer_contacto"):
                ej(mundo, "extincion", abl, s, ("--eleccion",))
        for abl in (None, "sin_apetito_especifico"):
            ej("camara", "apetito_especifico", abl, s)
        for mundo in ("minigrid", "camara"):
            for abl in (None, "sin_r10"):
                ej(mundo, "olvido", abl, s)
        for mundo, leg in (("minigrid", f"legados_contraste_{s}.json"), ("camara", f"legados_camara_{s}.json")):
            for abl in (None, "sin_herencia", "sin_previo"):
                ej(mundo, "instinto", abl, s, ("--legados", os.path.join(D, "legados", leg)),
                   deps=(f"leg_{'mg' if mundo == 'minigrid' else 'cam'}_{s}",))
# intercalar main y rama para que los dos códigos avancen a la par
m = [t for t in trab if t["id"].startswith("main:")]; r = [t for t in trab if t["id"].startswith("rama:")]
orden = [x for par in zip(m, r) for x in par]
json.dump(orden, open(os.path.join(B, "trabajos_A.json"), "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(orden))
