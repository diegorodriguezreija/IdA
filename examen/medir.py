"""Medición determinista y reanudable de tareas MiniHack por linaje y vida.

Uso típico (en WSL):
    python -m examen.medir \\
        --tareas MiniHack-KeyRoom-S5-v0 MiniHack-Room-Monster-15x15-v0 \\
        --semillas 46 47 \\
        --vidas 100 \\
        --salida /tmp/ensayo_examen \\
        --procesos 2
"""

from __future__ import annotations

import argparse
import dataclasses
import random
import sys
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Tuple

from examen.comun import (
    CONDICIONES_SIN_MANUAL,
    CONTRATO_DEFECTO,
    EQUILIBRADO,
    LATIDOS_POR_PASO,
    PLAZO_LOGICO_DEFECTO,
    POR_CLAVE,
    RAIZ_REPO,
    SELLO_ESPERADO_DEFECTO,
    TODAS_CONDICIONES,
    ConfigCondicion,
    asegurar_raiz_en_path,
    escribir_json_atomico,
    leer_json,
    parsear_semillas,
    ruta_checkpoint,
    ruta_linaje,
    ruta_manifiesto,
    sello_codigo,
    versiones_entorno,
)

asegurar_raiz_en_path(RAIZ_REPO)


def _preparar_perfil(perfil: Any, cfg: ConfigCondicion) -> Any:
    return dataclasses.replace(perfil, nucleo=cfg.nucleo, nucleo_sin=cfg.nucleo_sin)


def _ejecutar_vida_ida(
    mundo: Any,
    cfg: ConfigCondicion,
    azar_vida: Any,
    legado: Dict[str, Any],
    plazo_logico: float,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    from ida.core.latido import Organismo
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    mundo.reiniciar(azar_vida.semilla)
    memoria = Memoria(mundo.perfil.memoria)
    if cfg.manual:
        memoria.aplicar_manual(mundo.manual())
    if cfg.con_herencia and legado:
        memoria.heredar(legado, mundo.perfil.mecanismos.tasa_herencia)

    arquetipo = Arquetipo(
        linaje=mundo.nombre.capitalize(),
        apertura=EQUILIBRADO["apertura"],
        responsabilidad=EQUILIBRADO["responsabilidad"],
        neuroticismo=EQUILIBRADO["neuroticismo"],
        extraversion=EQUILIBRADO["extraversion"],
        umbral_miedo=EQUILIBRADO["umbral_miedo"],
    )
    org = Organismo(
        mundo,
        crear_sistemas(mundo.perfil),
        arquetipo,
        memoria,
        azar_vida,
        con_experiencia=cfg.con_experiencia,
    )
    org.ops_por_ms = float(plazo_logico)

    diag_inicio = mundo.diagnostico()
    max_pasos = int(diag_inicio.get("max_pasos") or 3000)
    tope_latidos = LATIDOS_POR_PASO * max_pasos
    vividos = int(org.vivir(tope_latidos))
    diag = mundo.diagnostico()

    termino = bool(mundo.terminado())
    causa = str(diag.get("causa_fin") or "atasco") if termino else "atasco"
    exito = bool(diag.get("exito")) and termino
    muerte = causa == "muerte"

    fila: Dict[str, Any] = {
        "aplicar": int(diag.get("aplicar", 0)),
        "ataques": int(diag.get("ataques", 0)),
        "causa_fin": causa,
        "coger": int(diag.get("coger", 0)),
        "dano": round(float(diag.get("dano", 0.0)), 4),
        "exito": exito,
        "latidos": vividos,
        "latidos_cortados": int(org.contadores["guillotinas"]),
        "max_pasos": max_pasos,
        "muerte": muerte,
        "pasos": int(diag.get("pasos", 0)),
        "recompensa": round(float(diag.get("recompensa", 0.0)), 4),
        "semilla_vida": int(azar_vida.semilla),
    }
    nuevo_legado = memoria.legado(org.ciclo) if cfg.con_herencia else {}
    return fila, nuevo_legado


def _ejecutar_vida_nativa(mundo: Any, azar_vida: Any) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    mundo.reiniciar(azar_vida.semilla)
    diag_inicio = mundo.diagnostico()
    max_pasos = int(diag_inicio.get("max_pasos") or 3000)
    rng = random.Random(int(azar_vida.semilla))
    n_acciones = int(mundo.acciones_nativas())
    while not mundo.terminado():
        mundo.paso_nativo(rng.randrange(n_acciones))
    diag = mundo.diagnostico()
    causa = str(diag.get("causa_fin") or "atasco")
    fila: Dict[str, Any] = {
        "aplicar": int(diag.get("aplicar", 0)),
        "ataques": int(diag.get("ataques", 0)),
        "causa_fin": causa,
        "coger": int(diag.get("coger", 0)),
        "dano": round(float(diag.get("dano", 0.0)), 4),
        "exito": bool(diag.get("exito")),
        "latidos": 0,
        "latidos_cortados": 0,
        "max_pasos": max_pasos,
        "muerte": causa == "muerte",
        "pasos": int(diag.get("pasos", 0)),
        "recompensa": round(float(diag.get("recompensa", 0.0)), 4),
        "semilla_vida": int(azar_vida.semilla),
    }
    return fila, {}


def ejecutar_linaje(
    tarea: str,
    condicion: str,
    semilla: int,
    n_vidas: int,
    plazo_logico: float,
    contrato: int,
    dir_salida: Path,
    *,
    checkpoint_cada: int = 20,
    detener_en_vida: Optional[int] = None,
) -> Dict[str, Any]:
    """Ejecuta (o reanuda desde checkpoint) un linaje completo y guarda su JSON determinista."""
    from ida.mundos.minihack import MundoMiniHack
    from ida.nucleo.azar import Azar

    cfg = POR_CLAVE[condicion]
    destino = ruta_linaje(dir_salida, tarea, condicion, semilla)
    ckpt = ruta_checkpoint(dir_salida, tarea, condicion, semilla)

    if destino.exists() and detener_en_vida is None:
        datos_ex = leer_json(destino)
        if datos_ex.get("completo") and int(datos_ex.get("n_vidas", -1)) == n_vidas:
            return {
                "tarea": tarea,
                "condicion": condicion,
                "semilla": semilla,
                "saltado": True,
                "latidos_cortados": int(datos_ex.get("latidos_cortados", 0)),
                "duracion_s": 0.0,
            }

    vidas_hechas: List[Dict[str, Any]] = []
    legado: Dict[str, Any] = {}
    inicio_g = 1
    if ckpt.exists():
        est = leer_json(ckpt)
        if (
            est.get("tarea") == tarea
            and est.get("condicion") == condicion
            and int(est.get("semilla", -1)) == semilla
            and int(est.get("n_vidas", -1)) == n_vidas
            and float(est.get("plazo_logico", -1.0)) == float(plazo_logico)
            and int(est.get("contrato", -1)) == int(contrato)
        ):
            vidas_hechas = list(est.get("vidas", []))
            legado = dict(est.get("legado", {})) if cfg.con_herencia else {}
            inicio_g = len(vidas_hechas) + 1

    t0 = time.perf_counter()
    azar_base = Azar(semilla)
    mundo = MundoMiniHack(entorno=tarea, manual=cfg.manual, contrato=contrato)
    try:
        if cfg.tipo == "ida":
            mundo.perfil = _preparar_perfil(mundo.perfil, cfg)

        limite = min(n_vidas, detener_en_vida) if detener_en_vida is not None else n_vidas
        for g in range(inicio_g, limite + 1):
            azar_vida = azar_base.derivar(g)
            if cfg.tipo == "nativo":
                fila, nuevo_legado = _ejecutar_vida_nativa(mundo, azar_vida)
            else:
                fila, nuevo_legado = _ejecutar_vida_ida(mundo, cfg, azar_vida, legado, plazo_logico)
            fila["vida"] = g
            vidas_hechas.append(fila)
            legado = nuevo_legado if cfg.con_herencia else {}

            if (checkpoint_cada > 0 and g % checkpoint_cada == 0 and g < n_vidas) or (
                detener_en_vida is not None and g == limite and g < n_vidas
            ):
                escribir_json_atomico(
                    ckpt,
                    {
                        "condicion": condicion,
                        "contrato": int(contrato),
                        "legado": legado if cfg.con_herencia else {},
                        "n_vidas": int(n_vidas),
                        "plazo_logico": float(plazo_logico),
                        "semilla": int(semilla),
                        "tarea": tarea,
                        "vidas": vidas_hechas,
                    },
                )
    finally:
        mundo.cerrar()

    dt = time.perf_counter() - t0
    if len(vidas_hechas) < n_vidas:
        return {
            "tarea": tarea,
            "condicion": condicion,
            "semilla": semilla,
            "saltado": False,
            "parcial": True,
            "vidas_hechas": len(vidas_hechas),
            "latidos_cortados": sum(int(v["latidos_cortados"]) for v in vidas_hechas),
            "duracion_s": round(dt, 3),
        }

    latidos_totales = sum(int(v["latidos"]) for v in vidas_hechas)
    latidos_cortados = sum(int(v["latidos_cortados"]) for v in vidas_hechas)
    registro = {
        "completo": True,
        "condicion": condicion,
        "contrato": int(contrato),
        "latidos_cortados": latidos_cortados,
        "latidos_totales": latidos_totales,
        "n_vidas": int(n_vidas),
        "plazo_logico": float(plazo_logico),
        "semilla": int(semilla),
        "tarea": tarea,
        "vidas": vidas_hechas,
    }
    escribir_json_atomico(destino, registro)
    if ckpt.exists():
        ckpt.unlink()

    return {
        "tarea": tarea,
        "condicion": condicion,
        "semilla": semilla,
        "saltado": False,
        "parcial": False,
        "latidos_cortados": latidos_cortados,
        "duracion_s": round(dt, 3),
    }


def _worker(args: Tuple[Any, ...]) -> Dict[str, Any]:
    tarea, condicion, semilla, n_vidas, plazo_logico, contrato, dir_salida_s, checkpoint_cada, detener = args
    return ejecutar_linaje(
        tarea,
        condicion,
        semilla,
        n_vidas,
        plazo_logico,
        contrato,
        Path(dir_salida_s),
        checkpoint_cada=checkpoint_cada,
        detener_en_vida=detener,
    )


def medir_lote(
    *,
    tareas: Sequence[str],
    condiciones: Sequence[str],
    semillas: Sequence[int],
    n_vidas: int,
    plazo_logico: float,
    contrato: int,
    dir_salida: Path,
    procesos: int = 1,
    sello_esperado: Optional[str] = SELLO_ESPERADO_DEFECTO,
    checkpoint_cada: int = 20,
    detener_en_vida: Optional[int] = None,
    quiet: bool = False,
) -> Dict[str, Any]:
    """Ejecuta (o reanuda) todas las combinaciones (tarea, condicion, semilla)."""
    if procesos < 1 or procesos > 3:
        raise ValueError(f"--procesos debe estar entre 1 y 3 (recibido: {procesos})")
    for c in condiciones:
        if c not in POR_CLAVE:
            raise ValueError(f"Condición desconocida: {c!r}")

    sello_ini = sello_codigo(RAIZ_REPO)
    if sello_esperado and not sello_ini.startswith(sello_esperado):
        raise RuntimeError(
            f"El sello del código ({sello_ini[:12]}) no coincide con el esperado ({sello_esperado})."
        )
    vers_ini = versiones_entorno()

    dir_salida.mkdir(parents=True, exist_ok=True)
    manif_ruta = ruta_manifiesto(dir_salida)
    duracion_previa = 0.0
    if manif_ruta.exists():
        prev = leer_json(manif_ruta)
        duracion_previa = float(prev.get("duracion_s", 0.0))

    manifiesto: Dict[str, Any] = {
        "condiciones": list(condiciones),
        "contrato": int(contrato),
        "duracion_s": round(duracion_previa, 3),
        "estado": "en_curso",
        "n_vidas": int(n_vidas),
        "plazo_logico": float(plazo_logico),
        "procesos": int(procesos),
        "procesos_abortados": 0,
        "sello_fin": None,
        "sello_inicio": sello_ini,
        "sello_inicio_corto": sello_ini[:12],
        "semillas": list(semillas),
        "tareas": list(tareas),
        "versiones": vers_ini,
        "versiones_fin": None,
    }
    escribir_json_atomico(manif_ruta, manifiesto)

    trabajos = [
        (t, c, s, n_vidas, plazo_logico, contrato, str(dir_salida), checkpoint_cada, detener_en_vida)
        for t in tareas
        for c in condiciones
        for s in semillas
    ]

    t0 = time.perf_counter()
    resultados: List[Dict[str, Any]] = []
    abortados = 0
    total = len(trabajos)

    if procesos == 1:
        for idx, tr in enumerate(trabajos, 1):
            try:
                r = _worker(tr)
                resultados.append(r)
                if not quiet:
                    estado_txt = "saltado" if r.get("saltado") else ("parcial" if r.get("parcial") else f"{r['duracion_s']}s")
                    print(
                        f"[{idx:3d}/{total}] {r['tarea']} | {r['condicion']:21s} | s={r['semilla']} | "
                        f"cortados={r['latidos_cortados']} | {estado_txt}",
                        flush=True,
                    )
            except Exception as exc:
                abortados += 1
                print(f"[ERROR] {tr[0]} {tr[1]} s={tr[2]}: {exc}", file=sys.stderr, flush=True)
    else:
        with ProcessPoolExecutor(max_workers=procesos) as pool:
            futuros = {pool.submit(_worker, tr): tr for tr in trabajos}
            for idx, fut in enumerate(as_completed(futuros), 1):
                tr = futuros[fut]
                try:
                    r = fut.result()
                    resultados.append(r)
                    if not quiet:
                        estado_txt = "saltado" if r.get("saltado") else ("parcial" if r.get("parcial") else f"{r['duracion_s']}s")
                        print(
                            f"[{idx:3d}/{total}] {r['tarea']} | {r['condicion']:21s} | s={r['semilla']} | "
                            f"cortados={r['latidos_cortados']} | {estado_txt}",
                            flush=True,
                        )
                except Exception as exc:
                    abortados += 1
                    print(f"[ERROR] {tr[0]} {tr[1]} s={tr[2]}: {exc}", file=sys.stderr, flush=True)

    dt = time.perf_counter() - t0
    sello_fin = sello_codigo(RAIZ_REPO)
    vers_fin = versiones_entorno()
    parcial = any(r.get("parcial") for r in resultados)

    manifiesto["duracion_s"] = round(duracion_previa + dt, 3)
    manifiesto["procesos_abortados"] = abortados
    manifiesto["sello_fin"] = sello_fin
    manifiesto["sello_fin_corto"] = sello_fin[:12]
    manifiesto["versiones_fin"] = vers_fin
    manifiesto["estado"] = "completo" if (abortados == 0 and not parcial) else ("parcial" if parcial else "abortado")
    escribir_json_atomico(manif_ruta, manifiesto)

    return {
        "manifiesto": manifiesto,
        "duracion_tramo_s": round(dt, 3),
        "linajes_procesados": len(resultados),
        "abortados": abortados,
    }


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--tareas", nargs="+", required=True, help="Nombres completos de entornos MiniHack.")
    parser.add_argument(
        "--condiciones",
        nargs="+",
        default=None,
        choices=TODAS_CONDICIONES,
        help="Condiciones a medir (por defecto: todas; con --omitir-manual, las 7 sin manual).",
    )
    parser.add_argument(
        "--omitir-manual",
        action="store_true",
        help="Omite la condición ida_con_manual (cuando el núcleo v2 no usa el manual).",
    )
    parser.add_argument("--semillas", nargs="+", required=True, help="Semillas o rangos inclusivos (p. ej. 46 47).")
    parser.add_argument("--vidas", type=int, default=100, help="Vidas por linaje (por defecto: 100).")
    parser.add_argument("--plazo-logico", type=float, default=PLAZO_LOGICO_DEFECTO, help="Plazo lógico (por defecto: 40).")
    parser.add_argument("--contrato", type=int, choices=(1, 2), default=CONTRATO_DEFECTO)
    parser.add_argument("--procesos", type=int, default=1, help="Procesos en paralelo (1..3).")
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta de salida (fuera del repositorio).")
    parser.add_argument("--sello-esperado", default=SELLO_ESPERADO_DEFECTO, help="Prefijo SHA-256 esperado del código.")
    parser.add_argument("--checkpoint-cada", type=int, default=20, help="Guardar punto de reanudación cada N vidas.")
    parser.add_argument("--detener-en-vida", type=int, default=None, help="Solo pruebas: detener cada linaje en la vida N.")
    parser.add_argument("--quiet", action="store_true")
    args = parser.parse_args(argv)

    if args.condiciones is not None:
        condiciones = list(args.condiciones)
    elif args.omitir_manual:
        condiciones = list(CONDICIONES_SIN_MANUAL)
    else:
        condiciones = list(TODAS_CONDICIONES)

    semillas = parsear_semillas(args.semillas)
    res = medir_lote(
        tareas=args.tareas,
        condiciones=condiciones,
        semillas=semillas,
        n_vidas=args.vidas,
        plazo_logico=args.plazo_logico,
        contrato=args.contrato,
        dir_salida=args.salida,
        procesos=args.procesos,
        sello_esperado=args.sello_esperado or None,
        checkpoint_cada=args.checkpoint_cada,
        detener_en_vida=args.detener_en_vida,
        quiet=args.quiet,
    )
    m = res["manifiesto"]
    print(
        f"FIN estado={m['estado']} sello={m['sello_inicio_corto']}->{m['sello_fin_corto']} "
        f"abortados={m['procesos_abortados']} duracion_tramo={res['duracion_tramo_s']}s "
        f"duracion_total={m['duracion_s']}s"
    )
    return 0 if m["estado"] == "completo" else 1


if __name__ == "__main__":
    raise SystemExit(main())
