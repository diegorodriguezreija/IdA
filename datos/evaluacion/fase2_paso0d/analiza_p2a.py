"""Fase 2, paso 0d (P2a): el vacío de la elección a partir de las trazas de ``traza_p2a.py`` (condición «normal», fase A).

- Universo: ventanas de la fase A con al menos una comida previa del activo (ensayos anteriores con respuesta al activo
  que alimentaba) y confianza de NUTRITIVO del activo < 0,5 en su primer latido con algún objeto de la elección a la vista.
- Vacío: ventanas del universo en las que el hábito del activo se consultó y no dio «sí» en ningún latido.
  (En el 0b, un sorteo sin consulta en el primer latido no contaba como «no»: aquí tampoco.)

Uso: analiza_p2a.py TRAZA.json.gz [TRAZA.json.gz ...]   (imprime n, vacío y proporción; JSON por la salida estándar)
"""

import gzip
import json
import sys
from typing import Any, Dict


def vacio(rutas: Any) -> Dict[str, Any]:
    n = v = sin_consulta = 0
    for ruta in rutas:
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            t = json.load(f)
        for vida in t["vidas"]:
            if vida["cond"] != "normal":
                continue
            por: Dict[int, list] = {}
            for latido, ensayo, _fase, conf in vida["latidos"]:
                por.setdefault(ensayo, []).append((latido, conf))
            comidas = 0
            for e in vida["ensayos"]:
                if e["fase"] != "A":
                    continue
                ls = por.get(e["ensayo"], [])
                if ls and comidas >= 1 and (ls[0][1] or 0.0) < 0.5:
                    n += 1
                    decisiones = [vida["habito"][str(latido)] for latido, _ in ls if str(latido) in vida["habito"]]
                    if not decisiones:
                        sin_consulta += 1
                    elif not any(decisiones):
                        v += 1
                if e["objeto"] == "activo" and e["alimenta"]:
                    comidas += 1
    return {"universo": n, "vacio": v, "proporcion": round(v / n, 4) if n else None, "sin_consulta": sin_consulta}


if __name__ == "__main__":
    print(json.dumps(vacio(sys.argv[1:]), ensure_ascii=False))
