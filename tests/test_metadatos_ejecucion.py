"""arbol_limpio ignora datos/ y la cabecera guarda los ficheros sin confirmar de fuera de datos/."""

import os
import subprocess
import sys

import pytest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, RAIZ)

from herramientas.metadatos_ejecucion import ficheros_de_porcelain, metadatos_ejecucion  # noqa: E402


def test_porcelain_ignora_datos():
    salida = "?? datos/evaluacion/x.json\n M datos/equivalencia/a.json\n?? datos/\n"
    assert ficheros_de_porcelain(salida) == []


def test_porcelain_lista_lo_de_fuera_de_datos():
    salida = " M ida/core/latido.py\n?? datos/x.json\nR  viejo.py -> herramientas/nuevo.py\n?? datosx/y.py\n"
    assert ficheros_de_porcelain(salida) == ["ida/core/latido.py", "herramientas/nuevo.py", "datosx/y.py"]


def _git(cwd: str, *args: str) -> None:
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_metadatos_en_repositorio_temporal(tmp_path):
    try:
        _git(str(tmp_path), "init", "-q")
    except (OSError, subprocess.CalledProcessError):
        pytest.skip("git no disponible")
    _git(str(tmp_path), "-c", "user.name=t", "-c", "user.email=t@t", "commit", "-q", "--allow-empty", "-m", "c")
    (tmp_path / "datos").mkdir()
    (tmp_path / "datos" / "r.json").write_text("{}")
    meta = metadatos_ejecucion(str(tmp_path), ())
    assert meta["arbol_limpio"] is True
    assert "ficheros_sin_confirmar" not in meta
    (tmp_path / "codigo.py").write_text("x = 1\n")
    meta = metadatos_ejecucion(str(tmp_path), ())
    assert meta["arbol_limpio"] is False
    assert meta["ficheros_sin_confirmar"] == ["codigo.py"]
