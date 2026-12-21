"""Fase 3, paso 1 (encargo 44): vidas de IdA en la pradera, con el bucle común, una ablación y las medidas de C.2.

Uso (desde la raíz):
    python datos/evaluacion/fase3_paso1/ida_pradera.py <sin|con> <ablacion> <salida.jsonl> <semilla> <k_desde> <k_hasta>

``sem_vida = semilla·1000 + k`` para k en [k_desde, k_hasta). Cada vida es una línea JSON (se puede reanudar: las vidas
ya escritas no se repiten). lobos=3, reposicion=60, longitud=3000, plazo lógico 40 (``ops_por_ms = 40``). Las semillas
de desarrollo son 31–33; las reservadas (6010–6019) solo con ``--reservada`` (parte E).
"""
from __future__ import annotations

import json
import os
import sys
import time
from typing import Any, Dict

RAIZ = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, RAIZ)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from ablacion import aplicar, contar_caras  # noqa: E402
from medidas_paso1 import SondaPaso1, medidas_vida  # noqa: E402

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

LOBOS, REPOSICION, LONGITUD = 3, 60, 3000
DESARROLLO = (31, 32, 33)
RESERVADAS = tuple(range(6010, 6020))


def vida(sem_vida: int, manual: bool) -> Dict[str, Any]:
    mundo = MundoPradera(lobos=LOBOS, reposicion=REPOSICION, longitud=LONGITUD, manual=manual)
    mundo.reiniciar(sem_vida)
    sonda = SondaPaso1(mundo)
    mem = Memoria(mundo.perfil.memoria)
    if manual:
        mem.aplicar_manual(mundo.manual())
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
    org.ops_por_ms = 40.0
    caras: Dict[str, int] = {}
    verbos: Dict[str, int] = {}

    def al_latir(o: Any, onda: Any) -> None:
        contar_caras(onda, caras)
        a = onda.reactiva.ef.get("Accion", {}).get("Accion")
        if a is not None:
            v = str(getattr(a.carga.get("verbo"), "value", a.carga.get("verbo")))
            verbos[v] = verbos.get(v, 0) + 1

    t0 = time.perf_counter()
    org.vivir(20 * mundo.longitud, al_latir=al_latir)
    d = mundo.diagnostico()
    fila = medidas_vida(sonda, mundo.env.paso)
    fila.update({"sem_vida": sem_vida, "causa": d.get("causa_muerte"), "latidos": org.ciclo,
                 "latidos_cortados": int(org.contadores["guillotinas"]), "caras": caras, "verbos": verbos,
                 "tragos": d.get("tragos_bebidos"), "bayas": d.get("bayas_comidas"),
                 "tiempos_siguiente_comida": d.get("tiempos_siguiente_comida"),
                 "vano": {k: d[k] for k in d if k.startswith("interacciones_arbusto_vacio")},
                 "llegadas": {k: d.get(k) for k in ("vueltas_a_lo_recordado", "descubrimientos", "llegadas_a_la_vista")},
                 "t_segundos": round(time.perf_counter() - t0, 1)})
    return fila


def main() -> None:
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    manual_txt, ablacion, salida = args[0], args[1], os.path.abspath(args[2])
    semilla, k0, k1 = int(args[3]), int(args[4]), int(args[5])
    permitidas = DESARROLLO + (RESERVADAS if "--reservada" in sys.argv else ())
    if semilla not in permitidas:
        raise SystemExit(f"semilla {semilla} no permitida")
    aplicar(ablacion)
    hechas = set()
    if os.path.exists(salida):
        with open(salida, encoding="utf-8") as f:
            hechas = {json.loads(linea)["sem_vida"] for linea in f if linea.strip()}
    for k in range(k0, k1):
        sem = semilla * 1000 + k
        if sem in hechas:
            continue
        fila = vida(sem, manual_txt == "con")
        fila.update({"manual": manual_txt, "ablacion": ablacion, "semilla": semilla, "k": k})
        with open(salida, "a", encoding="utf-8") as f:
            f.write(json.dumps(fila, ensure_ascii=False) + "\n")
        print(f"{manual_txt} {ablacion} {sem}: pasos={fila['pasos']} causa={fila['causa']} caras={fila['caras']} "
              f"cortados={fila['latidos_cortados']} t={fila['t_segundos']}s", flush=True)


if __name__ == "__main__":
    main()
