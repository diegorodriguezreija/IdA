"""Estado persistente, ``ESTADO.md``, ``bitacora.jsonl`` y promoción de ``HITO PENDIENTE``."""

from __future__ import annotations

import json
import time
from pathlib import Path
from typing import Any, Dict, List, Optional

from herramientas.arnes.integridad import verificar_sello


def ruta_estado_json(dir_estado: Path) -> Path:
    return dir_estado / "estado.json"


def ruta_estado_md(dir_estado: Path) -> Path:
    return dir_estado / "ESTADO.md"


def ruta_bitacora(dir_estado: Path) -> Path:
    return dir_estado / "bitacora.jsonl"


def estado_hito_inicial() -> Dict[str, Any]:
    return {
        "vueltas_gastadas": 0,
        "reviertes_seguidos": 0,
        "ultimo_veredicto": None,
        "mejor": None,
        "mejor_anterior": None,
        "hito_pendiente": None,
        "confirmado": None,
    }


def estado_inicial() -> Dict[str, Any]:
    return {
        "hito_actual": None,
        "vueltas_gastadas": 0,
        "reviertes_seguidos": 0,
        "ultimo_veredicto": None,
        "mejor": None,
        "mejor_anterior": None,
        "hito_pendiente": None,
        "hitos": {},
        "hitos_confirmados": [],
        "actualizado": None,
    }


def estado_de_hito(estado: Dict[str, Any], hito: str) -> Dict[str, Any]:
    """Devuelve (creándolo si no existe) el subestado persistente de ``hito``."""
    hitos = estado.setdefault("hitos", {})
    if hito not in hitos or not isinstance(hitos[hito], dict):
        hitos[hito] = estado_hito_inicial()
    else:
        for k, v in estado_hito_inicial().items():
            hitos[hito].setdefault(k, v)
    return dict(hitos[hito])


def guardar_estado_de_hito(estado: Dict[str, Any], hito: str, datos_hito: Dict[str, Any]) -> None:
    """Actualiza el subestado de ``hito`` y sincroniza los campos resumen de nivel superior."""
    hitos = estado.setdefault("hitos", {})
    hitos[hito] = datos_hito
    estado["hito_actual"] = hito
    estado["vueltas_gastadas"] = int(datos_hito.get("vueltas_gastadas", 0))
    estado["reviertes_seguidos"] = int(datos_hito.get("reviertes_seguidos", 0))
    estado["ultimo_veredicto"] = datos_hito.get("ultimo_veredicto")
    estado["mejor"] = datos_hito.get("mejor")
    estado["mejor_anterior"] = datos_hito.get("mejor_anterior")
    estado["hito_pendiente"] = datos_hito.get("hito_pendiente")


def cargar_estado(dir_estado: Path) -> Dict[str, Any]:
    p = ruta_estado_json(dir_estado)
    if not p.exists():
        return estado_inicial()
    datos = dict(json.loads(p.read_text(encoding="utf-8")))
    base = estado_inicial()
    base.update(datos)
    return base


def guardar_estado(dir_estado: Path, estado: Dict[str, Any]) -> Path:
    dir_estado.mkdir(parents=True, exist_ok=True)
    estado["actualizado"] = time.strftime("%Y-%m-%d %H:%M:%S")
    p = ruta_estado_json(dir_estado)
    p.write_text(json.dumps(estado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return p


def anotar_bitacora(dir_estado: Path, registro: Dict[str, Any]) -> Path:
    dir_estado.mkdir(parents=True, exist_ok=True)
    p = ruta_bitacora(dir_estado)
    linea = json.dumps({"fecha": time.strftime("%Y-%m-%d %H:%M:%S"), **registro}, ensure_ascii=False)
    with p.open("a", encoding="utf-8", newline="\n") as f:
        f.write(linea + "\n")
    return p


def leer_bitacora(dir_estado: Path) -> List[Dict[str, Any]]:
    p = ruta_bitacora(dir_estado)
    if not p.exists():
        return []
    salida: List[Dict[str, Any]] = []
    for linea in p.read_text(encoding="utf-8").splitlines():
        if linea.strip():
            salida.append(dict(json.loads(linea)))
    return salida


def intentar_promover_hito_pendiente(raiz: Path, dir_estado: Path) -> bool:
    """Convierte ``HITO PENDIENTE`` en ``HITO`` si hay sello de ``comprobar --completo`` del mismo código."""
    estado = cargar_estado(dir_estado)
    hito = estado.get("hito_actual")
    if hito:
        eh = estado_de_hito(estado, str(hito))
        pend = eh.get("hito_pendiente")
        ultimo = eh.get("ultimo_veredicto")
    else:
        eh = None
        pend = estado.get("hito_pendiente")
        ultimo = estado.get("ultimo_veredicto")

    if not pend or ultimo != "HITO PENDIENTE":
        return False
    ok, _msg, sello = verificar_sello(raiz, dir_estado, exigir_completo=True)
    if not ok or sello is None:
        return False
    if sello.get("sha256") != pend.get("sha256"):
        return False

    if hito and eh is not None:
        eh["ultimo_veredicto"] = "HITO"
        eh["hito_pendiente"] = None
        guardar_estado_de_hito(estado, str(hito), eh)
    else:
        estado["ultimo_veredicto"] = "HITO"
        estado["hito_pendiente"] = None
    guardar_estado(dir_estado, estado)
    anotar_bitacora(
        dir_estado,
        {
            "evento": "promocion_hito",
            "hito": pend.get("hito"),
            "veredicto": "HITO",
            "sha256": sello.get("sha256"),
        },
    )
    return True


def formatear_estado_md(estado: Dict[str, Any]) -> str:
    hito = estado.get("hito_actual") or "ninguno"
    vueltas = int(estado.get("vueltas_gastadas", 0))
    reviertes = int(estado.get("reviertes_seguidos", 0))
    veredicto = estado.get("ultimo_veredicto") or "sin medidas"
    confirmados = ", ".join(estado.get("hitos_confirmados", [])) or "ninguno"

    lineas = [
        "# Estado del arnés",
        "",
        f"- **Hito actual:** {hito}",
        f"- **Vueltas gastadas:** {vueltas}",
        f"- **REVIERTE seguidos:** {reviertes}",
        f"- **Último veredicto:** {veredicto}",
        f"- **Hitos confirmados:** {confirmados}",
    ]
    mejor = estado.get("mejor")
    if isinstance(mejor, dict):
        lineas.append(f"- **Mejor versión:** vuelta {mejor.get('vuelta', '?')} (`{str(mejor.get('sha256', ''))[:12]}`)")
        medias = mejor.get("medias", {})
        if medias:
            lineas.append("")
            lineas.append("| Tarea | Media (%) |")
            lineas.append("| --- | ---: |")
            for tarea, valor in medias.items():
                lineas.append(f"| {tarea} | {float(valor):.1f} |")
    else:
        lineas.append("- **Mejor versión:** ninguna")

    pend = estado.get("hito_pendiente")
    if pend:
        lineas.append("")
        lineas.append(
            f"> HITO PENDIENTE en `{pend.get('hito')}` (`{str(pend.get('sha256', ''))[:12]}`). "
            "Ejecuta `python -m herramientas.arnes comprobar --completo` en Windows y luego `estado`."
        )
    lineas.append("")
    return "\n".join(lineas)


def escribir_estado_md(dir_estado: Path, estado: Optional[Dict[str, Any]] = None) -> str:
    est = estado if estado is not None else cargar_estado(dir_estado)
    texto = formatear_estado_md(est)
    dir_estado.mkdir(parents=True, exist_ok=True)
    ruta_estado_md(dir_estado).write_text(texto, encoding="utf-8", newline="\n")
    return texto


def formatear_resumen_ejecucion(
    *,
    hito: str,
    vuelta: int,
    tipo: str,
    hipotesis: str,
    espera: str,
    veredicto: str,
    motivo: str,
    grupos: List[int],
    resultados_tareas: Dict[str, Dict[str, Any]],
    detalle_veredicto: Dict[str, Any],
    trazas_peor: Optional[Dict[str, Any]] = None,
    ablaciones: Optional[Dict[str, Any]] = None,
    pradera: Optional[Dict[str, Any]] = None,
) -> str:
    """Resumen de una página como máximo para el constructor."""
    lineas = [
        f"=== VEREDICTO: {veredicto} ({hito}, vuelta {vuelta}, tipo={tipo}) ===",
        f"Motivo: {motivo}",
        f"Hipótesis: {hipotesis}",
        f"Espera: {espera}",
        "",
        "Tarea | " + " | ".join(f"G{g}" for g in grupos) + " | Total (IC 95 %) | <=25%",
        "--- | " + " | ".join("---" for _ in grupos) + " | --- | ---",
    ]
    for tarea, res in resultados_tareas.items():
        cols_g = " | ".join(f"{res['medias_grupo'][str(g)]:.1f}%" for g in grupos)
        ic = res["ic95"]
        lineas.append(
            f"{tarea} | {cols_g} | {res['media']:.1f}% [{ic[0]:.1f}; {ic[1]:.1f}] | "
            f"{res['linajes_25_o_menos']}/{res['n_linajes_total']}"
        )

    diff_h = detalle_veredicto.get("diferencia_hito")
    if diff_h:
        ic_d = diff_h["ic95"]
        por_g = ", ".join(f"G{g}={v:+.1f}" for g, v in detalle_veredicto.get("diferencia_por_grupo", {}).items())
        lineas.append(f"\nDiferencia en {hito}: {diff_h['media']:+.1f} [{ic_d[0]:+.1f}; {ic_d[1]:+.1f}] ({por_g})")

    if ablaciones:
        lineas.append("\nAblaciones:")
        for nombre, info in ablaciones.items():
            lineas.append(
                f"- {nombre} ({info['tarea']}): completo {info['completo']:.1f}% vs sin_{info['ablacion']} "
                f"{info['sin']:.1f}% (diff {info['diferencia']:+.1f}, req >= {info['requerido']:.1f})"
            )

    if pradera:
        ic_p = pradera["ic95_pasos"]
        comp_con = pradera.get("comparado_con", "actual_con_herencia")
        lineas.append(
            f"\nPradera 1 (vs {comp_con}): diff {pradera['diferencia_pasos']:+.1f} pasos [{ic_p[0]:+.1f}; {ic_p[1]:+.1f}] "
            f"(margen > {pradera['margen_abs']}) -> {'CUMPLE' if pradera['cumple'] else 'NO CUMPLE'}"
        )
        info_n = pradera["nuevo"]
        info_con = pradera.get("actual_con_herencia", pradera.get("actual", {}))
        info_sin = pradera.get("actual_sin_herencia")
        lineas.append(
            f"  Info nuevo: {info_n['pasos_medios']:.1f} pasos, muertes necesidad/1000={info_n['muertes_necesidad_por_1000_pasos']}, "
            f"vivas={info_n['vivas_al_final']}/{info_n['vidas_deciden']}, causas={info_n['causas_muerte']}"
        )
        if info_sin is not None:
            lineas.append(
                f"  IdA actual: con herencia {info_con['pasos_medios']:.1f} pasos, "
                f"sin herencia {info_sin['pasos_medios']:.1f} pasos (comparado con: {comp_con})"
            )

    if trazas_peor and trazas_peor.get("fallos"):
        lineas.append(f"\nPeor tarea ({trazas_peor['tarea']}, 3 últimas vidas fallidas del linaje de orientación semilla 33):")
        for f in trazas_peor["fallos"][-3:]:
            ult = ", ".join(f["ultimos_5_actos"]) if f["ultimos_5_actos"] else "ninguno"
            lineas.append(
                f"  - vida {f['vida']}: causa={f['causa_fin']}, más repetido={f['acto_mas_repetido']}, últimos 5=[{ult}]"
            )

    return "\n".join(lineas)
