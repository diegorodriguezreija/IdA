"""De dónde salen los errores de la cámara (paso 4, B.4b), sobre las 120 vidas del paso 3 ya guardadas. Hipótesis: IdA atiende a
7 cosas (``AMPLITUD_PERCEPCION``) y hay 9 operandos, así que con n a la vista las n − 7 últimas ranuras quedan fuera. Predice el
primer error: ocurre cuando lo cebado que falta está solo en esas ranuras. Uso: python camara_foco.py"""
import collections
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
from datos_json import leer_json  # noqa: E402

for w in ("main", "rama"):
    cu = collections.defaultdict(collections.Counter)
    for s in (31, 32):
        for f in leer_json(os.path.join(RAIZ, f"datos/evaluacion/fase2_paso3/m/camara/{w}/rd_camara_ida_{s}.json.gz"))["vidas_filas"]:
            for e in f["ensayos"]:
                if e["previo"] or e["anulado"] or not e["m"]:
                    continue
                quedan, faltan = list(range(9)), set(e["cebadas"])
                for x in e["elecciones"]:
                    fuera = set(quedan[7:])
                    pred = not (faltan - fuera)
                    cu[e["k"]]["predicho error" if pred else "predicho acierto", "error" if not x["acierto"] else "acierto"] += 1
                    if not x["acierto"]:
                        cu[e["k"]]["el error cae en las previas", x["pos"] in e["previas"]] += 1
                        break
                    quedan.remove(x["pos"]); faltan.discard(x["pos"])
    print(w)
    for k in sorted(cu):
        print("  carga", k, {" / ".join(map(str, a)): n for a, n in sorted(cu[k].items(), key=str)})
