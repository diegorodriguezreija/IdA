"""Carga de ``paradas.toml`` y validación de hitos y semillas."""

from __future__ import annotations

import os
import tomllib
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence, Tuple

RAIZ_POR_DEFECTO = Path(__file__).resolve().parent.parent.parent
RUTA_PARADAS_DEFECTO = Path(__file__).resolve().parent / "paradas.toml"
HITOS_ORDEN = ("hito1", "hito2", "hito3")
MAX_PROCESOS = 3


class ErrorConfiguracion(ValueError):
    """Error de configuración o de semilla prohibida/no permitida."""


def cargar_paradas(ruta: Path | str | None = None) -> Dict[str, Any]:
    """Lee y valida ``paradas.toml``."""
    p = Path(ruta) if ruta is not None else RUTA_PARADAS_DEFECTO
    with p.open("rb") as f:
        datos: Dict[str, Any] = tomllib.load(f)
    if "comun" not in datos:
        raise ErrorConfiguracion(f"Falta la sección [comun] en {p}")
    return datos


def normalizar_hito(hito: str) -> str:
    """Normaliza ``1``/``hito1`` a ``hito1`` y comprueba que exista."""
    h = hito.strip().lower()
    if h in ("1", "2", "3"):
        h = f"hito{h}"
    if h not in HITOS_ORDEN:
        raise ErrorConfiguracion(f"Hito desconocido: {hito!r}. Válidos: {', '.join(HITOS_ORDEN)}")
    return h


def hitos_anteriores(hito: str) -> List[str]:
    """Devuelve los hitos anteriores al indicado, en orden."""
    h = normalizar_hito(hito)
    idx = HITOS_ORDEN.index(h)
    return list(HITOS_ORDEN[:idx])


def tareas_de_hito(config: Dict[str, Any], hito: str) -> List[str]:
    """Tareas con umbral en ``hito``."""
    h = normalizar_hito(hito)
    bloque = config.get(h, {})
    return list(bloque.get("umbral", {}).keys())


def tareas_anteriores(config: Dict[str, Any], hito: str) -> List[str]:
    """Tareas con umbral en todos los hitos anteriores a ``hito``."""
    salida: List[str] = []
    for ant in hitos_anteriores(hito):
        salida.extend(tareas_de_hito(config, ant))
    return salida


def umbrales_de_hito(config: Dict[str, Any], hito: str) -> Dict[str, float]:
    h = normalizar_hito(hito)
    return {k: float(v) for k, v in config.get(h, {}).get("umbral", {}).items()}


def ablaciones_de_hito(config: Dict[str, Any], hito: str) -> List[Tuple[str, str, float]]:
    """Lista de ``(nombre_ablacion, tarea, diferencia_minima)`` exigidas en ``hito``."""
    h = normalizar_hito(hito)
    bloque = config.get(h, {})
    salida: List[Tuple[str, str, float]] = []
    for clave, valor in bloque.items():
        if clave.startswith("sobre_sin_") and isinstance(valor, dict):
            ablacion = clave.removeprefix("sobre_sin_")
            for tarea, diff_min in valor.items():
                salida.append((ablacion, tarea, float(diff_min)))
    return salida


def es_semilla_prohibida(semilla: int, config: Dict[str, Any]) -> bool:
    """True si ``semilla`` cae en algún rango ``[a, b]`` de ``comun.prohibidas``."""
    for rango in config["comun"].get("prohibidas", []):
        if len(rango) == 2 and int(rango[0]) <= semilla <= int(rango[1]):
            return True
    return False


def validar_semillas(semillas: Iterable[int], modo: str, config: Dict[str, Any]) -> List[int]:
    """Comprueba que todas las semillas sean válidas para ``modo`` y ninguna esté prohibida.

    Modos:
    - ``probar`` / ``trazas``: solo ``comun.orientacion`` (33); nunca 31, 32, 34 ni 35.
    - ``ejecutar``: solo ``comun.grupos`` (31, 32); nunca 34 ni 35.
    - ``aceptar``: solo ``comun.refutacion`` (34, 35).
    """
    comun = config["comun"]
    grupos = {int(s) for s in comun["grupos"]}
    orientacion = {int(comun["orientacion"])}
    refutacion = {int(s) for s in comun["refutacion"]}

    if modo in ("probar", "trazas"):
        permitidas = orientacion
    elif modo == "ejecutar":
        permitidas = grupos
    elif modo == "aceptar":
        permitidas = refutacion
    else:
        raise ErrorConfiguracion(f"Modo de validación de semillas desconocido: {modo!r}")

    resultado: List[int] = []
    for s_raw in semillas:
        s = int(s_raw)
        if es_semilla_prohibida(s, config):
            raise ErrorConfiguracion(f"Semilla prohibida rechazada: {s}")
        if s not in permitidas:
            raise ErrorConfiguracion(
                f"Semilla {s} no permitida en modo {modo!r} (permitidas: {sorted(permitidas)})"
            )
        resultado.append(s)
    if not resultado:
        raise ErrorConfiguracion(f"No se indicaron semillas para modo {modo!r}")
    return resultado


def validar_procesos(procesos: int) -> int:
    if procesos < 1 or procesos > MAX_PROCESOS:
        raise ErrorConfiguracion(f"--procesos debe estar entre 1 y {MAX_PROCESOS} (recibido: {procesos})")
    return procesos


def dir_estado_defecto(raiz: Path) -> Path:
    return raiz.parent / "tmp" / "arnes"


def dir_tmp_defecto(raiz: Path) -> Path:
    return raiz.parent / "tmp"


def ruta_protegidos_defecto(raiz: Path) -> Path:
    return raiz / "docs" / "arnes" / "protegidos.sha256"


def ruta_retenidas_sha_defecto(raiz: Path) -> Path:
    return raiz / "docs" / "arnes" / "retenidas.sha256"


def es_windows() -> bool:
    return os.name == "nt"


def ventanas_desde_config(ventanas: Sequence[Sequence[int]]) -> List[Tuple[int, int]]:
    return [(int(v[0]), int(v[1])) for v in ventanas]
