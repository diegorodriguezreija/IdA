"""Fase 2, paso 2 (encargo 27), parte B: la puerta de lo apagado en el laboratorio, frente a ``main``, pareado.

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/b/analiza_b.py <carpeta_condiciones> <carpeta_main> <vidas_por_semilla> <salida.json>

- Condiciones: ficheros ``rd_minigrid_<cond>_<semilla>.json.gz`` de ``ejecutar_mecanismos.py`` (agente ``ida``), con
  ``<cond>`` en e1, e5, e6, e156.
- ``main``: ``rd_minigrid_ida_b1_<semilla>.json.gz`` de B1 (si la identidad lo permite, regla d) o
  ``rd_minigrid_main_<semilla>.json.gz`` medido de nuevo. Se toman sus vidas 1..vidas_por_semilla.
- Pareado por semilla y vida (la vida k de las dos tiene ``Azar(s).derivar(k)``): ``laboratorio_estadistica.rd_resumen``
  con la condición como agente y ``main`` como base. ΔK_R = K_R,med(condición) − K_R,med(main) por vida; (b) pasa si
  Wilcoxon sobre (ΔK_R − 1,25) da p < 0,01 con media > 0 (DISENO del 0b, §3.4).
- Regla de lo apagado (DISENO del paso 2, §B.3, escrita antes de medir): ΔK_R ≥ 1,25 y (b) pasa → basta
  (provisional); ΔK_R < 0,5 → no basta; en otro caso → ampliar a 120 vidas y juzgar con (b).
- Se informan también las anulaciones y omisiones por celda frente a ``main`` con M_A y M_O de la parte A.
"""
import glob
import json
import os
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

COND, MAIN, N, SALIDA = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]
SEMILLAS = (31, 32)
U = 1.25
M = json.load(open(os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "b2", "margenes_b2.json"), encoding="utf-8"))
M_A, M_O = M["M_A"]["margen"], M["M_O"]["margen"]
espec = lrd.leer_espec("minigrid")
h = lrd.lab.hash_json(espec)
dl = int(espec["mundo"]["config"]["demora_larga"])
alfa = float(espec["estadistica"]["alfa"])


def vidas(ruta: str) -> list:
    j = leer_json(ruta)
    if j["hash_especificacion"] != h:
        raise SystemExit(f"{ruta}: especificación distinta")
    filas = sorted((f for f in j["vidas_filas"] if int(f["vida"]) <= N), key=lambda f: f["vida"])
    if len(filas) != N:
        raise SystemExit(f"{ruta}: {len(filas)} vidas, se esperaban {N}")
    return filas


def ruta_main(s: int) -> str:
    for patron in (f"rd_minigrid_main_{s}.json*", f"rd_minigrid_ida_b1_{s}.json*"):
        r = glob.glob(os.path.join(MAIN, patron))
        if r:
            return r[0]
    raise SystemExit(f"no hay main para la semilla {s} en {MAIN}")


filas_main = [f for s in SEMILLAS for f in vidas(ruta_main(s))]
base = [est.rd_vida(f["ensayos"], dl) for f in filas_main]
res_main = est.rd_resumen(base, None, dl, alfa, U)
salida = {"vidas": 2 * N, "U": U, "M_A": M_A, "M_O": M_O, "main": {"fuente": [os.path.basename(ruta_main(s)) for s in SEMILLAS],
          "K_R_med": res_main["KR"]["K_med"], "celdas": res_main["KR"]["celdas"]}, "condiciones": {}}
for cond in ("e1", "e5", "e6", "e156"):
    rutas = [glob.glob(os.path.join(COND, f"rd_minigrid_{cond}_{s}.json*")) for s in SEMILLAS]
    if not all(rutas):
        continue
    filas = [f for r in rutas for f in vidas(r[0])]
    v = [est.rd_vida(f["ensayos"], dl) for f in filas]
    r = est.rd_resumen(v, base, dl, alfa, U)
    b = r["KR"]["b"]
    d = b["delta_media"]
    if d is not None and d >= U and b.get("pasa"):
        regla = "basta (provisional; lo confirma el hito con 120 vidas)"
    elif d is not None and d < 0.5:
        regla = "no basta"
    else:
        regla = "ampliar a 120 vidas y juzgar con (b)"
    tasas_c, tasas_m = r.get("tasas_por_celda", {}), res_main.get("tasas_por_celda", {})
    dif = {c: {"anulados": round(tasas_c[c]["anulados"] - tasas_m[c]["anulados"], 4),
               "omisiones": round(tasas_c[c]["omisiones"] - tasas_m[c]["omisiones"], 4)} for c in tasas_c if c in tasas_m}
    salida["condiciones"][cond] = {
        "K_R_med": r["KR"]["K_med"], "celdas": r["KR"]["celdas"], "b": b, "regla": regla,
        "cortados": sum(int(f.get("latidos_cortados", 0)) for f in filas),
        "dif_tasas": dif,
        "fuera_M_A": [c for c, x in dif.items() if abs(x["anulados"]) > M_A],
        "fuera_M_O": [c for c, x in dif.items() if abs(x["omisiones"]) > M_O],
        "diag_mecanismos": {k: sum(int(f.get("diag_mecanismos", {}).get(k, 0)) for f in filas)
                            for k in ("recuerdo_evocado", "recuerdo_repaso", "latidos_con_recuerdo", "diurno", "dia")}}
with open(SALIDA, "w", encoding="utf-8") as fh:
    json.dump(salida, fh, ensure_ascii=False, indent=1)
print("main K_R_med", salida["main"]["K_R_med"])
for c, x in salida["condiciones"].items():
    print(c, "K_R_med", x["K_R_med"], "dK_R", x["b"]["delta_media"], "p", x["b"].get("p_menos_U"), "pasa", x["b"].get("pasa"),
          "->", x["regla"], "| cortados", x["cortados"], "| fuera M_A", x["fuera_M_A"], "M_O", x["fuera_M_O"])
