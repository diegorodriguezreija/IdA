"""Fase 3, paso 1b (encargo 47), B.3: la celda B en una sala más grande (el aparato, no la firma ni el umbral).

Reutiliza ``datos/evaluacion/fase3_paso1/lab_paso1.py`` sin cambiarlo: solo sustituye la configuración de la celda B
(tamaño de la sala, comedero en el centro de la pared de arriba, agente en el centro, mismo rumbo y misma pausa de 150
pasos) por la de ``SALAS[tamano]``. El entorno (``EntornoExtincion``) y ``herramientas/laboratorio*.py`` no cambian (R0).
La celda N no cambia. Las ablaciones son las del paso 1b (``ablacion_1b.py``).

Uso (desde la raíz), con el tamaño de la sala delante:
    python datos/evaluacion/fase3_paso1b/lab_paso1b.py <tamano> r1 <salida.json>
    python datos/evaluacion/fase3_paso1b/lab_paso1b.py <tamano> sinteticos B <agente> <replica> <salida.json>
    python datos/evaluacion/fase3_paso1b/lab_paso1b.py <tamano> veredictos_B <carpeta> <salida.json>
    python datos/evaluacion/fase3_paso1b/lab_paso1b.py <tamano> techo <carpeta_o_fichero>... (comprueba el techo, DISENO 1b)
    python datos/evaluacion/fase3_paso1b/lab_paso1b.py <tamano> ida <celda> <condicion> <ablacion> <semilla> <k0> <k1> <salida>
"""
from __future__ import annotations

import glob
import json
import os
import sys
from typing import Any, Dict, List

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "datos", "evaluacion", "fase3_paso1"))

import lab_paso1 as lp  # noqa: E402

sys.path.insert(0, AQUI)
from ablacion_1b import aplicar  # noqa: E402

lp.aplicar = aplicar      # las ablaciones del paso 1b (``ablacion_1b.py``), también ``main``

TAMANOS = (31, 61, 91)


def configurar(tamano: int) -> int:
    """Pone la celda B en la sala de ``tamano`` y devuelve su techo: la mayor distancia Manhattan desde la casilla de
    partida (el centro) a una casilla interior."""
    if tamano not in TAMANOS:
        raise SystemExit(f"tamaño {tamano} no previsto ({TAMANOS})")
    c = tamano // 2
    lp.CELDAS["B"]["config"] = dict(lp.CELDAS["B"]["config"], tamano=tamano, comedero=[c, 0], agente=[c, c])
    return 2 * (c - 1)


def techo(tamano: int, rutas: List[str]) -> Dict[str, Any]:
    """Criterio del techo (DISENO.md, «Paso 1b», B.3): en cada condición, a lo más el 5 % de las vidas con
    desplazamiento máximo ≥ techo − 2 y la mediana ≤ 0,75·techo."""
    t = configurar(tamano)
    por: Dict[str, List[float]] = {}
    for r in rutas:
        ficheros = (glob.glob(os.path.join(r, "B_*.json")) + glob.glob(os.path.join(r, "*.jsonl"))) if os.path.isdir(r) else [r]
        for f in ficheros:
            if f.endswith(".jsonl"):
                with open(f, encoding="utf-8") as fh:
                    for linea in fh:
                        v = json.loads(linea)
                        if v.get("celda") == "B":
                            por.setdefault(f"ida {v['condicion']} {v['ablacion']}", []).append(v["desplazamiento_max"])
            elif f.endswith(".json"):
                with open(f, encoding="utf-8") as fh:
                    d = json.load(fh)
                if d.get("celda") == "B" and "vidas" in d:
                    for cond, vs in d["vidas"].items():
                        por.setdefault(f"{d['tipo']} {cond}", []).extend(x["desplazamiento_max"] for x in vs)
                elif "vidas" not in d:     # r1
                    for k, v in d.items():
                        if k.startswith("B "):
                            por.setdefault(f"r1 {k}", []).append(v["desplazamiento_max"])
    res: Dict[str, Any] = {"tamano": tamano, "techo": t, "condiciones": {}}
    ok = True
    for k, xs in sorted(por.items()):
        xs = sorted(xs)
        med = xs[len(xs) // 2] if len(xs) % 2 else (xs[len(xs) // 2 - 1] + xs[len(xs) // 2]) / 2
        cerca = sum(1 for x in xs if x >= t - 2) / len(xs)
        bien = cerca <= 0.05 and med <= 0.75 * t
        ok = ok and bien
        res["condiciones"][k] = {"n": len(xs), "mediana": med, "max": xs[-1], "frac_cerca_del_techo": round(cerca, 4),
                                 "pasa": bien}
    res["pasa"] = ok
    return res


def veredictos_b(carpeta: str, salida: str) -> None:
    res: Dict[str, Any] = {}
    for tipo in lp.TIPOS:
        esperado = lp.ESPERADO.get((tipo, "B"), "no aparece")
        por_r = []
        for r in range(5):
            with open(os.path.join(carpeta, f"B_{tipo}_r{r}.json"), encoding="utf-8") as fh:
                por_r.append(lp.firma("B", json.load(fh)["vidas"]))
        n_ok = sum(1 for f in por_r if f["veredicto"] == esperado)
        res[f"B {tipo}"] = {"esperado": esperado, "aciertos": n_ok, "replicas": por_r}
        print(f"B {tipo:10s} esperado {esperado:11s} aciertos {n_ok}/5 {[f['veredicto'] for f in por_r]} "
              f"medias r0 {por_r[0]['medias']}")
    with open(salida, "w", encoding="utf-8") as fh:
        json.dump(res, fh, ensure_ascii=False, indent=1)


def main() -> None:
    tamano, orden, args = int(sys.argv[1]), sys.argv[2], sys.argv[3:]
    configurar(tamano)
    if orden == "r1":
        lp.aplicar("main")    # R1 es una vida de main: todo apagado
        lp.r1(os.path.abspath(args[0]))
    elif orden == "sinteticos":
        if args[0] != "B":
            raise SystemExit("solo la celda B")
        lp.sinteticos("B", args[1], int(args[2]), os.path.abspath(args[3]))
    elif orden == "veredictos_B":
        veredictos_b(os.path.abspath(args[0]), os.path.abspath(args[1]))
    elif orden == "techo":
        print(json.dumps(techo(tamano, args), ensure_ascii=False, indent=1))
    elif orden == "ida":
        lp.vidas_ida(args[0], args[1], args[2], int(args[3]), int(args[4]), int(args[5]), os.path.abspath(args[6]))
    else:
        raise SystemExit(__doc__)


if __name__ == "__main__":
    main()
