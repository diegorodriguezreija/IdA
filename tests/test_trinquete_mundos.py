"""Test de trinquete de sobriedad (D18): las piezas propias de un mundo solo pueden disminuir."""

from typing import Any, List

import pytest

from ida.core.latido import Organismo
from ida.mundos import cargar
from ida.nucleo.azar import Azar
from ida.nucleo.linaje import Arquetipo
from ida.nucleo.memoria import Memoria
from ida.sistemas import crear_sistemas

LIMITE_PIEZAS_CRAFTER = 2


def _es_de_paquete(objeto: Any, paquete: str) -> bool:
    """Misma regla que ``herramientas/evaluar_crafter.py:es_de_paquete``."""
    modulo = type(objeto).__module__
    return modulo == paquete or modulo.startswith(paquete + ".")


def _piezas_montadas(org: Organismo) -> List[Any]:
    """Componentes (incluida preatención) y definiciones de estrategia montadas en ``org``."""
    defs = [
        d
        for s in org.sistemas
        for c in s.componentes()
        if c.tipo == "Estrategia" and hasattr(c, "catalogo")
        for d in c.catalogo.todas()
    ]
    return [*org.montados(), *defs]


def test_trinquete_piezas_propias_crafter():
    pytest.importorskip("crafter")
    clase_crafter = cargar("crafter")
    mundo = clase_crafter(ventana=0)
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(31))

    propias = [type(p).__name__ for p in _piezas_montadas(org) if _es_de_paquete(p, "ida.mundos.crafter")]
    n = len(propias)

    assert n <= LIMITE_PIEZAS_CRAFTER, (
        f"D18: las piezas propias de Crafter no pueden superar {LIMITE_PIEZAS_CRAFTER}; "
        f"hay {n}: {propias}"
    )
    assert n == LIMITE_PIEZAS_CRAFTER, f"baja el límite del trinquete a {n} (piezas actuales: {propias})"


LIMITE_PIEZAS_MINIGRID = 0   # G1 (docs/DISENO_MINIGRID.md): el trinquete de MiniGrid empieza en 0


def test_trinquete_piezas_propias_minigrid():
    pytest.importorskip("minigrid")
    mundo = cargar("minigrid")()
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(31))

    propias = [type(p).__name__ for p in _piezas_montadas(org) if _es_de_paquete(p, "ida.mundos.minigrid")]
    assert len(propias) <= LIMITE_PIEZAS_MINIGRID, (
        f"D18: las piezas propias de MiniGrid no pueden superar {LIMITE_PIEZAS_MINIGRID}; hay {len(propias)}: {propias}"
    )


LIMITE_PIEZAS_CAMARA = 0   # fase 1, bloque 1: la cámara operante empieza en 0 (solo un cuerpo con su Motor)


def test_trinquete_piezas_propias_camara():
    mundo = cargar("camara")()
    org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(31))

    propias = [type(p).__name__ for p in _piezas_montadas(org) if _es_de_paquete(p, "ida.mundos.camara")]
    assert len(propias) <= LIMITE_PIEZAS_CAMARA, (
        f"D18: las piezas propias de la cámara no pueden superar {LIMITE_PIEZAS_CAMARA}; hay {len(propias)}: {propias}"
    )


LIMITE_PIEZAS_MINIHACK = 0   # encargo 63: la prueba de generalidad no admite piezas propias (solo adaptador y Perfil)


def test_trinquete_piezas_propias_minihack():
    pytest.importorskip("minihack")
    for entorno in ("MiniHack-Room-Monster-15x15-v0", "MiniHack-KeyRoom-S5-v0"):
        mundo = cargar("minihack")(entorno=entorno)
        mundo.reiniciar(31)
        org = Organismo(mundo, crear_sistemas(), Arquetipo(), Memoria(), Azar(31))
        propias = [type(p).__name__ for p in _piezas_montadas(org) if _es_de_paquete(p, "ida.mundos.minihack")]
        mundo.cerrar()
        assert len(propias) <= LIMITE_PIEZAS_MINIHACK, (
            f"D18: las piezas propias de MiniHack no pueden superar {LIMITE_PIEZAS_MINIHACK}; hay {len(propias)}: {propias}"
        )
