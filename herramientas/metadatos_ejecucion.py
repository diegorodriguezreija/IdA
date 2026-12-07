"""Metadatos de ejecución (commit git, estado del árbol y versiones) para herramientas de evaluación."""

import importlib.metadata
import platform
import subprocess
from typing import Any, Dict, Iterable, List, Optional

# Los resultados de las mediciones se escriben en datos/ mientras se mide: no cuentan para saber si el código del
# árbol es el del commit.
CARPETA_IGNORADA = "datos"


def ficheros_de_porcelain(salida: str) -> List[str]:
    """Rutas de ``git status --porcelain`` (v1), sin las que caen en ``datos/``. En un renombrado vale la de destino."""
    rutas: List[str] = []
    for linea in salida.splitlines():
        if len(linea) < 4:
            continue
        ruta = linea[3:].strip()
        if " -> " in ruta:
            ruta = ruta.split(" -> ", 1)[1]
        ruta = ruta.strip('"').replace("\\", "/")
        if ruta == CARPETA_IGNORADA or ruta.startswith(CARPETA_IGNORADA + "/"):
            continue
        rutas.append(ruta)
    return rutas


def metadatos_ejecucion(raiz: str, paquetes: Iterable[str]) -> Dict[str, Any]:
    """Devuelve el commit de HEAD, si el árbol está limpio (sin contar ``datos/``) y las versiones de Python y de los
    paquetes indicados. Si hay ficheros sin confirmar fuera de ``datos/``, su lista va en ``ficheros_sin_confirmar``."""
    commit: Optional[str] = None
    arbol_limpio: Optional[bool] = None
    sin_confirmar: List[str] = []
    try:
        res_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=raiz, capture_output=True, text=True, check=True
        )
        commit = res_commit.stdout.strip()
        res_estado = subprocess.run(
            ["git", "status", "--porcelain"], cwd=raiz, capture_output=True, text=True, check=True
        )
        sin_confirmar = ficheros_de_porcelain(res_estado.stdout)
        arbol_limpio = not sin_confirmar
    except (OSError, subprocess.CalledProcessError):
        pass

    versiones: Dict[str, Optional[str]] = {"python": platform.python_version()}
    for pkg in paquetes:
        try:
            versiones[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versiones[pkg] = None

    meta: Dict[str, Any] = {
        "commit": commit,
        "arbol_limpio": arbol_limpio,
        "versiones": versiones,
    }
    if sin_confirmar:
        meta["ficheros_sin_confirmar"] = sin_confirmar
    return meta
