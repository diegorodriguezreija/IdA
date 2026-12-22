"""Encargo 61, parte B: ¿actúa el mecanismo? Una rama de Crafter frente a main, por etapas.

Uso (desde la raíz de un árbol con origin/main):
    python analiza_b.py <b1|b2> <carpeta rama encendida> <carpeta rama apagada> <carpeta main> <salida.json>

Cada carpeta tiene ``crafter_<s>.json.gz`` (``evaluar_crafter.py --sin-herencia --pasos 20000 --plazo-logico 40``,
semillas 31–33). En la rama, ``REGISTRAR_RECINTO = True`` (registro de solo lectura de la rama); el registro solo existe
en la rama, así que la medida de mecanismo se compara con la rama apagada, que debe ser idéntica a main (se comprueba).

Regla fijada en el encargo 61 antes de medir: la medida de mecanismo cambia «con claridad» si el IC 95 % de la diferencia
(en número absoluto) excluye el 0 y el cambio es de al menos un 30 %. IC por bootstrap de episodios estratificado por
semilla (2000 remuestreos, semilla 42).

- b1 (materiales a tiempo): vidas con piedra al atardecer (``piedras_paso_150 > 0``) y latidos ganados por la Peticion de
  Proteger antes del paso 150 (``latidos_peticion_proteger_antes_150``); información: muertes por zombi en la primera
  noche (pasos del entorno 150–270), vida, logros y Score.
- b2 (salir seguro): salidas del recinto con poca luz (``luz < 0,85``) y ``deficit_max < 0,90``, en total y por estrategia
  ganadora; información: muertes por zombi en la mañana siguiente (271–360), vida, logros y Score.
"""
import json
import os
import sys
from collections import Counter
from typing import Any, Dict, List

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import crafter_comun as cc  # noqa: E402

CAMPOS_IDENTIDAD = ("pasos_entorno", "logros", "causa_muerte", "vivo", "recompensa")


def rec(e: Dict[str, Any]) -> Dict[str, Any]:
    return (e.get("diagnosticos") or {}).get("recinto") or {}


def salidas_poca_luz(e: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [s for s in rec(e).get("salidas_recinto", []) if s.get("luz") is not None and s["luz"] < 0.85
            and float(s.get("deficit_max", 0.0)) < 0.90]


def identidad(off: List[List[Dict[str, Any]]], main: List[List[Dict[str, Any]]]) -> Dict[str, Any]:
    dif = []
    for s, a, b in zip(cc.SEMILLAS, off, main):
        if len(a) != len(b):
            dif.append({"semilla": s, "episodios": [len(a), len(b)]})
            continue
        for i, (x, y) in enumerate(zip(a, b)):
            for k in CAMPOS_IDENTIDAD:
                if x.get(k) != y.get(k):
                    dif.append({"semilla": s, "episodio": i + 1, "campo": k, "apagado": x.get(k), "main": y.get(k)})
                    break
    return {"identico": not dif, "diferencias": dif[:10], "n": len(dif)}


def claro(b: Dict[str, Any]) -> bool:
    return bool(b["ic_excluye_0"] and b["cambio_relativo"] is not None and abs(b["cambio_relativo"]) >= 0.30)


def main() -> None:
    cual, d_on, d_off, d_main, salida = sys.argv[1:6]
    on, off, mn = cc.episodios(d_on), cc.episodios(d_off), cc.episodios(d_main)
    res: Dict[str, Any] = {"rama": cual, "versiones": {"encendida": cc.resumen(d_on), "apagada": cc.resumen(d_off), "main": cc.resumen(d_main)},
                           "identidad_apagada_main": identidad(off, mn)}
    if cual == "b1":
        mec = {"vidas_con_piedra_al_atardecer": cc.bootstrap_diferencia(on, off, lambda e: int((rec(e).get("piedras_paso_150") or 0) > 0)),
               "latidos_peticion_proteger_antes_150": cc.bootstrap_diferencia(on, off, lambda e: int(rec(e).get("latidos_peticion_proteger_antes_150") or 0)),
               "piedras_paso_150_total": cc.bootstrap_diferencia(on, off, lambda e: int(rec(e).get("piedras_paso_150") or 0))}
        info = {"muertes_zombi_primera_noche_150_270": cc.bootstrap_diferencia(
            on, off, lambda e: int(e.get("causa_muerte") == "zombi" and 150 <= int(e["pasos_entorno"]) <= 270))}
        principal = ("vidas_con_piedra_al_atardecer", "latidos_peticion_proteger_antes_150")
    else:
        mec = {"salidas_poca_luz_deficit_bajo": cc.bootstrap_diferencia(on, off, lambda e: len(salidas_poca_luz(e))),
               "salidas_total": cc.bootstrap_diferencia(on, off, lambda e: len(rec(e).get("salidas_recinto", [])))}
        por_estr = {}
        for nombre, eps in (("encendida", on), ("apagada", off)):
            c = Counter(s.get("estrategia") or "(sin acción)" for g in eps for e in g for s in salidas_poca_luz(e))
            por_estr[nombre] = dict(c.most_common())
        mec["por_estrategia"] = por_estr
        info = {"muertes_zombi_manana_271_360": cc.bootstrap_diferencia(
            on, off, lambda e: int(e.get("causa_muerte") == "zombi" and 271 <= int(e["pasos_entorno"]) <= 360))}
        principal = ("salidas_poca_luz_deficit_bajo",)
    res["mecanismo"] = mec
    res["informacion"] = info
    res["regla"] = {k: {"claro": claro(mec[k]), "ic95": mec[k]["ic95"], "cambio_relativo": mec[k]["cambio_relativo"]} for k in principal}
    res["encendida_frente_a_main"] = cc.comparar(d_on, d_main)
    res["encendida_frente_a_apagada"] = cc.comparar(d_on, d_off)
    cort = sum(v["latidos_cortados"] for v in res["versiones"].values())
    res["latidos_cortados"] = cort
    res["veredicto"] = ("NO VÁLIDO: latidos cortados" if cort else
                        "EL MECANISMO CAMBIA CON CLARIDAD" if any(x["claro"] for x in res["regla"].values()) else
                        "EL MECANISMO NO CAMBIA CON CLARIDAD")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    corto = {k: res[k] for k in ("regla", "veredicto", "latidos_cortados")}
    corto["mecanismo"] = {k: v for k, v in mec.items()}
    corto["informacion"] = info
    corto["identidad"] = {k: res["identidad_apagada_main"][k] for k in ("identico", "n")}
    for k in ("encendida_frente_a_main",):
        x = res[k]
        corto[k] = {"vida": {kk: x["vida"][kk] for kk in ("razon_hl", "ic95_razon_hl", "vidas")}, "score": x["score_diferencia"],
                    "cambios": x["cambios"], "bajan": x["bajan"]}
    corto["score"] = {v: x["score_conjunto"] for v, x in res["versiones"].items()}
    print(json.dumps(corto, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
