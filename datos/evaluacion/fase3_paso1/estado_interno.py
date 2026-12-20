"""Fase 3, paso 1 (encargo 43), parte B: el estado interno de IdA en unas pocas vidas de la pradera (diagnóstico).

Con el bucle común (``Organismo.vivir``, memoria como en el cierre), registra por latido, solo leyendo:
- el paso del entorno, el verbo y la estrategia ganadora, su motivo;
- los candidatos que compitieron en el Tribunal (``onda.notas["evaluados"]``: estrategia, verbo, motivo, total);
- las estrategias activas (``onda.estrategias``: id y paso);
- las intensidades de los impulsos (``onda.ef("Impulso")``), el hambre del soma (``Soma.hambre``), la alarma y si hay
  calma para explorar (``motivacion.calma``: la condición de ``Explorar``);
- lo que hay a la vista: agua o bayas en la ventana (el mundo) y lo que IdA valora (máximo ``nutritivo`` de las cosas);
  para el río, su ``nutritivo`` máximo y si está al alcance (proximidad 1).

Uso: python datos/evaluacion/fase3_paso1/estado_interno.py <sin|con> <salida.json> <sem_vida> [<sem_vida> ...]
Solo semillas de desarrollo (31–33, ``sem_vida`` = s·1000 + v). No cambia nada del organismo ni del mundo.
"""
from __future__ import annotations

import json
import os
import sys
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from ida.sistemas.motivacion import CALMA_HAMBRE, CALMA_PELIGRO  # noqa: E402


def vida(sem: int, manual: bool) -> Dict[str, Any]:
    m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=manual)
    m.reiniciar(sem)
    mem = Memoria(m.perfil.memoria)
    if manual:
        mem.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sem))
    org.ops_por_ms = 40.0
    filas: List[List[Any]] = []

    def al_latir(o, onda):
        e = m.env
        a = onda.reactiva.ef.get("Accion", {}).get("Accion")
        c = a.carga if a is not None else {}
        imp = {k: round(float(p.carga.get("intensidad", p.arousal)), 3) for k, p in onda.ef("Impulso").items()}
        al = onda.ev("Supervivencia").get("alarma")   # lo que lee ``motivacion.calma``
        peligro = float(al.carga["peligro"]) if al is not None else 0.0
        rio = [p for p in onda.ev("Exterocepcion").values() if p.carga.get("clase") == "rio"]
        cosas = [p for p in onda.ev("Exterocepcion").values() if p.rasgo("lugar") < 0.5]
        evaluados = [[ev["sistema"], ev["verbo"], ev["motivo"], ev["total"]] for ev in (onda.notas.get("evaluados") or [])]
        filas.append([
            e.paso, getattr(c.get("verbo"), "value", ""), str((c.get("origen") or {}).get("estrategia", "")), str(c.get("motivo", "")),
            e.agua, e.comida, round(o.soma.hambre(), 3), int(e.dormido),
            int(peligro < CALMA_PELIGRO and o.soma.hambre() < CALMA_HAMBRE), round(peligro, 3), imp,
            sorted((k, str(p.carga.get("paso", ""))) for k, p in onda.estrategias.items()),
            evaluados,
            int(e._hay_agua_en_ventana()), int(e._hay_baya_en_ventana()),
            round(max((p.rasgo("nutritivo") for p in cosas), default=0.0), 3),
            round(max((p.rasgo("nutritivo") for p in rio), default=-1.0), 3),
            int(any(p.rasgo("proximidad") >= 1.0 for p in rio)),
            int(any(p.carga.get("clase") == "rio" for p in onda.ev("Objeto").values())),
        ])

    org.vivir(20 * m.longitud, al_latir=al_latir)
    d = m.diagnostico()
    return {"sem_vida": sem, "manual": manual, "pasos": d["pasos"], "causa": d["causa_muerte"], "latidos": org.ciclo,
            "cortados": int(org.contadores["guillotinas"]), "tragos": d["tragos_bebidos"], "bayas": d["bayas_comidas"],
            "columnas": ["paso", "verbo", "estrategia", "motivo", "agua", "comida", "hambre_soma", "dormida", "calma",
                         "peligro", "impulsos", "estrategias_activas", "evaluados", "agua_en_ventana", "bayas_en_ventana",
                         "max_nutritivo_cosas", "rio_nutritivo", "rio_al_alcance", "rio_atendido"],
            "filas": filas}


def main() -> None:
    manual = sys.argv[1] == "con"
    salida = os.path.abspath(sys.argv[2])
    sems = [int(x) for x in sys.argv[3:]]
    if any(s // 1000 not in (31, 32, 33) for s in sems):
        raise SystemExit("solo semillas de desarrollo 31–33")
    vidas = []
    for s in sems:
        vidas.append(vida(s, manual))
        print(f"{s} manual={manual}: pasos={vidas[-1]['pasos']} causa={vidas[-1]['causa']} cortados={vidas[-1]['cortados']}", flush=True)
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(vidas, f, ensure_ascii=False)


if __name__ == "__main__":
    main()
