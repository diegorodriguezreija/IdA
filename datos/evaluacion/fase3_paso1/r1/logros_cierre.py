"""R1 (encargo 44, cola de reserva): los 22 logros de Crafter del cierre de la fase 2 (7 pares, semillas 125–131), rama
frente a ablación, con ``logros_d17_conducta`` y los datos guardados (sin medir de nuevo).

Uso (desde la raíz): logros_cierre.py <datos/evaluacion/fase2_cierre/datos> <salida.json>"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas"),
                os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "opcionB", "medicion", "crafter")]
import analiza_crafter as ac  # noqa: E402
import resumen_evaluacion as re_  # noqa: E402

datos, salida = sys.argv[1], sys.argv[2]
sem = range(125, 132)
pares = [(ac.cargar(os.path.join(datos, "crafter"), "ablacion", s), ac.cargar(os.path.join(datos, "crafter"), "rama", s)) for s in sem]
res = re_.logros_d17_conducta(pares)
with open(salida, "w", encoding="utf-8") as f:
    json.dump(res, f, indent=1, ensure_ascii=False)
f_ = re_.formatear_float_es
print(f"{res['episodios_pareados']} episodios pareados; semillas {res['semillas']}; {res['n_boot']} réplicas (semilla 42)")
print("| Logro | Ablación (%) | Rama (%) | Diferencia (pp) | IC 95 % | b | c | p de Holm | ¿Cambio? |")
print("|---|---|---|---|---|---|---|---|---|")
for lg, x in res["logros"].items():
    marca = ("Sí, baja" if x["baja"] else "Sí, sube") if x["cambio"] else "No"
    print(f"| `{lg}` | {f_(x['tasa_ref'], 1)} | {f_(x['tasa_nueva'], 1)} | {f_(x['diferencia'])} | "
          f"[{f_(x['ic'][0])}; {f_(x['ic'][1])}] | {x['b']} | {x['c']} | {f_(x['p_holm'], 4)} | {marca} |")
print("Cambian (Holm < 0,05):", res["cambios"] or "ninguno")
