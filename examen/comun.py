"""Definiciones comunes de condiciones, versiones, sello y utilidades de E/S."""

from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Sequence, Tuple

RAIZ_REPO = Path(__file__).resolve().parent.parent
SELLO_ESPERADO_DEFECTO = "fc98c3026e87"
CONTRATO_DEFECTO = 2
PLAZO_LOGICO_DEFECTO = 40.0
LATIDOS_POR_PASO = 20

EQUILIBRADO: Dict[str, float] = {
    "apertura": 0.50,
    "responsabilidad": 0.50,
    "neuroticismo": 0.50,
    "extraversion": 0.50,
    "umbral_miedo": 0.60,
}

VENTANA_DECIDE: Tuple[int, int] = (81, 100)
VENTANAS_INFORMA: Tuple[Tuple[int, int], ...] = ((1, 1), (16, 25), (41, 50))
PAQUETES_VERSION = ("minihack", "nle", "gymnasium", "numpy")


@dataclass(frozen=True)
class ConfigCondicion:
    """Parámetros fijos de una condición experimental."""

    clave: str
    etiqueta: str
    tipo: str  # "ida" | "nativo"
    nucleo: str = "v2"
    manual: bool = False
    con_herencia: bool = True
    nucleo_sin: Tuple[str, ...] = ()
    con_experiencia: bool = True


CONDICIONES_CONFIG: Tuple[ConfigCondicion, ...] = (
    ConfigCondicion(
        clave="ida_sin_manual",
        etiqueta="IdA completa, sin manual",
        tipo="ida",
        nucleo="v2",
        manual=False,
        con_herencia=True,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="ida_con_manual",
        etiqueta="IdA completa, con manual",
        tipo="ida",
        nucleo="v2",
        manual=True,
        con_herencia=True,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="sin_aprender",
        etiqueta="Sin aprender (nucleo_sin=aprender), con defensa innata",
        tipo="ida",
        nucleo="v2",
        manual=False,
        con_herencia=True,
        nucleo_sin=("aprender",),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="sin_herencia",
        etiqueta="Sin herencia",
        tipo="ida",
        nucleo="v2",
        manual=False,
        con_herencia=False,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="anterior_con_herencia",
        etiqueta="IdA anterior (actual, contrato=2, sin manual), con herencia",
        tipo="ida",
        nucleo="actual",
        manual=False,
        con_herencia=True,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="anterior_sin_herencia",
        etiqueta="IdA anterior sin herencia",
        tipo="ida",
        nucleo="actual",
        manual=False,
        con_herencia=False,
        nucleo_sin=(),
        con_experiencia=True,
    ),
    ConfigCondicion(
        clave="azar_cuerpo",
        etiqueta="Azar con los actos del cuerpo",
        tipo="ida",
        nucleo="v2",
        manual=False,
        con_herencia=False,
        nucleo_sin=("s1", "s2", "s3", "aprender", "peligro"),
        con_experiencia=False,
    ),
    ConfigCondicion(
        clave="azar_nativo",
        etiqueta="Azar con las acciones nativas",
        tipo="nativo",
        nucleo="nativo",
        manual=False,
        con_herencia=False,
        nucleo_sin=(),
        con_experiencia=False,
    ),
)

POR_CLAVE: Dict[str, ConfigCondicion] = {c.clave: c for c in CONDICIONES_CONFIG}
TODAS_CONDICIONES: Tuple[str, ...] = tuple(c.clave for c in CONDICIONES_CONFIG)
CONDICIONES_SIN_MANUAL: Tuple[str, ...] = tuple(c.clave for c in CONDICIONES_CONFIG if c.clave != "ida_con_manual")


def asegurar_raiz_en_path(raiz: Path = RAIZ_REPO) -> None:
    s = str(raiz)
    if s not in sys.path:
        sys.path.insert(0, s)


def sello_codigo(raiz: Path = RAIZ_REPO) -> str:
    """SHA-256 conjunto de ida/, herramientas/ y tests/ (idéntico al arnés)."""
    asegurar_raiz_en_path(raiz)
    from herramientas.arnes.integridad import sha256_codigo

    return sha256_codigo(raiz)


def versiones_entorno() -> Dict[str, str]:
    """Versiones instaladas de Python y los paquetes de MiniHack."""
    salida: Dict[str, str] = {"python": sys.version.split()[0]}
    for pkg in PAQUETES_VERSION:
        try:
            mod = __import__(pkg)
            salida[pkg] = str(getattr(mod, "__version__", "desconocida"))
        except Exception as exc:
            salida[pkg] = f"ERROR: {exc}"
    return salida


def nombre_seguro(texto: str) -> str:
    """Convierte un nombre de tarea en un nombre de carpeta seguro."""
    return "".join(ch if ch.isalnum() or ch in ("-", "_", ".") else "_" for ch in texto)


def ruta_linaje(dir_salida: Path, tarea: str, condicion: str, semilla: int) -> Path:
    return dir_salida / "datos" / nombre_seguro(tarea) / condicion / f"semilla_{semilla}.json"


def ruta_checkpoint(dir_salida: Path, tarea: str, condicion: str, semilla: int) -> Path:
    return dir_salida / "datos" / nombre_seguro(tarea) / condicion / f"semilla_{semilla}.ckpt.json"


def ruta_manifiesto(dir_salida: Path) -> Path:
    return dir_salida / "manifiesto.json"


def escribir_json_atomico(ruta: Path, datos: Any) -> None:
    """Escribe JSON determinista (claves ordenadas, LF, UTF-8) de forma atómica."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    tmp = ruta.with_name(f"{ruta.name}.tmp.{os.getpid()}")
    texto = json.dumps(datos, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    tmp.write_text(texto, encoding="utf-8", newline="\n")
    os.replace(tmp, ruta)


def leer_json(ruta: Path) -> Any:
    return json.loads(ruta.read_text(encoding="utf-8"))


def parsear_semillas(spec: Sequence[str]) -> List[int]:
    """Acepta enteros sueltos ('46', '47') y rangos inclusivos ('6200-6219')."""
    resultado: List[int] = []
    for item in spec:
        for trozo in item.split(","):
            t = trozo.strip()
            if not t:
                continue
            if "-" in t and not t.startswith("-"):
                a_s, b_s = t.split("-", 1)
                a, b = int(a_s), int(b_s)
                if b < a:
                    raise ValueError(f"Rango de semillas invertido: {t!r}")
                resultado.extend(range(a, b + 1))
            else:
                resultado.append(int(t))
    if not resultado:
        raise ValueError("No se indicaron semillas.")
    if len(set(resultado)) != len(resultado):
        raise ValueError(f"Hay semillas repetidas: {resultado}")
    return resultado
