"""El terreno de la cuadrícula (D29): lo que el ``Repertorio`` recuerda de esta vida, para planear (``Cuerpo.terreno``).

Es una biblioteca del cuerpo, no un Componente: no decide ni aprende. Los caminos se buscan solo si se piden."""

import heapq
from collections import deque
from functools import cached_property
from typing import Any, Collection, Deque, Dict, List, Optional, Set, Tuple

from ida.nucleo.mundo import Terreno
from ida.cuerpos.cuadricula.core.sentir.repertorio import DIRECCIONES, Repertorio, _id
from ida.cuerpos.cuadricula.geometria import Pos, pos_de


def _vecinas(p: Pos) -> List[Pos]:
    return [(p[0] + d[0], p[1] + d[1]) for d in DIRECCIONES]


class TerrenoCuadricula(Terreno):
    COSTE_ABRIR = 4      # en pasos: cruzar una cosa que se sabe abrir
    COSTE_SIN_VER = 3    # en pasos: cruzar una casilla nunca vista

    def __init__(self, rep: Repertorio, aqui: Pos) -> None:
        self._rep = rep
        self.aqui = aqui
        self.cosas = dict(rep.cosas)
        self.actos = [(nombre, verbo) for nombre, verbo, _ in rep.motor.actos_sobre_cosa()] if rep.motor is not None else []   # type: ignore[attr-defined]
        self._datos = dict(rep.datos)
        self._malas = set(rep.malas)
        self._abiertas = rep._libres(aqui)
        self._libres = self._abiertas - self._malas - {p for p, (_, agente) in self.cosas.items() if agente}

    def cerrada(self, p: Any) -> bool:
        return p not in self._abiertas

    def pisable(self, p: Any) -> bool:
        return p in self._libres

    def peligrosa(self, p: Any) -> bool:
        return p in self._malas

    def datos(self, p: Any) -> Dict[str, Any]:
        return self._datos.get(p, {})

    def sitio(self, objetivo: str) -> Optional[Pos]:
        return pos_de(objetivo)

    # --- caminos --------------------------------------------------------------------------------------------------------
    @cached_property
    def _rutas(self) -> Tuple[Dict[Pos, int], Dict[Pos, Pos]]:
        """Pasos hasta cada casilla a la que se llega por lo pisable, y desde cuál se entra en ella."""
        pasos, previa = {self.aqui: 0}, {}
        cola: Deque[Pos] = deque([self.aqui])
        while cola:
            p = cola.popleft()
            for n in _vecinas(p):
                if n in self._libres and n not in pasos:
                    pasos[n], previa[n] = pasos[p] + 1, p
                    cola.append(n)
        return pasos, previa

    def _junto(self, p: Pos) -> Optional[Tuple[int, Pos]]:
        pasos = self._rutas[0]
        return min(((pasos[n], n) for n in _vecinas(p) if n in pasos), default=None)

    def pasos(self, p: Any) -> Optional[int]:
        j = self._junto(p)
        return j[0] if j is not None else None

    def hacia(self, p: Any) -> str:
        j = self._junto(p)
        if j is None:
            return ""
        n, previa = j[1], self._rutas[1]
        while n in previa and previa[n] != self.aqui:
            n = previa[n]
        return _id("celda", n)

    def sobre(self, p: Any) -> str:
        return _id(self.cosas[p][0], p) if p in self.cosas else ""

    def queda_por_ver(self) -> bool:
        return any(p not in self._rep.pisado and any(n not in self._rep.mapa for n in _vecinas(p)) for p in self._rutas[0])

    def esconde(self, p: Any) -> bool:
        mapa, pasos = self._rep.mapa, self._rutas[0]
        return any(n not in pasos and (n not in mapa or mapa[n] in self._rep.pasables) for n in _vecinas(p))

    def estorbo(self, metas: Collection[Any], abribles: Collection[str]) -> Optional[Tuple[str, Any]]:
        """Dijkstra por lo visto y una casilla más allá: lo pisable cuesta 1, lo que se sabe abrir ``COSTE_ABRIR`` y lo nunca
        visto ``COSTE_SIN_VER``."""
        mapa = self._rep.mapa
        if not mapa:
            return None
        xs, ys = [p[0] for p in mapa], [p[1] for p in mapa]
        x0, x1, y0, y1 = min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1
        cola: List[Tuple[int, int, Pos, Optional[Tuple[str, Any]]]] = [(0, 0, self.aqui, None)]
        hechas: Set[Pos] = set()
        orden = 0       # a igual coste, lo primero que se encontró
        while cola:
            coste, _, p, primero = heapq.heappop(cola)
            if p in hechas:
                continue
            hechas.add(p)
            if p in metas:
                return primero
            for n in _vecinas(p):
                if n in hechas or not (x0 <= n[0] <= x1 and y0 <= n[1] <= y1):
                    continue
                corta: Optional[Tuple[str, Any]] = None
                paso = 1
                if n not in metas and n not in self._libres:
                    cosa = self.cosas.get(n)
                    if cosa is not None and not cosa[1] and n not in self._malas and cosa[0] in abribles:
                        paso, corta = self.COSTE_ABRIR, ("cosa", n)
                    elif n not in mapa:
                        paso, corta = self.COSTE_SIN_VER, ("sin ver", n)
                    else:
                        continue
                orden += 1
                heapq.heappush(cola, (coste + paso, orden, n, primero or corta))
        return None
