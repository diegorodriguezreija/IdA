"""Encargo 54b: genera las órdenes del lote (153 con herencia y 62 del laboratorio) para ``fase3_paso1b/lote.sh``.

Uso: python ordenes.py <carpeta temporal de salida> <worktree de la rama> <worktree de main>
Las versiones «antes» y «despues» corren en la rama con ``con_olvido.py`` (OLVIDO_ENTERO False / True); «main» en main.
"""
import os
import sys

S, W, M = sys.argv[1], sys.argv[2], sys.argv[3]
L, MG, CR = "herramientas/laboratorio.py", "herramientas/evaluar_minigrid.py", "herramientas/evaluar_crafter.py"
IT4 = W + "/datos/evaluacion/fase1_paso3/iteracion4/"
her, lab = [], []


def orden(lista, v, nombre, sub, args):
    os.makedirs(f"{S}/lab/{v}/{sub}", exist_ok=True)
    arbol, pre = (M, "") if v == "main" else (W, f"datos/evaluacion/fase3_paso1b/olvido/con_olvido.py {v} ")
    lista.append(f"{v}_{sub}_{nombre} {arbol} {pre}{args} --plazo-logico 40 --quiet --salida {S}/lab/{v}/{sub}/{nombre}.json")


SIN5 = " ".join("--entorno MiniGrid-" + e for e in ("DoorKey-8x8-v0", "Unlock-v0", "LavaGapS7-v0", "DistShift1-v0", "FourRooms-v0"))
VS = ("antes", "despues", "main")
for s in (31, 32):
    for v in VS:
        for m, p, leg in (("minigrid", "", "lab_legados/legados_contraste_"), ("camara", "camara_", "cam_legados/legados_camara_")):
            for ab in ("", "sin_previo"):
                args = f"{L} ejecutar --mundo {m} --prueba instinto --agente ida --semilla {s} --legados {IT4}{leg}{s}.json"
                orden(her, v, f"{p}instinto_ida{'_' + ab if ab else ''}_{s}", f"instinto_{m}",
                      args + (f" --ablacion {ab}" if ab else ""))
for s in (31, 32, 33):
    for v in VS:
        orden(her, v, f"crafter_her_{s}", "crafter_her",
              f"{CR} --pasos 20000 --semilla {s} --vista oficial --manual estricto --perfil Equilibrado")
for s in range(201, 211):
    for v in VS:
        for brazo, b in (("her", "--herencia"), ("ctl", "--herencia-control")):
            orden(her, v, f"{brazo}_sin_{s}", "linajes", f"{MG} --semilla {s} {b} --generaciones 20 --sin-manual {SIN5}")
            orden(her, v, f"{brazo}_falso_{s}", "linajes",
                  f"{MG} --semilla {s} {b} --generaciones 20 --manual-ablacion falso --entorno MiniGrid-LavaGapS7-v0")
for m, p in (("minigrid", ""), ("camara", "camara_")):
    for s in (31, 32):
        for v in VS:
            orden(lab, v, f"{p}olvido_ida_{s}", f"olvido_{m}", f"{L} ejecutar --mundo {m} --prueba olvido --agente ida --semilla {s}")
for s in (31, 32):
    for m, p in (("minigrid", ""), ("camara", "camara_")):
        for v in VS:
            ext = f"{L} ejecutar --mundo {m} --prueba extincion"
            orden(lab, v, f"{p}extincion_ida_{s}", f"eleccion_{m}", f"{ext} --eleccion --agente ida --semilla {s}")
            orden(lab, v, f"{p}extincion_ida_{s}", f"extincion_{m}", f"{ext} --agente ida --semilla {s}")
            orden(lab, v, f"{p}extincion_ida_asistida_{s}", f"extincion_{m}", f"{ext} --asistida --agente ida --semilla {s}")
    for v in VS:
        orden(lab, v, f"camara_apetito_especifico_ida_{s}", "apetito_camara",
              f"{L} ejecutar --mundo camara --prueba apetito_especifico --agente ida --semilla {s}")
    for a in ("positivo", "borrado", "habituacion", "azar"):     # sintéticos de la elección de MiniGrid: su especificación cambió de hash
        os.makedirs(f"{S}/lab/sint", exist_ok=True)
        lab.append(f"sint_{a}_{s} {W} {L} ejecutar --prueba extincion --eleccion --agente {a} --semilla {s} --quiet"
                   f" --salida {S}/lab/sint/extincion_{a}_{s}.json")
for n, x in (("her", her), ("lab", lab)):
    with open(f"{S}/lab/ord_{n}.txt", "w", newline="\n") as f:
        f.write("\n".join(x) + "\n")
    print(n, len(x))
