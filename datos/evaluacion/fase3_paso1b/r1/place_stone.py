"""Cola de reserva R1 (encargo 47): diagnóstico de ``place_stone`` en el cierre de la fase 2 (Crafter, semillas 125–131,
rama frente a ablación de las memorias de la fase 2), con los datos guardados (sin medir de nuevo).

Pares: los episodios de la misma semilla por orden, sin el último de cada ejecución (censurado), como en
``fase3_paso1/r1/logros_cierre.py``. Para cada versión:

- tasa de ``collect_stone``, de ``place_stone`` y de ``place_stone`` condicionada a ``collect_stone``;
- en los pares discordantes de ``place_stone``: si el lado que no pone piedra la recogió, y su duración;
- duración de las vidas (pasos del entorno) y la cadena de requisitos (``make_wood_pickaxe`` → ``collect_stone`` →
  ``place_stone``).

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/r1/place_stone.py <salida.json>
"""
import json
import os
import statistics
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", "..", ".."))
sys.path[:0] = [RAIZ, os.path.join(RAIZ, "herramientas"),
                os.path.join(RAIZ, "datos", "evaluacion", "fase2_paso2", "opcionB", "medicion", "crafter")]
import analiza_crafter as ac  # noqa: E402

DATOS = os.path.join(RAIZ, "datos", "evaluacion", "fase2_cierre", "datos", "crafter")
SEMILLAS = range(125, 132)


def logros(e):
    v = e["logros"]
    return set(v if isinstance(v, list) else json.loads(v.replace("'", '"')))


def pasos(e):
    return int(e.get("pasos_entorno", e.get("pasos")))


def tasa(n, d):
    return round(100.0 * n / d, 2) if d else None


def main():
    pares = []
    for s in SEMILLAS:
        a = ac.cargar(DATOS, "ablacion", s)["por_episodio"][:-1]
        r = ac.cargar(DATOS, "rama", s)["por_episodio"][:-1]
        n = min(len(a), len(r))
        pares += [(a[i], r[i], s) for i in range(n)]
    res = {"pares": len(pares)}
    for nombre, k in (("ablacion", 0), ("rama", 1)):
        eps = [p[k] for p in pares]
        L = [logros(e) for e in eps]
        cs = sum("collect_stone" in x for x in L)
        ps = sum("place_stone" in x for x in L)
        wp = sum("make_wood_pickaxe" in x for x in L)
        res[nombre] = {
            "make_wood_pickaxe": tasa(wp, len(L)),
            "collect_stone": tasa(cs, len(L)),
            "collect_stone_si_wood_pickaxe": tasa(sum("collect_stone" in x for x in L if "make_wood_pickaxe" in x), wp),
            "place_stone": tasa(ps, len(L)),
            "place_stone_si_collect_stone": tasa(sum("place_stone" in x for x in L if "collect_stone" in x), cs),
            "place_stone_sin_collect_stone": sum("place_stone" in x and "collect_stone" not in x for x in L),
            "pasos_mediana": statistics.median(pasos(e) for e in eps),
            "pasos_mediana_con_collect_stone_sin_place": statistics.median(
                [pasos(e) for e, x in zip(eps, L, strict=True) if "collect_stone" in x and "place_stone" not in x] or [0]),
        }
    # discordantes de place_stone
    for etiqueta, k_si, k_no in (("ablacion_si_rama_no", 0, 1), ("rama_si_ablacion_no", 1, 0)):
        d = [p for p in pares if "place_stone" in logros(p[k_si]) and "place_stone" not in logros(p[k_no])]
        no = [p[k_no] for p in d]
        si = [p[k_si] for p in d]
        res[etiqueta] = {
            "n": len(d),
            "el_que_no_pone_recogio_piedra": sum("collect_stone" in logros(e) for e in no),
            "el_que_no_pone_hizo_wood_pickaxe": sum("make_wood_pickaxe" in logros(e) for e in no),
            "pasos_mediana_el_que_no_pone": statistics.median(pasos(e) for e in no) if no else None,
            "pasos_mediana_el_que_pone": statistics.median(pasos(e) for e in si) if si else None,
            "el_que_no_pone_vive_menos": sum(pasos(x) < pasos(y) for x, y in zip(no, si, strict=True)),
            "causas_el_que_no_pone": dict(sorted({c: sum(e["causa_muerte"] == c for e in no)
                                                  for c in {e["causa_muerte"] for e in no}}.items())),
        }
    with open(sys.argv[1], "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps(res, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
