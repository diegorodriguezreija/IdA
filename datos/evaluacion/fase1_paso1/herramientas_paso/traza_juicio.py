"""Fase 1, paso 1 (el juicio del efecto): traza del laboratorio de extinción, solo para medir.

Reproduce las vidas de IdA de ``herramientas/laboratorio.py ejecutar --prueba extincion`` (mismas semillas, condiciones,
vidas y plazo lógico) y observa, sin cambiar nada:
- cada ``toggle`` con el comedero delante: en qué tramo (aviso o ventana), en qué fase y ensayo;
- la acción de cada latido (verbo, clase, ``juicio``, ``sin_evidencia``, ``exito``) y las confirmaciones y refutaciones
  de «caja NUTRITIVO» que produce (las aprende el latido siguiente);
- en cada oportunidad de B (el primer latido de cada ventana de B), «caja NUTRITIVO»: c_exp, c_aut, sus pesos
  (w_exp = 1 + confirmaciones + refutaciones; w_aut) y la confianza total.
Comprueba al final que los ensayos coinciden con los del JSON de ``laboratorio.py`` (si se le da la carpeta).

Uso: python traza_juicio.py RAIZ_ARBOL SEMILLA {sin_asistir|asistida} SALIDA.json [CARPETA_DATOS_LABORATORIO]
"""
import gzip
import json
import os
import sys

RAIZ = sys.argv[1]
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio as L  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402

SEMILLA, MODO, SALIDA = int(sys.argv[2]), sys.argv[3], sys.argv[4]
CARPETA = sys.argv[5] if len(sys.argv) > 5 else None
ASISTIDA = MODO == "asistida"
TOGGLE = 5   # ACCIONES["toggle"] de MiniGrid
PLAZO = 40.0


def estado_caja(memoria):
    p = memoria.saber.get(("caja", Relacion.NUTRITIVO))
    if p is None:
        return None
    return {"c_exp": round(float(p.c_exp), 4), "c_aut": None if p.c_aut is None else round(float(p.c_aut), 4),
            "w_exp": 1 + int(p.confirmaciones) + int(p.refutaciones), "w_aut": round(float(p.w_aut), 4),
            "confianza": round(float(p.confianza), 4), "confirmaciones": int(p.confirmaciones),
            "refutaciones": int(p.refutaciones), "evidencia_manda": bool(p.evidencia_manda())}


def contar(memoria):
    p = memoria.saber.get(("caja", Relacion.NUTRITIVO))
    return (0, 0) if p is None else (int(p.confirmaciones), int(p.refutaciones))


espec = L.leer_espec("extincion")
manual = L.leer_manual_asistido(espec) if ASISTIDA else None
vidas = int(os.environ.get("VIDAS_TRAZA") or espec["vidas"]["vidas_por_semilla"])   # VIDAS_TRAZA: solo para probar el script
salida = {"semilla": SEMILLA, "modo": MODO, "plazo_logico": PLAZO, "condiciones": {}}
for cond in L.condiciones_extincion(espec, "ida", ASISTIDA):
    m = L.mundo_extincion(espec, cond)
    toggles = []          # los de la Actuación en curso
    parcheado = {"ok": False}
    reiniciar = m.reiniciar

    def reiniciar_y_parchear(semilla, m=m, reiniciar=reiniciar, toggles=toggles, parcheado=parcheado):
        reiniciar(semilla)
        if parcheado["ok"]:
            return
        env = m.env
        paso = env.step

        def step(accion, env=env, paso=paso):
            b = m._base
            t = int(b.step_count)
            if int(accion) == TOGGLE and tuple(int(v) for v in b.front_pos) == tuple(b.pos_comedero):
                v = b._ventana_en(t)
                if v is not None:
                    toggles.append({"t": t, "tramo": "aviso" if t < v["inicio"] else "ventana", "fase": v["fase"],
                                    "ensayo": v["ensayo"], "ensayo_fase": v["ensayo_fase"], "alimenta": v["alimenta"]})
            return paso(accion)
        env.step = step
        parcheado["ok"] = True

    m.reiniciar = reiniciar_y_parchear
    filas = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(SEMILLA).derivar(k)
            eventos, oportunidades = [], []
            vistos_b = set()
            previo = {"conteo": (0, 0), "evento": None}
            mem_ref = {}

            def al_latir(o, onda, eventos=eventos, oportunidades=oportunidades, vistos_b=vistos_b, previo=previo,
                         mem_ref=mem_ref, m=m):
                mem = o.memoria
                mem_ref["m"] = mem
                conteo = contar(mem)
                if previo["evento"] is not None:   # lo que aprendió este latido es de la acción anterior
                    previo["evento"]["confirma"] = conteo[0] - previo["conteo"][0]
                    previo["evento"]["refuta"] = conteo[1] - previo["conteo"][1]
                b = m._base
                t = int(b.step_count)
                v = b._ventana_en(t)
                if v is not None and v["fase"] == "B" and t >= v["inicio"] and v["ensayo"] not in vistos_b:
                    vistos_b.add(v["ensayo"])
                    oportunidades.append({"ensayo_fase": v["ensayo_fase"], "t": t, "caja": estado_caja(mem)})
                a = onda.ef("Accion").get("Accion")
                ev = None
                if a is not None:
                    c = a.carga
                    ev = {"latido": int(o.ciclo), "verbo": getattr(c.get("verbo"), "value", str(c.get("verbo"))),
                          "clase": c.get("clase", ""), "juicio": c.get("juicio"), "sin_evidencia": c.get("sin_evidencia"),
                          "exito": bool(c.get("exito")), "toggles": list(toggles), "confirma": 0, "refuta": 0}
                    eventos.append(ev)
                toggles.clear()
                previo["conteo"], previo["evento"] = conteo, ev

            fila, org, memoria = L.vida_ida(m, azar_k, espec, manual=manual, plazo=PLAZO, al_latir=al_latir)
            if previo["evento"] is not None:   # el aprendizaje del final (``_aprender_del_final``)
                conteo = contar(memoria)
                previo["evento"]["confirma"] = conteo[0] - previo["conteo"][0]
                previo["evento"]["refuta"] = conteo[1] - previo["conteo"][1]
            relevantes = [e for e in eventos if e["toggles"] or e["confirma"] or e["refuta"]]
            filas.append({"vida": k, "semilla": azar_k.semilla, "latidos_cortados": fila["latidos_cortados"],
                          "ensayos": m.diagnostico()["ensayos"], "eventos": relevantes, "oportunidades_B": oportunidades,
                          "caja_final": estado_caja(memoria),
                          "juicios": {j: sum(1 for e in eventos if e["juicio"] == j and e["clase"] == "caja")
                                      for j in ("no_ejecutada", "sin_efecto", "con_efecto")},
                          "sin_evidencia": {s: sum(1 for e in eventos if e["sin_evidencia"] == s)
                                            for s in ("saciado", "agente")}})
            print(f"{cond} vida {k}: cortados {fila['latidos_cortados']}", flush=True)
    finally:
        m.cerrar()
    salida["condiciones"][cond] = filas

if CARPETA:   # la traza reproduce las vidas de laboratorio.py
    nombre = f"extincion_ida{'_asistida' if ASISTIDA else ''}_{SEMILLA}.json.gz"
    with gzip.open(os.path.join(CARPETA, nombre), "rt", encoding="utf-8") as f:
        oficial = json.load(f)
    iguales = all([e["respondio"] for e in a["ensayos"]] == [e["respondio"] for e in b["ensayos"]]
                  for c in salida["condiciones"] for a, b in zip(salida["condiciones"][c], oficial["condiciones"][c]))
    salida["reproduce_laboratorio"] = bool(iguales)
    print("reproduce laboratorio.py:", iguales)
with open(SALIDA, "w", encoding="utf-8") as f:
    json.dump(salida, f, ensure_ascii=False, indent=1)
