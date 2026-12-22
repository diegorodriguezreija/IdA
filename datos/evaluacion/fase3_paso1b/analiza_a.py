"""Fase 3, paso 1b (encargo 47), A.1 y A.2: resumen de la reproducción de ``diag_pradera.py``.

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/analiza_a.py <carpeta> <salida.json>
    python datos/evaluacion/fase3_paso1b/analiza_a.py a2 <carpeta> <salida.json>
"""
from __future__ import annotations

import glob
import gzip
import json
import os
import statistics
import sys
from typing import Any, Dict, List


def _jsonl(patron: str) -> List[Dict[str, Any]]:
    filas: List[Dict[str, Any]] = []
    for r in sorted(glob.glob(patron) + glob.glob(patron + ".gz")):
        with (gzip.open(r, "rt", encoding="utf-8") if r.endswith(".gz") else open(r, encoding="utf-8")) as f:
            filas += [json.loads(linea) for linea in f if linea.strip()]
    return filas


def _q(xs: List[float]) -> Dict[str, Any]:
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return {"n": 0}
    q = statistics.quantiles(xs, n=4) if len(xs) > 1 else [xs[0]] * 3
    return {"n": len(xs), "mediana": round(statistics.median(xs), 3), "q1": round(q[0], 3), "q3": round(q[2], 3),
            "media": round(statistics.mean(xs), 3)}


CAMPOS = ("dist_agua_nacer", "dist_agua_min", "max_neto", "neto_100", "neto_200", "casillas_distintas", "frac_repetidos",
          "frac_mover_despierta", "movimientos", "despierta", "pasos")


def tray(filas: List[Dict[str, Any]]) -> Dict[str, Any]:
    return {c: _q([f["tray"][c] for f in filas]) for c in CAMPOS}


def recorrido_hasta(filas: List[Dict[str, Any]], t: int) -> Dict[str, Any]:
    """Casillas distintas y repetición en los primeros ``t`` pasos (comparable entre vidas de distinta duración)."""
    cas, rep = [], []
    for f in filas:
        pos = [tuple(p) for p in f["posiciones"][: t + 1]] if "posiciones" in f else None
        if pos is None or len(pos) < t + 1:
            continue
        vistas = {pos[0]}
        movs = r = 0
        for a, b in zip(pos, pos[1:], strict=False):
            if a != b:
                movs += 1
                r += b in vistas
                vistas.add(b)
        cas.append(len(vistas))
        rep.append(r / movs if movs else 0.0)
    return {"casillas": _q(cas), "frac_repetidos": _q(rep)}


def main() -> None:
    carpeta, salida = sys.argv[1], sys.argv[2]
    res: Dict[str, Any] = {}
    busc = {f["sem_vida"]: f for f in _jsonl(os.path.join(carpeta, "buscador_*.jsonl"))}
    for m in ("sin", "con"):
        filas = _jsonl(os.path.join(carpeta, f"{m}_ninguna_*.jsonl"))
        if not filas:
            continue
        r: Dict[str, Any] = {"vidas": len(filas), "coinciden": sum(f["coincide"] for f in filas),
                             "cortados": sum(f["latidos_cortados"] for f in filas)}
        nunca = [f for f in filas if f["nunca_ve_agua"]]
        ven = [f for f in filas if not f["nunca_ve_agua"]]
        from collections import Counter
        r["nunca_ve_agua"] = {"n": len(nunca), "causas": dict(Counter(f["causa"] for f in nunca))}
        r["nunca_ve_agua"]["tray"] = tray(nunca)
        r["nunca_ve_agua"]["primeros_100"] = recorrido_hasta(nunca, 100)
        r["nunca_ve_agua"]["primeros_200"] = recorrido_hasta(nunca, 200)
        r["ven_agua"] = {"n": len(ven), "tray": tray(ven)}
        # el buscador en las mismas semillas que las vidas que nunca ven el agua
        b = [busc[f["sem_vida"]] for f in nunca if f["sem_vida"] in busc]
        r["buscador_mismas_semillas"] = {"n": len(b), "nunca_ve_agua": sum(x["nunca_ve_agua"] for x in b),
                                         "causas": dict(Counter(x["causa"] for x in b)), "tray": tray(b)}
        # motivos de la acción ganadora sin nada a la vista, en las vidas que nunca ven el agua
        mot: Counter = Counter()
        for f in nunca:
            mot.update(f["motivos_sin_nada"])
        tot = sum(mot.values())
        r["nunca_ve_agua"]["motivos_sin_nada"] = {k: [v, round(v / tot, 4)] for k, v in mot.most_common(12)}
        # A.2: beben y mueren de hambre
        ham = [f for f in filas if f["bebio"] and f["causa"] == "hambre"]
        a2: Dict[str, Any] = {"n": len(ham), "pasos": _q([f["pasos"] for f in ham]),
                              "ven_bayas": sum(1 for f in ham if f["comida"]["pasos_baya_vis"] > 0),
                              "ven_bayas_con_hambre": sum(1 for f in ham if f["comida"]["pasos_baya_vis_hambre"] > 0),
                              "comen_alguna": sum(1 for f in ham if (f["bayas"] or 0) > 0),
                              "pasos_baya_vis_hambre": _q([f["comida"]["pasos_baya_vis_hambre"] for f in ham]),
                              "primer_paso_baya_vis": _q([f["comida"]["primer_paso_baya_vis"] for f in ham])}
        acc: Counter = Counter()
        mo: Counter = Counter()
        for f in ham:
            acc.update(f["comida"]["acciones_baya_hambre"])
            mo.update(f["comida"]["motivos_baya_hambre"])
        a2["acciones_con_bayas_y_hambre"] = dict(acc.most_common())
        a2["motivos_con_bayas_y_hambre"] = dict(mo.most_common(15))
        a2["tray"] = tray(ham)
        r["a2_beben_mueren_hambre"] = a2
        res[m] = r
    bus = list(busc.values())
    res["buscador_todas"] = {"n": len(bus), "nunca_ve_agua": sum(x["nunca_ve_agua"] for x in bus), "tray": tray(bus)}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))




def resumen_a2(carpeta: str, salida: str) -> None:
    """A.2, detalle (``diag_pradera.py a2``): qué gana con bayas en la ventana y hambre, a qué necesidad sirve la búsqueda
    y si el arbusto está entre los objetos atendidos.

    Uso: python datos/evaluacion/fase3_paso1b/analiza_a.py a2 <carpeta> <salida.json>"""
    from collections import Counter
    res: Dict[str, Any] = {}
    for m in ("sin", "con"):
        filas = _jsonl(os.path.join(carpeta, f"a2_{m}_*.jsonl"))
        lat = [x for r in filas for x in r["latidos_baya_hambre"]]
        busc = [x for x in lat if x["accion"] == "MOVER: buscar por necesidad"]
        no_at = [x for x in lat if x["arbusto_percibido"] and not x["arbusto_atendido"]]
        res[m] = {
            "vidas": len(filas), "latidos_bayas_en_ventana_y_hambre": len(lat), "gana_buscar": len(busc),
            "impulsos_de_la_busqueda": {"+".join(k): v for k, v in Counter(
                tuple(sorted({i for c, i in x["caras"] if c == "ii_a"})) for x in busc).most_common()},
            "u_hambre_mediana_al_buscar": statistics.median(x["u_hambre"] for x in busc) if busc else None,
            "u_sed_mediana_al_buscar": statistics.median(x["u_sed"] for x in busc) if busc else None,
            "arbusto_percibido": sum(x["arbusto_percibido"] for x in lat),
            "arbusto_atendido": sum(x["arbusto_atendido"] for x in lat),
            "percibido_no_atendido": len(no_at),
            "percibido_no_atendido_con_5_o_mas_rio_atendidos": sum(x["rio_atendidos"] >= 5 for x in no_at),
            "objetos_percibidos_mediana_si_no_atendido": statistics.median(x["objetos_percibidos"] for x in no_at) if no_at else None,
            "gana_buscar_sin_arbusto_atendido": sum(not x["arbusto_atendido"] for x in busc),
            "acciones": dict(Counter(x["accion"] for x in lat).most_common(12)),
        }
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    if sys.argv[1] == "a2":
        resumen_a2(sys.argv[2], sys.argv[3])
    else:
        main()
