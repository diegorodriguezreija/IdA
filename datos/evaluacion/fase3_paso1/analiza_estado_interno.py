"""Fase 3, paso 1 (encargo 43), parte B: resume el estado interno registrado por ``estado_interno.py``.

Uso: python datos/evaluacion/fase3_paso1/analiza_estado_interno.py <sin_manual.json> <con_manual.json>
Escribe el resumen en la salida estándar (lo copia DISENO.md, B.0).
"""
from __future__ import annotations

import collections
import json
import sys
from typing import Any, Dict, List


def filas(vida: Dict[str, Any]) -> List[Dict[str, Any]]:
    return [dict(zip(vida["columnas"], f, strict=True)) for f in vida["filas"]]


def nombre(estrategia: str) -> str:
    partes = estrategia.split(":")
    return partes[1] if len(partes) > 1 else (estrategia or "ninguna")


def pct(a: int, b: int) -> str:
    return f"{a}/{b} ({100.0 * a / b:.1f} %)" if b else f"{a}/0"


def resumen(ruta: str, etiqueta: str) -> None:
    vidas = json.load(open(ruta, encoding="utf-8"))
    F = [dict(f, sem=v["sem_vida"]) for v in vidas for f in filas(v)]
    desp = [f for f in F if not f["dormida"]]
    esp = [f for f in desp if f["verbo"] == "ESPERAR"]
    print(f"\n=== {etiqueta}: {len(vidas)} vidas, {len(F)} latidos, despierta {len(desp)}; cortados "
          f"{sum(v['cortados'] for v in vidas)}")
    print("vidas:", [(v["sem_vida"], v["pasos"], v["causa"], v["tragos"], v["bayas"]) for v in vidas])
    print("ESPERAR despierta:", pct(len(esp), len(desp)))
    print("  sin candidatos (ninguna estrategia propone):", pct(sum(1 for f in esp if not f["evaluados"]), len(esp)))
    print("  con alguna estrategia activa:", pct(sum(1 for f in esp if f["estrategias_activas"]), len(esp)))
    print("  ganadoras de todos los latidos despierta:",
          collections.Counter((f["verbo"], nombre(f["estrategia"])) for f in desp).most_common(8))
    # calma y necesidad
    for cal in (1, 0):
        sub = [f for f in desp if f["calma"] == cal]
        e = [f for f in sub if f["verbo"] == "ESPERAR"]
        print(f"  calma={cal}: latidos despierta {len(sub)}, ESPERAR {pct(len(e), len(sub))}")
    sin_calma_por_hambre = [f for f in desp if f["hambre_soma"] >= 0.6]
    print("  hambre del soma ≥ 0,6 (Explorar no elegible):",
          pct(sum(1 for f in sin_calma_por_hambre if f["verbo"] == "ESPERAR"), len(sin_calma_por_hambre)), "son ESPERAR")
    # nada con valor a la vista (lo que IdA valora: ninguna cosa con nutritivo > 0,1)
    nada = [f for f in desp if f["max_nutritivo_cosas"] <= 0.1]
    print("  nada con valor a la vista (IdA: nutritivo ≤ 0,1):", len(nada), "latidos; ESPERAR",
          pct(sum(1 for f in nada if f["verbo"] == "ESPERAR"), len(nada)))
    print("    por nivel del agua (mínimo de comida y agua del cuerpo):")
    por_nivel: Dict[int, List[int]] = collections.defaultdict(lambda: [0, 0])
    for f in nada:
        n = min(f["agua"], f["comida"])
        por_nivel[n][1] += 1
        por_nivel[n][0] += int(f["verbo"] == "ESPERAR")
    print("     ", {k: f"{a}/{b}" for k, (a, b) in sorted(por_nivel.items())})
    # en calma: qué estrategias activas hay cuando se espera
    e_calma = [f for f in esp if f["calma"]]
    print("  ESPERAR en calma: activas",
          collections.Counter(tuple(nombre(k) for k, _ in f["estrategias_activas"]) for f in e_calma).most_common(4),
          "| impulso de exploración", collections.Counter(f["impulsos"].get("exploracion") for f in e_calma).most_common(3))
    # cuando hay candidatos y gana ESPERAR o acecha
    otros = [f for f in esp if f["evaluados"]]
    print("  ESPERAR con candidatos:", len(otros), [f["evaluados"][:2] for f in otros[:3]])
    # el río
    rio = [f for f in desp if f["rio_nutritivo"] >= 0.0]
    print(f"  el río en la Exterocepcion: {len(rio)} latidos, en {len({f['sem'] for f in rio})} vidas; atendido (Objeto) "
          f"{sum(f['rio_atendido'] for f in rio)}; al alcance {sum(f['rio_al_alcance'] for f in rio)}; "
          f"nutritivo>0 {sum(1 for f in rio if f['rio_nutritivo'] > 0)}")
    alc = [f for f in rio if f["rio_al_alcance"]]
    if alc:
        print("    al alcance: sed (intensidad) ", collections.Counter(round(f["impulsos"].get("sed", 0.0), 1) for f in alc).most_common(6))
        print("    al alcance: ganadoras", collections.Counter((f["verbo"], nombre(f["estrategia"]), f["motivo"][:28]) for f in alc).most_common(8))
        print("    al alcance: alimentarse activa", sum(1 for f in alc if any(nombre(k) == "alimentarse" for k, _ in f["estrategias_activas"])),
              "| pasos de alimentarse", collections.Counter(p for f in alc for k, p in f["estrategias_activas"] if nombre(k) == "alimentarse").most_common(5))
        print("    al alcance con sed > 0,3:", sum(1 for f in alc if f["impulsos"].get("sed", 0) > 0.3),
              "| de ellos COMER:", sum(1 for f in alc if f["impulsos"].get("sed", 0) > 0.3 and f["verbo"] == "COMER"))
    vis = [f for f in rio if not f["rio_al_alcance"]]
    print("    a la vista, no al alcance: ganadoras", collections.Counter((f["verbo"], nombre(f["estrategia"])) for f in vis).most_common(6))
    print("      sed media", round(sum(f["impulsos"].get("sed", 0.0) for f in vis) / max(1, len(vis)), 3),
          "| motivo de MOVER", collections.Counter(f["motivo"][:30] for f in vis if f["verbo"] == "MOVER").most_common(5))
    # trayectoria por vida: último MOVER y paso de pérdida de calma
    for v in vidas:
        fv = [f for f in filas(v) if not f["dormida"]]
        mov = [f["paso"] for f in fv if f["verbo"] == "MOVER"]
        sin_calma = next((f["paso"] for f in fv if not f["calma"]), None)
        cola = 0
        for f in reversed(fv):
            if f["verbo"] != "ESPERAR":
                break
            cola += 1
        print(f"    {v['sem_vida']}: pasos {v['pasos']} ({v['causa']}); último MOVER en {mov[-1] if mov else None}; "
              f"pierde la calma en {sin_calma}; ESPERAR seguidos al final {cola}")


def main() -> None:
    resumen(sys.argv[1], "sin manual")
    resumen(sys.argv[2], "con manual")


if __name__ == "__main__":
    main()
