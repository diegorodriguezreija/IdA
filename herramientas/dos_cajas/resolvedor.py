"""Resolvedor de las dos cajas: búsqueda en anchura con las reglas del mundo (``transicion``), sabiendo qué hay en cada caja.
Da el número mínimo de acciones elementales. No es IdA: un individuo sin experiencia no sabe qué caja abrir."""

from __future__ import annotations

from typing import Dict, List, Optional, Tuple

from herramientas.dos_cajas.mundo import ACCIONES, Estado, acabado, transicion


def resolver(inicial: Estado, tipo: str, contenido: Dict[str, str], vetada: Optional[str] = None) -> Optional[List[str]]:
    """El plan más corto hasta el fin del episodio, o None si no lo hay. ``vetada``: una caja que no se puede abrir."""
    previo: Dict[Estado, Optional[Tuple[Estado, str]]] = {inicial: None}
    capa = [inicial]
    while capa:
        siguiente = []
        for e in capa:
            for accion in ACCIONES:
                if accion == "usar" and vetada is not None and e.en(e.delante) == vetada:
                    continue
                nuevo = transicion(e, accion, tipo, contenido)
                if nuevo in previo:
                    continue
                previo[nuevo] = (e, accion)
                if acabado(nuevo, tipo):
                    plan: List[str] = []
                    actual = nuevo
                    while (paso := previo[actual]) is not None:
                        actual = paso[0]
                        plan.append(paso[1])
                    return plan[::-1]
                siguiente.append(nuevo)
        capa = siguiente
    return None
