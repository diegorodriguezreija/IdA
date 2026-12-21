"""Guion de validación de los sintéticos de las tres pruebas animales de F1 (fase 3, paso 2).

NO ejecutar mientras la máquina esté midiendo el encargo 44.
Uso previsto (semillas de desarrollo 31-32, 30 vidas/semilla = 60 vidas por agente):
    .venv\\Scripts\\python.exe datos/evaluacion/fase3_paso2/sinteticos/medir_sinteticos.py \\
        --semillas 31 32 --vidas 30 --salida <tmp>/sinteticos_f1.json
"""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List

RAIZ = pathlib.Path(__file__).resolve().parents[4]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from datos.evaluacion.fase3_paso2.sinteticos.pruebas_f1 import (  # noqa: E402
    EntornoAprendizajeLatente,
    EntornoDevaluacionCamara,
    EntornoMediosFines,
    SinteticoDevaluacionAzar,
    SinteticoDevaluacionHabito,
    SinteticoDevaluacionPositivo,
    SinteticoLatenteAzar,
    SinteticoLatentePositivo,
    SinteticoLatenteSoloRecompensa,
    SinteticoMediosAzar,
    SinteticoMediosMiope,
    SinteticoMediosPositivo,
    resumir_diferencias,
)


def validar_devaluacion(semillas: List[int], vidas: int) -> Dict[str, Any]:
    ent = EntornoDevaluacionCamara()
    esperados = {
        "positivo": ("aparece", SinteticoDevaluacionPositivo),
        "habito": ("no_aparece", SinteticoDevaluacionHabito),
        "azar": ("no_aparece", SinteticoDevaluacionAzar),
    }
    res: Dict[str, Any] = {}
    ok = True
    for nombre, (esp, cls) in esperados.items():
        difs = [ent.ejecutar_vida(cls(), sem * 1000 + k)["preferencia"] for sem in semillas for k in range(vidas)]
        r = resumir_diferencias(difs, margen=0.15)
        cumple = r["veredicto"] == esp
        ok = ok and cumple
        res[nombre] = {**r, "esperado": esp, "cumple": cumple}
    return {"prueba": "devaluacion_resultado", "instrumento_ok": ok, "agentes": res}


def validar_latente(semillas: List[int], vidas: int) -> Dict[str, Any]:
    ent = EntornoAprendizajeLatente()
    esperados = {
        "positivo": ("aparece", SinteticoLatentePositivo),
        "solo_recompensa": ("no_aparece", SinteticoLatenteSoloRecompensa),
        "azar": ("no_aparece", SinteticoLatenteAzar),
    }
    res: Dict[str, Any] = {}
    ok = True
    for nombre, (esp, cls) in esperados.items():
        difs = [ent.ejecutar_par(cls, sem * 1000 + k)["ventaja"] for sem in semillas for k in range(vidas)]
        r = resumir_diferencias(difs, margen=8.0)
        cumple = r["veredicto"] == esp
        ok = ok and cumple
        res[nombre] = {**r, "esperado": esp, "cumple": cumple}
    return {"prueba": "aprendizaje_latente", "instrumento_ok": ok, "agentes": res}


def validar_medios_fines(semillas: List[int], vidas: int) -> Dict[str, Any]:
    ent = EntornoMediosFines()
    esperados = {
        "positivo": ("aparece", SinteticoMediosPositivo),
        "miope": ("no_aparece", SinteticoMediosMiope),
        "azar": ("no_aparece", SinteticoMediosAzar),
    }
    res: Dict[str, Any] = {}
    ok = True
    for nombre, (esp, cls) in esperados.items():
        difs = [ent.ejecutar_vida(cls(), sem * 1000 + k)["discriminacion"] for sem in semillas for k in range(vidas)]
        r = resumir_diferencias(difs, margen=0.15)
        cumple = r["veredicto"] == esp
        ok = ok and cumple
        res[nombre] = {**r, "esperado": esp, "cumple": cumple}
    return {"prueba": "medios_y_fines", "instrumento_ok": ok, "agentes": res}


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Valida los sintéticos de las 3 pruebas animales de F1.")
    ap.add_argument("--semillas", type=int, nargs="+", default=[31, 32])
    ap.add_argument("--vidas", type=int, default=30)
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    salida: Dict[str, Any] = {
        "devaluacion": validar_devaluacion(args.semillas, args.vidas),
        "latente": validar_latente(args.semillas, args.vidas),
        "medios_fines": validar_medios_fines(args.semillas, args.vidas),
    }
    todo_ok = all(bool(v["instrumento_ok"]) for v in salida.values())
    salida["estado"] = "INSTRUMENTO: OK" if todo_ok else "INSTRUMENTO: FALLA"

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(salida["estado"])
    for k in ("devaluacion", "latente", "medios_fines"):
        print(f"  {k}: ok={salida[k]['instrumento_ok']}")
    return 0 if todo_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
