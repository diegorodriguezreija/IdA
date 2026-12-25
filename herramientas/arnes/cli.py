"""Interfaz de línea de órdenes y puntos de entrada de ``python -m herramientas.arnes``."""

from __future__ import annotations

import argparse
import copy
import json
import shutil
import sys
import time
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Sequence, Tuple

from herramientas.arnes.comprobar import ejecutar_comprobar
from herramientas.arnes.config import (
    RAIZ_POR_DEFECTO,
    ErrorConfiguracion,
    ablaciones_de_hito,
    cargar_paradas,
    dir_estado_defecto,
    dir_tmp_defecto,
    hitos_anteriores,
    normalizar_hito,
    ruta_protegidos_defecto,
    ruta_retenidas_sha_defecto,
    tareas_anteriores,
    tareas_de_hito,
    umbrales_de_hito,
    validar_procesos,
    validar_semillas,
    ventanas_desde_config,
)
from herramientas.arnes.estadistica import evaluar_veredicto, ic95_emparejado
from herramientas.arnes.estado import (
    anotar_bitacora,
    cargar_estado,
    escribir_estado_md,
    estado_de_hito,
    formatear_resumen_ejecucion,
    guardar_estado,
    guardar_estado_de_hito,
    intentar_promover_hito_pendiente,
    ruta_bitacora,
)
from herramientas.arnes.integridad import (
    ErrorTurnoMaquina,
    TurnoMaquina,
    generar_protegidos,
    leer_manifiesto_sha256,
    verificar_protegidos,
    verificar_sello,
)
from herramientas.arnes.medicion import (
    CorredorVida,
    LatidoCortadoError,
    NucleoNoDisponibleError,
    medir_pradera1,
    medir_tarea,
    trazas_peor_tarea,
)

ABLACIONES_ACEPTAR_HITO1 = ("valores", "s1", "s2", "s3")


def cmd_probar(
    hito_raw: str,
    *,
    raiz: Path = RAIZ_POR_DEFECTO,
    ruta_paradas: Optional[Path] = None,
    dir_tmp: Optional[Path] = None,
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
    n_linajes: int = 4,
    n_vidas: int = 60,
    usar_turno: bool = True,
    salida: Any = None,
) -> int:
    out = salida or sys.stdout
    config = cargar_paradas(ruta_paradas)
    hito = normalizar_hito(hito_raw)
    validar_procesos(procesos)
    comun = config["comun"]
    semillas = validar_semillas([int(comun["orientacion"])], "probar", config)
    plazo = float(comun["plazo_logico"])
    cortados_max = int(comun["cortados_max"])
    deciden = (max(1, n_vidas - 19), n_vidas)
    informa = [(1, 1), (16, 25), (41, 50)]
    tareas = tareas_de_hito(config, hito)

    def _correr() -> Tuple[int, float]:
        total_vidas_loc = 0
        total_s_loc = 0.0
        print(f"=== PROBAR {hito} (semilla {semillas[0]}, {n_linajes} linajes x {n_vidas} vidas, nucleo={nucleo}) ===", file=out)
        for tarea in tareas:
            res = medir_tarea(
                tarea,
                semillas,
                n_linajes,
                n_vidas,
                deciden,
                informa,
                plazo,
                cortados_max=cortados_max,
                procesos=procesos,
                nucleo=nucleo,
                corredor_vida=corredor_vida,
            )
            total_vidas_loc += int(res["vidas_total"])
            total_s_loc += float(res["t_segundos"])
            print(
                f"  {tarea}: {res['media']:.1f}% [{res['ic95'][0]:.1f}; {res['ic95'][1]:.1f}] "
                f"({res['vidas_por_segundo']:.2f} vidas/s, {res['t_segundos']:.1f}s, cortados={res['latidos_cortados']})",
                file=out,
            )
        return total_vidas_loc, total_s_loc

    if usar_turno:
        with TurnoMaquina(dir_tmp or dir_tmp_defecto(raiz), etiqueta=f"arnes-probar-{hito}"):
            total_vidas, total_s = _correr()
    else:
        total_vidas, total_s = _correr()

    vps = total_vidas / total_s if total_s > 0 else 0.0
    vidas_ejecutar = len(tareas) * len(comun["grupos"]) * int(comun["linajes"]) * int(comun["vidas"])
    est_s = vidas_ejecutar / vps if vps > 0 else 0.0
    print(
        f"Ritmo medio: {vps:.2f} vidas/s ({total_vidas} vidas en {total_s:.1f}s). "
        f"Estimación `ejecutar {hito}` ({vidas_ejecutar} vidas): {est_s / 60.0:.1f} min ({est_s / 3600.0:.2f} h).",
        file=out,
    )
    return 0


def cmd_comprobar(
    *,
    raiz: Path = RAIZ_POR_DEFECTO,
    dir_estado: Optional[Path] = None,
    dir_tmp: Optional[Path] = None,
    completo: bool = False,
    corredor_cmd: Optional[Callable[[List[str], Path], Tuple[int, str]]] = None,
    corredor_determinismo: Optional[Callable[[], Tuple[bool, str]]] = None,
    salida: Any = None,
) -> int:
    out = salida or sys.stdout
    est_dir = dir_estado or dir_estado_defecto(raiz)
    tmp_dir = dir_tmp or dir_tmp_defecto(raiz)
    res = ejecutar_comprobar(
        raiz,
        est_dir,
        tmp_dir,
        completo=completo,
        corredor_cmd=corredor_cmd,
        corredor_determinismo=corredor_determinismo,
    )
    for nombre, info in res["checks"].items():
        print(f"  {nombre}: {'OK' if info['ok'] else 'FALLA'}", file=out)
    for aviso in res["avisos"]:
        print(aviso, file=out)
    modo = "completo" if res["completo"] else "básico"
    print(f"SELLO ({modo}): {'OK' if res['ok'] else 'FALLA'} ({res['sha256'][:12]})", file=out)
    return 0 if res["ok"] else 2


def cmd_estado(
    *,
    raiz: Path = RAIZ_POR_DEFECTO,
    dir_estado: Optional[Path] = None,
    salida: Any = None,
) -> int:
    out = salida or sys.stdout
    est_dir = dir_estado or dir_estado_defecto(raiz)
    promovido = intentar_promover_hito_pendiente(raiz, est_dir)
    texto = escribir_estado_md(est_dir)
    if promovido:
        print("HITO PENDIENTE promovido a HITO con el sello completo.", file=out)
    print(texto, file=out, end="")
    return 0


def cmd_ejecutar(
    hito_raw: str,
    *,
    tipo: str,
    hipotesis: str,
    espera: str,
    raiz: Path = RAIZ_POR_DEFECTO,
    ruta_paradas: Optional[Path] = None,
    ruta_protegidos: Optional[Path] = None,
    dir_estado: Optional[Path] = None,
    dir_tmp: Optional[Path] = None,
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
    usar_turno: bool = False,
    cronometrar_pradera: bool = True,
    salida: Any = None,
) -> int:
    """Ejecuta una vuelta de medición y emite veredicto. Nunca lee ``IDA_RETENIDAS``."""
    out = salida or sys.stdout
    config = cargar_paradas(ruta_paradas)
    hito = normalizar_hito(hito_raw)
    validar_procesos(procesos)
    est_dir = dir_estado or dir_estado_defecto(raiz)
    prot_path = ruta_protegidos or ruta_protegidos_defecto(raiz)
    comun = config["comun"]

    # 1. Protegidos
    ok_prot, errs_prot = verificar_protegidos(raiz, prot_path)
    if not ok_prot:
        print("PARA: ficheros protegidos modificados o ausentes:", file=out)
        for e in errs_prot:
            print(f"  - {e}", file=out)
        return 2

    # 2. Sello
    ok_sello, msg_sello, sello = verificar_sello(raiz, est_dir, exigir_completo=False)
    if not ok_sello or sello is None:
        print(f"PARA: {msg_sello}", file=out)
        return 2

    # Comprobar requisito de hito anterior confirmado y estado propio de este hito
    estado = cargar_estado(est_dir)
    anteriores = hitos_anteriores(hito)
    if anteriores:
        prev_hito = anteriores[-1]
        if prev_hito not in estado.get("hitos_confirmados", []):
            print(f"PARA: no se puede ejecutar {hito} porque {prev_hito} aún no está CONFIRMADO.", file=out)
            return 2

    est_hito = estado_de_hito(estado, hito)
    vueltas_max = int(comun["vueltas_max"])
    sin_mejora_max = int(comun["sin_mejora_max"])
    if int(est_hito["vueltas_gastadas"]) >= vueltas_max:
        print(f"PARA: ya se gastaron {est_hito['vueltas_gastadas']}/{vueltas_max} vueltas en {hito}.", file=out)
        return 2
    if int(est_hito["reviertes_seguidos"]) >= sin_mejora_max:
        print(f"PARA: ya hubo {est_hito['reviertes_seguidos']} REVIERTE seguidos en {hito}.", file=out)
        return 2

    # Referencia confirmada de tareas de hitos anteriores (para detectar regresiones incluso en la 1.ª medida)
    referencia_previas: Dict[str, Dict[str, List[float]]] = {}
    for ant in anteriores:
        eh_ant = estado_de_hito(estado, ant)
        conf_ant = eh_ant.get("confirmado") or eh_ant.get("mejor")
        if isinstance(conf_ant, dict) and isinstance(conf_ant.get("por_tarea"), dict):
            for t_ant, vals_ant in conf_ant["por_tarea"].items():
                referencia_previas[t_ant] = vals_ant

    grupos = validar_semillas([int(g) for g in comun["grupos"]], "ejecutar", config)
    semilla_orientacion = validar_semillas([int(comun["orientacion"])], "trazas", config)[0]
    n_linajes = int(comun["linajes"])
    n_vidas = int(comun["vidas"])
    deciden = (int(comun["deciden"][0]), int(comun["deciden"][1]))
    informa = ventanas_desde_config(comun["informa"])
    plazo = float(comun["plazo_logico"])
    cortados_max = int(comun["cortados_max"])

    t_previas = tareas_anteriores(config, hito)
    t_hito = tareas_de_hito(config, hito)
    todas_tareas = t_previas + t_hito

    def _medir_todo() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any], Optional[Dict[str, Any]], bool]:
        res_tareas: Dict[str, Dict[str, Any]] = {}
        for tarea in todas_tareas:
            res_tareas[tarea] = medir_tarea(
                tarea,
                grupos,
                n_linajes,
                n_vidas,
                deciden,
                informa,
                plazo,
                cortados_max=cortados_max,
                procesos=procesos,
                nucleo=nucleo,
                corredor_vida=corredor_vida,
            )

        umbrales = umbrales_de_hito(config, hito)
        umbrales_base_ok = all(float(res_tareas[t]["media"]) >= u for t, u in umbrales.items())

        res_ablaciones: Dict[str, Any] = {}
        ablaciones_ok = True
        if umbrales_base_ok:
            for nombre_abl, tarea_abl, diff_req in ablaciones_de_hito(config, hito):
                res_sin = medir_tarea(
                    tarea_abl,
                    grupos,
                    n_linajes,
                    n_vidas,
                    deciden,
                    informa,
                    plazo,
                    cortados_max=cortados_max,
                    procesos=procesos,
                    nucleo=nucleo,
                    ablaciones=(nombre_abl,),
                    corredor_vida=corredor_vida,
                )
                comp_m = float(res_tareas[tarea_abl]["media"])
                sin_m = float(res_sin["media"])
                diff = comp_m - sin_m
                cumple_abl = diff >= diff_req
                if not cumple_abl:
                    ablaciones_ok = False
                res_ablaciones[f"sin_{nombre_abl}"] = {
                    "ablacion": nombre_abl,
                    "tarea": tarea_abl,
                    "completo": comp_m,
                    "sin": sin_m,
                    "diferencia": round(diff, 3),
                    "requerido": diff_req,
                    "cumple": cumple_abl,
                    "por_grupo": res_sin["por_grupo"],
                    "medias_grupo": res_sin["medias_grupo"],
                    "ic95": res_sin["ic95"],
                }

        res_pradera: Optional[Dict[str, Any]] = None
        pradera_ok = True
        if hito == "hito2" and "pradera1" in config.get("hito2", {}):
            cfg_p = config["hito2"]["pradera1"]
            grupos_p = validar_semillas([int(g) for g in cfg_p["grupos"]], "ejecutar", config)
            res_pradera = medir_pradera1(
                cfg_p,
                grupos_p,
                procesos=procesos,
                nucleo_nuevo=nucleo,
                corredor_vida=corredor_vida,
                cronometrar=cronometrar_pradera,
            )
            pradera_ok = bool(res_pradera["cumple"])

        return res_tareas, res_ablaciones, res_pradera, (umbrales_base_ok and ablaciones_ok and pradera_ok)

    def _medir_y_trazar() -> Tuple[Dict[str, Dict[str, Any]], Dict[str, Any], Optional[Dict[str, Any]], bool, Dict[str, Any]]:
        res_t, res_a, res_p, umb_ok = _medir_todo()
        peor = min(t_hito, key=lambda t: float(res_t[t]["media"]))
        fallos = trazas_peor_tarea(
            peor,
            semilla_orientacion,
            plazo,
            nucleo=nucleo,
            corredor_vida=corredor_vida,
        )
        return res_t, res_a, res_p, umb_ok, {"tarea": peor, "fallos": fallos}

    if usar_turno:
        with TurnoMaquina(dir_tmp or dir_tmp_defecto(raiz), etiqueta=f"arnes-{hito}"):
            res_tareas, res_ablaciones, res_pradera, umbrales_cumplidos, trazas_info = _medir_y_trazar()
    else:
        res_tareas, res_ablaciones, res_pradera, umbrales_cumplidos, trazas_info = _medir_y_trazar()

    vuelta_actual = int(est_hito["vueltas_gastadas"]) + 1
    actual_por_tarea = {t: res_tareas[t]["por_grupo"] for t in todas_tareas}
    mejor_prev = est_hito.get("mejor")
    mejor_por_tarea = mejor_prev["por_tarea"] if isinstance(mejor_prev, dict) else None

    ev = evaluar_veredicto(
        tipo=tipo,
        tareas_hito=t_hito,
        tareas_previas=t_previas,
        grupos=grupos,
        actual=actual_por_tarea,
        mejor=mejor_por_tarea,
        umbrales_cumplidos=umbrales_cumplidos,
        sello_completo=bool(sello.get("completo")),
        vueltas_gastadas=vuelta_actual,
        vueltas_max=vueltas_max,
        reviertes_seguidos=int(est_hito["reviertes_seguidos"]),
        sin_mejora_max=sin_mejora_max,
        referencia_previas=referencia_previas or None,
    )
    veredicto = str(ev["veredicto"])

    # Actualizar estado del hito sin borrar los de otros hitos
    est_hito["vueltas_gastadas"] = vuelta_actual
    est_hito["reviertes_seguidos"] = int(ev["reviertes_seguidos"])
    est_hito["ultimo_veredicto"] = veredicto
    if ev["actualiza_mejor"]:
        est_hito["mejor_anterior"] = est_hito.get("mejor")
        mejor_nuevo: Dict[str, Any] = {
            "vuelta": vuelta_actual,
            "sha256": sello.get("sha256"),
            "medias": {t: res_tareas[t]["media"] for t in todas_tareas},
            "por_tarea": actual_por_tarea,
        }
        if res_ablaciones:
            mejor_nuevo["ablaciones"] = res_ablaciones
        est_hito["mejor"] = mejor_nuevo
    if veredicto == "HITO PENDIENTE":
        est_hito["hito_pendiente"] = {"hito": hito, "vuelta": vuelta_actual, "sha256": sello.get("sha256")}
    else:
        est_hito["hito_pendiente"] = None

    guardar_estado_de_hito(estado, hito, est_hito)
    guardar_estado(est_dir, estado)
    escribir_estado_md(est_dir, estado)
    registro_bitacora: Dict[str, Any] = {
        "evento": "ejecutar",
        "hito": hito,
        "vuelta": vuelta_actual,
        "tipo": tipo,
        "hipotesis": hipotesis,
        "espera": espera,
        "veredicto": veredicto,
        "sha256": sello.get("sha256"),
        "medias": {t: res_tareas[t]["media"] for t in todas_tareas},
        "detalle": ev["detalle"],
    }
    if res_ablaciones:
        registro_bitacora["ablaciones"] = res_ablaciones
    if res_pradera is not None:
        registro_bitacora["pradera"] = res_pradera
    anotar_bitacora(est_dir, registro_bitacora)

    resumen = formatear_resumen_ejecucion(
        hito=hito,
        vuelta=vuelta_actual,
        tipo=tipo,
        hipotesis=hipotesis,
        espera=espera,
        veredicto=veredicto,
        motivo=str(ev["detalle"].get("motivo", "")),
        grupos=grupos,
        resultados_tareas=res_tareas,
        detalle_veredicto=ev["detalle"],
        trazas_peor=trazas_info,
        ablaciones=res_ablaciones or None,
        pradera=res_pradera,
    )
    print(resumen, file=out)
    return int(ev["codigo_salida"])


def cmd_aceptar(
    hito_raw: str,
    *,
    raiz: Path = RAIZ_POR_DEFECTO,
    ruta_paradas: Optional[Path] = None,
    ruta_protegidos: Optional[Path] = None,
    ruta_retenidas_sha: Optional[Path] = None,
    dir_estado: Optional[Path] = None,
    dir_tmp: Optional[Path] = None,
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
    usar_turno: bool = True,
    cronometrar_pradera: bool = True,
    salida: Any = None,
) -> int:
    """Confirmación privada (solo Neon): semillas 34 y 35, ablaciones, pradera y retenidas."""
    from herramientas.arnes.retenidas import ErrorRetenidas, cargar_retenidas, evaluar_retenidas

    out = salida or sys.stdout
    config = cargar_paradas(ruta_paradas)
    hito = normalizar_hito(hito_raw)
    validar_procesos(procesos)
    est_dir = dir_estado or dir_estado_defecto(raiz)
    prot_path = ruta_protegidos or ruta_protegidos_defecto(raiz)
    sha_ret = ruta_retenidas_sha or ruta_retenidas_sha_defecto(raiz)
    comun = config["comun"]

    # 0. Precondiciones antes de medir ni gastar nada:
    #    (a) protegidos intactos, (b) sello completo actual, (c) último veredicto HITO de este hito con el mismo SHA-256
    ok_prot, errs_prot = verificar_protegidos(raiz, prot_path)
    if not ok_prot:
        print("PARA: ficheros protegidos modificados o ausentes:", file=out)
        for e in errs_prot:
            print(f"  - {e}", file=out)
        return 2

    ok_sello, msg_sello, sello = verificar_sello(raiz, est_dir, exigir_completo=True)
    if not ok_sello or sello is None:
        print(f"PARA: {msg_sello}", file=out)
        return 2

    estado = cargar_estado(est_dir)
    est_hito = estado_de_hito(estado, hito)
    mejor_hito = est_hito.get("mejor")
    if est_hito.get("ultimo_veredicto") != "HITO" or not isinstance(mejor_hito, dict):
        print(f"PARA: {hito} no tiene último veredicto HITO (actual: {est_hito.get('ultimo_veredicto')!r}).", file=out)
        return 2
    if mejor_hito.get("sha256") != sello.get("sha256"):
        print(f"PARA: el SHA-256 del HITO de {hito} no coincide con el código actual.", file=out)
        return 2

    # Exige IDA_RETENIDAS y hash válido antes de medir nada
    try:
        ruta_privada, _ = cargar_retenidas(sha_ret)
    except ErrorRetenidas as exc:
        print(f"PARA: {exc}", file=out)
        return 2

    dir_privado = ruta_privada.parent
    grupos_ref = validar_semillas([int(g) for g in comun["refutacion"]], "aceptar", config)
    n_linajes = int(comun["linajes"])
    n_linajes_diag = int(comun.get("linajes_diagnostico", n_linajes))
    n_vidas = int(comun["vidas"])
    deciden = (int(comun["deciden"][0]), int(comun["deciden"][1]))
    informa = ventanas_desde_config(comun["informa"])
    plazo = float(comun["plazo_logico"])
    cortados_max = int(comun["cortados_max"])
    t_hito = tareas_de_hito(config, hito)

    def _correr_aceptar() -> Tuple[Dict[str, Dict[str, Any]], bool, Dict[str, Any], bool, Dict[str, Any], Optional[Dict[str, Any]], bool, bool, str]:
        # 1. Repetir hito con semillas de refutación (34 y 35)
        res_ref_loc: Dict[str, Dict[str, Any]] = {}
        for t in t_hito:
            res_ref_loc[t] = medir_tarea(
                t,
                grupos_ref,
                n_linajes,
                n_vidas,
                deciden,
                informa,
                plazo,
                cortados_max=cortados_max,
                procesos=procesos,
                nucleo=nucleo,
                corredor_vida=corredor_vida,
            )

        umbrales = umbrales_de_hito(config, hito)
        umbrales_ok_loc = all(float(res_ref_loc[t]["media"]) >= (u - 5.0) for t, u in umbrales.items())

        # 2. Diferencias exigidas sobre ablaciones (con margen de 5 puntos)
        ablaciones_ref_loc: Dict[str, Any] = {}
        ablaciones_ok_loc = True
        for nombre_abl, tarea_abl, diff_req in ablaciones_de_hito(config, hito):
            res_sin = medir_tarea(
                tarea_abl,
                grupos_ref,
                n_linajes,
                n_vidas,
                deciden,
                informa,
                plazo,
                cortados_max=cortados_max,
                procesos=procesos,
                nucleo=nucleo,
                ablaciones=(nombre_abl,),
                corredor_vida=corredor_vida,
            )
            diff = float(res_ref_loc[tarea_abl]["media"]) - float(res_sin["media"])
            cumple = diff >= (diff_req - 5.0)
            if not cumple:
                ablaciones_ok_loc = False
            ablaciones_ref_loc[nombre_abl] = {
                "tarea": tarea_abl,
                "diff": round(diff, 3),
                "requerido": diff_req,
                "cumple": cumple,
            }

        # 3. En aceptar hito1: ablaciones diagnósticas valores, s1, s2, s3 (con linajes_diagnostico)
        ablaciones_hito1_loc: Dict[str, Any] = {}
        if hito == "hito1":
            for nombre_abl in ABLACIONES_ACEPTAR_HITO1:
                empeora_alguna = False
                por_t: Dict[str, Any] = {}
                for t in t_hito:
                    res_sin = medir_tarea(
                        t,
                        grupos_ref,
                        n_linajes_diag,
                        n_vidas,
                        deciden,
                        informa,
                        plazo,
                        cortados_max=cortados_max,
                        procesos=procesos,
                        nucleo=nucleo,
                        ablaciones=(nombre_abl,),
                        corredor_vida=corredor_vida,
                    )
                    vals_comp = [v for g in grupos_ref for v in res_ref_loc[t]["por_grupo"][str(g)][:n_linajes_diag]]
                    vals_sin = [v for g in grupos_ref for v in res_sin["por_grupo"][str(g)]]
                    md, li, ls = ic95_emparejado(vals_sin, vals_comp)
                    if ls < 0.0:
                        empeora_alguna = True
                    por_t[t] = {"diff_sin_menos_comp": round(md, 3), "ic95": [round(li, 3), round(ls, 3)]}
                ablaciones_hito1_loc[nombre_abl] = {
                    "aportacion": "detectada" if empeora_alguna else "no se detecta aportación",
                    "tareas": por_t,
                }

        # 4. Pradera 1 en hitos 2 y 3 con semillas de refutación
        pradera_ref_loc: Optional[Dict[str, Any]] = None
        pradera_ok_loc = True
        if hito in ("hito2", "hito3") and "pradera1" in config.get("hito2", {}):
            cfg_p = config["hito2"]["pradera1"]
            grupos_p_ref = validar_semillas([int(g) for g in cfg_p["refutacion"]], "aceptar", config)
            pradera_ref_loc = medir_pradera1(
                cfg_p,
                grupos_p_ref,
                procesos=procesos,
                nucleo_nuevo=nucleo,
                corredor_vida=corredor_vida,
                cronometrar=cronometrar_pradera,
            )
            pradera_ok_loc = bool(pradera_ref_loc["cumple"])

        # 5. Retenidas (con linajes_diagnostico)
        ret_pasa_loc, linea_ret_loc, _ = evaluar_retenidas(
            hito=hito,
            ruta_sha256=sha_ret,
            grupos=grupos_ref,
            n_linajes=n_linajes_diag,
            n_vidas=n_vidas,
            deciden=deciden,
            informa=informa,
            plazo_logico=plazo,
            cortados_max=cortados_max,
            procesos=procesos,
            nucleo=nucleo,
            corredor_vida=corredor_vida,
        )
        return (
            res_ref_loc,
            umbrales_ok_loc,
            ablaciones_ref_loc,
            ablaciones_ok_loc,
            ablaciones_hito1_loc,
            pradera_ref_loc,
            pradera_ok_loc,
            ret_pasa_loc,
            linea_ret_loc,
        )

    if usar_turno:
        with TurnoMaquina(dir_tmp or dir_tmp_defecto(raiz), etiqueta=f"arnes-aceptar-{hito}"):
            (
                res_ref,
                umbrales_ok,
                ablaciones_ref,
                ablaciones_ok,
                ablaciones_hito1,
                pradera_ref,
                pradera_ok,
                ret_pasa,
                linea_retenidas,
            ) = _correr_aceptar()
    else:
        (
            res_ref,
            umbrales_ok,
            ablaciones_ref,
            ablaciones_ok,
            ablaciones_hito1,
            pradera_ref,
            pradera_ok,
            ret_pasa,
            linea_retenidas,
        ) = _correr_aceptar()

    confirmado = umbrales_ok and ablaciones_ok and pradera_ok and ret_pasa

    # Guardar cifras de 34 y 35 SOLO en el directorio privado (fuera del repositorio)
    informe_privado = {
        "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
        "hito": hito,
        "confirmado": confirmado,
        "umbrales_ok": umbrales_ok,
        "ablaciones_ok": ablaciones_ok,
        "pradera_ok": pradera_ok,
        "retenidas_pasa": ret_pasa,
        "refutacion": {t: {"media": res_ref[t]["media"], "ic95": res_ref[t]["ic95"]} for t in t_hito},
        "ablaciones": ablaciones_ref,
        "ablaciones_hito1": ablaciones_hito1,
        "pradera": pradera_ref,
    }
    ruta_priv_ref = dir_privado / f"refutacion_{hito}_{time.strftime('%Y%m%d_%H%M%S')}.json"
    ruta_priv_ref.write_text(json.dumps(informe_privado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    # Actualizar estado público SIN cifras de 34/35 ni nombres de retenidas
    if confirmado:
        if hito not in estado["hitos_confirmados"]:
            estado["hitos_confirmados"].append(hito)
        est_hito["ultimo_veredicto"] = "CONFIRMADO"
        est_hito["confirmado"] = copy.deepcopy(mejor_hito)
        codigo = 0
    else:
        est_hito["reviertes_seguidos"] = int(est_hito.get("reviertes_seguidos", 0)) + 1
        est_hito["mejor"] = est_hito.get("mejor_anterior")
        est_hito["hito_pendiente"] = None
        sin_mejora_max = int(comun["sin_mejora_max"])
        if est_hito["reviertes_seguidos"] >= sin_mejora_max:
            est_hito["ultimo_veredicto"] = "PARA"
            codigo = 2
        else:
            est_hito["ultimo_veredicto"] = "REVIERTE"
            codigo = 1

    guardar_estado_de_hito(estado, hito, est_hito)
    guardar_estado(est_dir, estado)
    escribir_estado_md(est_dir, estado)
    anotar_bitacora(
        est_dir,
        {
            "evento": "aceptar",
            "hito": hito,
            "resultado": "CONFIRMADO" if confirmado else "NO CONFIRMADO",
            "retenidas": linea_retenidas,
        },
    )

    if confirmado:
        bit_src = ruta_bitacora(est_dir)
        bit_dst = raiz / "docs" / "arnes" / "bitacora.jsonl"
        if bit_src.exists() and bit_src.resolve() != bit_dst.resolve():
            bit_dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(bit_src, bit_dst)

    # Al constructor solo le llega CONFIRMADO/NO CONFIRMADO y la línea de retenidas
    print("CONFIRMADO" if confirmado else "NO CONFIRMADO", file=out)
    print(linea_retenidas, file=out)
    return codigo


def cmd_proteger(
    *,
    raiz: Path = RAIZ_POR_DEFECTO,
    ruta_protegidos: Optional[Path] = None,
    salida: Any = None,
) -> int:
    """Recalcula ``docs/arnes/protegidos.sha256`` (solo Neon; no para el constructor)."""
    out = salida or sys.stdout
    destino = ruta_protegidos or ruta_protegidos_defecto(raiz)
    anteriores: Dict[str, str] = leer_manifiesto_sha256(destino) if destino.exists() else {}
    nuevos = generar_protegidos(raiz, destino)

    anadidos = sorted(set(nuevos) - set(anteriores))
    eliminados = sorted(set(anteriores) - set(nuevos))
    modificados = sorted(k for k in (set(nuevos) & set(anteriores)) if nuevos[k] != anteriores[k])

    print(
        f"PROTEGIDOS RECALCULADOS: {len(nuevos)} ficheros en {destino} "
        f"(+{len(anadidos)} añadidos, ~{len(modificados)} modificados, -{len(eliminados)} eliminados)",
        file=out,
    )
    for k in anadidos:
        print(f"  + {k}", file=out)
    for k in modificados:
        print(f"  ~ {k}", file=out)
    for k in eliminados:
        print(f"  - {k}", file=out)
    return 0


def construir_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="python -m herramientas.arnes", description="Arnés de medición y decisión de IdA.")
    sub = p.add_subparsers(dest="orden", required=True)

    p_probar = sub.add_parser("probar", help="Medida corta de orientación (semilla 33, 4 linajes x 60 vidas).")
    p_probar.add_argument("hito", help="hito1 | hito2 | hito3")
    p_probar.add_argument("--procesos", type=int, default=1)
    p_probar.add_argument("--nucleo", choices=("v2", "actual"), default="v2")
    p_probar.add_argument("--dir-tmp", type=Path, default=None)

    p_comp = sub.add_parser("comprobar", help="Comprueba tests, ruff, mypy (y equivalencia con --completo) y guarda sello.")
    p_comp.add_argument("--completo", action="store_true")
    p_comp.add_argument("--dir-estado", type=Path, default=None)
    p_comp.add_argument("--dir-tmp", type=Path, default=None)

    p_ejec = sub.add_parser("ejecutar", help="Comprueba protegidos y sello, mide y emite veredicto (gasta 1 vuelta).")
    p_ejec.add_argument("hito", help="hito1 | hito2 | hito3")
    p_ejec.add_argument("--tipo", choices=("mejora", "pieza"), required=True)
    p_ejec.add_argument("--hipotesis", required=True)
    p_ejec.add_argument("--espera", required=True)
    p_ejec.add_argument("--procesos", type=int, default=1)
    p_ejec.add_argument("--nucleo", choices=("v2", "actual"), default="v2")
    p_ejec.add_argument("--dir-estado", type=Path, default=None)
    p_ejec.add_argument("--dir-tmp", type=Path, default=None)

    p_est = sub.add_parser("estado", help="Escribe y muestra ESTADO.md (y promueve HITO PENDIENTE si procede).")
    p_est.add_argument("--dir-estado", type=Path, default=None)

    p_acep = sub.add_parser("aceptar", help="Confirmación privada con semillas 34/35, ablaciones y retenidas (solo Neon).")
    p_acep.add_argument("hito", help="hito1 | hito2 | hito3")
    p_acep.add_argument("--procesos", type=int, default=1)
    p_acep.add_argument("--nucleo", choices=("v2", "actual"), default="v2")
    p_acep.add_argument("--dir-estado", type=Path, default=None)
    p_acep.add_argument("--dir-tmp", type=Path, default=None)

    p_prot = sub.add_parser("proteger", help="Recalcula docs/arnes/protegidos.sha256 (solo Neon; no para el constructor).")
    p_prot.add_argument("--salida", type=Path, default=None)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    try:
        if args.orden == "probar":
            return cmd_probar(args.hito, dir_tmp=args.dir_tmp, procesos=args.procesos, nucleo=args.nucleo, usar_turno=True)
        if args.orden == "comprobar":
            return cmd_comprobar(dir_estado=args.dir_estado, dir_tmp=args.dir_tmp, completo=args.completo)
        if args.orden == "estado":
            return cmd_estado(dir_estado=args.dir_estado)
        if args.orden == "ejecutar":
            return cmd_ejecutar(
                args.hito,
                tipo=args.tipo,
                hipotesis=args.hipotesis,
                espera=args.espera,
                procesos=args.procesos,
                nucleo=args.nucleo,
                dir_estado=args.dir_estado,
                dir_tmp=args.dir_tmp,
                usar_turno=True,
            )
        if args.orden == "aceptar":
            return cmd_aceptar(
                args.hito,
                procesos=args.procesos,
                nucleo=args.nucleo,
                dir_estado=args.dir_estado,
                dir_tmp=args.dir_tmp,
                usar_turno=True,
            )
        if args.orden == "proteger":
            return cmd_proteger(ruta_protegidos=args.salida)
    except (ErrorConfiguracion, NucleoNoDisponibleError, LatidoCortadoError, ErrorTurnoMaquina) as exc:
        print(f"PARA: {exc}", file=sys.stderr)
        return 2
    return 2
