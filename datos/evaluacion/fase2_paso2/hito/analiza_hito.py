"""Fase 2, paso 2 (encargo 27), implementación: el hito (laboratorio) y la predicción secundaria (cámara), rama frente a
``main``, pareado por semilla y vida (DISENO, D6 y D8; regla escrita antes de medir).

Uso (desde la raíz del repositorio):
    .venv/Scripts/python.exe datos/evaluacion/fase2_paso2/hito/analiza_hito.py <mundo> <carpeta_rama> <prefijo_rama>
        <carpeta_main> <prefijo_main> <vidas_por_semilla> <salida.json> [semillas] [--variante]

- Rama: ``<prefijo_rama>_<semilla>.json[.gz]``; ``main``: ``<prefijo_main>_<semilla>.json[.gz]`` (B1, por identidad).
  Semillas por defecto 31,32; vidas 1..vidas_por_semilla de cada una.
- ``laboratorio_estadistica.rd_resumen`` con la rama como agente y ``main`` como base: (a) K̄_R(1, 0), margen 0,15;
  (b) ΔK_R > U = 1,25 (Wilcoxon sobre ΔK_R − 1,25, p < 0,01, media > 0); (c) C_carga y C_demora, margen 0,10, con la
  regla de la demora efectiva; PI; anulados y omisiones por celda (una celda con más del 20 % de anulados no cuenta).
- D6: en cada celda, |rama − main| ≤ M_A (anulados) y ≤ M_O (omisiones). Si una celda se sale, la diferencia
  estandarizada por el valor de W en tramos de 0,1 (anulados: valor al empezar la muestra, ``valor_W_muestra``;
  omisiones: al abrir la respuesta, ``valor_W``), ponderada por los ensayos de ``main`` en cada tramo. Si ``main`` no
  tiene el valor al empezar la muestra (B1 no lo registraba), se dice y hace falta ``main`` medido con ese registro
  (la ablación por identidad).
- D6.3, información: anulados de las muestras con alguna W cebada con entrada viva frente a las demás (rama).
- Información: la curva de demora K_R(1, 0), K_R(1, 4) y K_R(1, D_L); la PI; m por carga; el valor de W.
"""
import glob
import json
import os
import sys
from typing import Any, Dict, List, Optional

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

args = [a for a in sys.argv[1:] if not a.startswith("--")]
VARIANTE = "--variante" in sys.argv
MUNDO, DIR_R, PRE_R, DIR_M, PRE_M, N, SALIDA = args[:7]
N_VIDAS = int(N)
SEMILLAS = [int(s) for s in args[7].split(",")] if len(args) > 7 else [31, 32]
U = 1.25
MARGENES = json.load(open(os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "b2", "margenes_b2.json"), encoding="utf-8"))
M_A, M_O = MARGENES["M_A"]["margen"], MARGENES["M_O"]["margen"]
espec_base = lrd.leer_espec(MUNDO)
espec = lrd.aplicar_variante(espec_base) if VARIANTE else espec_base
h = lrd.lab.hash_json(espec_base)
dl = int(espec["mundo"]["config"]["demora_larga"])
alfa = float(espec["estadistica"]["alfa"])


def filas(carpeta: str, prefijo: str, s: int) -> List[Dict[str, Any]]:
    rutas = glob.glob(os.path.join(carpeta, f"{prefijo}_{s}.json*"))
    if not rutas:
        raise SystemExit(f"no hay {prefijo}_{s} en {carpeta}")
    j = leer_json(rutas[0])
    if j["hash_especificacion"] != h:
        raise SystemExit(f"{rutas[0]}: especificación distinta")
    if bool(j.get("variante_reservada")) != VARIANTE:
        raise SystemExit(f"{rutas[0]}: variante reservada {j.get('variante_reservada')}, se pedía {VARIANTE}")
    fs = sorted((f for f in j["vidas_filas"] if int(f["vida"]) <= N_VIDAS), key=lambda f: int(f["vida"]))
    if len(fs) != N_VIDAS:
        raise SystemExit(f"{rutas[0]}: {len(fs)} vidas, se esperaban {N_VIDAS}")
    return fs


def tramo(x: Optional[float]) -> Optional[int]:
    return None if x is None else min(9, int(float(x) * 10))


def estandarizada(rama: List[Dict[str, Any]], main: List[Dict[str, Any]], celda: str, que: str) -> Dict[str, Any]:
    """Diferencia estandarizada por el valor de W (D6, 2): media de (tasa rama − tasa main) por tramo de 0,1, ponderada
    por los ensayos de ``main`` en el tramo (solo tramos con ensayos en los dos)."""
    k, d = (int(x) for x in celda.split(","))
    campo = "valor_W_muestra" if que == "anulados" else "valor_W"

    def ensayos(fs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        es = [e for f in fs for e in f["ensayos"] if not e["previo"] and (int(e["k"]), int(e["d"])) == (k, d)]
        return es if que == "anulados" else [e for e in es if not e["anulado"]]

    def evento(e: Dict[str, Any]) -> bool:
        return bool(e["anulado"]) if que == "anulados" else bool(e.get("omision"))

    er, em = ensayos(rama), ensayos(main)
    if any(e.get(campo) is None for e in em):
        return {"calculable": False, "motivo": f"main no registra {campo} en todos los ensayos de la celda"}
    if any(e.get(campo) is None for e in er):
        return {"calculable": False, "motivo": f"la rama no registra {campo} en todos los ensayos de la celda"}
    por: Dict[int, Dict[str, List[bool]]] = {}
    for lado, es in (("rama", er), ("main", em)):
        for e in es:
            t = tramo(e.get(campo))
            if t is not None:
                por.setdefault(t, {"rama": [], "main": []})[lado].append(evento(e))
    num = den = 0.0
    tramos = {}
    for t, x in sorted(por.items()):
        tramos[f"{t / 10:.1f}"] = {"rama": [sum(x["rama"]), len(x["rama"])], "main": [sum(x["main"]), len(x["main"])]}
        if x["rama"] and x["main"]:
            w = len(x["main"])
            num += w * (sum(x["rama"]) / len(x["rama"]) - sum(x["main"]) / len(x["main"]))
            den += w
    dif = num / den if den else None
    margen = M_A if que == "anulados" else M_O
    return {"calculable": dif is not None, "diferencia": None if dif is None else round(dif, 4), "margen": margen,
            "dentro": bool(dif is not None and abs(dif) <= margen), "tramos": tramos,
            "ensayos_main_sin_tramo_comun": int(sum(len(x["main"]) for x in por.values() if not x["rama"]))}


rama = [f for s in SEMILLAS for f in filas(DIR_R, PRE_R, s)]
main = [f for s in SEMILLAS for f in filas(DIR_M, PRE_M, s)]
for a, b in zip(rama, main, strict=True):
    if int(a["semilla"]) != int(b["semilla"]):
        raise SystemExit(f"vidas no pareadas: {a['semilla']} frente a {b['semilla']}")
vr = [est.rd_vida(f["ensayos"], dl) for f in rama]
vm = [est.rd_vida(f["ensayos"], dl) for f in main]
r = est.rd_resumen(vr, vm, dl, alfa, U)
rm = est.rd_resumen(vm, None, dl, alfa, U)

celdas_d6 = {}
fallo_d6 = []
for c, t in r["tasas_por_celda"].items():
    x: Dict[str, Any] = {"anulados": t["dif_anulados_base"], "omisiones": t["dif_omisiones_base"],
                         "rama": {"anulados": t["anulados"], "omisiones": t["omisiones"]},
                         "main": {"anulados": rm["tasas_por_celda"][c]["anulados"], "omisiones": rm["tasas_por_celda"][c]["omisiones"]},
                         "cuenta_para_hito": t["cuenta_para_hito"]}
    for que, margen in (("anulados", M_A), ("omisiones", M_O)):
        if abs(t[f"dif_{que}_base"]) > margen:
            e = estandarizada(rama, main, c, que)
            x[f"estandarizada_{que}"] = e
            if not e.get("calculable") or not e.get("dentro"):
                fallo_d6.append(f"{c} {que}")
    celdas_d6[c] = x

viva = {"con_entrada_viva": [0, 0], "sin_entrada_viva": [0, 0]}   # [anulados, ensayos]
for f in rama:
    for e in f["ensayos"]:
        if e["previo"]:
            continue
        clave = "con_entrada_viva" if e.get("entrada_viva_muestra") else "sin_entrada_viva"
        viva[clave][0] += int(bool(e["anulado"]))
        viva[clave][1] += 1

kr = r["KR"]
salida = {
    "mundo": MUNDO, "variante": VARIANTE, "semillas": SEMILLAS, "vidas": len(rama), "U": U, "M_A": M_A, "M_O": M_O,
    "fuentes": {"rama": [os.path.basename(glob.glob(os.path.join(DIR_R, f"{PRE_R}_{s}.json*"))[0]) for s in SEMILLAS],
                "main": [os.path.basename(glob.glob(os.path.join(DIR_M, f"{PRE_M}_{s}.json*"))[0]) for s in SEMILLAS]},
    "cortados": {"rama": sum(int(f.get("latidos_cortados", 0)) for f in rama),
                 "main": sum(int(f.get("latidos_cortados", 0)) for f in main)},
    "a": kr["a"], "b": kr["b"], "c": {"veredicto": kr["c"], "c_carga": kr["c_carga"], "c_demora": kr["c_demora"],
                                      "regla_demora_efectiva": r["regla_demora_efectiva"]},
    "K_R_med": {"rama": kr["K_med"], "main": rm["KR"]["K_med"]},
    "K_R_celdas": {"rama": kr["celdas"], "main": rm["KR"]["celdas"]},
    "curva_demora": {"rama": {d: kr["celdas"].get(f"1,{d}") for d in (0, 4, dl)},
                     "main": {d: rm["KR"]["celdas"].get(f"1,{d}") for d in (0, 4, dl)}},
    "pi": {"rama": r["pi"], "main": rm["pi"]},
    "secundaria_K": {"K_med": r["K"]["K_med"], "b": r["K"]["b"], "c": r["K"]["c"]},
    "d6": {"celdas": celdas_d6, "fuera_de_margen_sin_explicar": fallo_d6, "cumple": not fallo_d6},
    "d6_3_entrada_viva": {k: {"anulados": v[0], "ensayos": v[1], "tasa": round(v[0] / v[1], 4) if v[1] else None}
                          for k, v in viva.items()},
    "valor_W_respuesta": {"rama": r["valor_W"], "main": rm["valor_W"]},
    "m_por_carga": {"rama": r["m_por_carga"], "main": rm["m_por_carga"]},
    "acierto_por_orden_recogida_carga6": {"rama": r["acierto_por_orden_recogida_carga6"],
                                          "main": rm["acierto_por_orden_recogida_carga6"]},
    "anulados_medios": {"rama": round(sum(e["anulado"] for f in rama for e in f["ensayos"] if not e["previo"]) /
                                      max(1, sum(1 for f in rama for e in f["ensayos"] if not e["previo"])), 4),
                        "main": round(sum(e["anulado"] for f in main for e in f["ensayos"] if not e["previo"]) /
                                      max(1, sum(1 for f in main for e in f["ensayos"] if not e["previo"])), 4)},
}
with open(SALIDA, "w", encoding="utf-8") as fh:
    json.dump(salida, fh, ensure_ascii=False, indent=1, default=str)
print(f"{MUNDO}{' (variante)' if VARIANTE else ''}: {len(rama)} vidas; cortados {salida['cortados']}")
print(f"  (a) {kr['a'].get('media')} [{kr['a'].get('veredicto')}]")
print(f"  (b) dK_R {kr['b']['delta_media']} p {kr['b']['p_menos_U']} pasa {kr['b']['pasa']}  "
      f"(K_R,med rama {kr['K_med']} / main {rm['KR']['K_med']})")
print(f"  (c) {kr['c']}: C_carga {kr['c_carga'].get('media')} [{kr['c_carga'].get('veredicto')}], "
      f"C_demora {kr['c_demora'].get('media')} [{kr['c_demora'].get('veredicto')}]; "
      f"demora efectiva interpretable {r['regla_demora_efectiva']['interpretable']}")
print(f"  curva de demora rama {salida['curva_demora']['rama']} main {salida['curva_demora']['main']}")
print(f"  PI rama {r['pi'].get('media')} [{r['pi'].get('veredicto')}]")
print(f"  D6 {'CUMPLE' if not fallo_d6 else 'FUERA: ' + ', '.join(fallo_d6)}; anulados medios {salida['anulados_medios']}")
print(f"  D6.3 {salida['d6_3_entrada_viva']}; valor de W {salida['valor_W_respuesta']}")
