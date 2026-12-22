"""Encargo 54, cola E (y F): aplica la puerta del DISENO a los datos de ``con_salir.py`` o ``con_materiales.py`` y resume el registro del recinto.

Uso (desde la raíz): python datos/evaluacion/fase3_materiales/analiza.py <carpeta con rama/ y main/> <salida.json>

- Crafter: ``fase3_paso1b/fusion/analiza_fusion.crafter`` con 20 000 pasos (D17 con Holm, Hodges–Lehmann).
- Contadores: la suma de los ``*.contadores.json`` de Crafter.
- Registro del recinto (``diagnosticos.recinto`` por episodio): primer plan, piedras al atardecer (paso 150), sitio a
  15 pasos o menos al atardecer, accesos por cerrar al morir y luz y peligro en cada salida del recinto.
- Muertes por zombi en la mañana siguiente: causa «zombi» con ``pasos_entorno`` entre 271 y 360 (DISENO, §1).
- Identidad: el resto de ficheros, con ``herramientas/equivalencia.comparar_estructuras`` (sin tiempos ni contadores).
"""
import json
import os
import statistics
import sys
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1b", "fusion"))
import analiza_fusion as af  # noqa: E402
from datos_json import leer_json  # noqa: E402
from equivalencia import comparar_estructuras  # noqa: E402


def episodios(carpeta: str) -> List[Dict[str, Any]]:
    return [e for s in (31, 32, 33) for e in leer_json(af._ruta(carpeta, f"crafter_{s}"))["por_episodio"]]


def recinto(eps: List[Dict[str, Any]]) -> Dict[str, Any]:
    r = [e.get("diagnosticos", {}).get("recinto") or {} for e in eps]
    plan = [x["primer_plan_paso"] for x in r if x.get("primer_plan_paso") is not None]
    piedras = [x["piedras_paso_150"] for x in r if x.get("piedras_paso_150") is not None]
    sitio = [x["sitio_valido_15_al_atardecer"] for x in r if x.get("sitio_valido_15_al_atardecer") is not None]
    accesos = [x["accesos_por_cerrar_al_morir"] for x, e in zip(r, eps)
               if e.get("causa_muerte") and x.get("accesos_por_cerrar_al_morir") is not None]
    sal = [s for x in r for s in x.get("salidas_recinto", [])]
    luces = [s["luz"] for s in sal if s.get("luz") is not None]
    return {
        "episodios": len(eps),
        "con_plan": len(plan), "primer_plan_paso_mediana": statistics.median(plan) if plan else None,
        "al_atardecer": len(piedras), "piedras_150_media": round(statistics.mean(piedras), 3) if piedras else None,
        "vidas_con_piedra_al_atardecer": sum(p > 0 for p in piedras),
        "sitio_15_al_atardecer": sum(sitio),
        "muertes_con_accesos_por_cerrar": sum(a > 0 for a in accesos), "muertes_con_dato_de_accesos": len(accesos),
        "accesos_por_cerrar_media": round(statistics.mean(accesos), 3) if accesos else None,
        "salidas": len(sal), "salidas_luz_menor_0.85": sum(x < 0.85 for x in luces),
        "salidas_con_peligro": sum(float(s.get("peligro_exterior") or 0.0) > 0.0 for s in sal),
        "luz_salida_mediana": statistics.median(luces) if luces else None,
        "muertes_zombi_manana_271_360": sum(e.get("causa_muerte") == "zombi" and 271 <= int(e["pasos_entorno"]) <= 360
                                            for e in eps),
    }


def contadores(carpeta: str) -> Dict[str, int]:
    tot: Dict[str, int] = {}
    for s in (31, 32, 33):
        p = os.path.join(carpeta, f"crafter_{s}.json.contadores.json")
        if os.path.exists(p):
            for k, v in json.load(open(p, encoding="utf-8"))["contadores"].items():
                tot[k] = tot.get(k, 0) + int(v)
    return tot


def identidad(base: str) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for f in sorted(os.listdir(os.path.join(base, "rama"))):
        if f.startswith("crafter_") or f.endswith(".contadores.json"):
            continue
        a, b = leer_json(os.path.join(base, "rama", f)), leer_json(os.path.join(base, "main", f))
        for x in (a, b):
            x.pop("contadores", None)
            x.pop("version", None)
            for v in x.get("vidas", []) if isinstance(x.get("vidas"), list) else []:
                v.pop("contadores", None)
        d = comparar_estructuras(b, a)
        out[f] = {"identico": not d, "diferencias": d[:5], "n_diferencias": len(d)}
    return out


def main() -> None:
    base, salida = sys.argv[1], sys.argv[2]
    original = af.logros_d17_conducta
    af.logros_d17_conducta = lambda pares, pasos_minimos: original(pares, pasos_minimos=20000)
    r, m = os.path.join(base, "rama"), os.path.join(base, "main")
    cr = af.crafter(r, m)
    res = {"crafter": cr, "contadores": {"rama": contadores(r), "main": contadores(m)},
           "recinto": {"rama": recinto(episodios(r)), "main": recinto(episodios(m))}, "identidad": identidad(base)}
    res["puerta"] = {"vida_hl_0.95": cr["vida"]["razon_hodges_lehmann"] >= 0.95, "ningun_logro_baja": not cr["bajan"],
                     "identidad": all(v["identico"] for v in res["identidad"].values()), "cortados_0": cr["latidos_cortados"] == 0}
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    corto = {k: res[k] for k in ("contadores", "recinto", "puerta")}
    corto["crafter"] = {k: cr.get(k) for k in ("vida", "score", "bajan", "cambios", "muertes", "latidos_cortados")}
    corto["identidad"] = {k: v["identico"] for k, v in res["identidad"].items()}
    print(json.dumps(corto, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
