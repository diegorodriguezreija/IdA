"""Lanzador y resumen de la prueba de la respuesta demorada (fase 2, paso 0b; diseño en
``datos/evaluacion/fase2_paso0b/DISENO.md``). Va aparte de ``laboratorio.py`` para no tocar sus pruebas, sus bloques ni
sus resúmenes; reutiliza su vida de IdA (``vida_ida``), su cabecera y su validación de semillas.

Órdenes:

- ``ejecutar --mundo {minigrid,camara} --agente <ida|base|sintético> --semilla S [--vidas V] [--replica R]
  [--plazo-logico P] [--variante-reservada] --salida F``: las vidas del agente. La vida k usa ``Azar(s).derivar(k)``
  como semilla del aparato; con ``--replica r`` (solo sintéticos y base; parte 2, R2), s es la semilla de la réplica,
  ``Azar(semilla).derivar(1000000 + r).semilla``. Los sintéticos usan la derivación 7 de la vida y la base pareada
  (``sin_memoria``) la 8, como ``laboratorio.py``.
- ``ejecutar ... --piloto NIVEL``: el piloto del ajuste de encaje (diseño, «Ajuste de encaje (15/12/2026)»): solo
  los ensayos previos (sin bloques), con la alimentación fijada en NIVEL y una ventana de muestra de 2 × D_L.
- ``piloto --datos CARPETA [--salida F]``: el resumen del piloto por mundo y nivel (proporción recogida con latencia
  ≤ D_L, distribución de la latencia, p90 y estrategias y primitivas ganadoras en la muestra) y el nivel que elige el
  criterio, con sus ventanas k × p90 + c.
- ``resumen --mundo M --datos CARPETA [--salida F]``: las medidas de §3.2 (``laboratorio_estadistica.rd_resumen``) de
  cada agente frente a la base pareada (mismas semillas, vidas y réplica), y las tasas de veredictos por réplica frente a
  las de la simulación (``esperado``).

- ``--prueba respuesta_demorada_consolidacion`` (solo MiniGrid): la del paso 4 (``datos/evaluacion/fase2_paso4/DISENO.md``),
  con 2 sucesos vacíos y las firmas de la consolidación (``laboratorio_estadistica.rdc_resumen``); ``--lesion`` y
  ``--control`` dan las vidas de IdA del paso 3 y las que consolidan al azar.
- ``--prueba respuesta_demorada_sucesos`` (en ``ejecutar`` y ``resumen``; solo MiniGrid): la versión con sucesos
  interpuestos (fase 2, paso 3; ``datos/evaluacion/fase2_paso3/DISENO.md``, B.2), con su especificación, su variante
  reservada y sus medidas (``laboratorio_estadistica.rds_resumen``). En ``resumen``, ``--base CARPETA`` pone como base
  pareada las vidas de IdA de esa carpeta (``main``) en vez del sintético sin memoria.

Con IdA, el registro añade a cada ensayo el valor de W (la confianza de su NUTRITIVO en la memoria) en el primer latido
tras abrirse la respuesta, y, en el laboratorio, las correcciones de odometría y las aristas nuevas del mapa de lugares
(y cuántas no son contiguas) mientras dura el ensayo. Solo para medir: no cambia nada del organismo.
"""

import argparse
import copy
import glob
import json
import os
import random
import sys
import time
from typing import Any, Dict, List, Optional, Tuple

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from datos_json import escribir_episodios, leer_json  # noqa: E402
import laboratorio as lab  # noqa: E402
import laboratorio_estadistica as est  # noqa: E402
from ida.nucleo.vocabulario import Relacion  # noqa: E402
import laboratorio_sinteticos_rd as rd  # noqa: E402

PRUEBA = "respuesta_demorada"
PRUEBA_SUCESOS = "respuesta_demorada_sucesos"      # fase 2, paso 3: sucesos interpuestos; solo MiniGrid
PRUEBA_CONSOLIDACION = "respuesta_demorada_consolidacion"      # fase 2, paso 4: con sucesos vacíos; solo MiniGrid
CON_SUCESOS = (PRUEBA_SUCESOS, PRUEBA_CONSOLIDACION)
CARPETAS = {"minigrid": lab.DIR_PRUEBAS, "camara": os.path.join(RAIZ, "ida", "mundos", "camara", "pruebas")}
DERIVA_REPLICA = 1_000_000


def leer_espec(mundo: str, prueba: str = PRUEBA) -> Dict[str, Any]:
    with open(os.path.join(CARPETAS[mundo], f"{prueba}.json"), encoding="utf-8") as f:
        return dict(json.load(f))


def aplicar_variante(espec: Dict[str, Any]) -> Dict[str, Any]:
    e = copy.deepcopy(espec)
    cambios = e["variante_reservada"]["cambios"]
    e["mundo"]["config"].update(cambios.get("config", {}))
    for clave in ("clase_w", "clase_x"):
        if clave in cambios:
            e["mundo"][clave] = cambios[clave]
    return e


PILOTO_C = {"minigrid": 8, "camara": 4}       # la c de las ventanas k × p90 + c (ajuste de encaje, punto 2d)
PILOTO_CRITERIO = 0.8                           # proporción mínima de previos recogidos con latencia ≤ D_L


def espec_piloto(espec: Dict[str, Any], nivel: float) -> Dict[str, Any]:
    """La especificación del piloto del ajuste de encaje: solo los ensayos previos (sin bloques), la alimentación
    fijada en ``nivel`` y una ventana de muestra de 2 × D_L (``ventana`` = (0, 2·D_L): a·k + b con k = 1)."""
    e = copy.deepcopy(espec)
    cfg = e["mundo"]["config"]
    cfg["nivel_fijado"] = float(nivel)
    cfg["bloques"] = 0
    cfg["ventana"] = [0, 2 * int(cfg["demora_larga"])]
    return e


def bloques_reservados() -> Dict[str, range]:
    """Mundo -> bloque de semillas de la variante reservada de la respuesta demorada."""
    salida = {}
    for m in CARPETAS:
        s0, s1 = leer_espec(m)["variante_reservada"]["semillas"]
        salida[m] = range(int(s0), int(s1) + 1)
    return salida


def validar_semilla(semilla: int, variante: bool, mundo: str, prueba: str = PRUEBA) -> Optional[str]:
    """None si la semilla vale; si no, el motivo. Las semillas gastadas o reservadas de las demás pruebas no valen; las
    de la variante reservada de esta prueba, solo con su mundo y ``--variante-reservada``."""
    if semilla in lab.GASTADAS or any(semilla in r for r in lab.BLOQUES_RESERVADOS.values()):
        return f"la semilla {semilla} está gastada o reservada para MiniGrid (evaluar_minigrid.py)"
    for (m, p), r in lab.todos_los_bloques().items():
        if semilla in r:
            return f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «{p}» en «{m}»"
    for m, r in lab.bloques_reservados_eleccion().items():
        if semilla in r:
            return f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de la elección en «{m}»"
    for m, r in bloques_reservados().items():
        if semilla in r and not (variante and m == mundo and prueba == PRUEBA):
            return f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «{PRUEBA}» en «{m}»"
    con_sucesos = {PRUEBA_SUCESOS: lab.bloque_reservado_sucesos(), PRUEBA_CONSOLIDACION: lab.bloque_reservado_consolidacion()}
    for p, r in con_sucesos.items():
        if semilla in r and not (variante and mundo == "minigrid" and prueba == p):
            return f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «{p}» en «minigrid»"
    propio = bloques_reservados()[mundo] if prueba == PRUEBA else con_sucesos[prueba]
    if variante and semilla not in propio:
        return f"--variante-reservada solo vale con las semillas {propio.start} a {propio.stop - 1}"
    return None


def crear_mundo(espec: Dict[str, Any], mundo: str) -> Any:
    if mundo == "camara":
        from ida.mundos.camara import MundoCamara
        return MundoCamara({"respuesta_demorada": dict(espec["mundo"]["config"])})
    from ida.mundos.minigrid.laboratorio import MundoLaboratorio
    return MundoLaboratorio(espec["mundo"]["entorno"], dict(espec["mundo"]["config"]), comer=espec["mundo"]["comer"])


def protocolo_de(m: Any, mundo: str) -> Any:
    return m.caja.protocolo if mundo == "camara" else m._base.protocolo


def aristas(memoria: Any) -> Tuple[int, int]:
    """(aristas, aristas no contiguas) del mapa de lugares: dos ubicaciones ``celda_x_y`` a distancia de Manhattan ≠ 1."""
    total = no_contiguas = 0
    for origen, vecinos in memoria.mapa.items():
        for destino in vecinos:
            total += 1
            a, b = origen.rsplit("_", 2), destino.rsplit("_", 2)
            if len(a) == 3 and len(b) == 3 and a[0] == "celda" and b[0] == "celda":
                if abs(int(a[1]) - int(b[1])) + abs(int(a[2]) - int(b[2])) != 1:
                    no_contiguas += 1
    return total, no_contiguas


def valor_w(memoria: Any, clase: str) -> float:
    """La confianza del NUTRITIVO de la clase W en la memoria (0 si no hay)."""
    return max((float(p.confianza) for p in memoria.saber.values()
                if p.sujeto == clase and p.relacion.name == "NUTRITIVO"), default=0.0)


def entrada_viva(memoria: Any, onda: Any, clase: str) -> bool:
    """Si alguna pieza de la clase W a la vista tiene una entrada de la memoria de trabajo (sección «activo», fase 2,
    paso 2) de su clase. Solo lee; sin la sección, False."""
    if not memoria.tiene_seccion("activo"):
        return False
    activas = memoria.seccion("activo").activaciones(Relacion.NUTRITIVO, onda.ciclo)   # solo cuenta que la haya
    return any(p.carga.get("clase") == clase and activas.get(p.id, ("",))[0] == clase
               for p in onda.ev("Exterocepcion").values())


def ganadora(onda: Any) -> Tuple[str, str]:
    """(estrategia, primitiva) de la Acción del latido: el nombre de su estrategia de origen y su verbo. Solo lee la
    Onda (diagnóstico del ajuste de encaje)."""
    a = onda.ef("Accion").get("Accion")
    if a is None:
        return "sin acción", "—"
    c = a.carga
    verbo = str(getattr(c.get("verbo"), "value", c.get("verbo")))
    if str(c.get("motivo", "")) == "sin candidatos":
        return "sin candidatos", verbo
    est_id = (c.get("origen") or {}).get("estrategia", "")
    e = onda.estrategias.get(est_id) if est_id else None
    nombre = e.carga.get("nombre") if e is not None else (str(est_id).split(":")[0] if est_id else str(c.get("sistema", "?")))
    return str(nombre), verbo


def semilla_replica(semilla: int, replica: Optional[int]) -> int:
    from ida.nucleo.azar import Azar
    if replica is None:
        return int(semilla)
    return int(Azar(semilla).derivar(DERIVA_REPLICA + int(replica)).semilla)


def ejecutar(espec: Dict[str, Any], mundo: str, agente: str, semilla: int, vidas: int, plazo: Optional[float],
             replica: Optional[int] = None, quiet: bool = False) -> List[Dict[str, Any]]:
    from ida.nucleo.azar import Azar
    base_semilla = semilla_replica(semilla, replica)
    m = crear_mundo(espec, mundo)
    clase = str(espec["mundo"]["clase_w"])
    filas: List[Dict[str, Any]] = []
    try:
        for k in range(1, vidas + 1):
            azar_k = Azar(base_semilla).derivar(k)
            t0 = time.perf_counter()
            extra: Dict[str, Any] = {}
            if agente == "ida":
                estado = {"memoria": None, "aristas": (0, 0), "correcciones": 0}

                def al_latir(o: Any, onda: Any, estado: Dict[str, Any] = estado) -> None:
                    proto = protocolo_de(m, mundo)
                    fila = proto.fila
                    if fila is None:
                        return
                    memoria = o.memoria
                    if proto.fase == "muestra":
                        # Fase 2, paso 2 (DISENO, D6), solo lectura: el valor de W al empezar la muestra y si alguna W
                        # cebada tenía una entrada viva en la memoria de trabajo (sección «activo»)
                        if fila.get("valor_W_muestra") is None:
                            fila["valor_W_muestra"] = round(valor_w(memoria, clase), 4)
                        if not fila.get("entrada_viva_muestra") and entrada_viva(memoria, onda, clase):
                            fila["entrada_viva_muestra"] = True
                        nombre, verbo = ganadora(onda)
                        lm = fila.setdefault("latidos_muestra", {"estrategia": {}, "primitiva": {}})
                        lm["estrategia"][nombre] = lm["estrategia"].get(nombre, 0) + 1
                        lm["primitiva"][verbo] = lm["primitiva"].get(verbo, 0) + 1
                    if "sucesos" in fila:             # la edad de cada recogida al responder, en latidos (solo con sucesos)
                        for x in fila["recogidas"]:
                            x.setdefault("latido", int(onda.ciclo))
                        if fila["inicio_respuesta"] is not None:
                            fila.setdefault("latido_respuesta", int(onda.ciclo))
                    if proto.fase == "suceso" and fila["sucesos"][-1].get("valor_X") is None:
                        fila["sucesos"][-1]["valor_X"] = round(valor_w(memoria, str(espec["mundo"]["clase_x"])), 4)
                    if fila.get("inicio_respuesta") is not None and fila.get("valor_W") is None and proto.fase == "respuesta":
                        fila["valor_W"] = round(valor_w(memoria, clase), 4)
                    if mundo == "minigrid":
                        tot, nc = aristas(memoria)
                        pt, pn = estado["aristas"]
                        if tot != pt or nc != pn:
                            fila["aristas_nuevas"] = fila.get("aristas_nuevas", 0) + max(0, tot - pt)
                            fila["aristas_no_contiguas_nuevas"] = fila.get("aristas_no_contiguas_nuevas", 0) + max(0, nc - pn)
                            estado["aristas"] = (tot, nc)
                        cor = len(m.correcciones)
                        if cor != estado["correcciones"]:
                            fila["correcciones"] = fila.get("correcciones", 0) + cor - int(estado["correcciones"])
                            estado["correcciones"] = cor

                fila_vida, _, memoria = lab.vida_ida(m, azar_k, espec, plazo=plazo, al_latir=al_latir,
                                                     linaje=lab.MUNDOS_LAB[mundo][3])
                fila_vida.pop("saber_final", None)
                if mundo == "minigrid":
                    tot, nc = aristas(memoria)
                    extra = {"aristas": tot, "aristas_no_contiguas": nc, "correcciones": int(m.diagnostico()["correcciones"]),
                             "error_posicion": int(m.diagnostico()["error_posicion"])}
                extra["valor_W_final"] = round(valor_w(memoria, clase), 4)
                fila = {**fila_vida, **extra}
            else:
                deriva = lab.DERIVA_REFERENCIA if agente == rd.BASE_RD else lab.DERIVA_AGENTE
                rng = random.Random(azar_k.derivar(deriva).semilla)
                ag = rd.agente_rd(agente, espec, rng, mundo)
                pasos = lab.sin.vida_sintetica(m, ag, azar_k.semilla)
                fila = {"semilla": azar_k.semilla, "pasos": pasos, "latidos_cortados": 0}
                if mundo == "minigrid":
                    fila["correcciones"] = int(m.diagnostico()["correcciones"])
                    fila["error_posicion"] = int(m.diagnostico()["error_posicion"])
            proto = protocolo_de(m, mundo)
            fila["vida"] = k
            fila["terminado"] = bool(proto.terminado())
            fila["ensayos"] = copy.deepcopy(proto.ensayos)
            fila["t_segundos"] = round(time.perf_counter() - t0, 3)
            filas.append(fila)
            if not quiet:
                val = [e for e in fila["ensayos"] if not e["previo"]]
                print(f"  {agente} vida {k:3d}: anulados {sum(e['anulado'] for e in val)}/{len(val)}, "
                      f"omisiones {sum(bool(e.get('omision')) for e in val)}, aciertos "
                      f"{sum(e.get('H') or 0 for e in val)} ({fila['t_segundos']} s, cortados {fila['latidos_cortados']})")
    finally:
        m.cerrar()
    return filas


# --------------------------------------------------------------------------------------------- resumen
def _leer(carpeta: str, mundo: str) -> List[Dict[str, Any]]:
    rutas = sorted(set(glob.glob(os.path.join(carpeta, f"rd_{mundo}_*.json")) +
                       glob.glob(os.path.join(carpeta, f"rd_{mundo}_*.json.gz"))))
    return [leer_json(r) for r in rutas]


def _veredictos(r: Dict[str, Any]) -> Dict[str, Any]:
    kr = r["KR"]
    return {"b_pasa": kr.get("b", {}).get("pasa"), "c": kr["c"], "a": kr.get("a", {}).get("veredicto"),
            "c_carga": kr["c_carga"]["veredicto"], "c_demora": kr["c_demora"]["veredicto"], "pi": r["pi"]["veredicto"]}


def resumir_sucesos(carpeta: str, variante: bool = False, base: Optional[str] = None,
                    n_replicas: Optional[int] = None) -> Dict[str, Any]:
    """La prueba con sucesos interpuestos: (b) en las celdas cortas y en las largas, por agente, frente a la base sin
    memoria o, con ``base``, frente a las vidas de IdA de esa carpeta (``main``); y la puerta R2 con réplicas."""
    espec_base = leer_espec("minigrid", PRUEBA_SUCESOS)
    espec = aplicar_variante(espec_base) if variante else espec_base
    h = lab.hash_json(espec_base)
    celdas = espec["mundo"]["config"]["celdas_sucesos"]
    e = espec["estadistica"]

    def leer(c: str) -> Dict[Tuple[str, Optional[int]], Dict[int, List[Dict[str, Any]]]]:
        por: Dict[Tuple[str, Optional[int]], Dict[int, List[Dict[str, Any]]]] = {}
        for ruta in sorted(glob.glob(os.path.join(c, "rds_*.json")) + glob.glob(os.path.join(c, "rds_*.json.gz"))):
            j = leer_json(ruta)
            if bool(j.get("variante_reservada")) != bool(variante):
                continue
            if j["hash_especificacion"] != h:
                raise SystemExit(f"{ruta}: no es de la especificación actual ({h})")
            if j.get("replica") is not None and n_replicas is not None and not 0 <= int(j["replica"]) < n_replicas:
                continue
            por.setdefault((j["agente"], j.get("replica")), {})[int(j["semilla"])] = j["vidas_filas"]
        return por

    def vidas(d: Dict[int, List[Dict[str, Any]]]) -> List[Dict[str, Any]]:
        return [est.rds_vida(f["ensayos"], celdas) for s in sorted(d) for f in sorted(d[s], key=lambda x: x["vida"])]

    por = leer(carpeta)
    if not por:
        raise SystemExit(f"no hay datos de «{PRUEBA_SUCESOS}» en {carpeta}")
    de_main = leer(base).get(("ida", None)) if base else None
    if base and de_main is None:
        raise SystemExit(f"no hay vidas de IdA en {base}")
    salida: Dict[str, Any] = {"prueba": PRUEBA_SUCESOS, "hash_especificacion": h, "variante_reservada": variante,
                              "base": "ida de " + base if base else rd.BASE_RD, "agentes": {}, "replicas": {},
                              "latidos_cortados": sum(int(f.get("latidos_cortados", 0)) for d in por.values()
                                                      for fs in d.values() for f in fs)}
    for (a, r), d in sorted(por.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
        if a == rd.BASE_RD:
            continue
        de_base = de_main if de_main is not None else por.get((rd.BASE_RD, r))
        if de_base is not None and {s: len(v) for s, v in d.items()} != {s: len(v) for s, v in de_base.items()}:
            raise SystemExit(f"{a}, réplica {r}: sus vidas no son las de la base")
        res = est.rds_resumen(vidas(d), vidas(de_base) if de_base is not None else None, celdas, e)
        if r is None:
            salida["agentes"][a] = res
        else:
            salida["replicas"].setdefault(a, []).append(
                {"replica": r, "b_cortas": res["b_cortas"]["pasa"], "b_largas": res["b_largas"]["pasa"],
                 "delta_cortas": res["b_cortas"]["delta_media"], "delta_largas": res["b_largas"]["delta_media"],
                 "max_anulados": res["max_anulados"], "KR": res["celdas"]})
    if salida["replicas"]:
        esperado, r2 = espec["esperado"], {}
        for a in espec["sinteticos"]["agentes"]:
            filas = salida["replicas"].get(a, [])
            r2[a] = {m: {"esperado": esperado[m][a], "n": len(filas), "bien": sum(x[m] is esperado[m][a] for x in filas)}
                     for m in ("b_cortas", "b_largas")}
        salida["r2"] = r2
        salida["r2_cumple"] = all(x["bien"] >= int(esperado["minimo_replicas"]) for d in r2.values() for x in d.values())
    return salida


def resumir_consolidacion(carpeta: str, variante: bool = False, base: Optional[str] = None, lesion: Optional[str] = None,
                          control: Optional[str] = None, n_replicas: Optional[int] = None) -> Dict[str, Any]:
    """La prueba del paso 4 (``datos/evaluacion/fase2_paso4/DISENO.md``): ``est.rdc_resumen`` de cada agente de ``carpeta``.
    Con IdA: ``base``, las vidas sin memoria episódica (para (b) en las cortas); ``lesion``, las del paso 3; ``control``, las
    que consolidan al azar; lo que falte no se juzga. Con sintéticos salen de la misma carpeta (``firmas`` de la
    especificación), y con réplicas se juzga R2."""
    espec_base = leer_espec("minigrid", PRUEBA_CONSOLIDACION)
    espec = aplicar_variante(espec_base) if variante else espec_base
    h, celdas, e, papeles = lab.hash_json(espec_base), espec["mundo"]["config"]["celdas_sucesos"], espec["estadistica"], espec["firmas"]

    def leer(c: Optional[str]) -> Dict[Tuple[str, Optional[int]], Dict[Tuple[int, int], Dict[str, Any]]]:
        por: Dict[Tuple[str, Optional[int]], Dict[Tuple[int, int], Dict[str, Any]]] = {}
        for ruta in sorted(glob.glob(os.path.join(c, "rds_*.json")) + glob.glob(os.path.join(c, "rds_*.json.gz"))) if c else []:
            j = leer_json(ruta)
            if bool(j.get("variante_reservada")) != bool(variante):
                continue
            if j["hash_especificacion"] != h:
                raise SystemExit(f"{ruta}: no es de la especificación actual ({h})")
            if j.get("replica") is not None and n_replicas is not None and not 0 <= int(j["replica"]) < n_replicas:
                continue
            por.setdefault((j["agente"], j.get("replica")), {}).update(
                {(int(j["semilla"]), int(f["vida"])): {**est.rds_vida(f["ensayos"], celdas), "cortados": f["latidos_cortados"]}
                 for f in j["vidas_filas"]})
        return por

    por = leer(carpeta)
    if not por:
        raise SystemExit(f"no hay datos de «{PRUEBA_CONSOLIDACION}» en {carpeta}")
    fuera = {"base": leer(base), "lesion": leer(lesion), "control": leer(control)}
    salida: Dict[str, Any] = {"prueba": PRUEBA_CONSOLIDACION, "hash_especificacion": h, "variante_reservada": variante,
                              "agentes": {}, "replicas": {},
                              "latidos_cortados": sum(v["cortados"] for p in (por, *fuera.values()) for d in p.values() for v in d.values())}
    for (a, r), d in sorted(por.items(), key=lambda x: (x[0][0], x[0][1] or 0)):
        if a == rd.BASE_RD:
            continue
        refs: Dict[str, Optional[List[Dict[str, Any]]]] = {}
        for papel in ("base", "lesion", "control"):
            x = fuera[papel].get(("ida", None)) if a == "ida" else por.get((papeles[papel], r))
            if x is not None and set(x) != set(d):
                raise SystemExit(f"{a}, réplica {r}: sus vidas no son las de «{papel}»")
            refs[papel] = [x[k] for k in sorted(x)] if x is not None else None
        res = est.rdc_resumen([d[k] for k in sorted(d)], refs["base"], refs["lesion"], refs["control"], celdas, e)
        if r is None:
            salida["agentes"][a] = res
        else:
            salida["replicas"].setdefault(a, []).append({"replica": r, "veredictos": res["veredictos"], "max_anulados": res["max_anulados"],
                                                         "KR": res["celdas"], **{m: res[m] for m in est.RDC_MEDIDAS}})
    if salida["replicas"]:
        esperado = espec["esperado"]
        r2 = {a: {m: {"esperado": esperado[m][a], "n": len(salida["replicas"].get(a, [])),
                      "bien": sum(x["veredictos"][m] is esperado[m][a] for x in salida["replicas"].get(a, []))}
                  for m in est.RDC_VEREDICTOS} for a in espec["sinteticos"]["agentes"]}
        salida["r2"] = r2
        salida["r2_cumple"] = all(x["bien"] >= int(esperado["minimo_replicas"]) for d in r2.values() for x in d.values())
    return salida


def resumir(carpeta: str, mundo: str, variante: bool = False, minimo: Optional[int] = None,
            n_replicas: Optional[int] = None) -> Dict[str, Any]:
    """Las medidas de cada agente y, con réplicas, la puerta R2. Criterio de R2: la tasa de réplicas con el veredicto
    esperado dentro de ``margen_tasas`` (0,10) de la simulación; con ``minimo`` (decisión del autor del 15/12/2026 para
    el laboratorio: 5 réplicas), al menos ``minimo`` réplicas con el veredicto esperado. Con ``n_replicas``, entran
    exactamente las réplicas 0 a n_replicas − 1; los ficheros de otras réplicas no entran y se listan aparte."""
    espec_base = leer_espec(mundo)
    espec = aplicar_variante(espec_base) if variante else espec_base
    h = lab.hash_json(espec_base)
    jsons = [j for j in _leer(carpeta, mundo) if bool(j.get("variante_reservada")) == bool(variante)]
    fuera = []
    if n_replicas is not None:
        fuera = sorted(f"{j['agente']} r{j['replica']} s{j['semilla']}" for j in jsons
                       if j.get("replica") is not None and not 0 <= int(j["replica"]) < n_replicas)
        jsons = [j for j in jsons if j.get("replica") is None or 0 <= int(j["replica"]) < n_replicas]
    if not jsons:
        raise SystemExit(f"no hay datos de «{PRUEBA}» en «{mundo}» en {carpeta}")
    if {j["hash_especificacion"] for j in jsons} != {h}:
        raise SystemExit(f"los datos no son de la especificación actual ({h})")
    dl = int(espec["mundo"]["config"]["demora_larga"])
    alfa = float(espec["estadistica"]["alfa"])
    umbral = float(espec["estadistica"]["umbral_b"])
    por: Dict[Tuple[str, Optional[int]], Dict[int, List[Dict[str, Any]]]] = {}
    for j in jsons:
        clave = (j["agente"], j.get("replica"))
        por.setdefault(clave, {})[int(j["semilla"])] = j["vidas_filas"]
    cortados = sum(int(f.get("latidos_cortados", 0)) for j in jsons for f in j["vidas_filas"])

    def vidas_de(agente: str, replica: Optional[int]) -> Optional[List[Dict[str, Any]]]:
        d = por.get((agente, replica))
        if d is None:
            return None
        return [est.rd_vida(f["ensayos"], dl) for s in sorted(d) for f in sorted(d[s], key=lambda x: x["vida"])]

    salida: Dict[str, Any] = {"prueba": PRUEBA, "mundo": mundo, "hash_especificacion": h, "variante_reservada": variante,
                              "latidos_cortados": cortados, "agentes": {}, "replicas": {},
                              "ficheros_medidos_no_usados": fuera}
    replicas = sorted({r for (_, r) in por})
    agentes = sorted({a for (a, _) in por if a != rd.BASE_RD})
    for r in replicas:
        base = vidas_de(rd.BASE_RD, r)
        for a in agentes:
            v = vidas_de(a, r)
            if v is None:
                continue
            if base is not None and len(base) != len(v):
                raise SystemExit(f"{a} réplica {r}: {len(v)} vidas frente a {len(base)} de la base")
            res = est.rd_resumen(v, base, dl, alfa, umbral)
            if r is None:
                salida["agentes"][a] = res
            else:
                salida["replicas"].setdefault(a, []).append(_veredictos(res))
    if salida["replicas"]:
        esperado = espec["esperado"]
        margen = float(esperado["margen_tasas"])
        tasas: Dict[str, Any] = {}
        for a, lista in salida["replicas"].items():
            n = len(lista)
            t = {"n": n,
                 "b_pasa": sum(1 for x in lista if x["b_pasa"]) / n,
                 "c_aparece": sum(1 for x in lista if x["c"] == est.APARECE) / n,
                 "c_no_aparece": sum(1 for x in lista if x["c"] == est.NO_APARECE) / n,
                 "pi_aparece": sum(1 for x in lista if x["pi"] == est.APARECE) / n,
                 "a_aparece": sum(1 for x in lista if x["a"] == est.APARECE) / n}
            t["frente_a_simulacion"] = {
                clave: {"simulacion": esperado[clave].get(a), "mundo": t[clave],
                        "dentro": (abs(t[clave] - esperado[clave][a]) <= margen + 1e-12)
                        if esperado[clave].get(a) is not None else None}
                for clave in ("b_pasa", "c_aparece", "c_no_aparece", "pi_aparece") if a in esperado[clave]}
            tasas[a] = t
        puertas = esperado["puertas"]
        reglas = {"nulos_b_no_pasa": ("b_pasa", False), "nulos_c_no_aparece": ("c_no_aparece", True),
                  "capacidad_b_pasa": ("b_pasa", True), "capacidad_c_aparece": ("c_aparece", True),
                  "perfecta_c_no_aparece": ("c_no_aparece", True), "decaimiento_c_no_aparece": ("c_no_aparece", True)}

        def cumple(a: str, clave: str, positivo: bool) -> bool:
            t, n = tasas[a][clave], tasas[a]["n"]
            if minimo is not None:            # réplicas con el veredicto esperado
                return round((t if positivo else 1 - t) * n) >= minimo
            return t >= 1 - margen if positivo else t <= margen

        r2 = {}
        for nombre, lista_ag in puertas.items():
            clave, positivo = reglas[nombre]
            r2[nombre] = {a: {"tasa": tasas[a][clave], "n": tasas[a]["n"], "cumple": cumple(a, clave, positivo)}
                          for a in lista_ag if a in tasas}
        salida["criterio_r2"] = (f"al menos {minimo} de {max(t['n'] for t in tasas.values())} réplicas" if minimo
                                 is not None else f"tasa a ±{margen} de la simulación")
        salida["tasas_por_replicas"] = tasas
        salida["r2"] = r2
        salida["r2_cumple"] = all(x["cumple"] for d in r2.values() for x in d.values()) and all(
            all(a in tasas for a in lista_ag) for lista_ag in puertas.values())
    return salida


# --------------------------------------------------------------------------------------------- piloto (ajuste de encaje)
def p90_rango(latencias: List[float]) -> float:
    """El percentil 90 de rango más próximo: el valor en la posición ⌈0,9·n⌉ de las latencias ordenadas (los anulados,
    como infinito)."""
    xs = sorted(latencias)
    if not xs:
        return float("inf")
    i = -(-9 * len(xs) // 10)          # ⌈0,9·n⌉ en enteros
    return xs[i - 1]


def _cuantil(xs: List[float], q: float) -> Optional[float]:
    finitos = sorted(x for x in xs if x != float("inf"))
    if not finitos:
        return None
    return finitos[min(len(finitos) - 1, int(q * len(finitos)))]


def resumir_piloto(carpeta: str) -> Dict[str, Any]:
    """Por mundo y nivel (latencia de recogida = el campo ``latencia`` + 1, el paso del COMER incluido; diseño, «Ajuste de
    encaje»): proporción de los previos recogidos con latencia ≤ D_L, distribución de la latencia, p90 (de
    rango, anulados = ∞), y la proporción de latidos de la muestra por estrategia ganadora y por primitiva. Después, el
    criterio: el nivel menos privado (la alimentación más alta) con el que los dos mundos llegan al 80 %; y sus ventanas
    k × p90 + c, con el tope p90 ≤ D_L."""
    rutas = sorted(set(glob.glob(os.path.join(carpeta, "piloto_*.json")) + glob.glob(os.path.join(carpeta, "piloto_*.json.gz"))))
    por: Dict[Tuple[str, float], List[Dict[str, Any]]] = {}
    for r in rutas:
        j = leer_json(r)
        mundo = str(j.get("mundo", "minigrid"))
        if j.get("hash_especificacion") != lab.hash_json(leer_espec(mundo)):
            raise SystemExit(f"{r}: no es de la especificación actual")
        por.setdefault((mundo, float(j["piloto"]["nivel"])), []).append(j)
    niveles: Dict[str, Dict[str, Any]] = {}
    for (mundo, nivel), js in sorted(por.items(), key=lambda kv: (kv[0][0], -kv[0][1])):
        dl = int(leer_espec(mundo)["mundo"]["config"]["demora_larga"])
        lat: List[float] = []
        estr: Dict[str, int] = {}
        prim: Dict[str, int] = {}
        cortados = vidas = 0
        semillas = sorted({int(j["semilla"]) for j in js})
        for j in js:
            for f in j["vidas_filas"]:
                vidas += 1
                cortados += int(f.get("latidos_cortados", 0))
                for e in f["ensayos"]:
                    if not e["previo"]:
                        continue
                    lat.append(float(e["recogidas"][0]["latencia"]) + 1.0 if e["recogidas"] else float("inf"))  # + 1: el paso del COMER
                    lm = e.get("latidos_muestra") or {}
                    for k, v in lm.get("estrategia", {}).items():
                        estr[k] = estr.get(k, 0) + int(v)
                    for k, v in lm.get("primitiva", {}).items():
                        prim[k] = prim.get(k, 0) + int(v)
        n = len(lat)
        dentro = sum(1 for x in lat if x <= dl)
        tot_e, tot_p = sum(estr.values()) or 1, sum(prim.values()) or 1
        p90 = p90_rango(lat)
        niveles.setdefault(mundo, {})[str(int(nivel))] = {
            "semillas": semillas, "vidas": vidas, "latidos_cortados": cortados, "D_L": dl, "ensayos_previos": n,
            "recogidos_dentro_D_L": dentro, "proporcion_dentro_D_L": round(dentro / n, 4) if n else None,
            "anulados": sum(1 for x in lat if x == float("inf")),
            "latencia": {"p25": _cuantil(lat, 0.25), "mediana": _cuantil(lat, 0.5), "p75": _cuantil(lat, 0.75),
                         "max_recogida": max((x for x in lat if x != float("inf")), default=None)},
            "p90": None if p90 == float("inf") else p90, "p90_infinito": p90 == float("inf"),
            "cumple_80": n > 0 and dentro / n >= PILOTO_CRITERIO,
            "latidos_muestra": tot_e,
            "estrategias": {k: round(v / tot_e, 4) for k, v in sorted(estr.items(), key=lambda kv: -kv[1])},
            "primitivas": {k: round(v / tot_p, 4) for k, v in sorted(prim.items(), key=lambda kv: -kv[1])},
        }
    mundos = sorted(niveles)
    comunes = sorted({nv for m in mundos for nv in niveles[m]}, key=lambda x: -float(x))
    elegido = next((nv for nv in comunes if len(mundos) == 2 and all(niveles[m].get(nv, {}).get("cumple_80") for m in mundos)), None)
    salida: Dict[str, Any] = {"niveles": niveles, "criterio": f"proporción ≥ {PILOTO_CRITERIO} en los dos mundos; el nivel "
                              "menos privado", "nivel_elegido": None if elegido is None else float(elegido)}
    if elegido is None:
        salida["veredicto"] = "PARAR: ningún nivel medido cumple el criterio en los dos mundos"
        return salida
    ventanas = {}
    parar = []
    for m in mundos:
        x = niveles[m][elegido]
        if x["p90"] is None or x["p90"] > x["D_L"]:
            parar.append(m)
        ventanas[m] = {"p90": x["p90"], "c": PILOTO_C[m], "ventana": [x["p90"], PILOTO_C[m]],
                       "D_L": x["D_L"], "tope_p90_le_D_L": x["p90"] is not None and x["p90"] <= x["D_L"]}
    salida["ventanas"] = ventanas
    salida["veredicto"] = (f"PARAR: p90 > D_L en {', '.join(parar)}" if parar else
                           f"nivel {elegido}; ventanas k × p90 + c")
    return salida


# --------------------------------------------------------------------------------------------- CLI
def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Respuesta demorada (fase 2, paso 0b): lanzador y resumen")
    sub = parser.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--mundo", choices=tuple(CARPETAS), required=True)
    e.add_argument("--prueba", choices=(PRUEBA, *CON_SUCESOS), default=PRUEBA)
    e.add_argument("--agente", required=True)
    e.add_argument("--semilla", type=int, required=True)
    e.add_argument("--vidas", type=int, default=None)
    e.add_argument("--replica", type=int, default=None)
    e.add_argument("--plazo-logico", type=float, default=None)
    e.add_argument("--variante-reservada", action="store_true")
    e.add_argument("--salida", default=None)
    e.add_argument("--quiet", action="store_true")
    e.add_argument("--piloto", type=float, default=None,
                   help="Piloto del ajuste de encaje: solo los previos, alimentación fijada en este nivel, ventana 2 × D_L")
    pi = sub.add_parser("piloto")
    pi.add_argument("--datos", required=True)
    pi.add_argument("--salida", default=None)
    r = sub.add_parser("resumen")
    r.add_argument("--mundo", choices=tuple(CARPETAS), required=True)
    r.add_argument("--prueba", choices=(PRUEBA, *CON_SUCESOS), default=PRUEBA)
    r.add_argument("--lesion", default=None, help="Consolidación: la carpeta con las vidas de IdA del paso 3")
    r.add_argument("--control", default=None, help="Consolidación: la carpeta con las vidas de IdA que consolidan al azar")
    r.add_argument("--base", default=None, help="Con sucesos: la carpeta con las vidas de IdA de referencia (main)")
    r.add_argument("--datos", required=True)
    r.add_argument("--variante-reservada", action="store_true")
    r.add_argument("--salida", default=None)
    r.add_argument("--minimo-replicas", type=int, default=None,
                   help="R2: réplicas mínimas con el veredicto esperado (laboratorio: 4 de 5, decisión del autor)")
    r.add_argument("--replicas", type=int, default=None,
                   help="R2: entran exactamente las réplicas 0 a N − 1 (laboratorio: 5)")
    args = parser.parse_args(argv)
    if getattr(args, "prueba", PRUEBA) in CON_SUCESOS and args.mundo != "minigrid":
        parser.error(f"«{args.prueba}» solo existe en minigrid")
    if args.orden == "ejecutar":
        motivo = validar_semilla(args.semilla, bool(args.variante_reservada), args.mundo, args.prueba)
        if motivo:
            parser.error(motivo)
        espec_base = leer_espec(args.mundo, args.prueba)
        espec = aplicar_variante(espec_base) if args.variante_reservada else espec_base
        if args.piloto is not None:
            if args.prueba != PRUEBA:
                parser.error("--piloto (el ajuste de encaje) es solo de la prueba sin sucesos")
            if args.variante_reservada or args.replica is not None:
                parser.error("--piloto no va con --variante-reservada ni con --replica")
            espec = espec_piloto(espec, args.piloto)
        agentes = ("ida", rd.BASE_RD) + tuple(espec["sinteticos"]["agentes"])
        if args.agente not in agentes:
            parser.error(f"agente desconocido: {args.agente} ({', '.join(agentes)})")
        if args.replica is not None and args.agente == "ida":
            parser.error("--replica es solo para los sintéticos y la base (R2)")
        vidas = args.vidas or int(espec["vidas"]["vidas_por_semilla"])
        cab = lab._cabecera(args.prueba, espec_base, args.semilla, args.agente, vidas, args.plazo_logico,
                            args.variante_reservada, args.mundo)
        cab["mundo"] = args.mundo
        cab["replica"] = args.replica
        if args.piloto is not None:
            cab["piloto"] = {"nivel": float(args.piloto), "bloques": 0, "ventana": espec["mundo"]["config"]["ventana"]}
        cab["vidas_filas"] = ejecutar(espec, args.mundo, args.agente, args.semilla, vidas, args.plazo_logico,
                                      args.replica, args.quiet)
        if args.salida:
            print(f"Guardado en {escribir_episodios(args.salida, cab, ensure_ascii=False, indent=None, default=str)}")
        return 0
    if args.orden == "piloto":
        res_p = resumir_piloto(args.datos)
        texto = json.dumps(res_p, ensure_ascii=False, indent=1, default=str)
        if args.salida:
            os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
            with open(args.salida, "w", encoding="utf-8") as f:
                f.write(texto)
        for m, nv in res_p["niveles"].items():
            for nivel, x in nv.items():
                print(f"{m} {nivel}: ≤D_L {x['proporcion_dentro_D_L']} p90 {x['p90']} anulados {x['anulados']}/"
                      f"{x['ensayos_previos']} cortados {x['latidos_cortados']}")
        print(res_p["veredicto"])
        return 0
    if args.prueba == PRUEBA_SUCESOS:
        res = resumir_sucesos(args.datos, bool(args.variante_reservada), args.base, args.replicas)
    elif args.prueba == PRUEBA_CONSOLIDACION:
        res = resumir_consolidacion(args.datos, bool(args.variante_reservada), args.base, args.lesion, args.control, args.replicas)
    else:
        res = resumir(args.datos, args.mundo, bool(args.variante_reservada), args.minimo_replicas, args.replicas)
    texto = json.dumps(res, ensure_ascii=False, indent=1, default=str)
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
    for a, x in res["agentes"].items():
        if args.prueba == PRUEBA_SUCESOS:
            print(a, json.dumps({c: x.get(c) for c in ("celdas", "anulados", "b_cortas", "b_largas", "pi")}, ensure_ascii=False))
            continue
        if args.prueba == PRUEBA_CONSOLIDACION:
            print(a, json.dumps({c: x.get(c) for c in ("celdas", "anulados", *est.RDC_MEDIDAS, "pi", "veredictos")}, ensure_ascii=False))
            continue
        kr = x["KR"]
        print(a, json.dumps({"K_R_med": kr["K_med"], "b": kr.get("b"), "c": kr["c"], "pendiente": kr["pendiente"],
                             "pi": x["pi"]["veredicto"]},
                            ensure_ascii=False))
    if "r2" in res:
        if args.prueba in CON_SUCESOS:
            for a, x in res["r2"].items():
                print(a, {m: f"{y['bien']}/{y['n']} ({'sí' if y['esperado'] else 'no'})" for m, y in x.items()})
        print("R2:", "CUMPLE" if res["r2_cumple"] else "NO CUMPLE")
    print(f"cortados {res['latidos_cortados']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
