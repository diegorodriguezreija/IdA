"""Fase 2, paso 0d (diseño, D6): resumen de las trazas de ``traza_encuentros.py`` por medición y por sorteo.

Para cada τ (6, la fijada; 8, ``Perfil.corto_plazo``, solo información):
- ``encuentros``, ``max_D`` y ``largos`` (D > τ): solo estos pueden dejar de ser idénticos a ``main``;
- ``largos_no``: encuentros con «no» y D > τ (el «no» caduca y se vuelve a sortear);
- ``si_soltado_corto``: encuentros con «sí», D ≤ τ y una acción de otra estrategia después del sorteo, con la clave aún
  consultada. Con la liberación literal (volver a sortear en el latido siguiente) rompen la identidad; con la liberación
  por plazo de DISENO.md (D2.3), no;
- ``si_soltado_largo``: encuentros con «sí» en los que otra estrategia se ejecuta y la clave sigue consultándose en el
  latido t0 + τ o después: con la liberación por plazo, se vuelve a sortear;
- ``vidas_con_largos``: vidas con algún encuentro de D > τ.

Uso: analiza_encuentros.py CARPETA SALIDA.json   (lee CARPETA/*.json.gz)
"""

import glob
import gzip
import json
import os
import sys
from collections import defaultdict
from typing import Any, Dict, List

TAUS = (6, 8)


def propia(origen: str) -> bool:
    partes = origen.split(":")
    return len(partes) >= 2 and partes[1] == "alimentarse"


def encuentros(registros: List[List[Any]]) -> List[Dict[str, Any]]:
    por: Dict[Any, Dict[int, List[Any]]] = defaultdict(dict)
    for vida, clave, latido, extrae, decision, origen in registros:
        d = por[(vida, clave)]
        if latido not in d:                       # varias consultas en el mismo latido: cuenta la primera
            d[latido] = [extrae, decision, origen]
    salida = []
    for (vida, clave), d in por.items():
        actual = None
        for latido in sorted(d):
            extrae, decision, origen = d[latido]
            if extrae or actual is None:
                actual = {"vida": vida, "sorteo": clave.split("|")[0], "t0": latido, "ultimo": latido,
                          "decision": decision, "otras": []}
                salida.append(actual)
            else:
                actual["ultimo"] = latido
                if origen and not propia(origen):
                    actual["otras"].append(latido)
    return salida


def resumir(encs: List[Dict[str, Any]]) -> Dict[str, Any]:
    out: Dict[str, Any] = {}
    for sorteo in sorted({e["sorteo"] for e in encs}):
        es = [e for e in encs if e["sorteo"] == sorteo]
        fila: Dict[str, Any] = {"encuentros": len(es), "max_D": max(e["ultimo"] - e["t0"] + 1 for e in es),
                                "con_no": sum(1 for e in es if not e["decision"])}
        for tau in TAUS:
            largos = [e for e in es if e["ultimo"] - e["t0"] + 1 > tau]
            fila[f"tau{tau}"] = {
                "largos": len(largos),
                "largos_no": sum(1 for e in largos if not e["decision"]),
                "si_soltado_corto": sum(1 for e in es if e["decision"] and e["otras"] and e["ultimo"] - e["t0"] + 1 <= tau),
                "si_soltado_largo": sum(1 for e in es if e["decision"] and e["otras"] and e["ultimo"] >= e["t0"] + tau),
                "vidas_con_largos": len({e["vida"] for e in largos}),
            }
        out[sorteo] = fila
    return out


def main() -> None:
    carpeta, salida = sys.argv[1], sys.argv[2]
    res: Dict[str, Any] = {}
    for ruta in sorted(glob.glob(os.path.join(carpeta, "*.json.gz"))):
        with gzip.open(ruta, "rt", encoding="utf-8") as f:
            t = json.load(f)
        encs = encuentros(t["registros"])
        nombre = os.path.basename(ruta)[: -len(".json.gz")]
        res[nombre] = {"vidas": len({e["vida"] for e in encs}), "por_sorteo": resumir(encs)}
        print(nombre, json.dumps(res[nombre], ensure_ascii=False))
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
