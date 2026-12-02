"""Metadatos de ejecución (commit git, estado del árbol y versiones) para herramientas de evaluación."""

import importlib.metadata
import platform
import subprocess
from typing import Any, Dict, Iterable, Optional


def metadatos_ejecucion(raiz: str, paquetes: Iterable[str]) -> Dict[str, Any]:
    """Devuelve el commit de HEAD, si el árbol está limpio y las versiones de Python y los paquetes indicados."""
    commit: Optional[str] = None
    arbol_limpio: Optional[bool] = None
    try:
        res_commit = subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=raiz, capture_output=True, text=True, check=True
        )
        commit = res_commit.stdout.strip()
        res_estado = subprocess.run(
            ["git", "status", "--porcelain"], cwd=raiz, capture_output=True, text=True, check=True
        )
        arbol_limpio = res_estado.stdout.strip() == ""
    except (OSError, subprocess.CalledProcessError):
        pass

    versiones: Dict[str, Optional[str]] = {"python": platform.python_version()}
    for pkg in paquetes:
        try:
            versiones[pkg] = importlib.metadata.version(pkg)
        except importlib.metadata.PackageNotFoundError:
            versiones[pkg] = None

    return {
        "commit": commit,
        "arbol_limpio": arbol_limpio,
        "versiones": versiones,
    }
