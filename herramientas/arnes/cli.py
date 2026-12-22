"""Interfaz de línea de órdenes y puntos de entrada de ``python -m herramientas.arnes``."""

from __future__ import annotations

import argparse
import json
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
    formatear_resumen_ejecucion,
    guardar_estado,
    intentar_promover_hito_pendiente,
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
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
    n_linajes: int = 4,
    n_vidas: int = 60,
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

    total_vidas = 0
    total_s = 0.0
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
        total_vidas += int(res["vidas_total"])
        total_s += float(res["t_segundos"])
        print(
            f"  {tarea}: {res['media']:.1f}% [{res['ic95'][0]:.1f}; {res['ic95'][1]:.1f}] "
            f"({res['vidas_por_segundo']:.2f} vidas/s, {res['t_segundos']:.1f}s, cortados={res['latidos_cortados']})",
            file=out,
        )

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

    # Comprobar estado previo de parada
    estado = cargar_estado(est_dir)
    if estado.get("hito_actual") != hito:
        # Cambio de hito: reinicia contadores del hito, mantiene hitos_confirmados
        estado["hito_actual"] = hito
        estado["vueltas_gastadas"] = 0
        estado["reviertes_seguidos"] = 0
        estado["mejor"] = None
        estado["mejor_anterior"] = None
        estado["hito_pendiente"] = None

    vueltas_max = int(comun["vueltas_max"])
    sin_mejora_max = int(comun["sin_mejora_max"])
    if int(estado["vueltas_gastadas"]) >= vueltas_max:
        print(f"PARA: ya se gastaron {estado['vueltas_gastadas']}/{vueltas_max} vueltas en {hito}.", file=out)
        return 2
    if int(estado["reviertes_seguidos"]) >= sin_mejora_max:
        print(f"PARA: ya hubo {estado['reviertes_seguidos']} REVIERTE seguidos en {hito}.", file=out)
        return 2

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
                }

        res_pradera: Optional[Dict[str, Any]] = None
        pradera_ok = True
        if hito == "hito2" and umbrales_base_ok and ablaciones_ok and "pradera1" in config.get("hito2", {}):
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

    if usar_turno:
        with TurnoMaquina(dir_tmp or dir_tmp_defecto(raiz), etiqueta=f"arnes-{hito}"):
            res_tareas, res_ablaciones, res_pradera, umbrales_cumplidos = _medir_todo()
    else:
        res_tareas, res_ablaciones, res_pradera, umbrales_cumplidos = _medir_todo()

    vuelta_actual = int(estado["vueltas_gastadas"]) + 1
    actual_por_tarea = {t: res_tareas[t]["por_grupo"] for t in todas_tareas}
    mejor_prev = estado.get("mejor")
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
        reviertes_seguidos=int(estado["reviertes_seguidos"]),
        sin_mejora_max=sin_mejora_max,
    )
    veredicto = str(ev["veredicto"])

    # Trazas de 3 vidas fallidas de la peor tarea (solo semilla de orientación 33)
    peor_tarea = min(t_hito, key=lambda t: float(res_tareas[t]["media"]))
    fallos_peor = trazas_peor_tarea(
        peor_tarea,
        semilla_orientacion,
        plazo,
        nucleo=nucleo,
        corredor_vida=corredor_vida,
    )
    trazas_info = {"tarea": peor_tarea, "fallos": fallos_peor}

    # Actualizar estado
    estado["vueltas_gastadas"] = vuelta_actual
    estado["reviertes_seguidos"] = int(ev["reviertes_seguidos"])
    estado["ultimo_veredicto"] = veredicto
    if ev["actualiza_mejor"]:
        estado["mejor_anterior"] = estado.get("mejor")
        estado["mejor"] = {
            "vuelta": vuelta_actual,
            "sha256": sello.get("sha256"),
            "medias": {t: res_tareas[t]["media"] for t in todas_tareas},
            "por_tarea": actual_por_tarea,
        }
    if veredicto == "HITO PENDIENTE":
        estado["hito_pendiente"] = {"hito": hito, "vuelta": vuelta_actual, "sha256": sello.get("sha256")}
    else:
        estado["hito_pendiente"] = None

    guardar_estado(est_dir, estado)
    escribir_estado_md(est_dir, estado)
    anotar_bitacora(
        est_dir,
        {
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
        },
    )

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
    ruta_retenidas_sha: Optional[Path] = None,
    dir_estado: Optional[Path] = None,
    procesos: int = 1,
    nucleo: str = "v2",
    corredor_vida: Optional[CorredorVida] = None,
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
    sha_ret = ruta_retenidas_sha or ruta_retenidas_sha_defecto(raiz)
    comun = config["comun"]

    # Exige IDA_RETENIDAS y hash válido antes de medir nada
    try:
        ruta_privada, _ = cargar_retenidas(sha_ret)
    except ErrorRetenidas as exc:
        print(f"PARA: {exc}", file=out)
        return 2

    dir_privado = ruta_privada.parent
    grupos_ref = validar_semillas([int(g) for g in comun["refutacion"]], "aceptar", config)
    n_linajes = int(comun["linajes"])
    n_vidas = int(comun["vidas"])
    deciden = (int(comun["deciden"][0]), int(comun["deciden"][1]))
    informa = ventanas_desde_config(comun["informa"])
    plazo = float(comun["plazo_logico"])
    cortados_max = int(comun["cortados_max"])
    t_hito = tareas_de_hito(config, hito)

    # 1. Repetir hito con semillas de refutación (34 y 35)
    res_ref: Dict[str, Dict[str, Any]] = {}
    for t in t_hito:
        res_ref[t] = medir_tarea(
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
    umbrales_ok = all(float(res_ref[t]["media"]) >= (u - 5.0) for t, u in umbrales.items())

    # 2. Diferencias exigidas sobre ablaciones (con margen de 5 puntos)
    ablaciones_ref: Dict[str, Any] = {}
    ablaciones_ok = True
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
        diff = float(res_ref[tarea_abl]["media"]) - float(res_sin["media"])
        cumple = diff >= (diff_req - 5.0)
        if not cumple:
            ablaciones_ok = False
        ablaciones_ref[nombre_abl] = {
            "tarea": tarea_abl,
            "diff": round(diff, 3),
            "requerido": diff_req,
            "cumple": cumple,
        }

    # 3. En aceptar hito1: ablaciones diagnósticas valores, s1, s2, s3
    ablaciones_hito1: Dict[str, Any] = {}
    if hito == "hito1":
        for nombre_abl in ABLACIONES_ACEPTAR_HITO1:
            empeora_alguna = False
            por_t: Dict[str, Any] = {}
            for t in t_hito:
                res_sin = medir_tarea(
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
                    ablaciones=(nombre_abl,),
                    corredor_vida=corredor_vida,
                )
                vals_comp = [v for g in grupos_ref for v in res_ref[t]["por_grupo"][str(g)]]
                vals_sin = [v for g in grupos_ref for v in res_sin["por_grupo"][str(g)]]
                md, li, ls = ic95_emparejado(vals_sin, vals_comp)
                if ls < 0.0:
                    empeora_alguna = True
                por_t[t] = {"diff_sin_menos_comp": round(md, 3), "ic95": [round(li, 3), round(ls, 3)]}
            ablaciones_hito1[nombre_abl] = {
                "aportacion": "detectada" if empeora_alguna else "no se detecta aportación",
                "tareas": por_t,
            }

    # 4. Pradera 1 en hitos 2 y 3 con semillas de refutación
    pradera_ref: Optional[Dict[str, Any]] = None
    pradera_ok = True
    if hito in ("hito2", "hito3") and "pradera1" in config.get("hito2", {}):
        cfg_p = config["hito2"]["pradera1"]
        grupos_p_ref = validar_semillas([int(g) for g in cfg_p["refutacion"]], "aceptar", config)
        pradera_ref = medir_pradera1(
            cfg_p,
            grupos_p_ref,
            procesos=procesos,
            nucleo_nuevo=nucleo,
            corredor_vida=corredor_vida,
            cronometrar=cronometrar_pradera,
        )
        pradera_ok = bool(pradera_ref["cumple"])

    # 5. Retenidas
    ret_pasa, linea_retenidas, _ = evaluar_retenidas(
        hito=hito,
        ruta_sha256=sha_ret,
        grupos=grupos_ref,
        n_linajes=n_linajes,
        n_vidas=n_vidas,
        deciden=deciden,
        informa=informa,
        plazo_logico=plazo,
        cortados_max=cortados_max,
        procesos=procesos,
        nucleo=nucleo,
        corredor_vida=corredor_vida,
    )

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
    estado = cargar_estado(est_dir)
    if confirmado:
        if hito not in estado["hitos_confirmados"]:
            estado["hitos_confirmados"].append(hito)
        estado["ultimo_veredicto"] = "CONFIRMADO"
        codigo = 0
    else:
        estado["reviertes_seguidos"] = int(estado.get("reviertes_seguidos", 0)) + 1
        estado["mejor"] = estado.get("mejor_anterior")
        estado["hito_pendiente"] = None
        sin_mejora_max = int(comun["sin_mejora_max"])
        if estado["reviertes_seguidos"] >= sin_mejora_max:
            estado["ultimo_veredicto"] = "PARA"
            codigo = 2
        else:
            estado["ultimo_veredicto"] = "REVIERTE"
            codigo = 1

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

    p_prot = sub.add_parser("proteger", help="Recalcula docs/arnes/protegidos.sha256 (solo Neon; no para el constructor).")
    p_prot.add_argument("--salida", type=Path, default=None)

    return p


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = construir_parser()
    args = parser.parse_args(argv)
    try:
        if args.orden == "probar":
            return cmd_probar(args.hito, procesos=args.procesos, nucleo=args.nucleo)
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
            )
        if args.orden == "proteger":
            return cmd_proteger(ruta_protegidos=args.salida)
    except (ErrorConfiguracion, NucleoNoDisponibleError, LatidoCortadoError, ErrorTurnoMaquina) as exc:
        print(f"PARA: {exc}", file=sys.stderr)
        return 2
    return 2
