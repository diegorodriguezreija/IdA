"""Integridad de ficheros protegidos, sello de ``comprobar``, hash de retenidas y turnos de máquina."""

from __future__ import annotations

import hashlib
import json
import os
import time
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Tuple

IGNORAR_PARTES = {"__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache"}
IGNORAR_SUFIJOS = (".pyc", ".pyo")


def leer_normalizado(ruta: Path) -> bytes:
    """Lee un fichero sustituyendo ``\\r\\n`` por ``\\n`` para que Windows y WSL den el mismo hash."""
    return ruta.read_bytes().replace(b"\r\n", b"\n")


def sha256_fichero(ruta: Path) -> str:
    return hashlib.sha256(leer_normalizado(ruta)).hexdigest()


def _es_ignorado(ruta_rel: Path) -> bool:
    if any(p in IGNORAR_PARTES for p in ruta_rel.parts):
        return True
    return ruta_rel.name.endswith(IGNORAR_SUFIJOS)


def listar_ficheros(raiz: Path, carpetas: Sequence[str]) -> List[Path]:
    """Lista ficheros relativos bajo ``carpetas``, ordenados por ruta POSIX."""
    salida: List[Path] = []
    for carpeta in carpetas:
        base = raiz / carpeta
        if not base.exists():
            continue
        if base.is_file():
            rel = base.relative_to(raiz)
            if not _es_ignorado(rel):
                salida.append(rel)
            continue
        for p in base.rglob("*"):
            if p.is_file():
                rel = p.relative_to(raiz)
                if not _es_ignorado(rel):
                    salida.append(rel)
    salida.sort(key=lambda r: r.as_posix())
    return salida


def sha256_codigo(raiz: Path, carpetas: Sequence[str] = ("ida", "herramientas", "tests")) -> str:
    """SHA-256 conjunto de ``ida/``, ``herramientas/`` y ``tests/`` con finales de línea normalizados."""
    h = hashlib.sha256()
    for rel in listar_ficheros(raiz, carpetas):
        h.update(rel.as_posix().encode("utf-8"))
        h.update(b"\0")
        h.update(leer_normalizado(raiz / rel))
        h.update(b"\0")
    return h.hexdigest()


def _es_test_nucleo_v2(ruta_rel: Path) -> bool:
    return (
        len(ruta_rel.parts) == 2
        and ruta_rel.parts[0] == "tests"
        and ruta_rel.name.startswith("test_nucleo_v2")
        and ruta_rel.name.endswith(".py")
    )


def ficheros_protegidos_actuales(raiz: Path) -> List[Path]:
    """Protegidos: ``herramientas/arnes/`` (incluye ``paradas.toml``), ``ida/mundos/`` y tests existentes (salvo ``tests/test_nucleo_v2*.py``)."""
    return [r for r in listar_ficheros(raiz, ("herramientas/arnes", "ida/mundos", "tests")) if not _es_test_nucleo_v2(r)]


def generar_protegidos(raiz: Path, salida: Path) -> Dict[str, str]:
    """Escribe ``protegidos.sha256`` con formato ``<sha256>  <ruta_posix>``."""
    registros: Dict[str, str] = {}
    lineas: List[str] = []
    for rel in ficheros_protegidos_actuales(raiz):
        digest = sha256_fichero(raiz / rel)
        clave = rel.as_posix()
        registros[clave] = digest
        lineas.append(f"{digest}  {clave}\n")
    salida.parent.mkdir(parents=True, exist_ok=True)
    salida.write_text("".join(lineas), encoding="utf-8", newline="\n")
    return registros


def leer_manifiesto_sha256(ruta: Path) -> Dict[str, str]:
    """Lee un fichero ``<sha256>  <ruta>``."""
    registros: Dict[str, str] = {}
    for linea in ruta.read_text(encoding="utf-8").splitlines():
        texto = linea.strip()
        if not texto or texto.startswith("#"):
            continue
        partes = texto.split(None, 1)
        if len(partes) != 2:
            raise ValueError(f"Línea mal formada en {ruta}: {linea!r}")
        registros[partes[1].strip()] = partes[0].strip().lower()
    return registros


def verificar_protegidos(raiz: Path, ruta_sha256: Path) -> Tuple[bool, List[str]]:
    """Comprueba los ficheros protegidos contra ``protegidos.sha256``.

    Los tests nuevos (ficheros en ``tests/`` no listados) se admiten.
    Los cambios, borrados o ficheros añadidos en ``herramientas/arnes/`` o ``ida/mundos/`` fallan.
    """
    if not ruta_sha256.exists():
        return False, [f"Falta el fichero de hashes protegidos: {ruta_sha256}"]
    esperados = leer_manifiesto_sha256(ruta_sha256)
    errores: List[str] = []

    for rel_posix, digest_esperado in esperados.items():
        objetivo = raiz / rel_posix
        if not objetivo.exists():
            errores.append(f"Protegido ausente: {rel_posix}")
            continue
        digest_actual = sha256_fichero(objetivo)
        if digest_actual != digest_esperado:
            errores.append(f"Protegido modificado: {rel_posix}")

    # En herramientas/arnes/ e ida/mundos/ tampoco se permiten ficheros nuevos no registrados
    for rel in listar_ficheros(raiz, ("herramientas/arnes", "ida/mundos")):
        clave = rel.as_posix()
        if clave not in esperados:
            errores.append(f"Fichero no registrado en carpeta protegida: {clave}")

    return (len(errores) == 0), errores


def ruta_sello(dir_estado: Path) -> Path:
    return dir_estado / "sello.json"


def guardar_sello(
    dir_estado: Path,
    sha256: str,
    completo: bool,
    checks: Dict[str, Any],
    ok: bool,
) -> Path:
    dir_estado.mkdir(parents=True, exist_ok=True)
    datos = {
        "sha256": sha256,
        "completo": bool(completo),
        "ok": bool(ok),
        "fecha": time.strftime("%Y-%m-%d %H:%M:%S"),
        "checks": checks,
    }
    destino = ruta_sello(dir_estado)
    destino.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return destino


def cargar_sello(dir_estado: Path) -> Optional[Dict[str, Any]]:
    p = ruta_sello(dir_estado)
    if not p.exists():
        return None
    return dict(json.loads(p.read_text(encoding="utf-8")))


def verificar_sello(
    raiz: Path,
    dir_estado: Path,
    *,
    exigir_completo: bool = False,
) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Comprueba que el sello existe, pasó y corresponde exactamente al código actual."""
    sello = cargar_sello(dir_estado)
    if sello is None:
        return False, "No hay sello de comprobación. Ejecuta `python -m herramientas.arnes comprobar` en Windows.", None
    if not sello.get("ok"):
        return False, "El último `comprobar` falló. Corrige los errores y vuelve a ejecutar `comprobar`.", sello
    actual = sha256_codigo(raiz)
    if sello.get("sha256") != actual:
        return False, "El código cambió después del último `comprobar`. Vuelve a ejecutar `comprobar` en Windows.", sello
    if exigir_completo and not sello.get("completo"):
        return False, "Falta el sello de `comprobar --completo` para este mismo código.", sello
    return True, "OK", sello


def escribir_hash_retenidas(ruta_retenidas: Path, ruta_sha256: Path) -> str:
    """Guarda solo el SHA-256 (normalizado) de ``retenidas.toml`` en ``docs/arnes/retenidas.sha256``."""
    digest = sha256_fichero(ruta_retenidas)
    ruta_sha256.parent.mkdir(parents=True, exist_ok=True)
    ruta_sha256.write_text(f"{digest}\n", encoding="utf-8", newline="\n")
    return digest


def verificar_hash_retenidas(ruta_retenidas: Path, ruta_sha256: Path) -> Tuple[bool, str]:
    if not ruta_sha256.exists():
        return False, f"Falta el compromiso de retenidas: {ruta_sha256}"
    if not ruta_retenidas.exists():
        return False, "No existe el fichero indicado por IDA_RETENIDAS."
    esperado = ruta_sha256.read_text(encoding="utf-8").strip().split()[0].lower()
    actual = sha256_fichero(ruta_retenidas)
    if actual != esperado:
        return False, "El SHA-256 del fichero de retenidas no coincide con docs/arnes/retenidas.sha256."
    return True, "OK"


class ErrorTurnoMaquina(RuntimeError):
    """Se agotó la espera por ``OCUPADO.txt``."""


class TurnoMaquina:
    """Coordina ``OCUPADO.txt`` en la carpeta temporal del proyecto para no solapar mediciones y suites."""

    def __init__(
        self,
        dir_tmp: Path,
        etiqueta: str = "arnes",
        espera_max_s: float = 45 * 60,
        intervalo_s: float = 5.0,
    ) -> None:
        self.dir_tmp = Path(dir_tmp)
        self.fichero = self.dir_tmp / "OCUPADO.txt"
        self.etiqueta = etiqueta
        self.espera_max_s = espera_max_s
        self.intervalo_s = intervalo_s
        self._adquirido = False

    def __enter__(self) -> "TurnoMaquina":
        self.dir_tmp.mkdir(parents=True, exist_ok=True)
        inicio = time.monotonic()
        while True:
            try:
                fd = os.open(str(self.fichero), os.O_CREAT | os.O_EXCL | os.O_WRONLY)
                with os.fdopen(fd, "w", encoding="utf-8") as f:
                    f.write(f"{self.etiqueta} pid={os.getpid()} {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                self._adquirido = True
                return self
            except FileExistsError:
                if time.monotonic() - inicio >= self.espera_max_s:
                    raise ErrorTurnoMaquina(
                        f"OCUPADO.txt sigue presente tras {int(self.espera_max_s // 60)} min en {self.fichero}"
                    ) from None
                time.sleep(self.intervalo_s)

    def __exit__(self, exc_type: Any, exc: Any, tb: Any) -> None:
        if self._adquirido:
            try:
                self.fichero.unlink(missing_ok=True)
            finally:
                self._adquirido = False


def nombres_en_texto(texto: str, nombres: Iterable[str]) -> List[str]:
    """Devuelve los nombres presentes en ``texto`` (útil para comprobar que no se filtran retenidas)."""
    t_low = texto.lower()
    return [n for n in nombres if n and n.lower() in t_low]
