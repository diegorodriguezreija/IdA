"""Medición de la prueba de generalidad en MiniHack (encargo 63, parte D): IdA con manual, IdA sin manual y un agente
aleatorio, en las mismas semillas.

Cada episodio es una vida nueva, independiente (``Azar(semilla).derivar(k)``, como en ``evaluar_minigrid.py``): IdA no
lleva nada de un episodio a otro. Las tres condiciones usan la misma semilla de episodio, así que ven el mismo nivel. El
agente aleatorio elige al azar uniforme entre las acciones de la tarea de MiniHack (las suyas, con las diagonales), no
entre las primitivas del cuerpo de IdA.

Causa del fin: «meta» (éxito), «muerte», «trampa» (Memento), «tiempo» (``max_episode_steps`` de la tarea), «atasco»
(se agotan los latidos sin terminar el episodio: IdA deja de actuar y en NetHack el tiempo no corre sin acción) y
«abortado». Tope de latidos: ``LATIDOS_POR_PASO`` por cada paso de la tarea, como en MiniGrid.

Uso (en WSL; NetHack no corre en Windows):

    python herramientas/evaluar_minihack.py --entorno MiniHack-KeyRoom-S5-v0 --condicion manual --episodios 200 \\
        --semilla 6100 --plazo-logico 40 --salida /tmp/minihack/keyroom_manual.json
"""

import argparse
import math
import os
import random
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.metadatos_ejecucion import metadatos_ejecucion  # noqa: E402
from ida.core.latido import Organismo  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
from datos_json import escribir_episodios  # noqa: E402

CONDICIONES = ("manual", "sin_manual", "azar")
EQUILIBRADO = {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60}
LATIDOS_POR_PASO = 20


def wilson(exitos: int, n: int, z: float = 1.96) -> List[float]:
    """IC 95 % de Wilson para una proporción, en %."""
    if n == 0:
        return [0.0, 0.0]
    p = exitos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(100 * max(0.0, centro - margen), 1), round(100 * min(1.0, centro + margen), 1)]


def diferencia_newcombe(e1: int, n1: int, e2: int, n2: int) -> Tuple[float, List[float]]:
    """Diferencia de proporciones p1 − p2 (en puntos %) con el IC 95 % híbrido de Newcombe (método 10, a partir de los
    intervalos de Wilson de cada una)."""
    p1, p2 = e1 / n1, e2 / n2
    l1, u1 = (v / 100 for v in wilson(e1, n1))
    l2, u2 = (v / 100 for v in wilson(e2, n2))
    d = p1 - p2
    abajo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    arriba = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return round(100 * d, 1), [round(100 * abajo, 1), round(100 * arriba, 1)]


def vida_ida(m: Any, azar_k: Azar, con_manual: bool, plazo_logico: Optional[float], latidos_por_paso: int,
             traza: Optional[List[Any]] = None) -> Dict[str, Any]:
    """Una vida de IdA en el episodio ya reiniciado."""
    memoria = Memoria(m.perfil.memoria)
    if con_manual:
        memoria.aplicar_manual(m.manual())
    org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniHack", **EQUILIBRADO), memoria, azar_k, con_experiencia=True)
    org.ops_por_ms = plazo_logico
    acciones: Dict[str, int] = {}

    def anotar(o: Any, onda: Any) -> None:
        accion = onda.ef("Accion").get("Accion")
        if accion is None:
            return
        verbo = getattr(accion.carga.get("verbo"), "value", accion.carga.get("verbo"))
        acciones[str(verbo)] = acciones.get(str(verbo), 0) + 1
        if traza is not None:
            traza.append((o.ciclo, str(verbo), str(accion.carga.get("objetivo")), m.t))

    vividos = org.vivir(latidos_por_paso * int(m.diagnostico()["max_pasos"]), al_latir=anotar)
    return {"latidos": int(vividos), "latidos_cortados": int(org.contadores["guillotinas"]), "acciones": acciones}


def vida_azar(m: Any, semilla: int) -> Dict[str, Any]:
    """Una vida del agente aleatorio: acciones de la tarea de MiniHack al azar uniforme."""
    rng = random.Random(semilla)
    n = m.acciones_nativas()
    while not m.terminado():
        m.paso_nativo(rng.randrange(n))
    return {"latidos": 0, "latidos_cortados": 0, "acciones": {}}


def evaluar(entorno: str, condicion: str, episodios: int, semilla: int, plazo_logico: Optional[float] = None,
            desde: int = 1, latidos_por_paso: int = LATIDOS_POR_PASO, quiet: bool = False,
            traza: Optional[List[Any]] = None, contrato: int = 1) -> Dict[str, Any]:
    from ida.mundos.minihack import MundoMiniHack

    if condicion not in CONDICIONES:
        raise ValueError(f"condición desconocida: {condicion}")
    m = MundoMiniHack(entorno=entorno, manual=condicion == "manual", contrato=contrato)
    base = Azar(semilla)
    filas: List[Dict[str, Any]] = []
    t0 = time.perf_counter()
    try:
        for k in range(desde - 1, desde - 1 + episodios):
            azar_k = base.derivar(k + 1)
            t_ep = time.perf_counter()
            m.reiniciar(azar_k.semilla)
            if condicion == "azar":
                vida = vida_azar(m, azar_k.semilla)
            else:
                vida = vida_ida(m, azar_k, condicion == "manual", plazo_logico, latidos_por_paso, traza)
            d = m.diagnostico()
            causa = d["causa_fin"] or "atasco"
            fila = {"episodio": k + 1, "semilla": azar_k.semilla, "exito": bool(d["exito"]), "causa_fin": causa,
                    **{c: d[c] for c in ("recompensa", "pasos", "max_pasos", "coger", "aplicar", "ataques", "primera_llave",
                                         "puerta_abierta", "dano", "noop", "casillas_visitadas", "casillas_ultimas_60")},
                    "t_segundos": round(time.perf_counter() - t_ep, 3), **vida}
            filas.append(fila)
            if not quiet:
                print(f"  {entorno} {condicion} ep {k + 1:3d}: {causa:8s} pasos {d['pasos']:4d} latidos {vida['latidos']:5d}",
                      flush=True)
    finally:
        m.cerrar()
    exitos = sum(1 for f in filas if f["exito"])
    causas: Dict[str, int] = {}
    for f in filas:
        causas[f["causa_fin"]] = causas.get(f["causa_fin"], 0) + 1
    latidos = sum(f["latidos"] for f in filas)
    t_total = time.perf_counter() - t0
    return {"entorno": entorno, "condicion": condicion, "contrato": contrato, "episodios": len(filas), "exitos": exitos,
            "tasa_exito": round(100.0 * exitos / max(1, len(filas)), 1), "ic95_exito": wilson(exitos, len(filas)),
            "causas_fin": dict(sorted(causas.items())), "latidos_cortados": sum(f["latidos_cortados"] for f in filas),
            "pasos_medios": round(sum(f["pasos"] for f in filas) / max(1, len(filas)), 1),
            "ms_por_latido": round(1000.0 * t_total / latidos, 3) if latidos else None, "t_segundos": round(t_total, 1),
            "por_episodio": filas}


def verificar_determinismo(entorno: str, semilla: int, episodios: int = 1, plazo_logico: float = 40.0,
                           latidos_por_paso: int = LATIDOS_POR_PASO) -> bool:
    """Misma semilla, misma vida: dos ejecuciones con manual dan la misma traza (latido, verbo, objetivo, paso)."""
    a: List[Any] = []
    b: List[Any] = []
    ra = evaluar(entorno, "manual", episodios, semilla, plazo_logico, latidos_por_paso=latidos_por_paso, quiet=True, traza=a)
    rb = evaluar(entorno, "manual", episodios, semilla, plazo_logico, latidos_por_paso=latidos_por_paso, quiet=True, traza=b)
    return a == b and bool(a) and [f["causa_fin"] for f in ra["por_episodio"]] == [f["causa_fin"] for f in rb["por_episodio"]]


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--entorno", required=True)
    parser.add_argument("--condicion", choices=CONDICIONES, required=True)
    parser.add_argument("--episodios", type=int, default=200)
    parser.add_argument("--semilla", type=int, required=True)
    parser.add_argument("--desde", type=int, default=1)
    parser.add_argument("--plazo-logico", type=float, default=None, help="Guillotina lógica: operaciones por ms de plazo")
    parser.add_argument("--latidos-por-paso", type=int, default=LATIDOS_POR_PASO)
    parser.add_argument("--contrato", type=int, choices=(1, 2), default=1,
                        help="Reglas del adaptador (encargo 65): 1, las del encargo 63; 2, las del núcleo nuevo")
    parser.add_argument("--salida", default=None)
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)
    if args.condicion != "azar" and args.plazo_logico is None:
        parser.error("las vidas de IdA se miden con plazo lógico (AGENTS.md): --plazo-logico")
    res = evaluar(args.entorno, args.condicion, args.episodios, args.semilla, args.plazo_logico, args.desde,
                  args.latidos_por_paso, args.quiet, contrato=args.contrato)
    print(f"{res['entorno']} {res['condicion']} contrato {res['contrato']}: éxito {res['tasa_exito']} % ({res['exitos']}/{res['episodios']}, "
          f"IC 95 % {res['ic95_exito']}), causas {res['causas_fin']}, latidos cortados {res['latidos_cortados']}, "
          f"{res['t_segundos']} s")
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        salida = {"herramienta": "evaluar_minihack.py", "fecha": time.strftime("%Y-%m-%d %H:%M"),
                  **metadatos_ejecucion(RAIZ, ("numpy", "minihack", "nle", "gymnasium")),
                  "semilla": args.semilla, "desde": args.desde, "plazo_logico": args.plazo_logico,
                  "latidos_por_paso": args.latidos_por_paso, **res}
        print(f"Guardado en {escribir_episodios(args.salida, salida, ensure_ascii=False, indent=1, default=str)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
