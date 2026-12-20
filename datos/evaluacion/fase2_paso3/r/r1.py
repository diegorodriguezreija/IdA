"""R1 (DISENO.md, B.2): una vida de IdA. Uso: python r1.py <fichero> [...]"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "..", "herramientas"))
from datos_json import leer_json  # noqa: E402

for r in sys.argv[1:]:
    for f in leer_json(r)["vidas_filas"]:
        com = {x["t"] for e in f["ensayos"] for x in e.get("elecciones", []) + e["recogidas"] + [s for s in e["sucesos"] if s["comida"]]}
        fij = [e["inicio"] for e in f["ensayos"]] + [e["inicio_respuesta"] for e in f["ensayos"] if e.get("inicio_respuesta") is not None] + [
            m["t"] for e in f["ensayos"] for m in e["mantenimientos"]]
        val = [e for e in f["ensayos"] if e.get("inicio_respuesta") is not None]
        print({k: f.get(k) for k in f if k in ("correcciones", "latidos_cortados", "cortados", "aristas_no_contiguas", "error_posicion", "terminado")},
              f"sucesos a la vista {sum(s['a_la_vista'] for e in f['ensayos'] for s in e['sucesos'])}/{sum(len(e['sucesos']) for e in f['ensayos'])}; "
              f"fijaciones en el paso de un COMER {sum(t - 1 in com for t in fij)}/{len(fij)}; respuestas {len(val)}; "
              f"campos de la respuesta: { {k: sum(bool(e.get(k)) for e in val) for k in val[0] if 'vista' in k} }")
