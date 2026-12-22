"""Orden ``comprobar [--completo]``: tests, ruff, mypy, equivalencia con reintento por carga y sello."""

from __future__ import annotations

import datetime
import subprocess
import sys
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional, Tuple

from herramientas.arnes.estado import anotar_bitacora, leer_bitacora
from herramientas.arnes.integridad import TurnoMaquina, guardar_sello, sha256_codigo
from herramientas.arnes.medicion import CONTRATO_ARNES, EQUILIBRADO, crear_mundo

TESTS_COMPROBAR = (
    "tests/test_pureza.py",
    "tests/test_trinquete_mundos.py",
    "tests/test_contrato_adaptadores.py",
)


def _ejecutar_cmd(cmd: List[str], cwd: Path) -> Tuple[int, str]:
    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    salida = (proc.stdout or "") + (proc.stderr or "")
    return int(proc.returncode), salida


def fallo_solo_minimo_o_archivos(salida: str) -> bool:
    """True si ``equivalencia.py`` pasó Crafter/laboratorio y el resto de invariancia, fallando solo en minimo/archivos."""
    obligatorios_ok = (
        "31: IDÉNTICO",
        "32: IDÉNTICO",
        "31h: IDÉNTICO",
        "31h legado: IDÉNTICO",
        "laboratorio: IDÉNTICO",
        "crafter: OK",
        "ajedrez: OK",
        "snake: OK",
    )
    if not all(linea in salida for linea in obligatorios_ok):
        return False
    minimo_ok = "minimo: OK" in salida
    archivos_ok = "archivos: OK" in salida
    return not (minimo_ok and archivos_ok)


def contar_fallas_carga_ultima_semana(dir_estado: Path, ahora: Optional[datetime.datetime] = None) -> int:
    ref = ahora or datetime.datetime.now()
    limite = ref - datetime.timedelta(days=7)
    total = 0
    for reg in leer_bitacora(dir_estado):
        if reg.get("evento") != "equivalencia_falla_carga":
            continue
        fecha_txt = reg.get("fecha")
        if not fecha_txt:
            continue
        try:
            dt = datetime.datetime.strptime(str(fecha_txt), "%Y-%m-%d %H:%M:%S")
        except ValueError:
            continue
        if dt >= limite:
            total += 1
    return total


def comprobar_determinismo_vida(plazo_logico: float = 40.0) -> Tuple[bool, str]:
    """Comprueba que una vida repetida con la misma semilla da exactamente lo mismo (pradera, 100 latidos)."""
    from ida.core.latido import Organismo
    from ida.nucleo.azar import Azar
    from ida.nucleo.linaje import Arquetipo
    from ida.nucleo.memoria import Memoria
    from ida.sistemas import crear_sistemas

    trazas: List[List[Tuple[int, str, str]]] = []
    cortados_total = 0
    for _ in range(2):
        m = crear_mundo("pradera", contrato=CONTRATO_ARNES)
        try:
            azar = Azar(33).derivar(1)
            m.reiniciar(azar.semilla)
            mem = Memoria(m.perfil.memoria)
            arq = Arquetipo(
                linaje="Pradera",
                apertura=EQUILIBRADO["apertura"],
                responsabilidad=EQUILIBRADO["responsabilidad"],
                neuroticismo=EQUILIBRADO["neuroticismo"],
                extraversion=EQUILIBRADO["extraversion"],
                umbral_miedo=EQUILIBRADO["umbral_miedo"],
            )
            org = Organismo(m, crear_sistemas(), arq, mem, azar, con_experiencia=True)
            org.ops_por_ms = plazo_logico
            traza: List[Tuple[int, str, str]] = []

            def anotar(o: Any, onda: Any, traza: List[Tuple[int, str, str]] = traza) -> None:
                accion = onda.ef("Accion").get("Accion")
                if accion is None:
                    traza.append((int(o.ciclo), "", ""))
                    return
                verbo = getattr(accion.carga.get("verbo"), "value", accion.carga.get("verbo"))
                traza.append((int(o.ciclo), str(verbo), str(accion.carga.get("objetivo") or "")))

            org.vivir(100, al_latir=anotar)
            cortados_total += int(org.contadores["guillotinas"])
            trazas.append(traza)
        finally:
            m.cerrar()

    if cortados_total > 0:
        return False, f"Latidos cortados en comprobación de determinismo: {cortados_total}"
    if not trazas[0] or trazas[0] != trazas[1]:
        return False, "Una vida repetida con la misma semilla dio trazas distintas."
    return True, "OK"


def ejecutar_comprobar(
    raiz: Path,
    dir_estado: Path,
    dir_tmp: Path,
    *,
    completo: bool = False,
    corredor_cmd: Optional[Callable[[List[str], Path], Tuple[int, str]]] = None,
    corredor_determinismo: Optional[Callable[[], Tuple[bool, str]]] = None,
) -> Dict[str, Any]:
    """Ejecuta las comprobaciones y guarda el sello con el SHA-256 del código."""
    ejec = corredor_cmd or _ejecutar_cmd
    py = sys.executable
    checks: Dict[str, Any] = {}
    avisos: List[str] = []
    todo_ok = True

    pasos = [
        ("pytest", [py, "-m", "pytest", "-q", *TESTS_COMPROBAR]),
        ("ruff", [py, "-m", "ruff", "check", "ida", "tests"]),
        ("mypy", [py, "-m", "mypy", "ida"]),
    ]
    for nombre, cmd in pasos:
        rc, out = ejec(cmd, raiz)
        checks[nombre] = {"ok": rc == 0, "codigo": rc, "resumen": out.strip()[-500:]}
        if rc != 0:
            todo_ok = False

    if completo and todo_ok:
        with TurnoMaquina(dir_tmp, etiqueta="arnes-comprobar"):
            rc_eq, out_eq = ejec([py, "herramientas/equivalencia.py"], raiz)
            eq_ok = rc_eq == 0 and "EQUIVALENCIA: OK" in out_eq
            if not eq_ok and fallo_solo_minimo_o_archivos(out_eq):
                anotar_bitacora(
                    dir_estado,
                    {
                        "evento": "equivalencia_falla_carga",
                        "salida": out_eq,
                    },
                )
                n_sem = contar_fallas_carga_ultima_semana(dir_estado)
                if n_sem >= 3:
                    avisos.append(
                        f"AVISO para Diego: {n_sem} fallos por carga en equivalencia.py en los últimos 7 días; abrir diagnóstico aparte."
                    )
                # Vale si da OK dos veces seguidas sin nada más en marcha
                ok_1, out_1 = ejec([py, "herramientas/equivalencia.py"], raiz)
                if ok_1 != 0 or "EQUIVALENCIA: OK" not in out_1:
                    if fallo_solo_minimo_o_archivos(out_1):
                        anotar_bitacora(dir_estado, {"evento": "equivalencia_falla_carga", "salida": out_1})
                    eq_ok = False
                else:
                    ok_2, out_2 = ejec([py, "herramientas/equivalencia.py"], raiz)
                    if ok_2 == 0 and "EQUIVALENCIA: OK" in out_2:
                        eq_ok = True
                    else:
                        if fallo_solo_minimo_o_archivos(out_2):
                            anotar_bitacora(dir_estado, {"evento": "equivalencia_falla_carga", "salida": out_2})
                        eq_ok = False
            checks["equivalencia"] = {"ok": eq_ok, "codigo": rc_eq}
            if not eq_ok:
                todo_ok = False

        det_fn = corredor_determinismo or comprobar_determinismo_vida
        det_ok, det_msg = det_fn()
        checks["determinismo"] = {"ok": det_ok, "detalle": det_msg}
        if not det_ok:
            todo_ok = False

    digest = sha256_codigo(raiz)
    guardar_sello(dir_estado, sha256=digest, completo=bool(completo and todo_ok), checks=checks, ok=todo_ok)
    return {
        "ok": todo_ok,
        "completo": bool(completo and todo_ok),
        "sha256": digest,
        "checks": checks,
        "avisos": avisos,
    }
