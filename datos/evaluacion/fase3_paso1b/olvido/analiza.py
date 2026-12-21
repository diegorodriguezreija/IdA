"""Encargo 54a: aplica la puerta de ``con_olvido.py``.

Uso (desde la raíz): python datos/evaluacion/fase3_paso1b/olvido/analiza.py <carpeta con antes/ y despues/> <salida.json>
"""
import json
import os
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "fusion"))
sys.path.insert(0, os.path.join(AQUI, "..", "..", "fase3_huir"))
import analiza_fusion as af  # noqa: E402
from datos_json import leer_json  # noqa: E402
from medir_huir import _ic95_pareado_pp  # noqa: E402


def main() -> None:
    base, salida = sys.argv[1], sys.argv[2]
    d, a = os.path.join(base, "despues"), os.path.join(base, "antes")
    original = af.logros_d17_conducta
    af.logros_d17_conducta = lambda pares, pasos_minimos: original(pares, pasos_minimos=20000)
    fr = af.fourrooms(d, a)
    for man, x in fr.items():
        x["episodios_distintos"] = sum(
            (p["exito"], p["pasos"]) != (q["exito"], q["pasos"]) for s in (31, 32) for p, q in zip(
                leer_json(af._ruta(d, f"fr_{man}_{s}"))["entornos"][0]["por_episodio"],
                leer_json(af._ruta(a, f"fr_{man}_{s}"))["entornos"][0]["por_episodio"], strict=True))
    cr = af.crafter(d, a)
    pd = [p for s in (31, 32) for p in leer_json(af._ruta(d, f"ajedrez_{s}"))["partidas_detalle"]]
    pa = [p for s in (31, 32) for p in leer_json(af._ruta(a, f"ajedrez_{s}"))["partidas_detalle"]]
    aj = {"partidas": len(pd), "puntos_pct": {k: 100.0 * sum(af_p(p) for p in v) / len(v) for k, v in (("antes", pa), ("despues", pd))},
          "pareada": _ic95_pareado_pp(pd, pa), "partidas_distintas": sum(x != y for x, y in zip(pd, pa, strict=True)),
          "cortados": sum(int(p["cortados"]) for p in pd + pa)}
    hl = cr["vida"]["razon_hodges_lehmann"]
    res = {"fourrooms": fr, "ajedrez": aj, "crafter": cr,
           "puerta": {"vida_hl_0.95": hl >= 0.95, "ningun_logro_baja": not cr["bajan"]}}
    for x in fr.values():      # «main» en ``analiza_fusion`` es aquí «antes»
        x["exito_antes"], x["exito_despues"] = x.pop("exito_main"), x.pop("exito_version")
        x.pop("cumple")
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(json.dumps({"fourrooms": fr, "ajedrez": aj, "puerta": res["puerta"], "vida": cr["vida"], "score": cr["score"],
                      "bajan": cr["bajan"], "cambios": cr["cambios"], "muertes": cr["muertes"],
                      "cortados_crafter": cr["latidos_cortados"]}, ensure_ascii=False, indent=1))


def af_p(p: dict) -> float:
    return {"VICTORIA": 1.0, "TABLAS": 0.5}.get(str(p["resultado"]), 0.0)


if __name__ == "__main__":
    main()
