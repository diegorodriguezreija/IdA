"""Encargo 54a: el arreglo del olvido (``Proposicion.OLVIDO_ENTERO``) medido con y sin él, sobre el mismo código
(``conducta/buscar`` con ``origin/main`` fusionado, que ya tiene Huir).

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1b/olvido/con_olvido.py <antes|despues> herramientas/<script>.py [args]
    python datos/evaluacion/fase3_paso1b/olvido/con_olvido.py <antes|despues> ajedrez <semilla> <partidas> <salida.json.gz>

Puerta, fijada antes de medir (del encargo): Crafter, semillas 31-33, 20 000 pasos, sin herencia, con manual: razón de
Hodges-Lehmann de la duración de la vida (después / antes) ≥ 0,95 y ningún logro que baje (D17: McNemar exacta con Holm
entre los 22, p < 0,05). FourRooms (31-32, 100 episodios, con y sin manual) y ajedrez (31-32, 100 partidas) se informan.
Predicción: sin manual ni herencia (FourRooms sin manual; ajedrez, donde el instrumento no aplica el manual) la fórmula
es la misma y el resultado debe salir idéntico. Plazo lógico 40 y 0 latidos cortados en todo el lote.
"""
import gzip
import json
import os
import runpy
import sys

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
sys.path.insert(0, RAIZ)

from ida.nucleo.memoria.proposiciones import Proposicion  # noqa: E402

if __name__ == "__main__":
    version = sys.argv[1]
    if version not in ("antes", "despues"):
        raise SystemExit(f"versión desconocida: {version}")
    Proposicion.OLVIDO_ENTERO = version == "despues"
    print("OLVIDO_ENTERO:", Proposicion.OLVIDO_ENTERO, flush=True)
    if sys.argv[2] == "ajedrez":
        sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_huir"))
        from medir_huir import medir_ajedrez
        res = medir_ajedrez([int(sys.argv[3])], int(sys.argv[4]), desempatar=True)
        with gzip.open(sys.argv[5], "wt", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
        print({k: v for k, v in res.items() if k != "partidas_detalle"})
    else:
        sys.argv = sys.argv[2:]
        sys.path.insert(0, os.path.dirname(os.path.abspath(sys.argv[0])))
        runpy.run_path(sys.argv[0], run_name="__main__")
