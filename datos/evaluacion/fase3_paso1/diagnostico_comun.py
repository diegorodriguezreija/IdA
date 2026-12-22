"""Fase 3, paso 1 (encargo 43), parte A.1: el diagnóstico de la pradera con el bucle común.

Repite las medidas de ``datos/evaluacion/pradera/piloto/DIAGNOSTICO.md`` (vio el agua, candidato, llegó a la orilla,
bebió, reparto de acciones, causas, desplazamiento), con las mismas sondas de solo lectura del piloto
(``SondaVida`` y ``BuscadorGuionizado`` de ``diagnostico_piloto.py``, importadas sin cambios), pero con el bucle común:
``Organismo.vivir`` (con la fase de descanso de D6) y la memoria construida como en el cierre de la fase 2
(``Memoria(m.perfil.memoria)``; con manual, ``aplicar_manual``). Es el bucle de ``medir_panel.py``, función ``pradera``.

Añade, solo para la tarea A.2, cuántos arbustos vacía IdA (deja a 0 bayas al comer) y cuántas manchas agota.

Uso (desde la raíz del repositorio):
    python datos/evaluacion/fase3_paso1/diagnostico_comun.py <ida_sin|ida_con|buscador> <salida.json> [semillas...]

Configuración fija: lobos=3, reposicion=60, longitud=3000, semillas 31–33, 10 vidas por semilla (sem_vida = s*1000+v),
plazo lógico 40 (``ops_por_ms = 40``). No modifica el mundo ni el organismo.
"""
from __future__ import annotations

import collections
import importlib.util
import json
import os
import sys
import time
from typing import Any, Dict, List

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "diagnostico_piloto", os.path.join(RAIZ, "datos", "evaluacion", "pradera", "piloto", "diagnostico_piloto.py"))
piloto = importlib.util.module_from_spec(_spec)
assert _spec.loader is not None
_spec.loader.exec_module(piloto)

LOBOS, REPOSICION, LONGITUD = 3, 60, 3000


class SondaAgotamiento:
    """A.2: arbustos vaciados y manchas agotadas al comer (lee el entorno después de cada paso; no lo cambia)."""

    def __init__(self, mundo: MundoPradera) -> None:
        env = mundo.env
        self.vaciados: set = set()
        self.manchas_agotadas: int = 0
        self.min_frac_mancha: float = 1.0
        self.bayas_por_mancha: collections.Counter = collections.Counter()
        orig = env.step

        def step(accion: str) -> Dict[str, Any]:
            delante = env.casilla_delante()
            res = orig(accion)
            if res.get("comio") and delante in env.arbustos:
                arb = env.arbustos[delante]
                self.bayas_por_mancha[arb.mancha_id] += 1
                if arb.bayas(env.paso, env.reposicion) == 0:
                    self.vaciados.add(arb.id)
                mancha = env.manchas[arb.mancha_id]
                quedan = sum(a.bayas(env.paso, env.reposicion) for a in mancha)
                self.min_frac_mancha = min(self.min_frac_mancha, quedan / (5.0 * len(mancha)))
                if quedan == 0:
                    self.manchas_agotadas += 1
            return res

        env.step = step  # type: ignore[method-assign]

    def fila(self) -> Dict[str, Any]:
        return {"arbustos_vaciados": len(self.vaciados), "manchas_agotadas": self.manchas_agotadas,
                "min_fraccion_mancha": round(self.min_frac_mancha, 4),
                "max_bayas_una_mancha": max(self.bayas_por_mancha.values(), default=0)}


def vida_ida(sem_vida: int, semilla: int, manual: bool) -> Dict[str, Any]:
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=manual)
    mundo.reiniciar(sem_vida)
    sonda = piloto.SondaVida(mundo)
    agot = SondaAgotamiento(mundo)
    obs_orig = mundo.observar

    def observar():
        obs = obs_orig()
        sonda.registrar_observacion(obs, mundo.env.paso)
        return obs

    mundo.observar = observar  # type: ignore[method-assign]
    mem = Memoria(mundo.perfil.memoria)
    if manual:
        mem.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
    org.ops_por_ms = 40.0
    ganadoras: collections.Counter = collections.Counter()

    def al_latir(o, onda):
        sonda.registrar_onda(onda)
        a = onda.reactiva.ef.get("Accion", {}).get("Accion") if onda is not None else None
        c = a.carga if a is not None else {}
        ganadoras[str((c.get("origen") or {}).get("estrategia", "")) or "ninguna"] += 1

    org.vivir(20 * mundo.longitud, al_latir=al_latir)
    fila = sonda.resumen_vida(sem_vida, semilla, int(org.contadores["guillotinas"]))
    d = mundo.diagnostico()
    fila.update(agot.fila())
    fila.update({"latidos": org.ciclo, "tiempos_siguiente_comida": d["tiempos_siguiente_comida"],
                 "interacciones_arbusto_vacio": d["interacciones_arbusto_vacio"],
                 "vano": {k: d[k] for k in d if k.startswith("interacciones_arbusto_vacio_")},
                 "pasos_despierta": d["pasos_despierta"], "llegadas": {k: d[k] for k in (
                     "vueltas_a_lo_recordado", "descubrimientos", "llegadas_a_la_vista")},
                 "ganadoras": dict(ganadoras)})
    return fila


def vida_buscador(sem_vida: int, semilla: int) -> Dict[str, Any]:
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=False)
    mundo.reiniciar(sem_vida)
    sonda = piloto.SondaVida(mundo)
    agot = SondaAgotamiento(mundo)
    agente = piloto.BuscadorGuionizado()
    while not mundo.terminado():
        obs = mundo.observar()
        sonda.registrar_observacion(obs, mundo.env.paso)
        mundo.ejecutar_primitivas([agente.decidir(obs)])
    fila = sonda.resumen_vida(sem_vida, semilla, 0)
    d = mundo.diagnostico()
    fila.update(agot.fila())
    fila.update({"tiempos_siguiente_comida": d["tiempos_siguiente_comida"],
                 "interacciones_arbusto_vacio": d["interacciones_arbusto_vacio"],
                 "vano": {k: d[k] for k in d if k.startswith("interacciones_arbusto_vacio_")},
                 "pasos_despierta": d["pasos_despierta"]})
    return fila


def main() -> None:
    agente, salida = sys.argv[1], os.path.abspath(sys.argv[2])
    semillas = tuple(int(s) for s in sys.argv[3:]) or (31, 32, 33)
    if any(s not in (31, 32, 33) for s in semillas):
        raise SystemExit("solo semillas de desarrollo 31–33")
    t0 = time.perf_counter()
    vidas: List[Dict[str, Any]] = []
    for s in semillas:
        for v in range(10):
            sem = s * 1000 + v
            if agente == "buscador":
                vidas.append(vida_buscador(sem, s))
            else:
                vidas.append(vida_ida(sem, s, manual=(agente == "ida_con")))
            print(f"{agente} {sem}: pasos={vidas[-1]['pasos']} causa={vidas[-1]['causa_muerte']}", flush=True)
    res = {"agente": agente, "config": {"lobos": LOBOS, "reposicion": REPOSICION, "longitud": LONGITUD,
                                        "plazo_logico": 40.0, "bucle": "Organismo.vivir" if agente != "buscador" else "guion"},
           "t_segundos": round(time.perf_counter() - t0, 2),
           "resumen": piloto.resumir_agente(agente, vidas), "vidas": vidas}
    os.makedirs(os.path.dirname(salida), exist_ok=True)
    with open(salida, "w", encoding="utf-8") as f:
        json.dump(res, f, ensure_ascii=False, indent=1)
    print(f"[{agente}] vidas={len(vidas)} cortados={res['resumen']['guillotinas']} t={res['t_segundos']}s")


if __name__ == "__main__":
    main()
