"""Instrumento de medición para conducta/huir-valor (encargo 49).

Mide con plazo lógico 40 y contador de solo lectura ``huir_salida_suboptima``:
1. Ajedrez (60 partidas, semillas 31-32, 30/semilla, RivalLocal dificultad 2, apertura 4),
   con traza por jugada: jugada elegida, estrategia ganadora, opciones evaluadas, mejor del
   techo (argmax nutritivo - peligro), diferencia de material y contador del defecto.
2. Pradera (30 vidas, semillas 31-33, con manual, 3 lobos, reposición 60, máx 3000 pasos).
3. Snake simulado (semillas 1-3 de invariancia, reloj lógico).
"""

from __future__ import annotations

import argparse
import collections
import gzip
import json
import math
import pathlib
import statistics
import sys
from typing import Any, Dict, List, Optional, Tuple

RAIZ = pathlib.Path(__file__).resolve().parents[3]
if str(RAIZ) not in sys.path:
    sys.path.insert(0, str(RAIZ))

from ida.core.latido import Organismo  # noqa: E402
from ida.mundos.ajedrez import MundoAjedrez  # noqa: E402
from ida.mundos.pradera import MundoPradera  # noqa: E402
from ida.mundos.snake import MundoSnake  # noqa: E402
from ida.nucleo.arquitectura import Contexto  # noqa: E402
from ida.nucleo.azar import Azar  # noqa: E402
from ida.nucleo.linaje import Arquetipo  # noqa: E402
from ida.nucleo.memoria import Memoria  # noqa: E402
from ida.nucleo.pieza import Pieza  # noqa: E402
from ida.s1 import comun as s1_comun  # noqa: E402
from ida.s1.reaccionar.estrategias import defenderse as s1_defenderse  # noqa: E402
from ida.s1.reaccionar.estrategias import huir as s1_huir  # noqa: E402
from ida.s1.reaccionar.estrategias import quieto_o_huir as s1_quieto_o_huir  # noqa: E402
from ida.s1.reaccionar.estrategias import sobresalto as s1_sobresalto  # noqa: E402
from ida.s1.sentir.valoracion import Valoracion  # noqa: E402
from ida.sistemas import crear_sistemas  # noqa: E402
from ida.sistemas.piezas import lugares  # noqa: E402

_MODULOS_SALIDA = (s1_comun, s1_huir, s1_sobresalto, s1_defenderse, s1_quieto_o_huir)


class ContadorDefecto:
    """Envoltura de solo lectura sobre ``_salida`` en todos los módulos que la importan."""

    def __init__(self) -> None:
        self.llamadas = 0
        self.suboptimas = 0
        self._orig = s1_comun._salida

    def __enter__(self) -> "ContadorDefecto":
        def envuelto(ctx: Contexto, peligro: float) -> Optional[Pieza]:
            elegida = self._orig(ctx, peligro)
            if elegida is not None:
                self.llamadas += 1
                cands = lugares(ctx)
                orden = Valoracion.orden_lugares(ctx, cands)
                p_min = elegida.rasgo("peligro")
                empate = [c for c in cands if c.rasgo("peligro") == p_min]
                mejor_clave = max((orden[c.id], c.rasgo("novedad")) for c in empate)
                elegida_clave = (orden[elegida.id], elegida.rasgo("novedad"))
                if elegida_clave < mejor_clave:
                    self.suboptimas += 1
            return elegida

        for mod in _MODULOS_SALIDA:
            mod._salida = envuelto  # type: ignore[attr-defined]
        return self

    def __exit__(self, *_: Any) -> None:
        for mod in _MODULOS_SALIDA:
            mod._salida = self._orig  # type: ignore[attr-defined]


def _medir_partida_ajedrez(
    semilla: int,
    dificultad: int,
    apertura: int,
    desempatar: bool,
    plazo_logico: float = 40.0,
) -> Dict[str, Any]:
    previo = s1_comun.DESEMPATAR_SALIDA
    s1_comun.DESEMPATAR_SALIDA = desempatar
    try:
        mundo = MundoAjedrez(dificultad=dificultad, apertura=apertura, semilla=semilla)
        mundo.reiniciar(semilla)
        mem = Memoria(mundo.perfil.memoria)
        org = Organismo(mundo, crear_sistemas(), Arquetipo(), mem, Azar(semilla))
        org.ops_por_ms = float(plazo_logico)

        jugadas_traza: List[Dict[str, Any]] = []
        difiere_techo = 0
        difiere_por_huir = 0
        perdidas_grandes_no_techo = 0

        with ContadorDefecto() as cont:
            latidos = 0
            while not mundo.terminado() and mundo.jugadas < 150 and latidos < 450:
                mat_antes = mundo.puntuacion()["material"]
                dif_antes = float(mat_antes[0]) - float(mat_antes[1])
                sub_antes = cont.suboptimas
                onda = org.latir()
                latidos += 1
                mat_desp = mundo.puntuacion()["material"]
                dif_desp = float(mat_desp[0]) - float(mat_desp[1])

                acc = onda.reactiva.ef.get("Accion", {}).get("Accion")
                elegida = str(acc.carga.get("objetivo", "")) if acc is not None else ""
                estrategia = str((acc.carga.get("origen") or {}).get("estrategia", "")) if acc is not None else ""

                ext = onda.ev("Exterocepcion")
                opciones: List[Tuple[float, str, float, float]] = []
                for p in ext.values():
                    if p.rasgo("lugar") >= 0.5:
                        n_v = p.rasgo("nutritivo")
                        p_v = p.rasgo("peligro")
                        opciones.append((n_v - p_v, p.id, n_v, p_v))
                if opciones:
                    mejor_val = max(o[0] for o in opciones)
                    mejores_ids = {o[1] for o in opciones if abs(o[0] - mejor_val) <= 1e-9}
                    mejor_techo = next(o[1] for o in opciones if o[1] in mejores_ids)
                    val_eleg = next((o[0] for o in opciones if o[1] == elegida), None)
                    dif_t = elegida not in mejores_ids
                else:
                    mejor_val = 0.0
                    mejor_techo = ""
                    val_eleg = None
                    dif_t = False

                if dif_t:
                    difiere_techo += 1
                    if "huir" in estrategia or "sobresalto" in estrategia:
                        difiere_por_huir += 1
                    if dif_desp - dif_antes <= -2.5:
                        perdidas_grandes_no_techo += 1

                jugadas_traza.append(
                    {
                        "latido": latidos,
                        "elegida": elegida,
                        "estrategia": estrategia,
                        "mejor_techo": mejor_techo,
                        "val_elegida": round(val_eleg, 4) if val_eleg is not None else None,
                        "val_techo": round(mejor_val, 4),
                        "difiere_techo": dif_t,
                        "suboptima_huir": cont.suboptimas > sub_antes,
                        "delta_mat": round(dif_desp - dif_antes, 2),
                        "evaluados": list(onda.notas.get("evaluados") or [])[:4],  # type: ignore[call-overload]
                    }
                )

        punt = mundo.puntuacion()
        return {
            "semilla": semilla,
            "resultado": punt["resultado"],
            "jugadas": int(punt["jugadas"]),
            "material": list(punt["material"]),
            "cortados": int(org.contadores["guillotinas"]),
            "huir_llamadas": cont.llamadas,
            "huir_suboptimas": cont.suboptimas,
            "difiere_techo": difiere_techo,
            "difiere_por_huir": difiere_por_huir,
            "perdidas_grandes_no_techo": perdidas_grandes_no_techo,
            "traza": jugadas_traza,
        }
    finally:
        s1_comun.DESEMPATAR_SALIDA = previo


def medir_ajedrez(semillas: List[int], partidas: int, desempatar: bool) -> Dict[str, Any]:
    res_p: List[Dict[str, Any]] = []
    for sem in semillas:
        for k in range(partidas):
            res_p.append(_medir_partida_ajedrez(sem * 1000 + k, dificultad=2, apertura=4, desempatar=desempatar))
    resultados = collections.Counter(str(p["resultado"]) for p in res_p)
    tot = len(res_p)
    pts = resultados.get("VICTORIA", 0) + 0.5 * resultados.get("TABLAS", 0)
    derrotas = [p for p in res_p if p["resultado"] == "DERROTA"]
    return {
        "modo": "rama" if desempatar else "main",
        "semillas": semillas,
        "partidas": tot,
        "resultados": dict(resultados),
        "puntos_pct": round(100.0 * pts / tot, 2) if tot else 0.0,
        "cortados": sum(int(p["cortados"]) for p in res_p),
        "huir_llamadas": sum(int(p["huir_llamadas"]) for p in res_p),
        "huir_suboptimas": sum(int(p["huir_suboptimas"]) for p in res_p),
        "jugadas_totales": sum(int(p["jugadas"]) for p in res_p),
        "difiere_techo_total": sum(int(p["difiere_techo"]) for p in res_p),
        "difiere_por_huir_total": sum(int(p["difiere_por_huir"]) for p in res_p),
        "derrotas_con_perdida_grande_no_techo": sum(1 for p in derrotas if int(p["perdidas_grandes_no_techo"]) > 0),
        "derrotas_con_difiere_por_huir": sum(1 for p in derrotas if int(p["difiere_por_huir"]) > 0),
        "partidas_detalle": res_p,
    }


def medir_pradera(semillas: List[int], vidas_por_sem: int, desempatar: bool) -> Dict[str, Any]:
    previo = s1_comun.DESEMPATAR_SALIDA
    s1_comun.DESEMPATAR_SALIDA = desempatar
    try:
        vidas: List[Dict[str, Any]] = []
        with ContadorDefecto() as cont:
            for sem in semillas:
                for k in range(vidas_por_sem):
                    sv = sem * 1000 + k
                    m = MundoPradera(lobos=3, reposicion=60, longitud=3000, manual=True, hogar=False)
                    m.reiniciar(sv)
                    mem = Memoria(m.perfil.memoria)
                    mem.aplicar_manual(m.manual())
                    org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sv))
                    org.ops_por_ms = 40.0
                    while not m.terminado():
                        org.latir()
                    vidas.append(
                        {
                            "sem_vida": sv,
                            "pasos": int(m.t),
                            "causa_muerte": m.env.causa_muerte,
                            "cortados": int(org.contadores["guillotinas"]),
                        }
                    )
        causas = collections.Counter(str(v["causa_muerte"]) for v in vidas)
        pasos = [int(v["pasos"]) for v in vidas]
        return {
            "modo": "rama" if desempatar else "main",
            "vidas": len(vidas),
            "vida_media": round(statistics.mean(pasos), 1) if pasos else 0.0,
            "vida_mediana": statistics.median(pasos) if pasos else 0.0,
            "causas_muerte": dict(causas),
            "cortados": sum(int(v["cortados"]) for v in vidas),
            "huir_llamadas": cont.llamadas,
            "huir_suboptimas": cont.suboptimas,
        }
    finally:
        s1_comun.DESEMPATAR_SALIDA = previo


def medir_snake(semillas: List[int], desempatar: bool) -> Dict[str, Any]:
    previo = s1_comun.DESEMPATAR_SALIDA
    s1_comun.DESEMPATAR_SALIDA = desempatar
    try:
        partidas: List[Dict[str, Any]] = []
        with ContadorDefecto() as cont:
            for sem in semillas:
                m = MundoSnake(simulado=True)
                m.reiniciar(sem)
                mem = Memoria(m.perfil.memoria)
                org = Organismo(m, crear_sistemas(), Arquetipo(), mem, Azar(sem))
                org.ops_por_ms = 40.0
                lat = 0
                while not m.terminado() and lat < 500:
                    org.latir()
                    lat += 1
                partidas.append(
                    {
                        "semilla": sem,
                        "puntos": int(m.puntos),
                        "latidos": lat,
                        "cortados": int(org.contadores["guillotinas"]),
                    }
                )
        return {
            "modo": "rama" if desempatar else "main",
            "partidas": partidas,
            "puntos_medios": round(statistics.mean(int(p["puntos"]) for p in partidas), 2) if partidas else 0.0,
            "cortados": sum(int(p["cortados"]) for p in partidas),
            "huir_llamadas": cont.llamadas,
            "huir_suboptimas": cont.suboptimas,
        }
    finally:
        s1_comun.DESEMPATAR_SALIDA = previo


def _puntos_partida(resultado: str) -> float:
    if resultado == "VICTORIA":
        return 1.0
    if resultado == "TABLAS":
        return 0.5
    return 0.0


def _ic95_pareado_pp(rama_det: List[Dict[str, Any]], main_det: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Diferencia pareada en puntos porcentuales (rama - main) e IC 95 % por partida."""
    assert len(rama_det) == len(main_det)
    difs = [
        100.0 * (_puntos_partida(str(a["resultado"])) - _puntos_partida(str(b["resultado"])))
        for a, b in zip(rama_det, main_det, strict=True)
    ]
    n = len(difs)
    media = statistics.mean(difs) if n else 0.0
    sd = statistics.stdev(difs) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n else 0.0
    lo, hi = media - 1.959963984540054 * se, media + 1.959963984540054 * se
    return {
        "n_pareadas": n,
        "diff_pp": round(media, 2),
        "ic95_pp": [round(lo, 2), round(hi, 2)],
        "no_inferior_5pp": lo >= -5.0,
    }


def main(argv: List[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Medición de conducta/huir-valor (encargo 49).")
    ap.add_argument("--modo", choices=("ajedrez", "pradera", "snake"), required=True)
    ap.add_argument("--partidas", type=int, default=100, help="Partidas por semilla en ajedrez (defecto 100 = 200 total).")
    ap.add_argument("--salida", type=pathlib.Path, required=True)
    args = ap.parse_args(argv)

    res: Dict[str, Any]
    if args.modo == "ajedrez":
        rama_aj = medir_ajedrez([31, 32], args.partidas, desempatar=True)
        main_aj = medir_ajedrez([31, 32], args.partidas, desempatar=False)
        res = {
            "rama": rama_aj,
            "main": main_aj,
            "comparacion_pareada": _ic95_pareado_pp(rama_aj["partidas_detalle"], main_aj["partidas_detalle"]),
        }
    elif args.modo == "pradera":
        res = {
            "rama": medir_pradera([31, 32, 33], 10, desempatar=True),
            "main": medir_pradera([31, 32, 33], 10, desempatar=False),
        }
    else:
        res = {
            "rama": medir_snake([1, 2, 3, 31, 32], desempatar=True),
            "main": medir_snake([1, 2, 3, 31, 32], desempatar=False),
        }

    args.salida.parent.mkdir(parents=True, exist_ok=True)
    if args.salida.suffix == ".gz":
        with gzip.open(args.salida, "wt", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False)
    else:
        args.salida.write_text(json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    for k in ("rama", "main"):
        v = res[k]
        print(
            f"[{args.modo}:{k}] cortados={v['cortados']} huir_suboptimas={v['huir_suboptimas']}/{v['huir_llamadas']} "
            f"{ {kk: vv for kk, vv in v.items() if kk not in ('partidas_detalle', 'partidas')} }"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
