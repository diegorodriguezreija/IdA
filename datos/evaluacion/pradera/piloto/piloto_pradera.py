"""Script auxiliar para el piloto de main en la pradera (Parte D, Encargo 34)."""

from __future__ import annotations

import argparse
import concurrent.futures
import json
import statistics
import time
from collections import Counter
from typing import Any, Dict, List, Tuple

from ida.core.latido import Organismo
from ida.mundos.pradera import MundoPradera
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas


def correr_semilla(args: Tuple[int, int, int, int, int, float]) -> List[Dict[str, Any]]:
    semilla, n_vidas, lobos, reposicion, longitud, plazo_logico = args
    resultados: List[Dict[str, Any]] = []
    for v in range(n_vidas):
        sem_vida = semilla * 1000 + v
        mundo = MundoPradera(lobos=lobos, reposicion=reposicion, longitud=longitud, hogar=False)
        mundo.reiniciar(sem_vida)
        mem = Memoria()
        org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
        org.ops_por_ms = plazo_logico
        while not mundo.terminado() and org.soma.esta_vivo:
            org.latir()
        d = mundo.diagnostico()
        pd = max(1, d["pasos_despierta"])
        n_ll = len(d["llegadas_arbusto_con_bayas"])
        resultados.append(
            {
                "semilla": semilla,
                "vida_idx": v,
                "sem_vida": sem_vida,
                "pasos": d["pasos"],
                "pasos_despierta": d["pasos_despierta"],
                "pasos_dormida": d["pasos_dormida"],
                "bayas_comidas": d["bayas_comidas"],
                "tragos_bebidos": d["tragos_bebidos"],
                "mordiscos_recibidos": d["mordiscos_recibidos"],
                "efi": d["bayas_comidas"] * 100.0 / pd,
                "gasto": d["gasto_alimentacion"] * 100.0 / pd,
                "gasto_alimentacion": d["gasto_alimentacion"],
                "vueltas_n": d["vueltas_a_lo_recordado"],
                "desc_n": d["descubrimientos"],
                "vista_n": d["llegadas_a_la_vista"],
                "llegadas_n": n_ll,
                "vuelta_prop": (d["vueltas_a_lo_recordado"] / n_ll) if n_ll > 0 else None,
                "vano": d["interacciones_arbusto_vacio"] * 100.0 / pd,
                "vacios_n": d["interacciones_arbusto_vacio"],
                "tiempos": d["tiempos_siguiente_comida"],
                "alim_media": d["suma_alimentacion_despierta"] / pd,
                "causa": d["causa_muerte"] or "viva",
                "guillotinas": int(org.contadores["guillotinas"]),
                "latidos": int(org.ciclo),
            }
        )
    return resultados


def resumir(filas: List[Dict[str, Any]], etiqueta: str) -> Dict[str, Any]:
    n = len(filas)
    causas = Counter(f["causa"] for f in filas)
    muertes = [f for f in filas if f["causa"] != "viva"]
    n_muertes = len(muertes)
    pct_lobo_muertes = (causas["lobo"] / n_muertes * 100.0) if n_muertes > 0 else 0.0
    pct_lobo_vidas = causas["lobo"] / n * 100.0

    vidas = [f["pasos"] for f in filas]
    efis = [f["efi"] for f in filas]
    gastos = [f["gasto"] for f in filas]
    vanos = [f["vano"] for f in filas]
    alims = [f["alim_media"] for f in filas]
    vueltas_v = [f["vuelta_prop"] for f in filas if f["vuelta_prop"] is not None]
    tiempos = [t for f in filas for t in f["tiempos"]]
    guill = sum(f["guillotinas"] for f in filas)

    v_tot = sum(f["vueltas_n"] for f in filas)
    d_tot = sum(f["desc_n"] for f in filas)
    vi_tot = sum(f["vista_n"] for f in filas)
    ll_tot = sum(f["llegadas_n"] for f in filas)

    res = {
        "etiqueta": etiqueta,
        "n_vidas": n,
        "guillotinas": guill,
        "vida_media": statistics.mean(vidas),
        "vida_mediana": statistics.median(vidas),
        "vida_sd": statistics.stdev(vidas) if n > 1 else 0.0,
        "efi_media": statistics.mean(efis),
        "efi_mediana": statistics.median(efis),
        "efi_sd": statistics.stdev(efis) if n > 1 else 0.0,
        "gasto_media": statistics.mean(gastos),
        "gasto_mediana": statistics.median(gastos),
        "gasto_90pct": 0.90 * statistics.mean(gastos),
        "vueltas_tot": v_tot,
        "desc_tot": d_tot,
        "vista_tot": vi_tot,
        "llegadas_tot": ll_tot,
        "vuelta_prop_global": (v_tot / ll_tot) if ll_tot > 0 else 0.0,
        "vuelta_prop_media": statistics.mean(vueltas_v) if vueltas_v else 0.0,
        "vuelta_prop_mediana": statistics.median(vueltas_v) if vueltas_v else 0.0,
        "vuelta_prop_sd": statistics.stdev(vueltas_v) if len(vueltas_v) > 1 else 0.0,
        "vuelta_n_vidas": len(vueltas_v),
        "vano_media": statistics.mean(vanos),
        "vano_mediana": statistics.median(vanos),
        "vano_sd": statistics.stdev(vanos) if n > 1 else 0.0,
        "tiempos_n": len(tiempos),
        "tiempos_media": statistics.mean(tiempos) if tiempos else 0.0,
        "tiempos_mediana": statistics.median(tiempos) if tiempos else 0.0,
        "tiempos_sd": statistics.stdev(tiempos) if len(tiempos) > 1 else 0.0,
        "alim_media": statistics.mean(alims),
        "alim_mediana": statistics.median(alims),
        "alim_sd": statistics.stdev(alims) if n > 1 else 0.0,
        "causas": dict(causas),
        "n_muertes": n_muertes,
        "pct_lobo_sobre_muertes": pct_lobo_muertes,
        "pct_lobo_sobre_vidas": pct_lobo_vidas,
    }
    print(f"=== {etiqueta} (n={n}, guillotinas={guill}) ===")
    print(f"  vida:      media={res['vida_media']:.1f}  mediana={res['vida_mediana']:.1f}  sd={res['vida_sd']:.1f}")
    print(f"  efi:       media={res['efi_media']:.4f}  mediana={res['efi_mediana']:.4f}  sd={res['efi_sd']:.4f}")
    print(f"  gasto:     media={res['gasto_media']:.4f}  90%={res['gasto_90pct']:.4f}  mediana={res['gasto_mediana']:.4f}")
    print(
        f"  llegadas:  tot={ll_tot} (vueltas={v_tot}, desc={d_tot}, vista={vi_tot})  "
        f"prop_glob={res['vuelta_prop_global']:.4f}  "
        f"por_vida(n={len(vueltas_v)}): media={res['vuelta_prop_media']:.4f} med={res['vuelta_prop_mediana']:.4f} sd={res['vuelta_prop_sd']:.4f}"
    )
    print(f"  vano:      media={res['vano_media']:.4f}  mediana={res['vano_mediana']:.4f}  sd={res['vano_sd']:.4f}")
    print(
        f"  tiempos:   n={res['tiempos_n']}  media={res['tiempos_media']:.1f}  "
        f"mediana={res['tiempos_mediana']:.1f}  sd={res['tiempos_sd']:.1f}"
    )
    print(f"  alim_desp: media={res['alim_media']:.2f}  mediana={res['alim_mediana']:.2f}  sd={res['alim_sd']:.2f}")
    print(
        f"  causas:    {res['causas']}  (lobo: {res['pct_lobo_sobre_muertes']:.1f}% de muertes, "
        f"{res['pct_lobo_sobre_vidas']:.1f}% de vidas)"
    )
    return res


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lobos", type=int, default=3)
    parser.add_argument("--reposicion", type=int, default=60)
    parser.add_argument("--vidas", type=int, default=10)
    parser.add_argument("--longitud", type=int, default=3000)
    parser.add_argument("--plazo-logico", type=float, default=40.0)
    parser.add_argument("--semillas", type=int, nargs="+", default=[31, 32, 33])
    parser.add_argument("--salida", type=str, default="")
    args = parser.parse_args()

    t0 = time.perf_counter()
    tareas = [(s, args.vidas, args.lobos, args.reposicion, args.longitud, args.plazo_logico) for s in args.semillas]
    todas: List[Dict[str, Any]] = []
    with concurrent.futures.ProcessPoolExecutor(max_workers=min(3, len(tareas))) as ex:
        for res_s in ex.map(correr_semilla, tareas):
            todas.extend(res_s)
    dt = time.perf_counter() - t0
    etiqueta = f"lobos={args.lobos} reposicion={args.reposicion} vidas={args.vidas}/semilla ({dt:.1f}s)"
    resumen = resumir(todas, etiqueta)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            json.dump({"config": vars(args), "resumen": resumen, "vidas": todas}, f, indent=2)


if __name__ == "__main__":
    main()
