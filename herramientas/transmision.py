"""¿Qué legado se transmite? (encargo 74).

Núcleo v2, ``contrato=2``, sin manual, plazo lógico 40, 0 latidos cortados, semilla 40, 48 linajes en 8 poblaciones fijas
de 6 (1-6, 7-12...). La vida ``g`` del linaje ``i`` usa ``Azar(40).derivar(10000 · i + g)`` en todas las condiciones (en
el cambio de mundo, la segunda tarea sigue con ``g`` = 61-120).

**Nota de una vida (``B``).** Solo del cuerpo, calculada fuera de él: en cada paso del mundo, 1 menos el déficit de la
necesidad más apretada (``Necesidad.deficit`` con los valores de la ``Interocepcion`` del latido); un paso sin latido
propio (p. ej. varios pasos de sueño en un latido) toma el valor del último latido. Tras el último paso, los que quedaban
hasta la duración posible de la vida cuentan 1 si llegó a la meta (``exito``) y 0 si no (murió o se atascó). ``B`` es la
media sobre toda la duración posible.

**Condiciones** (qué legado recibe la vida siguiente):

- ``R`` (hoy): el del padre.
- ``T`` (según le fue al padre): el del padre si su ``B`` es igual o mayor que la media de ``B`` de las 10 vidas anteriores
  del linaje (las que haya; sin ninguna, lo transmite); si es menor, el que el padre recibió al nacer. El historial sigue
  en el cambio de mundo.
- ``S`` (selección): cada 10 vidas, si al linaje le quedan vidas, en cada población los 2 linajes de peor ``B`` media del
  bloque siguen con una copia del legado de los 2 mejores (el peor, del mejor; el segundo peor, del segundo mejor;
  empates por índice). También tras la vida 60 del primer mundo del cambio de mundo.
- ``A`` (selección al azar): el mismo calendario y el mismo número de copias que ``S``; se sortean 4 linajes distintos de
  la población (los 2 primeros son sustituidos por copias de los 2 siguientes), con un azar propio que no toca el de las
  vidas.

Las variantes se aplican desde este guion; no toca ``ida/`` ni el estado del arnés.
"""

from __future__ import annotations

import argparse
import copy
import json
import os
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    EQUILIBRADO,
    LATIDOS_POR_PASO,
    LatidoCortadoError,
    crear_mundo,
    preparar_perfil,
)
from ida.nucleo.azar import Azar

SEMILLA_ENCARGO = 40
PLAZO_LOGICO = 40.0
N_LINAJES = 48
TAM_POBLACION = 6
BLOQUE = 10
HISTORIAL_T = 10
SUSTITUIDOS = 2
CONDICIONES: Tuple[str, ...] = ("R", "T", "S", "A")
DESFASE_AZAR_SELECCION = 900000   # azar de A: derivar(900000 + 1000 · población + vida), fuera del de las vidas
UMBRAL_HUNDIDO_PASOS = 400.0
UMBRAL_HUNDIDO_EXITO = 25.0

# clave -> lista de (tarea, vidas) en orden, ventanas que cuentan (de la última tarea, en vidas de esa tarea), métrica
TAREAS: Dict[str, Tuple[Tuple[Tuple[str, int], ...], Tuple[Tuple[int, int], ...], str]] = {
    "pradera": ((("pradera", 50),), ((31, 50),), "pasos"),
    "unlockpickup": ((("MiniGrid-UnlockPickup-v0", 60),), ((41, 60),), "exito"),
    "room_monster": ((("MiniHack-Room-Monster-15x15-v0", 60),), ((41, 60),), "exito"),
    "doorkey_unlockpickup": ((("MiniGrid-DoorKey-8x8-v0", 60), ("MiniGrid-UnlockPickup-v0", 60)), ((1, 20), (41, 60)),
                             "exito"),
}


def poblacion(idx: int) -> int:
    """Población (1-8) del linaje ``idx`` (1-48): 1-6 -> 1, 7-12 -> 2..."""
    return (idx - 1) // TAM_POBLACION + 1


# ---------------------------------------------------------------------------------------------------------------------
# La nota B
# ---------------------------------------------------------------------------------------------------------------------
def nota_b(calidad_por_paso: Sequence[float], max_pasos: int, exito: bool) -> float:
    """``B``: media, sobre ``max_pasos``, de la calidad de cada paso vivido y, para los que quedaban, 1 si llegó a la meta
    y 0 si no."""
    vividos = list(calidad_por_paso)[:max_pasos]
    resto = max(0, max_pasos - len(vividos))
    return (sum(vividos) + (resto if exito else 0)) / float(max_pasos)


def calidad(perfil: Any, valores: Dict[str, float]) -> float:
    """1 menos el déficit de la necesidad más apretada (las que se pueden calcular con ``valores``)."""
    deficits = [d for n in perfil.necesidades for d in [n.deficit(valores)] if d is not None]
    return 1.0 - max(deficits) if deficits else 1.0


def _paso_del_mundo(mundo: Any) -> int:
    env = getattr(mundo, "env", None)
    if env is not None and hasattr(env, "paso") and isinstance(env.paso, int):
        return int(env.paso)
    return int(getattr(mundo, "t", 0))


# ---------------------------------------------------------------------------------------------------------------------
# Una vida
# ---------------------------------------------------------------------------------------------------------------------
def vivir(mundo: Any, azar_vida: Azar, legado: Dict[str, Any],
          plazo_logico: float = PLAZO_LOGICO) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    """Una vida como ``herramientas.arnes.medicion._ejecutar_vida_real`` con herencia (mismo organismo, arquetipo y tope
    de latidos), con su ``B``. Devuelve (fila, legado de la vida)."""
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(azar_vida.semilla)
    memoria = Memoria(mundo.perfil.memoria)
    if legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)
    arquetipo = Arquetipo(linaje=mundo.nombre.capitalize(), apertura=EQUILIBRADO["apertura"],
                          responsabilidad=EQUILIBRADO["responsabilidad"], neuroticismo=EQUILIBRADO["neuroticismo"],
                          extraversion=EQUILIBRADO["extraversion"], umbral_miedo=EQUILIBRADO["umbral_miedo"])
    org = Organismo(mundo, crear_sistemas(mundo.perfil), arquetipo, memoria, azar_vida, con_experiencia=True)
    org.ops_por_ms = float(plazo_logico)
    perfil = mundo.perfil
    por_paso: List[float] = []
    ultima = [1.0]

    def al_latir(_o: Any, onda: Any) -> None:
        valores = {str(n): float(x.carga.get("valor", 0.0)) for n, x in onda.ev("Interocepcion").items()}
        if valores:
            ultima[0] = calidad(perfil, valores)
        paso = _paso_del_mundo(mundo)
        while len(por_paso) < paso:
            por_paso.append(ultima[0])

    diag0 = mundo.diagnostico()
    max_pasos = int(diag0.get("max_pasos") or getattr(mundo, "longitud", 3000) or 3000)
    latidos = int(org.vivir(LATIDOS_POR_PASO * max_pasos, al_latir=al_latir))
    diag = mundo.diagnostico()
    if mundo.nombre == "pradera":
        causa = getattr(mundo.env, "causa_muerte", None)
        vivo = bool(org.soma.esta_vivo) and causa is None
        fila: Dict[str, Any] = {"exito": vivo, "pasos": int(getattr(mundo.env, "paso", 0)), "causa": causa or "vivo"}
        exito_b = False   # la pradera no tiene meta: vivir hasta el tope ya cuenta paso a paso
    else:
        termino = bool(mundo.terminado())
        causa_fin = str(diag.get("causa_fin") or "atasco") if termino else "atasco"
        fila = {"exito": bool(diag.get("exito")) and termino, "pasos": int(diag.get("pasos", 0)), "causa": causa_fin}
        exito_b = bool(fila["exito"])
    while len(por_paso) < fila["pasos"]:
        por_paso.append(ultima[0])
    fila["B"] = round(nota_b(por_paso[: fila["pasos"]], max_pasos, exito_b), 6)
    fila["latidos"] = latidos
    fila["latidos_cortados"] = int(org.contadores["guillotinas"])
    return fila, memoria.legado(org.ciclo)


# ---------------------------------------------------------------------------------------------------------------------
# Una población con una condición
# ---------------------------------------------------------------------------------------------------------------------
def _mundo(tarea: str) -> Any:
    mundo = crear_mundo(tarea, contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo="v2")
    return mundo


def elegir_selectiva(medias: Dict[int, float]) -> List[Tuple[int, int]]:
    """S: (sustituido, fuente): el peor recibe del mejor, el segundo peor del segundo mejor; empates por índice."""
    orden = sorted(medias, key=lambda i: (medias[i], i))
    peores = orden[:SUSTITUIDOS]
    mejores = sorted(medias, key=lambda i: (-medias[i], i))[:SUSTITUIDOS]
    return list(zip(peores, mejores, strict=True))


def elegir_azar(linajes: Sequence[int], azar: Azar) -> List[Tuple[int, int]]:
    """A: 4 linajes distintos al azar; los 2 primeros son sustituidos por copias de los 2 siguientes."""
    claves = [(azar.uniforme(), i) for i in linajes]
    orden = [i for _, i in sorted(claves)]
    return list(zip(orden[:SUSTITUIDOS], orden[SUSTITUIDOS:2 * SUSTITUIDOS], strict=True))


def ejecutar_poblacion(clave: str, condicion: str, pob: int, semilla: int = SEMILLA_ENCARGO,
                       vidas: Optional[Sequence[int]] = None, tam: int = TAM_POBLACION) -> Dict[str, Any]:
    """Los ``tam`` linajes de la población ``pob`` con la ``condicion``, vida a vida, en todas las tareas de ``clave``.
    ``vidas``: solo para pruebas (vidas por tarea)."""
    if condicion not in CONDICIONES:
        raise ValueError(f"Condición desconocida: {condicion!r}")
    tareas = TAREAS[clave][0]
    linajes = list(range((pob - 1) * tam + 1, pob * tam + 1))
    base = Azar(semilla)
    legado: Dict[int, Dict[str, Any]] = {i: {} for i in linajes}
    filas: Dict[int, List[Dict[str, Any]]] = {i: [] for i in linajes}
    copias: List[Dict[str, Any]] = []
    t0 = time.perf_counter()
    g = 0
    total = sum(int(vidas[k]) if vidas else n for k, (_, n) in enumerate(tareas))
    for k, (tarea, n) in enumerate(tareas):
        n = int(vidas[k]) if vidas else n
        mundo = _mundo(tarea)
        try:
            for _ in range(n):
                g += 1
                for i in linajes:
                    recibido = legado[i]
                    fila, nuevo = vivir(mundo, base.derivar(10000 * i + g), recibido)
                    if int(fila["latidos_cortados"]) > 0:
                        raise LatidoCortadoError(f"Latido cortado en {clave}/{condicion}/L{i}/vida {g}: PARAR (encargo 74)")
                    fila.update({"vida": g, "tarea": tarea})
                    historial = [f["B"] for f in filas[i][-HISTORIAL_T:]]
                    if condicion == "T" and historial and fila["B"] < sum(historial) / len(historial):
                        legado[i] = recibido
                        fila["transmite"] = "recibido"
                    else:
                        legado[i] = nuevo
                        fila["transmite"] = "propio"
                    filas[i].append(fila)
                if condicion in ("S", "A") and g % BLOQUE == 0 and g < total:
                    if condicion == "S":
                        medias = {i: sum(f["B"] for f in filas[i][-BLOQUE:]) / BLOQUE for i in linajes}
                        pares = elegir_selectiva(medias)
                    else:
                        pares = elegir_azar(linajes, base.derivar(DESFASE_AZAR_SELECCION + 1000 * pob + g))
                    nuevos = {s: copy.deepcopy(legado[f]) for s, f in pares}
                    legado.update(nuevos)
                    copias += [{"tras_vida": g, "sustituido": s, "fuente": f} for s, f in pares]
        finally:
            mundo.cerrar()
    return {"tarea": clave, "condicion": condicion, "poblacion": pob, "semilla": semilla,
            "segundos": round(time.perf_counter() - t0, 1), "copias": copias,
            "linajes": {str(i): filas[i] for i in linajes}}


# ---------------------------------------------------------------------------------------------------------------------
# Persistencia y ejecución
# ---------------------------------------------------------------------------------------------------------------------
def leer_jsonl(ruta: Path) -> List[Dict[str, Any]]:
    if not ruta.exists():
        return []
    return [json.loads(x) for x in ruta.read_text(encoding="utf-8").splitlines() if x.strip()]


def procesos_maximos() -> int:
    return max(1, (os.cpu_count() or 2) // 2 - 1)


def correr(clave: str, condiciones: Sequence[str], poblaciones: Sequence[int], salida: Path, semilla: int,
           registrar: Any) -> None:
    """Un proceso: todas las condiciones de una tarea, población a población; reanudable."""
    datos = salida / "resultados.jsonl"
    hechos = {(r["tarea"], r["condicion"], int(r["poblacion"])) for r in leer_jsonl(datos)}
    for cond in condiciones:
        for pob in poblaciones:
            if (clave, cond, pob) in hechos:
                continue
            r = ejecutar_poblacion(clave, cond, pob, semilla)
            with datos.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
            registrar(f"hecho {clave}/{cond}/población {pob} en {r['segundos']} s, latidos cortados 0, copias {len(r['copias'])}")


# ---------------------------------------------------------------------------------------------------------------------
# Resumen
# ---------------------------------------------------------------------------------------------------------------------
def _media(xs: Sequence[float]) -> float:
    return float(sum(xs) / len(xs)) if xs else float("nan")


def media_linaje(vidas: List[Dict[str, Any]], tarea: str, desde: int, hasta: int, metrica: str) -> float:
    """Media de la ventana [desde, hasta], contada en vidas de ``tarea`` (la última del encadenado)."""
    propias = [v for v in vidas if v["tarea"] == tarea]
    tramo = propias[desde - 1: hasta]
    if metrica == "pasos":
        return _media([float(v["pasos"]) for v in tramo])
    return 100.0 * _media([1.0 if v["exito"] else 0.0 for v in tramo])


def resumen(filas: List[Dict[str, Any]], clave: str) -> Dict[str, Any]:
    """Por condición y ventana: media por población (la unidad, 8), diferencias emparejadas por población, hundidos."""
    tareas, ventanas, metrica = TAREAS[clave]
    ultima = tareas[-1][0]
    umbral = UMBRAL_HUNDIDO_PASOS if metrica == "pasos" else UMBRAL_HUNDIDO_EXITO
    res: Dict[str, Any] = {"tarea": clave, "ventanas": {}}
    for a, b in ventanas:
        por_cond: Dict[str, Dict[int, float]] = {}
        hund: Dict[str, int] = {}
        nlin: Dict[str, int] = {}
        bmed: Dict[str, float] = {}
        for r in filas:
            if r["tarea"] != clave:
                continue
            medias = [media_linaje(v, ultima, a, b, metrica) for v in r["linajes"].values()]
            por_cond.setdefault(r["condicion"], {})[int(r["poblacion"])] = _media(medias)
            hund[r["condicion"]] = hund.get(r["condicion"], 0) + sum(
                1 for m in medias if (m < umbral if metrica == "pasos" else m <= umbral))
            nlin[r["condicion"]] = nlin.get(r["condicion"], 0) + len(medias)
            bs = [f["B"] for v in r["linajes"].values() for f in [x for x in v if x["tarea"] == ultima][a - 1: b]]
            bmed.setdefault(r["condicion"], 0.0)
            bmed[r["condicion"]] += sum(bs)
        tabla: Dict[str, Any] = {}
        for c, pobs in por_cond.items():
            fila: Dict[str, Any] = {"poblaciones": len(pobs), "media": ic95_t(list(pobs.values())),
                                    "hundidos": hund[c], "linajes": nlin[c],
                                    "B_media": bmed[c] / max(1, nlin[c] * (b - a + 1)),
                                    "por_poblacion": dict(sorted(pobs.items()))}
            tabla[c] = fila
        difs: Dict[str, Any] = {}
        for x, y in (("S", "R"), ("S", "A"), ("A", "R"), ("T", "R"), ("S", "T")):
            if x in por_cond and y in por_cond:
                comunes = sorted(set(por_cond[x]) & set(por_cond[y]))
                if len(comunes) > 1:
                    difs[f"{x}-{y}"] = ic95_emparejado([por_cond[x][p] for p in comunes], [por_cond[y][p] for p in comunes])
        res["ventanas"][f"{a}-{b}"] = {"condiciones": tabla, "diferencias": difs}
    return res


def por_linaje(filas: List[Dict[str, Any]], clave: str) -> Dict[str, Any]:
    """Descriptivo (no decide): diferencia por linaje con R, y por separado los linajes de R que nacen hundidos (también
    en las vidas 1-10 de la tarea que cuenta) y los que se hunden después (vidas 1-10 por encima del umbral)."""
    tareas, ventanas, metrica = TAREAS[clave]
    ultima = tareas[-1][0]
    a, b = ventanas[-1]
    umbral = UMBRAL_HUNDIDO_PASOS if metrica == "pasos" else UMBRAL_HUNDIDO_EXITO

    def hundido(m: float) -> bool:
        return m < umbral if metrica == "pasos" else m <= umbral

    medias: Dict[str, Dict[int, float]] = {}
    inicio: Dict[int, float] = {}
    for r in filas:
        if r["tarea"] != clave:
            continue
        for i, v in r["linajes"].items():
            medias.setdefault(r["condicion"], {})[int(i)] = media_linaje(v, ultima, a, b, metrica)
            if r["condicion"] == "R":
                inicio[int(i)] = media_linaje(v, ultima, 1, BLOQUE, metrica)
    ref = medias.get("R", {})
    clase = {i: ("nace_hundido" if hundido(inicio[i]) else "se_hunde") if hundido(m) else "sano" for i, m in ref.items()}
    res: Dict[str, Any] = {"ventana": f"{a}-{b}", "clase": {str(i): c for i, c in sorted(clase.items())}, "diferencias": {}}
    for c, ms in medias.items():
        if c == "R":
            continue
        comunes = sorted(set(ms) & set(ref))
        d = {i: ms[i] - ref[i] for i in comunes}
        grupos = {g: [d[i] for i in comunes if clase[i] == g] for g in ("nace_hundido", "se_hunde", "sano")}
        res["diferencias"][c] = {
            "todos": ic95_t(list(d.values())) if len(d) > 1 else None,
            **{g: {"n": len(x), "media": _media(x), "hundidos_despues": sum(
                1 for i in comunes if clase[i] == g and hundido(ms[i]))} for g, x in grupos.items()},
            "por_linaje": {str(i): round(x, 3) for i, x in d.items()},
        }
    return res


# ---------------------------------------------------------------------------------------------------------------------
# Línea de órdenes
# ---------------------------------------------------------------------------------------------------------------------
def main(argv: Optional[Sequence[str]] = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("orden", choices=("medir", "resumen"))
    p.add_argument("--tareas", required=True, help="claves de TAREAS, en orden, separadas por comas")
    p.add_argument("--salida", required=True, help="carpeta de datos (fuera del repositorio mientras se mide)")
    p.add_argument("--entrada", action="append", default=[], help="resumen: otros resultados.jsonl")
    p.add_argument("--condiciones", default=",".join(CONDICIONES))
    p.add_argument("--semilla", type=int, default=SEMILLA_ENCARGO)
    p.add_argument("--poblaciones", type=int, default=N_LINAJES // TAM_POBLACION)
    a = p.parse_args(argv)
    salida = Path(a.salida)
    salida.mkdir(parents=True, exist_ok=True)
    tareas = [t for t in a.tareas.split(",") if t]

    def registrar(msg: str) -> None:
        linea = f"{time.strftime('%Y-%m-%d %H:%M:%S')} {msg}"
        print(linea, flush=True)
        with (salida / "bitacora.log").open("a", encoding="utf-8") as f:
            f.write(linea + "\n")

    if a.orden == "medir":
        conds = [c for c in a.condiciones.split(",") if c]
        registrar(f"medir {tareas} × {conds} × {a.poblaciones} poblaciones de {TAM_POBLACION}, semilla {a.semilla}")
        for clave in tareas:   # todas las condiciones de una tarea antes de pasar a la siguiente
            correr(clave, conds, list(range(1, a.poblaciones + 1)), salida, a.semilla, registrar)
            registrar(f"tarea {clave} terminada")
        return 0
    filas = leer_jsonl(salida / "resultados.jsonl") + [r for e in a.entrada for r in leer_jsonl(Path(e))]
    res = {clave: {**resumen(filas, clave), "por_linaje": por_linaje(filas, clave)} for clave in tareas}
    (salida / "resumen.json").write_text(json.dumps(res, ensure_ascii=False, indent=1, default=str), encoding="utf-8")
    print(json.dumps(res, ensure_ascii=False, indent=1, default=str)[:20000])
    return 0


if __name__ == "__main__":
    sys.exit(main())
