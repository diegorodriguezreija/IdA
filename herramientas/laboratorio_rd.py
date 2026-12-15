"""Lanzador y resumen de la prueba de la respuesta demorada (fase 2, paso 0b; diseño en
``datos/evaluacion/fase2_paso0b/DISENO.md``). Va aparte de ``laboratorio.py`` para no tocar sus pruebas, sus bloques ni
sus resúmenes; reutiliza su vida de IdA (``vida_ida``), su cabecera y su validación de semillas.

Órdenes:

- ``ejecutar --mundo {minigrid,camara} --agente <ida|base|sintético> --semilla S [--vidas V] [--replica R]
  [--plazo-logico P] [--variante-reservada] --salida F``: las vidas del agente. La vida k usa ``Azar(s).derivar(k)``
  como semilla del aparato; con ``--replica r`` (solo sintéticos y base; parte 2, R2), s es la semilla de la réplica,
  ``Azar(semilla).derivar(1000000 + r).semilla``. Los sintéticos usan la derivación 7 de la vida y la base pareada
  (``sin_memoria``) la 8, como ``laboratorio.py``.
- ``resumen --mundo M --datos CARPETA [--salida F]``: las medidas de §3.2 (``laboratorio_estadistica.rd_resumen``) de
  cada agente frente a la base pareada (mismas semillas, vidas y réplica), y las tasas de veredictos por réplica frente a
  las de la simulación (``esperado``).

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
import laboratorio_sinteticos_rd as rd  # noqa: E402

PRUEBA = "respuesta_demorada"
CARPETAS = {"minigrid": lab.DIR_PRUEBAS, "camara": os.path.join(RAIZ, "ida", "mundos", "camara", "pruebas")}
DERIVA_REPLICA = 1_000_000


def leer_espec(mundo: str) -> Dict[str, Any]:
    with open(os.path.join(CARPETAS[mundo], f"{PRUEBA}.json"), encoding="utf-8") as f:
        return dict(json.load(f))


def aplicar_variante(espec: Dict[str, Any]) -> Dict[str, Any]:
    e = copy.deepcopy(espec)
    cambios = e["variante_reservada"]["cambios"]
    e["mundo"]["config"].update(cambios.get("config", {}))
    if "clase_w" in cambios:
        e["mundo"]["clase_w"] = cambios["clase_w"]
    return e


def bloques_reservados() -> Dict[str, range]:
    """Mundo -> bloque de semillas de la variante reservada de la respuesta demorada."""
    salida = {}
    for m in CARPETAS:
        s0, s1 = leer_espec(m)["variante_reservada"]["semillas"]
        salida[m] = range(int(s0), int(s1) + 1)
    return salida


def validar_semilla(semilla: int, variante: bool, mundo: str) -> Optional[str]:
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
        if semilla in r and not (variante and m == mundo):
            return f"las semillas {r.start} a {r.stop - 1} son de la variante reservada de «{PRUEBA}» en «{m}»"
    propio = bloques_reservados()[mundo]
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


# --------------------------------------------------------------------------------------------- CLI
def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Respuesta demorada (fase 2, paso 0b): lanzador y resumen")
    sub = parser.add_subparsers(dest="orden", required=True)
    e = sub.add_parser("ejecutar")
    e.add_argument("--mundo", choices=tuple(CARPETAS), required=True)
    e.add_argument("--agente", required=True)
    e.add_argument("--semilla", type=int, required=True)
    e.add_argument("--vidas", type=int, default=None)
    e.add_argument("--replica", type=int, default=None)
    e.add_argument("--plazo-logico", type=float, default=None)
    e.add_argument("--variante-reservada", action="store_true")
    e.add_argument("--salida", default=None)
    e.add_argument("--quiet", action="store_true")
    r = sub.add_parser("resumen")
    r.add_argument("--mundo", choices=tuple(CARPETAS), required=True)
    r.add_argument("--datos", required=True)
    r.add_argument("--variante-reservada", action="store_true")
    r.add_argument("--salida", default=None)
    r.add_argument("--minimo-replicas", type=int, default=None,
                   help="R2: réplicas mínimas con el veredicto esperado (laboratorio: 4 de 5, decisión del autor)")
    r.add_argument("--replicas", type=int, default=None,
                   help="R2: entran exactamente las réplicas 0 a N − 1 (laboratorio: 5)")
    args = parser.parse_args(argv)
    if args.orden == "ejecutar":
        motivo = validar_semilla(args.semilla, bool(args.variante_reservada), args.mundo)
        if motivo:
            parser.error(motivo)
        espec_base = leer_espec(args.mundo)
        espec = aplicar_variante(espec_base) if args.variante_reservada else espec_base
        agentes = ("ida", rd.BASE_RD) + tuple(espec["sinteticos"]["agentes"])
        if args.agente not in agentes:
            parser.error(f"agente desconocido: {args.agente} ({', '.join(agentes)})")
        if args.replica is not None and args.agente == "ida":
            parser.error("--replica es solo para los sintéticos y la base (R2)")
        vidas = args.vidas or int(espec["vidas"]["vidas_por_semilla"])
        cab = lab._cabecera(PRUEBA, espec_base, args.semilla, args.agente, vidas, args.plazo_logico,
                            args.variante_reservada, args.mundo)
        cab["mundo"] = args.mundo
        cab["replica"] = args.replica
        cab["vidas_filas"] = ejecutar(espec, args.mundo, args.agente, args.semilla, vidas, args.plazo_logico,
                                      args.replica, args.quiet)
        if args.salida:
            print(f"Guardado en {escribir_episodios(args.salida, cab, ensure_ascii=False, indent=None, default=str)}")
        return 0
    res = resumir(args.datos, args.mundo, bool(args.variante_reservada), args.minimo_replicas,
                  args.replicas)
    texto = json.dumps(res, ensure_ascii=False, indent=1, default=str)
    if args.salida:
        os.makedirs(os.path.dirname(os.path.abspath(args.salida)), exist_ok=True)
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
    for a, x in res["agentes"].items():
        kr = x["KR"]
        print(a, json.dumps({"K_R_med": kr["K_med"], "b": kr.get("b"), "c": kr["c"], "pi": x["pi"]["veredicto"]},
                            ensure_ascii=False))
    if "r2" in res:
        print("R2:", "CUMPLE" if res["r2_cumple"] else "NO CUMPLE")
    print(f"cortados {res['latidos_cortados']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
