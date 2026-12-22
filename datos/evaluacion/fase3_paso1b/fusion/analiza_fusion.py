"""Fase 3, paso 1b, decisión de fusión (encargo 52): aplica la regla del autor (DISENO, «Paso 1b, decisión de fusión»).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/fusion/analiza_fusion.py <carpeta de las mediciones> <salida.json>

La carpeta tiene una subcarpeta por versión (``rama``, ``solo_i``, ``solo_ii``, ``main``) con ``crafter_<s>.json.gz``
(60 000 pasos), ``fr_<manual|sinmanual>_<s>.json.gz`` (FourRooms, 100 episodios) y, para ``solo_i`` y ``solo_ii``,
``mg400_Unlock_<s>.json.gz``. Unlock de ``rama`` y ``main`` se lee de ``fase3_paso1b/d5`` (encargo 47).

(a) FourRooms: éxitos de la versión − éxitos de ``main``, en puntos; cumple si ≥ +10 con y sin manual.
(b) Crafter: ``logros_d17_conducta`` (pares ``main``, versión; semillas 31–33; ``pasos_minimos`` 60 000); cumple si
    ``bajan`` está vacía.
(c) Unlock sin manual: diferencia pareada por episodio; cumple si la estimación ≥ −5,0.
"""
import json
import math
import os
import statistics as st
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "herramientas"))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1b", "a3"))
from datos_json import leer_json  # noqa: E402
from minigrid_pares import analizar, bootstrap  # noqa: E402
from resumen_evaluacion import cargar_evaluacion, logros_d17_conducta  # noqa: E402

VERSIONES = ("rama", "solo_i", "solo_ii")
D5 = os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1b", "d5")
CADENA = ("collect_stone", "make_stone_pickaxe", "place_furnace", "collect_iron")


def _ruta(carpeta, nombre):
    for ext in (".json.gz", ".json"):
        if os.path.exists(os.path.join(carpeta, nombre + ext)):
            return os.path.join(carpeta, nombre + ext)
    raise FileNotFoundError(os.path.join(carpeta, nombre))


def fourrooms(dv, dm):
    res = {}
    for man in ("manual", "sinmanual"):
        pares, cortados = {}, 0
        for s in (31, 32):
            a = leer_json(_ruta(dv, f"fr_{man}_{s}"))["entornos"][0]
            b = leer_json(_ruta(dm, f"fr_{man}_{s}"))["entornos"][0]
            cortados += a["latidos_cortados"] + b["latidos_cortados"]
            ps = []
            for x, y in zip(a["por_episodio"], b["por_episodio"], strict=True):
                assert x["semilla"] == y["semilla"]
                ps.append((int(x["exito"]), int(y["exito"])))
            pares[s] = ps
        todos = [p for v in pares.values() for p in v]
        n = len(todos)
        ev, em = sum(a for a, _ in todos), sum(b for _, b in todos)
        res[man] = {"episodios": n, "exito_version": ev, "exito_main": em,
                    "diferencia_puntos": round(100.0 * (ev - em) / n, 2), "ic95": bootstrap(pares),
                    "latidos_cortados": cortados, "cumple": 100.0 * (ev - em) / n >= 10.0}
    return res


def crafter(dv, dm):
    pares = [(cargar_evaluacion(_ruta(dm, f"crafter_{s}")), cargar_evaluacion(_ruta(dv, f"crafter_{s}"))) for s in (31, 32, 33)]
    d17 = logros_d17_conducta(pares, pasos_minimos=60000)
    eps = {k: [e for p in pares for e in p[i]["por_episodio"]] for i, k in ((0, "main"), (1, "version"))}
    vida = {k: [e["pasos_entorno"] for e in v] for k, v in eps.items()}
    hl = math.exp(st.median([math.log(a) - math.log(b) for a in vida["version"] for b in vida["main"]]))
    muertes = {}
    for k, v in eps.items():
        c = {}
        for e in v:
            c[str(e.get("causa_muerte"))] = c.get(str(e.get("causa_muerte")), 0) + 1
        muertes[k] = dict(sorted(c.items()))
    cadena = {lg: {k: sum(lg in e["logros"] for e in v) for k, v in eps.items()} for lg in CADENA}
    cortados = sum(int(p[i].get("latidos_cortados", 0)) for p in pares for i in (0, 1))
    return {"bajan": d17["bajan"], "cambios": d17["cambios"], "cumple": not d17["bajan"],
            "logros": {lg: {k: (round(v, 4) if isinstance(v, float) else v) for k, v in x.items()} for lg, x in d17["logros"].items()},
            "episodios_pareados": d17["episodios_pareados"], "avisos": d17["avisos"],
            "score": {k: [p[i]["score"] for p in pares] for i, k in ((0, "main"), (1, "version"))},
            "vida": {"episodios": {k: len(v) for k, v in vida.items()}, "mediana": {k: st.median(v) for k, v in vida.items()},
                     "razon_hodges_lehmann": round(hl, 3)},
            "muertes": muertes, "cadena_hierro_episodios": cadena, "latidos_cortados": cortados}


def unlock(dv, dm):
    r = analizar(dv, dm, "mg400_Unlock")["MiniGrid-Unlock-v0"]
    r = {k: v for k, v in r.items() if k != "grupos"}
    r["cumple"] = r["diferencia_puntos"] >= -5.0
    return r


def main():
    base, salida = sys.argv[1], sys.argv[2]
    dm = os.path.join(base, "main")
    res = {}
    for v in VERSIONES:
        dv = os.path.join(base, v)
        du = (os.path.join(D5, "rama"), os.path.join(D5, "main")) if v == "rama" else (dv, os.path.join(D5, "main"))
        r = {"a_fourrooms": fourrooms(dv, dm), "b_crafter": crafter(dv, dm), "c_unlock": unlock(*du)}
        r["cumple"] = {"a": all(x["cumple"] for x in r["a_fourrooms"].values()), "b": r["b_crafter"]["cumple"],
                       "c": r["c_unlock"]["cumple"]}
        r["cumple_todo"] = all(r["cumple"].values())
        res[v] = r
    if res["rama"]["cumple_todo"]:
        decision = "se fusionan las dos caras"
    else:
        solos = [v for v in ("solo_i", "solo_ii") if res[v]["cumple_todo"]]
        if len(solos) == 1:
            decision = f"se fusiona {solos[0]} ({'la cara (i)' if solos[0] == 'solo_i' else 'la cara (ii)'})"
        elif not solos:
            decision = "no se fusiona nada; se pasa al paso de exploración"
        else:
            decision = "la regla no decide (la rama no cumple y cumplen las dos versiones de una cara): parar e informar"
    res["decision"] = decision
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    for v in VERSIONES:
        r = res[v]
        a = r["a_fourrooms"]
        print(f"{v}: (a) FourRooms con {a['manual']['diferencia_puntos']:+.1f} {a['manual']['ic95']}, sin "
              f"{a['sinmanual']['diferencia_puntos']:+.1f} {a['sinmanual']['ic95']} -> {r['cumple']['a']} | "
              f"(b) bajan {r['b_crafter']['bajan']} cambios {r['b_crafter']['cambios']} -> {r['cumple']['b']} | "
              f"(c) Unlock {r['c_unlock']['diferencia_puntos']:+.2f} {r['c_unlock']['ic95']} -> {r['cumple']['c']}")
    print("DECISIÓN:", decision)


if __name__ == "__main__":
    main()
