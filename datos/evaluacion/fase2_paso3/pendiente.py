"""La puerta de la pendiente (DISENO.md, B.7): K_R/k sobre las cargas 2, 4 y 6, por vida, con su intervalo.
Uso (desde la raíz): python pendiente.py <carpeta> [...]  (ficheros rd_minigrid_*.json.gz)"""
import glob
import json
import os
import sys

sys.path[:0] = [os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "..", "herramientas")]
import laboratorio_estadistica as est  # noqa: E402
import laboratorio_rd as lrd  # noqa: E402
from datos_json import leer_json  # noqa: E402

dl = lrd.leer_espec("minigrid")["mundo"]["config"]["demora_larga"]
for c in sys.argv[1:]:
    filas = [f for r in sorted(glob.glob(os.path.join(c, "rd_minigrid_*.json*"))) for f in leer_json(r)["vidas_filas"]]
    r = est.rd_resumen([est.rd_vida(f["ensayos"], dl) for f in filas], None, dl, 1.25)
    print(os.path.basename(os.path.normpath(c)), len(filas), "vidas:", json.dumps(
        r.get("pendiente") or {k: v.get("pendiente") for k, v in r.items() if isinstance(v, dict) and "pendiente" in v}))
