"""Medición independiente de Pradera 1 con el protocolo del hito 2 (semilla 44, 40 linajes).

Compara en exactamente el mismo mundo y los mismos sorteos:
- ``v2`` completo (código de ``a6da3bb0``),
- ``actual_con`` (IdA actual con herencia),
- ``actual_sin`` (IdA actual sin herencia).

No gasta vueltas del arnés ni toca ``tmp/arnes/``, ``ida/`` ni ``herramientas/arnes/``.
"""

from __future__ import annotations

import argparse
import collections
import hashlib
import json
import os
import statistics
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.estadistica import ic95_emparejado, ic95_t
from herramientas.arnes.medicion import (
    CONTRATO_ARNES,
    LatidoCortadoError,
    _ejecutar_vida_real,
    crear_mundo,
    ejecutar_linaje,
    preparar_perfil,
)
from ida.nucleo.azar import Azar

SEMILLA = 44
N_LINAJES = 40
N_VIDAS = 50
DECIDEN = (31, 50)
INFORMA = ((1, 1), (11, 20), (31, 50))
PLAZO_LOGICO = 40.0
MARGEN_ABS = -100.0

CONDICIONES: Tuple[Tuple[str, str, Tuple[str, ...]], ...] = (
    ("v2", "v2", ()),
    ("actual_con", "actual", ()),
    ("actual_sin", "actual", ("herencia",)),
)


def _medir_linaje_pradera(
    idx: int,
    semilla: int,
    nucleo: str,
    ablaciones: Tuple[str, ...],
    con_herencia: bool,
    huellas_mundo: List[str],
) -> Dict[str, Any]:
    mundo = crear_mundo("pradera", contrato=CONTRATO_ARNES)
    mundo.perfil = preparar_perfil(mundo.perfil, nucleo=nucleo, ablaciones=ablaciones)
    tragos_vida: List[int] = []
    tope_vida: List[bool] = []
    causas_vida: List[str] = []

    def corredor(
        _tarea: str,
        semilla_vida: int,
        _idx: int,
        _g: int,
        _base: int,
        _nucleo: str,
        _abl: Tuple[str, ...],
        plazo: float,
        legado: Dict[str, Any],
        grabar_actos: bool,
    ) -> Tuple[Dict[str, Any], Dict[str, Any]]:
        res, nuevo_legado = _ejecutar_vida_real(
            mundo, Azar(semilla_vida), legado, con_herencia, plazo, grabar_actos=grabar_actos
        )
        lobos_centros = sorted(tuple(lb.centro) for lb in mundo.env.lobos)
        huellas_mundo.append(
            f"{idx}:{_g}:{semilla_vida}:{mundo._nacimiento}:{len(mundo.env.arbustos)}:{lobos_centros}"
        )
        diag = mundo.diagnostico()
        tragos_vida.append(int(diag.get("tragos_bebidos", 0)))
        llego_tope = bool(res.get("vivo")) and int(res.get("pasos", 0)) >= int(mundo.longitud)
        tope_vida.append(llego_tope)
        causa = "vivo" if bool(res.get("vivo")) else str(res.get("causa_muerte") or res.get("causa_fin") or "desconocida")
        causas_vida.append(causa)
        return res, nuevo_legado

    try:
        fila = ejecutar_linaje(
            "pradera",
            semilla,
            idx,
            N_VIDAS,
            DECIDEN,
            INFORMA,
            PLAZO_LOGICO,
            nucleo=nucleo,
            ablaciones=ablaciones,
            corredor_vida=corredor,
            metrica="pasos",
        )
    finally:
        mundo.cerrar()

    tramo_tragos = tragos_vida[DECIDEN[0] - 1 : DECIDEN[1]]
    tramo_tope = tope_vida[DECIDEN[0] - 1 : DECIDEN[1]]
    tramo_causas = causas_vida[DECIDEN[0] - 1 : DECIDEN[1]]
    fila["bebida_deciden"] = {
        "vidas_beben": sum(1 for t in tramo_tragos if t > 0),
        "n_deciden": len(tramo_tragos),
        "vidas_tope": sum(1 for x in tramo_tope if x),
        "causas": dict(collections.Counter(tramo_causas)),
    }
    return fila


def medir_condicion(
    clave: str,
    nucleo: str,
    ablaciones: Tuple[str, ...],
    *,
    semilla: int = SEMILLA,
    n_linajes: int = N_LINAJES,
) -> Dict[str, Any]:
    con_herencia = "herencia" not in ablaciones
    filas: List[Dict[str, Any]] = []
    huellas_mundo: List[str] = []
    t0 = time.perf_counter()

    for idx in range(1, n_linajes + 1):
        fila = _medir_linaje_pradera(idx, semilla, nucleo, ablaciones, con_herencia, huellas_mundo)
        if int(fila["latidos_cortados"]) > 0:
            raise LatidoCortadoError(
                f"Latidos cortados en pradera/{clave} linaje {idx}: {fila['latidos_cortados']}"
            )
        filas.append(fila)

    dt = time.perf_counter() - t0
    huella_sha = hashlib.sha256("\n".join(huellas_mundo).encode("utf-8")).hexdigest()

    valores = [float(f["media_deciden"]) for f in filas]
    media, li, ls = ic95_t(valores)
    mediana = float(statistics.median(valores))
    menor_400 = sum(1 for v in valores if v < 400.0)

    vidas_beben = sum(int(f["bebida_deciden"]["vidas_beben"]) for f in filas)
    vidas_dec = sum(int(f["bebida_deciden"]["n_deciden"]) for f in filas)
    vidas_tope = sum(int(f["bebida_deciden"]["vidas_tope"]) for f in filas)
    causas_tot: collections.Counter[str] = collections.Counter()
    for f in filas:
        causas_tot.update(f["bebida_deciden"]["causas"])

    return {
        "condicion": clave,
        "nucleo": nucleo,
        "ablaciones": list(ablaciones),
        "semilla": semilla,
        "n_linajes": n_linajes,
        "n_vidas": N_VIDAS,
        "deciden": list(DECIDEN),
        "valores": [round(v, 4) for v in valores],
        "media": round(media, 3),
        "mediana": round(mediana, 3),
        "ic95": [round(li, 3), round(ls, 3)],
        "linajes_menor_400": menor_400,
        "vidas_beben": vidas_beben,
        "vidas_deciden": vidas_dec,
        "fraccion_beben": round(vidas_beben / vidas_dec, 4) if vidas_dec else 0.0,
        "vidas_tope": vidas_tope,
        "fraccion_tope": round(vidas_tope / vidas_dec, 4) if vidas_dec else 0.0,
        "causas": dict(sorted(causas_tot.items())),
        "huella_mundo_sorteos_sha256": huella_sha,
        "n_vidas_verificadas": len(huellas_mundo),
        "latidos_cortados": 0,
        "t_segundos": round(dt, 2),
        "linajes_detalle": filas,
    }


def cargar_jsonl(ruta: Path) -> Dict[str, Dict[str, Any]]:
    regs: Dict[str, Dict[str, Any]] = {}
    if not ruta.exists():
        return regs
    with ruta.open("r", encoding="utf-8") as f:
        for linea in f:
            s = linea.strip()
            if not s:
                continue
            r = json.loads(s)
            regs[str(r["condicion"])] = r
    return regs


def escribir_jsonl(ruta: Path, reg: Dict[str, Any]) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    with ruta.open("a", encoding="utf-8") as f:
        f.write(json.dumps(reg, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


def imprimir_resumen(regs: Dict[str, Dict[str, Any]]) -> None:
    huellas = {c: r["huella_mundo_sorteos_sha256"] for c, r in regs.items()}
    iguales = len(set(huellas.values())) == 1
    print(f"Mismo mundo y sorteos (SHA-256 idéntico en {len(huellas)} condiciones): {iguales}")
    for c, h in huellas.items():
        print(f"  {c}: {h[:16]}... ({regs[c]['n_vidas_verificadas']} vidas)")

    for c in ("v2", "actual_con", "actual_sin"):
        if c not in regs:
            continue
        r = regs[c]
        print(
            f"  {c}: media={r['media']:.1f} IC95=[{r['ic95'][0]:.1f}; {r['ic95'][1]:.1f}] "
            f"mediana={r['mediana']:.1f} <400={r['linajes_menor_400']}/{r['n_linajes']} "
            f"beben={r['vidas_beben']}/{r['vidas_deciden']} ({100*r['fraccion_beben']:.1f}%) "
            f"tope={r['vidas_tope']}/{r['vidas_deciden']} ({100*r['fraccion_tope']:.1f}%) "
            f"causas={r['causas']} t={r['t_segundos']}s"
        )

    if all(c in regs for c in ("v2", "actual_con", "actual_sin")):
        mejor = "actual_sin" if regs["actual_sin"]["media"] > regs["actual_con"]["media"] else "actual_con"
        otra = "actual_con" if mejor == "actual_sin" else "actual_sin"
        d_m, li_m, ls_m = ic95_emparejado(regs["v2"]["valores"], regs[mejor]["valores"])
        d_o, li_o, ls_o = ic95_emparejado(regs["v2"]["valores"], regs[otra]["valores"])
        print(f"\nMejor actual: {mejor} ({regs[mejor]['media']:.1f} pasos)")
        print(f"v2 - {mejor}: {d_m:+.1f} [{li_m:+.1f}; {ls_m:+.1f}] -> criterio LI > -100: {'CUMPLE' if li_m > MARGEN_ABS else 'NO CUMPLE'}")
        print(f"v2 - {otra}: {d_o:+.1f} [{li_o:+.1f}; {ls_o:+.1f}]")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Pradera 1 protocolo hito 2 (semilla 44, 40 linajes).")
    raiz = Path(__file__).resolve().parent.parent
    parser.add_argument(
        "--salida",
        type=Path,
        default=raiz.parent / "tmp" / "pradera_h2_s44" / "resultados_s44.jsonl",
        help="JSONL reanudable de salida.",
    )
    parser.add_argument("--resumen", action="store_true", help="Imprime resumen del JSONL.")
    args = parser.parse_args(argv)

    regs = cargar_jsonl(args.salida)
    if args.resumen:
        imprimir_resumen(regs)
        return 0

    for clave, nucleo, abl in CONDICIONES:
        if clave in regs:
            print(f"[SALTAR] {clave}", flush=True)
            continue
        print(f"[EJECUTAR] pradera / {clave} (s={SEMILLA}, {N_LINAJES}×{N_VIDAS}, 1 proceso)", flush=True)
        res = medir_condicion(clave, nucleo, abl)
        escribir_jsonl(args.salida, res)
        regs[clave] = res
        print(
            f"  -> {clave}: media={res['media']:.1f} mediana={res['mediana']:.1f} "
            f"<400={res['linajes_menor_400']}/{N_LINAJES} beben={res['vidas_beben']}/{res['vidas_deciden']} "
            f"tope={res['vidas_tope']}/{res['vidas_deciden']} sha={res['huella_mundo_sorteos_sha256'][:12]} "
            f"t={res['t_segundos']}s",
            flush=True,
        )

    huellas = {r["huella_mundo_sorteos_sha256"] for r in regs.values()}
    if len(huellas) != 1:
        raise AssertionError(f"Las condiciones NO usaron exactamente el mismo mundo/sorteos: {huellas}")
    imprimir_resumen(regs)
    return 0


if __name__ == "__main__":
    sys.exit(main())
