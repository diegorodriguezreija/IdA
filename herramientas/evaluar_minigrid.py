"""Evaluación de IdA en MiniGrid (G1 y G3, ``docs/DISENO_MINIGRID.md``, secciones 5.4 y 6).

Por cada entorno, N episodios (``--episodios``) con la semilla base (``--semilla``). Cada episodio es una vida nueva sin
herencia (un individuo recién nacido, con el arquetipo Equilibrado), con el manual estricto del mundo salvo con
``--sin-manual``. La semilla del episodio (la del entorno y la del organismo) sale de ``Azar(semilla).derivar(k)``.

Mide por entorno: tasa de éxito (cumplir el objetivo de la misión: llegar a la meta en G1 y DoorKey, abrir la puerta,
coger el objeto pedido; G3) con su IC 95 % de Wilson, recompensa media de MiniGrid (diagnóstico:
el organismo no la ve), pasos del entorno medios (todos y en los éxitos), latidos, causas de fin (meta, lava, tiempo,
latidos agotados, otra), latidos cortados por la guillotina, ms por latido y las constantes por sistema de O22 (media por
episodio con IC 95 %). De cada fallo guarda el diagnóstico (posición real final, pasos, causa). G2: el error de posición
de la integración de trayectoria (máximo por episodio, medido en cada latido) y las correcciones de deriva. G3: los
hitos de cada episodio para diagnosticar los fallos (misión reconocida, objetivo, cogidas, soltadas, activaciones, paso de
la primera llave en la mano y de la primera puerta abierta, lo que lleva al final, casillas visitadas y las de los
últimos 60 pasos). ``--nivel 1`` (G1, por defecto) o ``--nivel 2`` (G3) elige las tareas si no se da ``--entorno``.

``--azar``: referencia sin organismo, una política aleatoria uniforme sobre las 7 acciones de MiniGrid (con su propia
semilla por episodio). ``--plazo-logico OPS``: guillotina lógica (la misma vida aunque la máquina esté cargada), como en
``evaluar_crafter.py``.

Semillas (``docs/PROTOCOLO_MINIGRID.md``, apartado 3): 31 y 32 de desarrollo, 41 y 42 de validación (43 y 44 cuando se
gasten). Las 3000 a 3009 están reservadas (G5) y la herramienta las rechaza. Las de validación ya gastadas (41, 42, 51 y
52; ``docs/PUERTAS_CONDUCTA.md``, apartado 5) se rechazan salvo con ``--semilla-gastada``. Las tareas reservadas del apartado 4
(``TAREAS_RESERVADAS``) solo se ejecutan con ``--reservada``, que solo se usa en G5.

Uso:
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-Empty-5x5-v0 --episodios 50 --semilla 31
    python herramientas/evaluar_minigrid.py --episodios 50 --semilla 31 --sin-manual --salida datos/evaluacion/minigrid/g1_sin_manual_31.json
    python herramientas/evaluar_minigrid.py --episodios 50 --semilla 31 --azar
    python herramientas/evaluar_minigrid.py --nivel 2 --episodios 50 --semilla 31 --plazo-logico 40
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-KeyCorridorS3R2-v0 --desde 191 --episodios 810 --semilla 81
"""

import argparse
import math
import os
import random
import sys
import time
from typing import Any, Dict, List, Optional

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.metadatos_ejecucion import metadatos_ejecucion  # noqa: E402
from ida.core.latido import Organismo  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from ida.telemetria.constantes import Constantes, resumir  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios  # noqa: E402

ENTORNOS_G1 = ("MiniGrid-Empty-5x5-v0", "MiniGrid-Empty-8x8-v0", "MiniGrid-Empty-16x16-v0", "MiniGrid-FourRooms-v0")
ENTORNOS_G3 = ("MiniGrid-DoorKey-5x5-v0", "MiniGrid-DoorKey-6x6-v0", "MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0",
               "MiniGrid-UnlockPickup-v0", "MiniGrid-KeyCorridorS3R1-v0", "MiniGrid-KeyCorridorS3R2-v0")
ENTORNOS_G4A = ("MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0", "MiniGrid-DistShift2-v0",
                "MiniGrid-Dynamic-Obstacles-8x8-v0")
NIVELES = {1: ENTORNOS_G1, 2: ENTORNOS_G3, 3: ENTORNOS_G4A}
# Tareas reservadas (PROTOCOLO_MINIGRID.md, apartado 4): no están en NIVELES y solo se ejecutan con --reservada (G5).
TAREAS_RESERVADAS = ("MiniGrid-MultiRoom-N2-S4-v0", "MiniGrid-DoorKey-16x16-v0", "MiniGrid-KeyCorridorS3R3-v0",
                     "MiniGrid-LavaCrossingS9N1-v0", "MiniGrid-MemoryS13Random-v0", "MiniGrid-ObstructedMaze-1Dl-v0",
                     "MiniGrid-BlockedUnlockPickup-v0", "MiniGrid-LockedRoom-v0")
HITOS = ("mision", "mision_reconocida", "objetivo", "coger", "soltar", "activar", "primera_llave", "puerta_abierta",
         "llevado_al_final", "casillas_visitadas", "casillas_ultimas_60")
EQUILIBRADO = {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60}
RESERVADAS = range(3000, 3010)   # semillas reservadas de MiniGrid (G5, PROTOCOLO_MINIGRID.md)
# Semillas de validación que ya decidieron (PUERTAS_CONDUCTA.md, apartado 5): no vuelven a decidir.
GASTADAS = (41, 42, 51, 52)
LATIDOS_POR_PASO = 20     # tope de latidos de un episodio: 20 por cada paso permitido (hay latidos sin paso del entorno)


def wilson(exitos: int, n: int, z: float = 1.96) -> List[float]:
    """IC 95 % de Wilson de una proporción, en %."""
    if n == 0:
        return [0.0, 0.0]
    p = exitos / n
    centro = (p + z * z / (2 * n)) / (1 + z * z / n)
    margen = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(100 * max(0.0, centro - margen), 1), round(100 * min(1.0, centro + margen), 1)]


def _media(xs: List[float]) -> Optional[float]:
    return round(sum(xs) / len(xs), 3) if xs else None


def _origen(onda: Any, accion: Any) -> str:
    """Diagnóstico: «estrategia · verbo» de la acción del latido, o «sin candidatos» si el Tribunal no tuvo ninguno."""
    c = accion.carga
    if str(c.get("motivo", "")) == "sin candidatos":
        return "sin candidatos"
    est_id = (c.get("origen") or {}).get("estrategia", "")
    est = onda.estrategias.get(est_id) if est_id else None
    nombre = est.carga.get("nombre") if est is not None else (str(est_id).split(":")[0] if est_id else "?")
    verbo = getattr(c.get("verbo"), "value", c.get("verbo"))
    return f"{nombre} · {verbo}"


def episodio_azar(m: Any, semilla: int) -> Dict[str, Any]:
    """Un episodio con la política aleatoria uniforme sobre las acciones de MiniGrid."""
    rng = random.Random(semilla)
    m.reiniciar(semilla)
    acciones = m.primitivas()
    while not m.terminado():
        m.ejecutar_primitivas([rng.choice(acciones)])
    return {"latidos": m.t, "latidos_cortados": 0, "error_posicion_max": m.error_posicion()}


def evaluar_entorno(entorno: str, episodios: int, semilla: int, sin_manual: bool = False, azar: bool = False,
                    plazo_logico: Optional[float] = None, constantes: bool = True, quiet: bool = False,
                    latidos_por_paso: int = LATIDOS_POR_PASO, desde: int = 1) -> Dict[str, Any]:
    """``desde``: número (base 1) del primer episodio; los episodios son independientes (``Azar(semilla).derivar(k)``),
    así que ``desde`` K con N episodios da los episodios K a K + N − 1 de una medición desde el 1."""
    from ida.mundos.minigrid import MundoMiniGrid

    m = MundoMiniGrid(entorno=entorno)
    base = Azar(semilla)
    filas: List[Dict[str, Any]] = []
    latidos_total, t0 = 0, time.perf_counter()
    try:
        for k in range(desde - 1, desde - 1 + episodios):
            azar_k = base.derivar(k + 1)
            t_ep = time.perf_counter()
            if azar:
                vida = episodio_azar(m, azar_k.semilla)
                const_ep = None
            else:
                m.reiniciar(azar_k.semilla)
                memoria = Memoria(m.perfil.memoria)
                if not sin_manual:
                    memoria.aplicar_manual(m.manual())
                org = Organismo(m, crear_sistemas(), Arquetipo(linaje="MiniGrid", **EQUILIBRADO), memoria, azar_k,
                                con_experiencia=True)
                org.ops_por_ms = plazo_logico
                acumulador = Constantes(org) if constantes else None

                errores = [0]
                acciones: Dict[str, int] = {}

                def anotar(o: Any, onda: Any, c: Optional[Constantes] = acumulador, errores: List[int] = errores,
                           acciones: Dict[str, int] = acciones) -> None:
                    if c is not None:
                        c.latir(o, onda)
                    errores[0] = max(errores[0], m.error_posicion())
                    accion = onda.ef("Accion").get("Accion")
                    if accion is not None:
                        clave = _origen(onda, accion)
                        acciones[clave] = acciones.get(clave, 0) + 1
                vividos = org.vivir(latidos_por_paso * int(m.diagnostico()["max_pasos"]), al_latir=anotar)
                vida = {"latidos": vividos, "latidos_cortados": int(org.contadores["guillotinas"]), "error_posicion_max": errores[0],
                        "acciones": dict(sorted(acciones.items(), key=lambda kv: -kv[1])[:8])}
                const_ep = acumulador.cerrar(org) if acumulador is not None else None
            diag = m.diagnostico()
            causa = diag["causa_fin"] or "latidos agotados"
            fila = {"episodio": k + 1, "semilla": azar_k.semilla, "exito": bool(diag["exito"]), "causa_fin": causa,
                    "recompensa": diag["recompensa"], "pasos": diag["pasos"], "max_pasos": diag["max_pasos"],
                    "pos_final": diag["pos"], "correcciones": diag["correcciones"], "t_segundos": round(time.perf_counter() - t_ep, 3),
                    **{h: diag.get(h) for h in HITOS}, **vida}
            if const_ep is not None:
                fila["constantes"] = const_ep
            latidos_total += int(vida["latidos"])
            filas.append(fila)
            if not quiet:
                print(f"  {entorno} ep {k + 1:3d} (semilla {azar_k.semilla}): {causa:16s} pasos {diag['pasos']:4d}"
                      f" latidos {vida['latidos']:5d} recompensa {diag['recompensa']:.3f}")
    finally:
        m.cerrar()
    t_total = time.perf_counter() - t0
    exitos = [f for f in filas if f["exito"]]
    causas: Dict[str, int] = {}
    for f in filas:
        causas[f["causa_fin"]] = causas.get(f["causa_fin"], 0) + 1
    res: Dict[str, Any] = {
        "entorno": entorno,
        "episodios": len(filas),
        "exitos": len(exitos),
        "tasa_exito": round(100.0 * len(exitos) / max(1, len(filas)), 1),
        "ic95_exito": wilson(len(exitos), len(filas)),
        "recompensa_media": _media([f["recompensa"] for f in filas]),
        "pasos_medios": _media([f["pasos"] for f in filas]),
        "pasos_medios_exito": _media([f["pasos"] for f in exitos]),
        "latidos_medios": _media([f["latidos"] for f in filas]),
        "causas_fin": dict(sorted(causas.items())),
        "latidos_cortados": sum(int(f["latidos_cortados"]) for f in filas),
        "error_posicion_max": max((int(f["error_posicion_max"]) for f in filas), default=0),
        "correcciones": sum(int(f["correcciones"]) for f in filas),
        "ms_por_latido": round(1000.0 * t_total / max(1, latidos_total), 3),
        "t_segundos": round(t_total, 1),
        "misiones_no_reconocidas": sum(1 for f in filas if not f["mision_reconocida"]),
        "fallos": [{k: f.get(k) for k in ("episodio", "semilla", "causa_fin", "pasos", "latidos", "pos_final", "acciones") + HITOS}
                   for f in filas if not f["exito"]],
        "por_episodio": filas,
    }
    if constantes and not azar:
        res["constantes"] = resumir([f["constantes"] for f in filas if "constantes" in f])
    return res


def imprimir(res: Dict[str, Any]) -> None:
    print(f"{res['entorno']}: éxito {res['tasa_exito']} % ({res['exitos']}/{res['episodios']}, IC 95 % {res['ic95_exito']}),"
          f" recompensa media {res['recompensa_media']}, pasos medios {res['pasos_medios']}"
          f" (en éxitos {res['pasos_medios_exito']}), latidos medios {res['latidos_medios']},"
          f" causas {res['causas_fin']}, latidos cortados {res['latidos_cortados']}, {res['ms_por_latido']} ms/latido,"
          f" error de posición máximo {res['error_posicion_max']}, correcciones {res['correcciones']}")


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Evaluación de IdA en MiniGrid (G1 y G3)")
    parser.add_argument("--entorno", action="append", help="Entorno de MiniGrid (se puede repetir); por defecto, los del nivel")
    parser.add_argument("--nivel", type=int, choices=sorted(NIVELES), default=1,
                        help="Banco de tareas: 1 (G1, navegación), 2 (G3, objetos) o 3 (G4a, peligro)")
    parser.add_argument("--episodios", type=int, default=50)
    parser.add_argument("--semilla", type=int, default=31)
    parser.add_argument("--desde", type=int, default=1,
                        help="Número del primer episodio (base 1): mide solo los episodios que faltan de una medición")
    parser.add_argument("--sin-manual", action="store_true", help="Sin el manual del mundo: solo la experiencia")
    parser.add_argument("--azar", action="store_true", help="Referencia: política aleatoria uniforme, sin organismo")
    parser.add_argument("--plazo-logico", type=float, default=None, help="Guillotina lógica: operaciones por ms de plazo")
    parser.add_argument("--latidos-por-paso", type=int, default=LATIDOS_POR_PASO,
                        help="Tope de latidos por paso permitido (20; más bajo solo para diagnosticar)")
    parser.add_argument("--sin-constantes", action="store_true", help="No calcula las constantes por sistema (O22)")
    parser.add_argument("--salida", default=None, help="JSON de salida (p. ej. datos/evaluacion/minigrid/g1_31.json)")
    parser.add_argument("--quiet", action="store_true")
    parser.add_argument("--reservada", action="store_true",
                        help="Admite las tareas reservadas (solo G5, PROTOCOLO_MINIGRID.md)")
    parser.add_argument("--semilla-gastada", action="store_true",
                        help="Admite una semilla de validación ya gastada (41, 42, 51 y 52), que no vuelve a decidir: "
                             "ver docs/PUERTAS_CONDUCTA.md, apartado 5")
    args = parser.parse_args(argv)
    if args.semilla in RESERVADAS:
        parser.error("las semillas 3000 a 3009 están reservadas (G5, PROTOCOLO_MINIGRID.md)")
    if args.semilla in GASTADAS and not args.semilla_gastada:
        parser.error(f"la semilla {args.semilla} es de validación y ya está gastada (no vuelve a decidir; "
                     "docs/PUERTAS_CONDUCTA.md, apartado 5). Para usarla sin que decida: --semilla-gastada")
    reservadas = [e for e in (args.entorno or []) if e in TAREAS_RESERVADAS]
    if reservadas and not args.reservada:
        parser.error(f"tareas reservadas (solo G5, PROTOCOLO_MINIGRID.md, apartado 4): {', '.join(reservadas)}")
    if args.desde < 1:
        parser.error("--desde empieza en 1")
    if args.azar and args.sin_manual:
        parser.error("--azar no usa el organismo: --sin-manual no tiene sentido con él")
    entornos = args.entorno or list(NIVELES[args.nivel])
    resultados = []
    for entorno in entornos:
        res = evaluar_entorno(entorno, args.episodios, args.semilla, args.sin_manual, args.azar, args.plazo_logico,
                              not args.sin_constantes, args.quiet, args.latidos_por_paso, args.desde)
        imprimir(res)
        resultados.append(res)
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        salida = {
            "herramienta": "evaluar_minigrid.py",
            "fecha": time.strftime("%Y-%m-%d %H:%M"),
            **metadatos_ejecucion(RAIZ, ("numpy", "minigrid", "gymnasium")),
            "semilla": args.semilla,
            "episodios": args.episodios,
            "desde": args.desde,
            "configuracion": "azar" if args.azar else ("sin_manual" if args.sin_manual else "manual"),
            "plazo_logico": args.plazo_logico,
            "herencia": False,
            "latidos_por_paso": args.latidos_por_paso,
            "entornos": resultados,
        }
        real = escribir_episodios(args.salida, salida, ensure_ascii=False, indent=1, default=str)
        print(f"Guardado en {real}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
