"""Regresión de MiniGrid (con peligro y panel) y laboratorio (fases 1-2) para conducta/huir-valor."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any, Dict, List

RAIZ = pathlib.Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.minigrid import MundoMiniGrid  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.s1 import comun as s1_comun  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402

from medir_huir import ContadorDefecto  # noqa: E402

ENTORNOS_PELIGRO = (
    "MiniGrid-Dynamic-Obstacles-8x8-v0",
    "MiniGrid-LavaGapS7-v0",
)
ENTORNOS_PANEL = (
    "MiniGrid-FourRooms-v0",
    "MiniGrid-KeyCorridorS3R2-v0",
    "MiniGrid-KeyCorridorS3R3-v0",
    "MiniGrid-BlockedUnlockPickup-v0",
    "MiniGrid-UnlockPickup-v0",
)


def _correr_entorno(
    entorno: str,
    semillas: List[int],
    episodios: int,
    desempatar: bool,
    plazo_logico: float = 40.0,
) -> Dict[str, Any]:
    previo = s1_comun.DESEMPATAR_SALIDA
    s1_comun.DESEMPATAR_SALIDA = desempatar
    try:
        exitos = 0
        cortados = 0
        huir_llamadas = 0
        huir_suboptimas = 0
        huellas: List[Dict[str, Any]] = []
        mundo = MundoMiniGrid(entorno=entorno)
        manual = mundo.manual()
        try:
            for sem in semillas:
                for ep in range(episodios):
                    s_ep = sem * 100000 + ep + 1
                    mundo.reiniciar(s_ep)
                    mem = Memoria(mundo.perfil.memoria)
                    if manual:
                        mem.aplicar_manual(manual)
                    org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(s_ep))
                    org.ops_por_ms = float(plazo_logico)
                    with ContadorDefecto() as cont:
                        lat = 0
                        while not mundo.terminado() and lat < 600:
                            org.latir()
                            lat += 1
                    punt = mundo.puntuacion()
                    ok = bool(punt.get("exito"))
                    exitos += int(ok)
                    cortados += int(org.contadores["guillotinas"])
                    huir_llamadas += cont.llamadas
                    huir_suboptimas += cont.suboptimas
                    huellas.append(
                        {
                            "semilla": s_ep,
                            "exito": ok,
                            "pasos": int(punt.get("pasos", 0)),
                            "causa": punt.get("causa_fin"),
                            "latidos": lat,
                        }
                    )
        finally:
            mundo.cerrar()
        total = len(semillas) * episodios
        return {
            "entorno": entorno,
            "modo": "rama" if desempatar else "main",
            "episodios": total,
            "exitos": exitos,
            "tasa_exito_pct": round(100.0 * exitos / max(1, total), 2),
            "cortados": cortados,
            "huir_llamadas": huir_llamadas,
            "huir_suboptimas": huir_suboptimas,
            "huellas": huellas,
        }
    finally:
        s1_comun.DESEMPATAR_SALIDA = previo


def main() -> None:
    ap = argparse.ArgumentParser(description="Regresión MiniGrid para conducta/huir-valor.")
    ap.add_argument("--episodios", type=int, default=30, help="Episodios por semilla (31 y 32).")
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args()

    semillas = [31, 32]
    resultados: Dict[str, Any] = {"semillas": semillas, "episodios_por_semilla": args.episodios, "entornos": {}}
    for ent in (*ENTORNOS_PELIGRO, *ENTORNOS_PANEL):
        rama = _correr_entorno(ent, semillas, args.episodios, desempatar=True)
        main_r = _correr_entorno(ent, semillas, args.episodios, desempatar=False)
        identico = rama["huellas"] == main_r["huellas"]
        resumen = {
            "rama_exito_pct": rama["tasa_exito_pct"],
            "main_exito_pct": main_r["tasa_exito_pct"],
            "diferencia_pp": round(rama["tasa_exito_pct"] - main_r["tasa_exito_pct"], 2),
            "identico": identico,
            "rama_cortados": rama["cortados"],
            "main_cortados": main_r["cortados"],
            "rama_huir_suboptimas": f"{rama['huir_suboptimas']}/{rama['huir_llamadas']}",
            "main_huir_suboptimas": f"{main_r['huir_suboptimas']}/{main_r['huir_llamadas']}",
        }
        resultados["entornos"][ent] = resumen
        print(f"[{ent}] {resumen}", flush=True)

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    args.salida.write_text(json.dumps(resultados, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Guardado en {args.salida}")


if __name__ == "__main__":
    main()
