"""Resumen de la medición de MiniHack (encargo 63, parte D): éxito con IC 95 % (Wilson), diferencia frente al azar con su
IC 95 % (Newcombe) y causas de los fallos, por tarea y condición.

Uso: python herramientas/resumen_minihack.py CARPETA   (la carpeta con los JSON de evaluar_minihack.py)
"""

import glob
import os
import sys
from typing import Any, Dict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from datos_json import leer_json  # noqa: E402
from evaluar_minihack import diferencia_newcombe  # noqa: E402

TAREAS = ("Room-Monster-15x15", "KeyRoom-S5", "Memento-Short-F2")
CONDICIONES = ("manual", "sin_manual", "azar")


def cargar(carpeta: str) -> Dict[str, Dict[str, Any]]:
    datos: Dict[str, Dict[str, Any]] = {}
    for ruta in sorted(glob.glob(os.path.join(carpeta, "*.json*"))):
        d = leer_json(ruta)
        corto = d["entorno"].replace("MiniHack-", "").replace("-v0", "")
        datos.setdefault(corto, {})[d["condicion"]] = d
    return datos


def main() -> int:
    datos = cargar(sys.argv[1])
    cortados = 0
    for tarea in TAREAS:
        if tarea not in datos:
            continue
        print(f"\n## {tarea}" + (" (informativa)" if tarea.startswith("Memento") else ""))
        print("| Condición | Éxito | IC 95 % | Diferencia frente al azar (puntos) | IC 95 % (Newcombe) | Causas | Pasos medios |"
              " Latidos cortados | Commit |")
        print("|---|---|---|---|---|---|---|---|---|")
        azar = datos[tarea].get("azar")
        for c in CONDICIONES:
            d = datos[tarea].get(c)
            if d is None:
                continue
            cortados += int(d["latidos_cortados"])
            if azar is not None and c != "azar":
                dif, ic = diferencia_newcombe(d["exitos"], d["episodios"], azar["exitos"], azar["episodios"])
                txt_dif, txt_ic = f"{dif:+.1f}", f"[{ic[0]:+.1f}; {ic[1]:+.1f}]"
            else:
                txt_dif, txt_ic = "—", "—"
            causas = ", ".join(f"{k} {v}" for k, v in d["causas_fin"].items())
            print(f"| {c} | {d['exitos']}/{d['episodios']} ({d['tasa_exito']} %) | {d['ic95_exito']} | {txt_dif} | {txt_ic} |"
                  f" {causas} | {d['pasos_medios']} | {d['latidos_cortados']} | {str(d.get('commit'))[:8]}"
                  f"{'' if d.get('arbol_limpio') else ' (árbol no limpio)'} |")
    print(f"\nLatidos cortados en todo el lote: {cortados}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
