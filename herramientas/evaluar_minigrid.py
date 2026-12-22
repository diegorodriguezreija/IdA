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
gasten; 51–52 gastadas; 59–60 disponibles). Las 3000 a 3009 (bloque ``g5``) ya están gastadas (G5 bloques A y B) y se
rechazan siempre, incluso con ``--semilla-reservada g5``. Las 3100 a 3109 (bloque ``linaje``) están reservadas y solo
se ejecutan con ``--semilla-reservada linaje``, que queda escrita en el JSON (``semilla_reservada: "linaje"``); las
3110 a 3119 (bloque ``linaje_3110``, la siguiente evaluación reservada del linaje), igual con
``--semilla-reservada linaje_3110``. Las de
validación ya gastadas (41, 42, 51 y 52; ``docs/PUERTAS_CONDUCTA.md``, apartado 5) se rechazan salvo con
``--semilla-gastada``. Las tareas reservadas del apartado 4 (``TAREAS_RESERVADAS``) solo se ejecutan con
``--reservada``.

G5 (``docs/historico/PROTOCOLO_G5.md``):

- ``--manual-ablacion 50``: el manual con el corte semántico del apartado 3.1: ``P01``, ``P02`` y las misiones ``M01`` a
  ``M09`` sin el campo ``pasos``; se retiran los requisitos ``R01`` a ``R04`` (y cualquier otro hecho que no esté en
  esa lista: ``M10``, de la tarea de memoria, que está fuera de G5). Las notas no se cargan nunca y se conservan.
  ``--manual-ablacion falso``: el manual entero con un único hecho invertido, ``P02`` con ``veredicto: niega`` (la lava
  no es peligrosa). El JSON lleva en su cabecera (``manual_ablacion``) el modo, el hash SHA-256 del manual aplicado y
  los IDs de los hechos que quedan, de los retirados y de los cambiados. El manual se sustituye en el mundo antes del
  primer episodio, así que la plantilla de misión y las metas del episodio salen del manual cortado.
- ``--herencia --generaciones G``: un linaje por tarea (un ``Linaje`` en un directorio temporal limpio), de G
  generaciones. La generación g juega un episodio con la semilla ``Azar(semilla).derivar(g)`` (la misma que el episodio g
  sin herencia), con el arquetipo Equilibrado sin mutar, el manual (si lo hay) y, después, el legado de la generación
  anterior (``Memoria.heredar`` con la ``tasa_herencia`` del Perfil). Al terminar, el legado de la vida pasa al linaje.
- ``--herencia-control --generaciones G``: el control del linaje. Las mismas G generaciones, con las mismas semillas
  (``Azar(semilla).derivar(g)``), el mismo arquetipo y el mismo manual, pero ninguna generación recibe legado: cada una
  nace sin herencia. La cabecera del JSON lleva ``herencia: false`` y ``herencia_control: true``.
  Cada episodio guarda su generación, cuántos hechos heredó, el saber de su memoria al morir (estado y confianza de cada
  proposición) y las proposiciones de su legado; la tarea guarda el legado final del linaje (``legado_final``).

Uso:
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-Empty-5x5-v0 --episodios 50 --semilla 31
    python herramientas/evaluar_minigrid.py --episodios 50 --semilla 31 --sin-manual --salida datos/evaluacion/minigrid/g1_sin_manual_31.json
    python herramientas/evaluar_minigrid.py --episodios 50 --semilla 31 --azar
    python herramientas/evaluar_minigrid.py --nivel 2 --episodios 50 --semilla 31 --plazo-logico 40
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-KeyCorridorS3R2-v0 --desde 191 --episodios 810 --semilla 81
    python herramientas/evaluar_minigrid.py --nivel 3 --episodios 50 --semilla 31 --manual-ablacion falso --plazo-logico 40
    python herramientas/evaluar_minigrid.py --entorno MiniGrid-FourRooms-v0 --sin-manual --herencia --generaciones 20 --semilla 31 --plazo-logico 40
"""

import argparse
import copy
import hashlib
import json
import math
import os
import random
import sys
import tempfile
import time
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.metadatos_ejecucion import metadatos_ejecucion  # noqa: E402
from ida.core.latido import Organismo  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo, Linaje  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from ida.telemetria.constantes import Constantes, resumir  # noqa: E402
sys.path.append(os.path.dirname(os.path.abspath(__file__)))   # datos_json (política de datos), junto a esta herramienta
from datos_json import escribir_episodios  # noqa: E402
import evidencia_linaje  # noqa: E402

ENTORNOS_G1 = ("MiniGrid-Empty-5x5-v0", "MiniGrid-Empty-8x8-v0", "MiniGrid-Empty-16x16-v0", "MiniGrid-FourRooms-v0")
ENTORNOS_G3 = ("MiniGrid-DoorKey-5x5-v0", "MiniGrid-DoorKey-6x6-v0", "MiniGrid-DoorKey-8x8-v0", "MiniGrid-Unlock-v0",
               "MiniGrid-UnlockPickup-v0", "MiniGrid-KeyCorridorS3R1-v0", "MiniGrid-KeyCorridorS3R2-v0")
ENTORNOS_G4A = ("MiniGrid-LavaGapS7-v0", "MiniGrid-DistShift1-v0", "MiniGrid-DistShift2-v0",
                "MiniGrid-Dynamic-Obstacles-8x8-v0")
NIVELES = {1: ENTORNOS_G1, 2: ENTORNOS_G3, 3: ENTORNOS_G4A}
# Tareas reservadas (PROTOCOLO_MINIGRID.md, apartado 4): no están en NIVELES y solo se ejecutan con --reservada (G5).
# 22/12/2026: KeyCorridorS3R3 y BlockedUnlockPickup salen de TAREAS_RESERVADAS (G5 cerrado; usadas en pilotos y cierre de fase 2).
TAREAS_RESERVADAS = ("MiniGrid-MultiRoom-N2-S4-v0", "MiniGrid-DoorKey-16x16-v0",
                     "MiniGrid-LavaCrossingS9N1-v0", "MiniGrid-MemoryS13Random-v0", "MiniGrid-ObstructedMaze-1Dl-v0",
                     "MiniGrid-LockedRoom-v0",
                     "MiniGrid-LavaCrossingS9N2-v0")   # reservada para la evaluación reservada del linaje (3100–3109, tras T y M)
HITOS = ("mision", "mision_reconocida", "objetivo", "coger", "soltar", "activar", "primera_llave", "puerta_abierta",
         "llevado_al_final", "casillas_visitadas", "casillas_ultimas_60")
EQUILIBRADO = {"apertura": 0.50, "responsabilidad": 0.50, "neuroticismo": 0.50, "extraversion": 0.50, "umbral_miedo": 0.60}
BLOQUES_RESERVADOS = {
    "g5": range(3000, 3010),
    "linaje": range(3100, 3110),
    "linaje_3110": range(3110, 3120),   # segunda evaluación reservada del linaje (HOJA_DE_RUTA: fin de la fase 1)
}
BLOQUES_RESERVADOS_GASTADOS = ("g5",)   # A y B ya medidos (docs/PUERTAS_CONDUCTA.md, apartado 5)
RESERVADAS = tuple(s for r in BLOQUES_RESERVADOS.values() for s in r)
# Semillas de validación que ya decidieron (PUERTAS_CONDUCTA.md, apartado 5): no vuelven a decidir.
GASTADAS = (41, 42, 51, 52)
LATIDOS_POR_PASO = 20     # tope de latidos de un episodio: 20 por cada paso permitido (hay latidos sin paso del entorno)
# G5, curva de ablación (PROTOCOLO_G5.md, apartado 3.1): lo que queda del manual en el corte semántico del 50 %.
ABLACION_50_QUEDAN = ("P01", "P02", "M01", "M02", "M03", "M04", "M05", "M06", "M07", "M08", "M09")
ABLACION_FALSO = "P02"    # el único hecho que se invierte en la condición del hecho falso
MODOS_ABLACION = ("50", "falso")


def manual_ablacion(manual: Dict[str, Any], modo: str) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """G5 (apartado 3.1): el manual de la condición ``modo`` y su descripción para la cabecera del JSON (modo, hash
    SHA-256 del manual aplicado e IDs de los hechos que quedan, de los retirados y de los cambiados). No toca ``manual``.

    - ``50``: quedan ``P01``, ``P02`` y ``M01``–``M09`` sin el campo ``pasos`` (y sin su cita); se retira todo hecho
      cargable más (``R01``–``R04`` y ``M10``). Las notas se conservan (no se cargan).
    - ``falso``: el manual entero con ``P02`` invertido (``veredicto: niega``)."""
    if modo not in MODOS_ABLACION:
        raise ValueError(f"modo de ablación desconocido: {modo}")
    salida = copy.deepcopy(manual)
    hechos: List[Dict[str, Any]] = []
    retirados: List[str] = []
    cambiados: List[str] = []
    for h in salida.get("hechos", []):
        hid = str(h.get("id", ""))
        if modo == "50" and h.get("tipo") != "nota":
            if hid not in ABLACION_50_QUEDAN:
                retirados.append(hid)
                continue
            if any(k in h for k in ("pasos", "cita_pasos", "lugar_pasos")):
                for k in ("pasos", "cita_pasos", "lugar_pasos"):
                    h.pop(k, None)
                cambiados.append(hid)
        if modo == "falso" and hid == ABLACION_FALSO:
            if h.get("veredicto", "afirma") != "afirma":
                raise ValueError(f"{ABLACION_FALSO} ya no afirma: no se puede invertir")
            h["veredicto"] = "niega"
            cambiados.append(hid)
        hechos.append(h)
    salida["hechos"] = hechos
    faltan = [i for i in (ABLACION_50_QUEDAN if modo == "50" else (ABLACION_FALSO,))
              if i not in {str(h.get("id")) for h in hechos}]
    if faltan:
        raise ValueError(f"el manual no tiene los hechos {faltan} de la condición {modo}")
    texto = json.dumps(salida, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    cabecera = {"modo": modo, "hash_sha256": hashlib.sha256(texto.encode("utf-8")).hexdigest(),
                "hechos": [str(h.get("id")) for h in hechos if h.get("tipo") != "nota"],
                "retirados": retirados, "cambiados": cambiados}
    return salida, cabecera


def _saber(memoria: Any, ahora: int) -> Dict[str, List[Any]]:
    """Diagnóstico de la herencia: estado y confianza de cada proposición de la memoria («sujeto RELACION»)."""
    return {f"{p.sujeto} {p.relacion.name}": [p.estado(ahora).name, round(float(p.confianza), 3)]
            for p in sorted(memoria.saber.values(), key=lambda q: (q.sujeto, q.relacion.name))}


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
                    latidos_por_paso: int = LATIDOS_POR_PASO, desde: int = 1, manual: Optional[Dict[str, Any]] = None,
                    herencia: bool = False, control: bool = False) -> Dict[str, Any]:
    """``desde``: número (base 1) del primer episodio; los episodios son independientes (``Azar(semilla).derivar(k)``),
    así que ``desde`` K con N episodios da los episodios K a K + N − 1 de una medición desde el 1.

    ``manual``: el manual que sustituye al del mundo (G5, ``manual_ablacion``). ``herencia``: los ``episodios`` son las
    generaciones de un linaje (G5, bloque C); exige ``desde`` 1. ``control`` (con ``herencia``): el linaje de control,
    con las mismas generaciones y semillas, sin que ninguna reciba el legado de la anterior."""
    from ida.mundos.minigrid import MundoMiniGrid

    if herencia and (azar or desde != 1):
        raise ValueError("la herencia necesita el organismo y un linaje entero (desde el episodio 1)")
    if control and not herencia:
        raise ValueError("el control es de un linaje: necesita herencia")
    m = MundoMiniGrid(entorno=entorno)
    if manual is not None:
        # G5 (curva de ablación): el manual del mundo, sustituido antes del primer episodio. El adaptador lo lee para
        # reconocer la plantilla de misión y para las metas del episodio (``MundoMiniGrid.manual``); no tiene otra vía.
        m._manual = copy.deepcopy(manual)
    base = Azar(semilla)
    filas: List[Dict[str, Any]] = []
    latidos_total, t0 = 0, time.perf_counter()
    dir_linaje = tempfile.mkdtemp(prefix="ida_linaje_minigrid_") if herencia else None
    linaje = Linaje(os.path.join(dir_linaje, "linaje.json")) if dir_linaje is not None else None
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
                if linaje is not None and not control and linaje.legado():   # G5, bloque C: el manual y después el legado
                    memoria.heredar(linaje.legado(), m.perfil.mecanismos.tasa_herencia)
                arquetipo = Arquetipo(linaje="MiniGrid", **EQUILIBRADO)
                org = Organismo(m, crear_sistemas(), arquetipo, memoria, azar_k, con_experiencia=True)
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
                if linaje is not None:
                    legado_ep = memoria.legado(org.ciclo)
                    linaje.registrar(arquetipo, {"latidos": vividos, "vivo": org.soma.esta_vivo,
                                                 "causa_fin": m.diagnostico()["causa_fin"]}, legado_ep)
                    vida.update({"generacion": k + 1, "heredados": int(memoria.heredados),
                                 "saber_final": _saber(memoria, org.ciclo),
                                 "legado_proposiciones": legado_ep.get("proposiciones", []),
                                 "legado_previos": legado_ep.get("previos", []),
                                 "evidencia_linaje": evidencia_linaje.evidencia(memoria)})   # paso 3, criterio 3c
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
    if linaje is not None:
        res["generaciones"] = len(filas)
        res["herencia_control"] = control
        res["legado_final"] = linaje.legado()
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
    parser.add_argument("--semilla-reservada", choices=tuple(BLOQUES_RESERVADOS.keys()), default=None,
                        help="Abre un bloque de semillas reservadas: g5 (3000–3009, ya gastado), linaje (3100–3109) o "
                             "linaje_3110 (3110–3119); "
                             "queda en el JSON")
    parser.add_argument("--manual-ablacion", choices=MODOS_ABLACION, default=None,
                        help="G5, curva de ablación (PROTOCOLO_G5.md, 3.1): 50 (corte semántico) o falso (P02 invertido)")
    parser.add_argument("--herencia", action="store_true",
                        help="G5, bloque C: un linaje por tarea; cada generación hereda el legado de la anterior")
    parser.add_argument("--herencia-control", action="store_true",
                        help="Control del linaje: las mismas generaciones y semillas que --herencia, sin legado")
    parser.add_argument("--generaciones", type=int, default=None,
                        help="Con --herencia o --herencia-control: generaciones del linaje (sustituye a --episodios)")
    args = parser.parse_args(argv)
    for bloque_gastado in BLOQUES_RESERVADOS_GASTADOS:
        r_gastado = BLOQUES_RESERVADOS[bloque_gastado]
        if args.semilla in r_gastado:
            parser.error(f"las semillas {r_gastado.start} a {r_gastado.stop - 1} (bloque '{bloque_gastado}') ya están "
                         "gastadas (docs/PUERTAS_CONDUCTA.md, apartado 5) y quedan bloqueadas incluso con --semilla-reservada")
    if args.semilla_reservada in BLOQUES_RESERVADOS_GASTADOS:
        r_gastado = BLOQUES_RESERVADOS[args.semilla_reservada]
        parser.error(f"el bloque reservado '{args.semilla_reservada}' ({r_gastado.start} a {r_gastado.stop - 1}) "
                     "ya está gastado (docs/PUERTAS_CONDUCTA.md, apartado 5)")
    for bloque, rango in BLOQUES_RESERVADOS.items():
        if args.semilla in rango and args.semilla_reservada != bloque:
            parser.error(f"las semillas {rango.start} a {rango.stop - 1} están reservadas para el bloque '{bloque}' "
                         f"(docs/PUERTAS_CONDUCTA.md, apartado 5); solo se ejecutan con --semilla-reservada {bloque}")
    if args.semilla_reservada is not None and args.semilla not in BLOQUES_RESERVADOS[args.semilla_reservada]:
        r_bloque = BLOQUES_RESERVADOS[args.semilla_reservada]
        parser.error(f"--semilla-reservada {args.semilla_reservada} solo vale con las semillas "
                     f"{r_bloque.start} a {r_bloque.stop - 1} (no con {args.semilla})")
    if args.manual_ablacion is not None and (args.sin_manual or args.azar):
        parser.error("--manual-ablacion cambia el manual: no tiene sentido con --sin-manual ni con --azar")
    if args.herencia and args.herencia_control:
        parser.error("--herencia y --herencia-control son excluyentes: el control es otra medición")
    if args.herencia or args.herencia_control:
        bandera = "--herencia" if args.herencia else "--herencia-control"
        if args.generaciones is None or args.generaciones < 1:
            parser.error(f"{bandera} necesita --generaciones G (G ≥ 1)")
        if args.azar:
            parser.error(f"{bandera} necesita el organismo: no tiene sentido con --azar")
        if args.desde != 1:
            parser.error(f"{bandera} mide el linaje entero: --desde no vale")
        args.episodios = args.generaciones
    elif args.generaciones is not None:
        parser.error("--generaciones solo vale con --herencia o --herencia-control")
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
    manual: Optional[Dict[str, Any]] = None
    cabecera_ablacion: Optional[Dict[str, Any]] = None
    if args.manual_ablacion is not None:
        from ida.mundos.minigrid.adaptador import cargar_manual
        manual, cabecera_ablacion = manual_ablacion(cargar_manual(), args.manual_ablacion)
        print(f"Manual de la ablación {args.manual_ablacion}: sha256 {cabecera_ablacion['hash_sha256']}, "
              f"hechos {', '.join(cabecera_ablacion['hechos'])}")
    resultados = []
    for entorno in entornos:
        res = evaluar_entorno(entorno, args.episodios, args.semilla, args.sin_manual, args.azar, args.plazo_logico,
                              not args.sin_constantes, args.quiet, args.latidos_por_paso, args.desde, manual=manual,
                              herencia=args.herencia or args.herencia_control, control=args.herencia_control)
        imprimir(res)
        resultados.append(res)
    configuracion = ("azar" if args.azar else "sin_manual" if args.sin_manual
                     else f"ablacion_{args.manual_ablacion}" if args.manual_ablacion else "manual")
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        salida = {
            "herramienta": "evaluar_minigrid.py",
            "fecha": time.strftime("%Y-%m-%d %H:%M"),
            **metadatos_ejecucion(RAIZ, ("numpy", "minigrid", "gymnasium")),
            "semilla": args.semilla,
            "episodios": args.episodios,
            "desde": args.desde,
            "configuracion": configuracion,
            "plazo_logico": args.plazo_logico,
            "herencia": bool(args.herencia),
            "herencia_control": bool(args.herencia_control),
            "latidos_por_paso": args.latidos_por_paso,
            "entornos": resultados,
        }
        if args.semilla_reservada:
            salida["semilla_reservada"] = args.semilla_reservada   # rastro del bloque reservado desbloqueado
        if cabecera_ablacion is not None:
            salida["manual_ablacion"] = cabecera_ablacion
        if args.herencia or args.herencia_control:
            salida["generaciones"] = args.generaciones
        real = escribir_episodios(args.salida, salida, ensure_ascii=False, indent=1, default=str)
        print(f"Guardado en {real}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
