"""Fase 2, paso 0d (P2c): previos de la cámara anulados «sin candidatos», con la alimentación en 20. Solo lectura.

- Traza (``traza_camara.py`` del 0b): un previo cuenta si está anulado y en todos los latidos de su muestra la ganadora
  es «sin candidatos». Denominador: los previos de las vidas trazadas.
- Identidad: los ensayos de la traza (recogidas, anulado, duración de la muestra) son los del piloto
  (``laboratorio_rd.py ejecutar --piloto 20``) en todas las vidas.
- Contraste con el piloto: lo mismo con ``latidos_muestra.estrategia`` de cada ensayo del piloto.

Uso: cuenta_p2c.py CARPETA   (con traza_camara_20_{31,32}.json.gz y piloto_camara_20_{31,32}.json.gz)
"""

import gzip
import json
import os
import sys
from typing import Any, Dict

SIN = "sin candidatos"


def leer(r: str) -> Any:
    with gzip.open(r, "rt", encoding="utf-8") as f:
        return json.load(f)


def main() -> None:
    carpeta = sys.argv[1]
    res: Dict[str, Any] = {"previos": 0, "anulados": 0, "anulados_sin_candidatos": 0, "previos_piloto": 0,
                           "anulados_piloto": 0, "anulados_sin_candidatos_piloto": 0, "vidas_identicas": 0, "vidas": 0,
                           "latidos_cortados": 0}
    for s in (31, 32):
        tr = leer(os.path.join(carpeta, f"traza_camara_20_{s}.json.gz"))
        pil = leer(os.path.join(carpeta, f"piloto_camara_20_{s}.json.gz"))
        for vt, vp in zip(tr["vidas"], pil["vidas_filas"], strict=True):
            res["vidas"] += 1
            res["latidos_cortados"] += int(vt["latidos_cortados"]) + int(vp.get("latidos_cortados", 0))
            a = [(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vt["ensayos"]]
            b = [(e["recogidas"], e["anulado"], e["dur_muestra"]) for e in vp["ensayos"]]
            res["vidas_identicas"] += a == b
            por: Dict[int, list] = {}
            for la in vt["latidos"]:
                if la["fase"] == "muestra":
                    por.setdefault(la["ensayo"], []).append(la["ganadora"])
            for e in vt["ensayos"]:
                if not e["previo"]:
                    continue
                res["previos"] += 1
                if e["anulado"]:
                    res["anulados"] += 1
                    g = por.get(e["ensayo"], [])
                    res["anulados_sin_candidatos"] += bool(g) and all(x == SIN for x in g)
            for e in vp["ensayos"]:
                if not e["previo"]:
                    continue
                res["previos_piloto"] += 1
                if e["anulado"]:
                    res["anulados_piloto"] += 1
                    est = (e.get("latidos_muestra") or {}).get("estrategia", {})
                    res["anulados_sin_candidatos_piloto"] += bool(est) and set(est) == {SIN}
    n = res["previos"]
    res["proporcion"] = round(res["anulados_sin_candidatos"] / n, 4) if n else None
    res["puerta_5pc"] = bool(n) and res["anulados_sin_candidatos"] <= 0.05 * n
    print(json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
