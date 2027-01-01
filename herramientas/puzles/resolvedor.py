"""Resolvedor de los puzles: búsqueda en anchura con el mapa completo a la vista. Da el número mínimo de acciones de
MiniGrid hasta la meta. No es IdA ni una referencia de lo que puede hacer un agente que solo ve 7 × 7 casillas.

El estado es (posición, dirección, mano, objetos sueltos, puertas abiertas). Se dejan fuera las acciones que nunca acortan
el camino: no hacer nada, cerrar una puerta abierta y avanzar contra algo que no se pisa.
``prohibido`` quita interacciones, para comprobar qué hace falta en cada puzle: «coger:key», «coger:key:red»,
«coger:ball», «usar:box», «usar:door»... Vale también «coger» (nada se coge).
"""

from __future__ import annotations

from typing import Any, Dict, FrozenSet, List, Optional, Tuple

Pos = Tuple[int, int]
Objeto = Tuple[str, str, Any]                     # tipo, color, contenido (otro Objeto o None)
Estado = Tuple[int, int, int, Optional[Objeto], FrozenSet[Tuple[Pos, Objeto]], FrozenSet[Pos]]

IZQUIERDA, DERECHA, AVANZAR, COGER, SOLTAR, USAR = range(6)
VECTORES = ((1, 0), (0, 1), (-1, 0), (0, -1))


def _objeto(obj: Any) -> Objeto:
    dentro = getattr(obj, "contains", None)
    return str(obj.type), str(obj.color), _objeto(dentro) if dentro is not None else None


class Modelo:
    """Las reglas de MiniGrid (``MiniGridEnv.step`` y ``WorldObj.toggle``) sobre estados inmutables."""

    def __init__(self, env: Any, prohibido: Tuple[str, ...] = ()) -> None:
        base = env.unwrapped
        self.prohibido = frozenset(prohibido)
        self.paredes, self.puertas = set(), {}     # type: ignore[var-annotated]
        sueltos, abiertas = [], []
        for x in range(base.width):
            for y in range(base.height):
                obj = base.grid.get(x, y)
                if obj is None:
                    continue
                if obj.type == "wall":
                    self.paredes.add((x, y))
                elif obj.type == "door":
                    if not obj.is_open and not obj.is_locked:
                        raise ValueError("el modelo solo cubre puertas abiertas o cerradas con llave")
                    self.puertas[(x, y)] = str(obj.color)
                    if obj.is_open:
                        abiertas.append((x, y))
                else:
                    sueltos.append(((x, y), _objeto(obj)))
        x, y = (int(v) for v in base.agent_pos)
        mano = _objeto(base.carrying) if base.carrying is not None else None
        self.inicial: Estado = (x, y, int(base.agent_dir), mano, frozenset(sueltos), frozenset(abiertas))

    def _vetado(self, verbo: str, obj: Objeto) -> bool:
        return bool(self.prohibido & {verbo, f"{verbo}:{obj[0]}", f"{verbo}:{obj[0]}:{obj[1]}"})

    def sucesores(self, e: Estado) -> List[Tuple[int, Estado, bool]]:
        """(acción, estado, si llega a la meta) de cada acción que cambia algo."""
        x, y, d, mano, sueltos, abiertas = e
        salida = [(IZQUIERDA, (x, y, (d - 1) % 4, mano, sueltos, abiertas), False),
                  (DERECHA, (x, y, (d + 1) % 4, mano, sueltos, abiertas), False)]
        f = (x + VECTORES[d][0], y + VECTORES[d][1])
        if f in self.paredes:
            return salida
        if f in self.puertas:
            color = self.puertas[f]
            if f in abiertas:
                salida.append((AVANZAR, (f[0], f[1], d, mano, sueltos, abiertas), False))
            elif mano is not None and mano[:2] == ("key", color) and not self._vetado("usar", ("door", color, None)):
                salida.append((USAR, (x, y, d, mano, sueltos, abiertas | {f}), False))
            return salida
        obj = next((o for p, o in sueltos if p == f), None)
        if obj is None:
            salida.append((AVANZAR, (f[0], f[1], d, mano, sueltos, abiertas), False))
            if mano is not None:
                salida.append((SOLTAR, (x, y, d, None, sueltos | {(f, mano)}, abiertas), False))
            return salida
        if obj[0] == "goal":
            salida.append((AVANZAR, (f[0], f[1], d, mano, sueltos, abiertas), True))
            return salida
        resto = sueltos - {(f, obj)}
        if mano is None and not self._vetado("coger", obj):
            salida.append((COGER, (x, y, d, obj, resto, abiertas), False))
        if obj[0] == "box" and not self._vetado("usar", obj):
            salida.append((USAR, (x, y, d, mano, resto | {(f, obj[2])} if obj[2] else resto, abiertas), False))
        return salida


def resolver(env: Any, prohibido: Tuple[str, ...] = ()) -> Optional[List[int]]:
    """El plan más corto desde el estado actual de ``env`` (que no se toca), o None si no hay ninguno."""
    modelo = Modelo(env, prohibido)
    previo: Dict[Estado, Optional[Tuple[Estado, int]]] = {modelo.inicial: None}
    capa = [modelo.inicial]
    while capa:
        siguiente = []
        for e in capa:
            for accion, nuevo, meta in modelo.sucesores(e):
                if meta:
                    plan, actual = [accion], e
                    while (paso := previo[actual]) is not None:
                        actual = paso[0]
                        plan.append(paso[1])
                    return plan[::-1]
                if nuevo not in previo:
                    previo[nuevo] = (e, accion)
                    siguiente.append(nuevo)
        capa = siguiente
    return None
