"""Piloto de calibración de main (371c77ec) en la pradera CON MANUAL (un solo proceso).

Plazo lógico 40, 0 latidos cortados, semillas 31-33, 10 vidas/semilla (máx. 3000 pasos).
"""

from __future__ import annotations

import argparse
import json
import statistics
import time
from collections import Counter
from typing import Any, Dict, List

from ida.core.latido import Organismo
from ida.mundos.pradera import MundoPradera
from ida.mundos.pradera.entorno import RIO, VADO
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.nucleo.mundo import Observacion
from ida.sistemas import crear_sistemas

EFI_ALEATORIO_MEDIA = 0.1317   # suelo del agente aleatorio (90 vidas, 31-33, lobos=3, rep=60)


def correr_config(lobos: int, reposicion: int, vidas_por_semilla: int = 10, longitud: int = 3000) -> Dict[str, Any]:
    t0 = time.perf_counter()
    filas: List[Dict[str, Any]] = []
    for s in (31, 32, 33):
        for v in range(vidas_por_semilla):
            sem_vida = s * 1000 + v
            mundo = MundoPradera(lobos=lobos, reposicion=reposicion, longitud=longitud, manual=True, hogar=False)
            mundo.reiniciar(sem_vida)

            vio_agua = False
            rio_cand = False
            acciones_tot: Counter[str] = Counter()

            obs_orig = mundo.observar

            def _obs_envuelta() -> Observacion:
                nonlocal vio_agua
                obs = obs_orig()
                casillas = (obs.cuerpo or {}).get("casillas") or {}
                if not vio_agua and any(t in (RIO, VADO) for t in casillas.values()):
                    vio_agua = True
                return obs

            step_orig = mundo.env.step

            def _step_envuelto(accion: str) -> Dict[str, Any]:
                if accion.startswith("move_"):
                    acciones_tot["moverse"] += 1
                elif accion == "do":
                    acciones_tot["interactuar"] += 1
                elif accion == "sleep":
                    acciones_tot["dormir"] += 1
                else:
                    acciones_tot["noop"] += 1
                return step_orig(accion)

            mundo.observar = _obs_envuelta  # type: ignore[method-assign]
            mundo.env.step = _step_envuelto  # type: ignore[method-assign]

            mem = Memoria()
            mem.aplicar_manual(mundo.manual())
            org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(sem_vida))
            org.ops_por_ms = 40.0
            while not mundo.terminado() and org.soma.esta_vivo:
                onda = org.latir()
                if not rio_cand:
                    for p in onda.acc("Accion").values():
                        c = p.carga
                        if str(c.get("clase") or "") == RIO or str(c.get("objetivo") or "").startswith(f"{RIO}_"):
                            rio_cand = True
                            break

            d = mundo.diagnostico()
            pd = max(1, d["pasos_despierta"])
            n_ll = len(d["llegadas_arbusto_con_bayas"])
            filas.append(
                {
                    "semilla": s,
                    "sem_vida": sem_vida,
                    "pasos": d["pasos"],
                    "pasos_despierta": d["pasos_despierta"],
                    "pasos_dormida": d["pasos_dormida"],
                    "bayas_comidas": d["bayas_comidas"],
                    "tragos_bebidos": d["tragos_bebidos"],
                    "efi": d["bayas_comidas"] * 100.0 / pd,
                    "gasto": d["gasto_alimentacion"] * 100.0 / pd,
                    "vueltas_n": d["vueltas_a_lo_recordado"],
                    "desc_n": d["descubrimientos"],
                    "vista_n": d["llegadas_a_la_vista"],
                    "llegadas_n": n_ll,
                    "vuelta_prop": (d["vueltas_a_lo_recordado"] / n_ll) if n_ll > 0 else None,
                    "vano": d["interacciones_arbusto_vacio"] * 100.0 / pd,
                    "tiempos": d["tiempos_siguiente_comida"],
                    "alim_media": d["suma_alimentacion_despierta"] / pd,
                    "causa": d["causa_muerte"] or "viva",
                    "guillotinas": int(org.contadores["guillotinas"]),
                    "vio_agua": vio_agua,
                    "rio_candidato": rio_cand,
                    "acciones": dict(acciones_tot),
                }
            )

    dt = time.perf_counter() - t0
    vidas = [f["pasos"] for f in filas]
    efis = [f["efi"] for f in filas]
    gastos = [f["gasto"] for f in filas]
    causas = Counter(f["causa"] for f in filas)
    muertes = [f for f in filas if f["causa"] != "viva"]
    n_muertes = len(muertes)
    pct_lobo_muertes = (causas["lobo"] / n_muertes * 100.0) if n_muertes > 0 else 0.0
    guill = sum(f["guillotinas"] for f in filas)
    acc_all: Counter[str] = Counter()
    for f in filas:
        acc_all.update(f["acciones"])
    n_acc = max(1, sum(acc_all.values()))

    vida_med = statistics.median(vidas)
    efi_media = statistics.mean(efis)
    gasto_media = statistics.mean(gastos)
    cumple_rep = (vida_med >= 600.0) and (efi_media > EFI_ALEATORIO_MEDIA) and (efi_media <= 0.90 * gasto_media)
    cumple_lobos = pct_lobo_muertes <= 25.0

    resumen = {
        "lobos": lobos,
        "reposicion": reposicion,
        "n_vidas": len(filas),
        "duracion_s": round(dt, 1),
        "guillotinas": guill,
        "vida_media": statistics.mean(vidas),
        "vida_mediana": vida_med,
        "vida_sd": statistics.stdev(vidas),
        "efi_media": efi_media,
        "efi_mediana": statistics.median(efis),
        "gasto_media": gasto_media,
        "gasto_90pct": 0.90 * gasto_media,
        "cumple_reposicion": cumple_rep,
        "pct_lobo_muertes": pct_lobo_muertes,
        "cumple_lobos": cumple_lobos,
        "causas": dict(causas),
        "vio_agua_n": sum(1 for f in filas if f["vio_agua"]),
        "rio_candidato_n": sum(1 for f in filas if f["rio_candidato"]),
        "bebio_n": sum(1 for f in filas if f["tragos_bebidos"] > 0),
        "comio_n": sum(1 for f in filas if f["bayas_comidas"] > 0),
        "pct_noop": acc_all["noop"] * 100.0 / n_acc,
        "pct_moverse": acc_all["moverse"] * 100.0 / n_acc,
        "pct_interactuar": acc_all["interactuar"] * 100.0 / n_acc,
        "pct_dormir": acc_all["dormir"] * 100.0 / n_acc,
        "llegadas_tot": sum(f["llegadas_n"] for f in filas),
        "vueltas_tot": sum(f["vueltas_n"] for f in filas),
        "desc_tot": sum(f["desc_n"] for f in filas),
        "vista_tot": sum(f["vista_n"] for f in filas),
        "vano_media": statistics.mean(f["vano"] for f in filas),
        "alim_media": statistics.mean(f["alim_media"] for f in filas),
    }
    print(
        f"lobos={lobos} rep={reposicion} ({dt:.1f}s, guill={guill}) | "
        f"vida med={vida_med:.1f} (media={resumen['vida_media']:.1f}) | "
        f"efi media={efi_media:.4f} (med={resumen['efi_mediana']:.4f}) | "
        f"gasto media={gasto_media:.4f} (90%={resumen['gasto_90pct']:.4f}) | "
        f"lobo={pct_lobo_muertes:.1f}% muertes | causas={resumen['causas']} | "
        f"rep_OK={cumple_rep} lobos_OK={cumple_lobos}"
    )
    print(
        f"  diag: vio_agua={resumen['vio_agua_n']}/30 cand_rio={resumen['rio_candidato_n']}/30 "
        f"bebio={resumen['bebio_n']}/30 comio={resumen['comio_n']}/30 "
        f"noop={resumen['pct_noop']:.1f}% mov={resumen['pct_moverse']:.1f}% "
        f"int={resumen['pct_interactuar']:.1f}% dorm={resumen['pct_dormir']:.1f}%"
    )
    return {"resumen": resumen, "vidas": filas}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--lobos", type=int, required=True)
    parser.add_argument("--reposicion", type=int, required=True)
    parser.add_argument("--salida", type=str, required=True)
    args = parser.parse_args()
    datos = correr_config(args.lobos, args.reposicion)
    with open(args.salida, "w", encoding="utf-8") as f:
        json.dump(datos, f, indent=2, ensure_ascii=False)


if __name__ == "__main__":
    main()
