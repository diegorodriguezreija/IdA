"""Verificación de integridad de una medición SIN mostrar tasas de éxito ni muertes.

Comprueba:
1. Manifiesto presente, estado «completo» y 0 procesos abortados.
2. Sello del código igual al esperado al empezar y al acabar (y opcionalmente igual al árbol actual).
3. Versiones de Python, minihack, nle, gymnasium y numpy anotadas, sin errores e iguales al inicio y al fin.
4. Ausencia de ficheros temporales o checkpoints sin cerrar.
5. Todas las tareas, condiciones, semillas y vidas (1..n_vidas) presentes, sin huecos ni duplicados.
6. 0 latidos cortados en todos los linajes y en todas las vidas.

Uso:
    python -m examen.integridad --entrada /tmp/ensayo_examen --sello-esperado fc98c3026e87
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence

from examen.comun import (
    CONTRATO_DEFECTO,
    PAQUETES_VERSION,
    PLAZO_LOGICO_DEFECTO,
    RAIZ_REPO,
    SELLO_ESPERADO_DEFECTO,
    leer_json,
    ruta_linaje,
    ruta_manifiesto,
    sello_codigo,
)


def verificar_integridad(
    dir_entrada: Path,
    *,
    sello_esperado: str = SELLO_ESPERADO_DEFECTO,
    plazo_esperado: float = PLAZO_LOGICO_DEFECTO,
    contrato_esperado: int = CONTRATO_DEFECTO,
    comprobar_codigo_actual: bool = False,
    versiones_esperadas: Optional[Dict[str, str]] = None,
) -> Dict[str, Any]:
    """Comprueba la integridad de ``dir_entrada`` sin leer ni exponer éxito ni muertes."""
    errores: List[str] = []
    manif_ruta = ruta_manifiesto(dir_entrada)
    if not manif_ruta.exists():
        return {"ok": False, "errores": [f"Falta manifiesto.json en {dir_entrada}"], "resumen": {}}

    m = leer_json(manif_ruta)

    # 1. Estado y procesos abortados
    if m.get("estado") != "completo":
        errores.append(f"Estado del manifiesto no completo: {m.get('estado')!r}")
    if int(m.get("procesos_abortados", -1)) != 0:
        errores.append(f"Procesos abortados distintos de 0: {m.get('procesos_abortados')!r}")

    # 2. Sello al empezar y al acabar
    s_ini = str(m.get("sello_inicio") or "")
    s_fin = str(m.get("sello_fin") or "")
    if not s_ini.startswith(sello_esperado):
        errores.append(f"Sello de inicio ({s_ini[:12]!r}) no coincide con el esperado ({sello_esperado!r}).")
    if not s_fin.startswith(sello_esperado):
        errores.append(f"Sello de fin ({s_fin[:12]!r}) no coincide con el esperado ({sello_esperado!r}).")
    if s_ini != s_fin:
        errores.append(f"El sello cambió durante la medición: {s_ini[:12]} -> {s_fin[:12]}.")
    if comprobar_codigo_actual:
        s_act = sello_codigo(RAIZ_REPO)
        if s_act != s_ini:
            errores.append(f"El código actual ({s_act[:12]}) difiere del sello medido ({s_ini[:12]}).")

    # 3. Versiones anotadas
    vers_ini = m.get("versiones") or {}
    vers_fin = m.get("versiones_fin") or {}
    claves_vers = ("python", *PAQUETES_VERSION)
    for k in claves_vers:
        v1 = vers_ini.get(k)
        v2 = vers_fin.get(k)
        if not v1 or str(v1).startswith("ERROR"):
            errores.append(f"Versión de {k} ausente o inválida al inicio: {v1!r}")
        if v1 != v2:
            errores.append(f"Versión de {k} cambió durante la medición: {v1!r} -> {v2!r}")
        if versiones_esperadas and k in versiones_esperadas and str(v1) != str(versiones_esperadas[k]):
            errores.append(f"Versión de {k} ({v1!r}) distinta de la esperada ({versiones_esperadas[k]!r}).")

    # 4. Contrato y plazo lógico
    if int(m.get("contrato", -1)) != int(contrato_esperado):
        errores.append(f"Contrato {m.get('contrato')!r} != esperado {contrato_esperado}.")
    if float(m.get("plazo_logico", -1.0)) != float(plazo_esperado):
        errores.append(f"Plazo lógico {m.get('plazo_logico')!r} != esperado {plazo_esperado}.")

    # 5. Restos temporales o checkpoints sin cerrar
    sobrantes = sorted(
        p.relative_to(dir_entrada).as_posix()
        for p in dir_entrada.rglob("*")
        if p.is_file() and (p.name.endswith(".ckpt.json") or ".tmp." in p.name)
    )
    if sobrantes:
        errores.append(f"Hay ficheros temporales o checkpoints sin cerrar ({len(sobrantes)}): {sobrantes[:5]}")

    # 6. Todas las vidas previstas y 0 latidos cortados
    tareas = list(m.get("tareas") or [])
    condiciones = list(m.get("condiciones") or [])
    semillas = [int(s) for s in (m.get("semillas") or [])]
    n_vidas = int(m.get("n_vidas", 0))

    if not tareas or not condiciones or not semillas or n_vidas <= 0:
        errores.append("El manifiesto no declara tareas, condiciones, semillas o n_vidas válidos.")

    linajes_esperados = len(tareas) * len(condiciones) * len(semillas)
    linajes_ok = 0
    vidas_totales = 0
    latidos_cortados_total = 0

    for tarea in tareas:
        for cond in condiciones:
            for sem in semillas:
                p = ruta_linaje(dir_entrada, tarea, cond, sem)
                if not p.exists():
                    errores.append(f"Falta fichero de linaje: {tarea} / {cond} / semilla_{sem}")
                    continue
                try:
                    reg = leer_json(p)
                except Exception as exc:
                    errores.append(f"JSON corrupto en {p}: {exc}")
                    continue

                if not reg.get("completo"):
                    errores.append(f"Linaje no marcado completo: {tarea}/{cond}/s={sem}")
                if (
                    reg.get("tarea") != tarea
                    or reg.get("condicion") != cond
                    or int(reg.get("semilla", -1)) != sem
                ):
                    errores.append(f"Metadatos de linaje incoherentes en {p}")
                if float(reg.get("plazo_logico", -1.0)) != float(plazo_esperado):
                    errores.append(f"Plazo lógico distinto en {tarea}/{cond}/s={sem}: {reg.get('plazo_logico')}")
                if int(reg.get("contrato", -1)) != int(contrato_esperado):
                    errores.append(f"Contrato distinto en {tarea}/{cond}/s={sem}: {reg.get('contrato')}")

                vidas = reg.get("vidas")
                if not isinstance(vidas, list) or len(vidas) != n_vidas:
                    errores.append(
                        f"Número de vidas incorrecto en {tarea}/{cond}/s={sem}: "
                        f"{len(vidas) if isinstance(vidas, list) else 'no-lista'} != {n_vidas}"
                    )
                    continue

                indices = [int(v.get("vida", -1)) for v in vidas]
                if indices != list(range(1, n_vidas + 1)):
                    errores.append(f"Índices de vida con huecos o desordenados en {tarea}/{cond}/s={sem}")

                cortados_linaje = 0
                for v in vidas:
                    c_vida = int(v.get("latidos_cortados", 0))
                    if c_vida != 0:
                        errores.append(f"Latidos cortados ({c_vida}) en {tarea}/{cond}/s={sem}/vida={v.get('vida')}")
                    cortados_linaje += c_vida
                    if not v.get("causa_fin"):
                        errores.append(f"causa_fin vacía en {tarea}/{cond}/s={sem}/vida={v.get('vida')}")

                if int(reg.get("latidos_cortados", -1)) != cortados_linaje:
                    errores.append(
                        f"Suma de latidos_cortados incoherente en {tarea}/{cond}/s={sem}: "
                        f"cabecera={reg.get('latidos_cortados')} vs vidas={cortados_linaje}"
                    )
                if int(reg.get("latidos_cortados", 0)) != 0 and cortados_linaje == 0:
                    errores.append(f"Cabecera con latidos_cortados != 0 en {tarea}/{cond}/s={sem}")

                latidos_cortados_total += cortados_linaje
                vidas_totales += len(vidas)
                linajes_ok += 1

    resumen = {
        "estado_manifiesto": m.get("estado"),
        "sello_inicio": s_ini[:12],
        "sello_fin": s_fin[:12],
        "versiones": vers_ini,
        "tareas": len(tareas),
        "condiciones": len(condiciones),
        "semillas": len(semillas),
        "linajes_esperados": linajes_esperados,
        "linajes_presentes": linajes_ok,
        "vidas_esperadas": linajes_esperados * n_vidas,
        "vidas_presentes": vidas_totales,
        "latidos_cortados_total": latidos_cortados_total,
        "procesos_abortados": int(m.get("procesos_abortados", -1)),
        "duracion_s": m.get("duracion_s"),
    }
    return {"ok": len(errores) == 0, "errores": errores, "resumen": resumen}


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--entrada", type=Path, required=True, help="Carpeta con manifiesto.json y datos/.")
    parser.add_argument("--sello-esperado", default=SELLO_ESPERADO_DEFECTO)
    parser.add_argument("--plazo-logico", type=float, default=PLAZO_LOGICO_DEFECTO)
    parser.add_argument("--contrato", type=int, default=CONTRATO_DEFECTO)
    parser.add_argument("--comprobar-codigo-actual", action="store_true")
    parser.add_argument("--json", action="store_true", help="Imprimir salida en JSON.")
    args = parser.parse_args(argv)

    res = verificar_integridad(
        args.entrada,
        sello_esperado=args.sello_esperado,
        plazo_esperado=args.plazo_logico,
        contrato_esperado=args.contrato,
        comprobar_codigo_actual=args.comprobar_codigo_actual,
    )
    if args.json:
        print(json.dumps(res, ensure_ascii=False, indent=2, sort_keys=True))
    else:
        r = res["resumen"]
        print(f"INTEGRIDAD: {'OK' if res['ok'] else 'FALLO'}")
        if r:
            print(
                f"  sello: {r['sello_inicio']} -> {r['sello_fin']} | "
                f"linajes: {r['linajes_presentes']}/{r['linajes_esperados']} | "
                f"vidas: {r['vidas_presentes']}/{r['vidas_esperadas']} | "
                f"latidos_cortados: {r['latidos_cortados_total']} | "
                f"abortados: {r['procesos_abortados']}"
            )
            print(f"  versiones: {r['versiones']}")
        for e in res["errores"]:
            print(f"  ERROR: {e}")
    return 0 if res["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
