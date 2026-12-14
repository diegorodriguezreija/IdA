"""Lectura y escritura de los JSON de las herramientas (política de datos, 6/12/2026).

- Los JSON de episodios (los que guardan una fila por episodio o por vida: ``evaluar_minigrid.py``,
  ``evaluar_crafter.py``, ``benchmark.py`` y los diagnósticos) se escriben comprimidos, en ``.json.gz``, con gzip
  reproducible: sin nombre de fichero ni fecha en la cabecera (``mtime`` 0), así que el mismo contenido da los mismos
  bytes. ``escribir_episodios`` añade ``.gz`` a una ruta que acaba en ``.json`` y devuelve la ruta escrita.
- Los resúmenes (``.md`` y JSON de resumen) siguen sin comprimir: no pasan por aquí.
- ``leer_json`` lee los dos formatos: reconoce gzip por sus dos primeros bytes (no por la extensión) y, si la ruta pedida
  no existe pero sí ``ruta + ".gz"``, lee esa; si existen las dos, la más reciente (``ruta_existente``). Así las
  herramientas que leen siguen aceptando las rutas de siempre.

Los ficheros que ya existen no se comprimen ni se mueven.
"""

import gzip
import io
import json
import os
from typing import Any, Iterator, Optional

MAGIA_GZIP = b"\x1f\x8b"
NIVEL = 9


def ruta_existente(ruta: str) -> str:
    """La ruta que hay en disco. Si solo existe ``ruta`` o solo ``ruta + ".gz"``, esa. Si existen las dos (un ``.json``
    viejo sin comprimir y el ``.json.gz`` que acaba de escribir ``escribir_episodios``), la modificada más tarde; si
    tienen la misma fecha, el ``.gz``, que es lo que escriben las herramientas. Si no existe ninguna, ``ruta`` (y abrirla
    dará el error de siempre)."""
    comprimida = ruta + ".gz"
    if not os.path.exists(comprimida):
        return ruta
    if not os.path.exists(ruta):
        return comprimida
    return ruta if os.path.getmtime(ruta) > os.path.getmtime(comprimida) else comprimida


def es_gzip(ruta: str) -> bool:
    with open(ruta, "rb") as f:
        return f.read(2) == MAGIA_GZIP


def abrir_texto(ruta: str) -> io.TextIOBase:
    """Abre para leer un fichero de texto (JSON o JSONL), comprimido o no."""
    real = ruta_existente(ruta)
    if es_gzip(real):
        return io.TextIOWrapper(gzip.open(real, "rb"), encoding="utf-8")
    return open(real, encoding="utf-8")


def leer_json(ruta: str) -> Any:
    """Lee un JSON de ``.json`` o ``.json.gz`` (ver el docstring del módulo)."""
    with abrir_texto(ruta) as f:
        return json.load(f)


def lineas(ruta: str) -> Iterator[str]:
    """Las líneas de un JSONL, comprimido o no."""
    with abrir_texto(ruta) as f:
        yield from f


def nombre_base(ruta: str) -> str:
    """El nombre del fichero sin carpeta ni extensión (``.json``, ``.jsonl`` y su ``.gz``): ``x.json.gz`` da ``x``."""
    nombre = os.path.basename(ruta)
    for ext in (".json.gz", ".jsonl.gz", ".json", ".jsonl", ".gz"):
        if nombre.endswith(ext):
            return nombre[: -len(ext)]
    return os.path.splitext(nombre)[0]


def ruta_episodios(ruta: str) -> str:
    """La ruta con la que se guarda un JSON de episodios: ``.json`` pasa a ``.json.gz``; otra extensión, igual."""
    return ruta + ".gz" if ruta.endswith(".json") else ruta


def escribir_episodios(ruta: str, datos: Any, aviso: bool = True, **opciones_json: Any) -> str:
    """Escribe ``datos`` en ``ruta_episodios(ruta)`` como JSON en gzip reproducible (``mtime`` 0, sin nombre en la
    cabecera) y devuelve la ruta escrita. ``opciones_json`` pasa a ``json.dump`` (``indent``, ``ensure_ascii``,
    ``default``...). Si ya había un ``.json`` sin comprimir con ese nombre, no lo toca y lo avisa: las lecturas por esa ruta
    leerían el viejo."""
    real = ruta_episodios(ruta)
    carpeta = os.path.dirname(os.path.abspath(real))
    os.makedirs(carpeta, exist_ok=True)
    texto = json.dumps(datos, **opciones_json).encode("utf-8")
    with open(real, "wb") as crudo:
        with gzip.GzipFile(filename="", mode="wb", fileobj=crudo, compresslevel=NIVEL, mtime=0) as gz:
            gz.write(texto)
    if aviso and real != ruta and os.path.exists(ruta):
        print(f"Aviso: ya existe {ruta} sin comprimir; los datos nuevos están en {real}")
    return real


def tamano_sin_comprimir(ruta: str) -> Optional[int]:
    """Bytes del JSON sin comprimir (para estimar la razón de compresión), o None si no se puede leer."""
    try:
        with abrir_texto(ruta) as f:
            return len(f.read().encode("utf-8"))
    except OSError:
        return None
