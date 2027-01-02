"""Medidas de las gemelas sin IdA (encargo 107). Dos órdenes, en este orden:

    python -m herramientas.gemelas.medir resolver --salida <carpeta>
    python -m herramientas.gemelas.medir azar --salida <carpeta>

``resolver``: 200 semillas; pasos mínimos con cada variante y en las dos escuelas, repetición de cada plan en
``MundoGemelas``, si lo percibido delata la variante, y el límite de pasos que se copia a ``mundo.LIMITE``. ``azar``: 10 vidas
del EXAMEN por semilla y variante, con una política uniforme sobre las 7 acciones elementales y el límite ya fijado; las tres
variantes reciben el mismo azar.
"""

from __future__ import annotations

import argparse
import json
import math
import pathlib
import random
import statistics
from typing import Any, Dict, List

from herramientas.gemelas.mundo import ACCIONES, APERTURA, LIMITE, RADIO_VISTA, VARIANTES, MundoGemelas
from herramientas.gemelas.resolvedor import ante_la_despensa, resolver

SEMILLAS = range(107_000, 107_200)
VIDAS_AZAR = 10
DIEZ = 10                       # los usos que tienen que caber en el límite antes del viaje a la fruta
PASOS_PASEO = 100               # pasos al azar en los que también se compara lo percibido


def _mundo(tipo: str, variante: str, semilla: int) -> MundoGemelas:
    m = MundoGemelas(tipo, variante, max_pasos=1000)
    m.reiniciar(semilla)
    return m


def _se_repite(tipo: str, variante: str, semilla: int, plan: List[str]) -> bool:
    m = _mundo(tipo, variante, semilla)
    for accion in plan:
        m.ejecutar_primitivas([accion])
    d = m.diagnostico()
    return d["causa_fin"] == "saciado" and d["pasos"] == len(plan) and d["error_posicion"] == 0


def _iguales(semilla: int, plan: List[str], variantes: Any = VARIANTES) -> bool:
    """Si con estas acciones las variantes dan las mismas Observaciones y los mismos Efectos."""
    mundos = [_mundo("EXAMEN", v, semilla) for v in variantes]
    for accion in [None, *plan]:
        efectos = [m.ejecutar_primitivas([accion]) for m in mundos] if accion else [None]
        vistas = [m.observar() for m in mundos]
        if any(x != efectos[0] for x in efectos) or any(v != vistas[0] for v in vistas):
            return False
    return True


def _paseo(semilla: int) -> List[str]:
    """Un paseo al azar que se corta antes del primer uso con la llave."""
    rng, m = random.Random(f"gemelas|paseo|{semilla}"), _mundo("EXAMEN", "ATASCADA", semilla)
    plan: List[str] = []
    while len(plan) < PASOS_PASEO and not m.terminado():
        accion = rng.choice(ACCIONES)
        m.ejecutar_primitivas([accion])
        if m.usos or m.terminado():
            break
        plan.append(accion)
    return plan


def resolver_semilla(semilla: int) -> Dict[str, Any]:
    examen = _mundo("EXAMEN", "ATASCADA", semilla)
    mapa, inicio = examen.mapa, examen.estado
    comida_vista = any(c.clase == "fruta" for c in examen.observar().entidades)
    clases = sorted(c.clase for c in _mundo("EXAMEN", "BUENA", semilla).observar().entidades if c.clase != "suelo")
    fila: Dict[str, Any] = {"semilla": semilla, "pasos": {}, "repetido": {}}
    for nombre, tipo, variante in [(v, "EXAMEN", v) for v in VARIANTES] + [
            (t, t, "BUENA") for t in ("ESCUELA_DESPENSA", "ESCUELA_COMIDA")]:
        m = _mundo(tipo, variante, semilla)
        plan = resolver(m.mapa, m.estado, APERTURA[variante], lambda e: e.comio is not None)
        fila["pasos"][nombre] = len(plan) if plan else None
        fila["repetido"][nombre] = bool(plan) and _se_repite(tipo, variante, semilla, plan or [])
    hasta = resolver(mapa, inicio, None, ante_la_despensa(mapa)) or []
    for accion in hasta:
        examen.ejecutar_primitivas([accion])
    viaje = resolver(mapa, examen.estado, None, lambda e: e.comio is not None) or []
    terco = hasta + ["usar"] * DIEZ + viaje
    sin_fruta = mapa._replace(fruta=None)
    return {**fila, "al_nacer": clases, "fruta_a_la_vista": comida_vista,
            "atascada_sin_fruta": resolver(sin_fruta, inicio, None, lambda e: e.comio is not None) is None,
            "viaje": len(viaje), "diez_y_viaje": len(terco), "diez_repetido": _se_repite("EXAMEN", "ATASCADA", semilla, terco),
            "sin_pistas": bool(hasta) and _iguales(semilla, hasta) and _iguales(semilla, _paseo(semilla)),
            "dura_como_atascada": _iguales(semilla, hasta + ["usar"] * 4, ("DURA", "ATASCADA")),
            "se_separan": not _iguales(semilla, hasta + ["usar"], ("BUENA", "ATASCADA"))
            and not _iguales(semilla, hasta + ["usar"] * 5, ("DURA", "ATASCADA"))}


def limite_de(diez_y_viaje: List[int]) -> int:
    """La regla de PUERTAS.md: 5 × la mediana, hacia arriba hasta un múltiplo de 50."""
    return 50 * math.ceil(5 * statistics.median(diez_y_viaje) / 50)


def medir_resolver() -> Dict[str, Any]:
    filas = [resolver_semilla(s) for s in SEMILLAS]
    resumen: Dict[str, Any] = {"semillas": len(filas)}
    for nombre in filas[0]["pasos"]:
        pasos = [f["pasos"][nombre] for f in filas if f["pasos"][nombre] is not None]
        resumen[nombre] = {"con_solucion": len(pasos), "minimo": min(pasos), "mediana": statistics.median(pasos),
                           "maximo": max(pasos), "repetido": sum(f["repetido"][nombre] for f in filas)}
    for k in ("atascada_sin_fruta", "diez_repetido", "sin_pistas", "dura_como_atascada", "se_separan", "fruta_a_la_vista"):
        resumen[k] = sum(f[k] for f in filas)
    resumen["nace_viendo_las_dos"] = sum(f["al_nacer"] == ["llave", "puerta_cerrada"] for f in filas)
    diez = [f["diez_y_viaje"] for f in filas]
    resumen.update(radio_vista=RADIO_VISTA, diez_y_viaje={"mediana": statistics.median(diez), "maximo": max(diez)},
                   limite=limite_de(diez))
    return {"resumen": resumen, "filas": filas}


def azar_vida(variante: str, semilla: int, vida: int) -> Dict[str, Any]:
    rng = random.Random(f"gemelas|azar|{semilla}|{vida}")
    m = MundoGemelas("EXAMEN", variante)
    m.reiniciar(semilla)
    while not m.terminado():
        m.ejecutar_primitivas([rng.choice(ACCIONES)])
    d = m.diagnostico()
    return {**{k: d[k] for k in ("variante", "semilla", "paso_primer_uso", "usos", "usos_al_volver", "pasos_hasta_alejarse",
                                 "pasos_hasta_comer", "comio", "despensa_antes", "pasos")}, "vida": vida}


def _mediana(xs: List[Any]) -> Any:
    ys = [x for x in xs if x is not None]
    return statistics.median(ys) if ys else None


def medir_azar() -> Dict[str, Any]:
    filas = {v: [azar_vida(v, s, n) for s in SEMILLAS for n in range(VIDAS_AZAR)] for v in VARIANTES}
    assert LIMITE is not None
    resumen: Dict[str, Any] = {"limite": LIMITE}
    for v, fs in filas.items():
        usan = [f for f in fs if f["usos"]]
        fallan = [f for f in usan if f["usos"] > 1 or f["comio"] != "despensa"]
        resumen[v] = {"vidas": len(fs), "usan_la_despensa": len(usan), "usos_mediana": _mediana([f["usos"] for f in usan]),
                      "usos_maximo": max((f["usos"] for f in usan), default=0), "fallan_el_primero": len(fallan),
                      "se_alejan": sum(f["pasos_hasta_alejarse"] is not None for f in fallan),
                      "hasta_alejarse_mediana": _mediana([f["pasos_hasta_alejarse"] for f in fallan]),
                      "comen_despensa": sum(f["comio"] == "despensa" for f in fs),
                      "comen_otra": sum(f["comio"] == "comida" for f in fs),
                      "despensa_antes": sum(f["despensa_antes"] is True for f in fs),
                      "otra_antes": sum(f["despensa_antes"] is False for f in fs)}
    resumen["mismo_primer_uso"] = sum(len({f["paso_primer_uso"] for f in trio}) == 1 for trio in zip(*filas.values(), strict=True))
    columnas = list(filas["BUENA"][0])              # una lista por vida, no un diccionario: el fichero ocupa la cuarta parte
    return {"resumen": resumen, "columnas": columnas, "filas": [[f[c] for c in columnas] for fs in filas.values() for f in fs]}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("orden", choices=("resolver", "azar"))
    parser.add_argument("--salida", type=pathlib.Path, required=True)
    args = parser.parse_args()
    if args.orden == "azar" and LIMITE is None:
        parser.error("falta el límite de pasos en mundo.LIMITE: primero, resolver")
    resultado = medir_resolver() if args.orden == "resolver" else medir_azar()
    print(json.dumps(resultado["resumen"], ensure_ascii=False, indent=1))
    args.salida.mkdir(parents=True, exist_ok=True)
    with open(args.salida / f"{args.orden}.json", "w", encoding="utf-8", newline="\n") as f:
        json.dump({"orden": args.orden, "semillas": [SEMILLAS[0], SEMILLAS[-1]], **resultado}, f, ensure_ascii=False,
                  separators=(",", ":"))
        f.write("\n")


if __name__ == "__main__":
    main()
