"""Resolvedor de las gemelas: búsqueda en anchura con las reglas del mundo (``transicion``), sabiendo la variante y dónde está
todo. Da el número mínimo de acciones elementales. No es IdA: un individuo no sabe si su despensa abrirá ni ve la fruta."""

from __future__ import annotations

from typing import Callable, Dict, List, Optional, Tuple

from herramientas.gemelas.mundo import ACCIONES, DESPENSA, Estado, Mapa, cosa_en, transicion


def resolver(mapa: Mapa, inicial: Estado, apertura: Optional[int], meta: Callable[[Estado], bool]) -> Optional[List[str]]:
    """El plan más corto desde ``inicial`` hasta un estado que cumpla ``meta``, o None si no lo hay."""
    previo: Dict[Estado, Optional[Tuple[Estado, str]]] = {inicial: None}
    capa = [inicial]
    while capa:
        siguiente = []
        for e in capa:
            for accion in ACCIONES:
                nuevo = transicion(mapa, e, accion, apertura)
                if nuevo in previo:
                    continue
                previo[nuevo] = (e, accion)
                if meta(nuevo):
                    plan: List[str] = []
                    actual = nuevo
                    while (paso := previo[actual]) is not None:
                        actual = paso[0]
                        plan.append(paso[1])
                    return plan[::-1]
                if nuevo.comio is None:             # saciarse acaba el episodio: de ahí no se sigue
                    siguiente.append(nuevo)
        capa = siguiente
    return None


def ante_la_despensa(mapa: Mapa) -> Callable[[Estado], bool]:
    """La meta «con la llave en la mano y de cara a la despensa»: el siguiente ``usar`` es un uso con la llave."""
    return lambda e: e.llave and cosa_en(mapa, e, e.delante) == DESPENSA
