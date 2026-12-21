"""Agente de techo para MiniGrid: encadena subobjetivos (obstáculo → llave → puerta → objetivo).

Cubre ``BlockedUnlockPickup``, ``UnlockPickup`` y ``ObstructedMaze-1Dl`` usando solo
``MundoMiniGrid`` y sus observaciones en el marco propio del cuerpo (sin leer ``env.grid``).
"""

from __future__ import annotations

import collections
import random
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.minigrid.adaptador import MundoMiniGrid
from ida.nucleo.mundo import Observacion

Pos = Tuple[int, int]
DIRECCIONES: Tuple[Pos, ...] = ((1, 0), (0, 1), (-1, 0), (0, -1))
TRANSITABLES_CLASE: Set[str] = {"vacio", "baldosa", "meta"}


def _pos_propia(obs: Observacion) -> Pos:
    partes = obs.ubicacion.split("_")
    if len(partes) == 3 and partes[0] == "celda":
        return (int(partes[1]), int(partes[2]))
    return (0, 0)


def _giro_hacia(actual: Pos, objetivo: Pos) -> str:
    idx_a = DIRECCIONES.index(actual)
    idx_o = DIRECCIONES.index(objetivo)
    diff = (idx_o - idx_a) % 4
    if diff == 1:
        return "right"
    return "left"


def _bfs(inicio: Pos, metas: Set[Pos], caminables: Set[Pos]) -> Optional[List[Pos]]:
    if inicio in metas:
        return [inicio]
    cola: collections.deque[List[Pos]] = collections.deque([[inicio]])
    vistos: Set[Pos] = {inicio}
    while cola:
        camino = cola.popleft()
        u = camino[-1]
        for dx, dy in DIRECCIONES:
            v = (u[0] + dx, u[1] + dy)
            if v in vistos:
                continue
            if v in metas:
                return camino + [v]
            if v in caminables:
                vistos.add(v)
                cola.append(camino + [v])
    return None


class AgenteSubobjetivosMiniGrid:
    """Encadena subobjetivos con memoria local de casillas y objetos observados."""

    def __init__(self, objetivo_clase: str = "caja", semilla: int = 0) -> None:
        self.objetivo_clase = objetivo_clase
        self.rng = random.Random(semilla)
        self.casillas: Dict[Pos, str] = {}
        self.objetos: Dict[Pos, Tuple[str, Optional[str]]] = {}  # pos -> (clase, estado)
        self.visitadas: Set[Pos] = set()

    def _actualizar_mapa(self, obs: Observacion, pos: Pos) -> None:
        self.visitadas.add(pos)
        vistas = (obs.cuerpo or {}).get("casillas") or {}
        for k, v in vistas.items():
            p = (int(k[0]), int(k[1]))
            self.casillas[p] = str(v)
            if p in self.objetos:
                del self.objetos[p]
        for e in obs.entidades:
            if e.rasgos.get("lugar", 0.0) >= 0.5:
                continue
            ep = e.datos.get("pos")
            if isinstance(ep, (list, tuple)) and len(ep) == 2:
                p = (int(ep[0]), int(ep[1]))
                estado = e.datos.get("estado")
                self.objetos[p] = (e.clase, str(estado) if estado is not None else None)

    def _caminables(self) -> Set[Pos]:
        res: Set[Pos] = set()
        for p, c in self.casillas.items():
            if c in TRANSITABLES_CLASE:
                res.add(p)
            elif c == "puerta":
                obj = self.objetos.get(p)
                if obj is not None and obj[1] == "abierta":
                    res.add(p)
        return res

    def _ir_junto_y(self, pos: Pos, orient: Pos, blanco: Pos, accion: str) -> Optional[str]:
        if abs(pos[0] - blanco[0]) + abs(pos[1] - blanco[1]) == 1:
            deseada = (blanco[0] - pos[0], blanco[1] - pos[1])
            if orient == deseada:
                return accion
            return _giro_hacia(orient, deseada)
        caminables = self._caminables() | {pos}
        adyacentes = {
            (blanco[0] + dx, blanco[1] + dy)
            for dx, dy in DIRECCIONES
            if (blanco[0] + dx, blanco[1] + dy) in caminables
        }
        if not adyacentes:
            return None
        camino = _bfs(pos, adyacentes, caminables)
        if camino is None or len(camino) < 2:
            return None
        sig = camino[1]
        deseada = (sig[0] - pos[0], sig[1] - pos[1])
        if orient == deseada:
            return "forward"
        return _giro_hacia(orient, deseada)

    def _obstaculo_de_puerta(self, puerta: Pos) -> Optional[Pos]:
        caminables = self._caminables()
        for dx, dy in DIRECCIONES:
            v = (puerta[0] + dx, puerta[1] + dy)
            obj = self.objetos.get(v)
            if obj is not None and obj[0] in {"bola", "caja"}:
                # Si la puerta no tiene otra casilla libre en este lado, el objeto la bloquea
                libres = [
                    (puerta[0] + ax, puerta[1] + ay)
                    for ax, ay in DIRECCIONES
                    if (puerta[0] + ax, puerta[1] + ay) in caminables
                ]
                if not libres or v not in caminables:
                    return v
        return None

    def _soltar_en_hueco(self, pos: Pos, orient: Pos, evitar: Set[Pos]) -> Optional[str]:
        caminables = self._caminables()
        for dx, dy in DIRECCIONES:
            v = (pos[0] + dx, pos[1] + dy)
            if v in caminables and v not in evitar and v not in self.objetos:
                if orient == (dx, dy):
                    return "drop"
                return _giro_hacia(orient, (dx, dy))
        return None

    def decidir(self, obs: Observacion) -> str:
        pos = _pos_propia(obs)
        orient_raw = (obs.cuerpo or {}).get("orientacion", (1, 0))
        orient: Pos = (int(orient_raw[0]), int(orient_raw[1]))
        self._actualizar_mapa(obs, pos)
        inv = {k: float(v) for k, v in (obs.inventario or {}).items() if float(v) > 0}
        lleva = next(iter(inv), None)

        puertas_llave = [p for p, (c, _) in self.objetos.items() if c == "puerta_con_llave"]
        puertas_cerradas = [p for p, (c, est) in self.objetos.items() if c == "puerta" and est == "cerrada"]
        llaves = [p for p, (c, _) in self.objetos.items() if c == "llave"]
        objetivos = [p for p, (c, _) in self.objetos.items() if c == self.objetivo_clase]
        cajas_extra = [p for p, (c, _) in self.objetos.items() if c == "caja" and self.objetivo_clase != "caja"]

        # 1. Si el objetivo está alcanzable (sin puerta bloqueando): soltar lo llevado y cogerlo
        for obj_pos in objetivos:
            if lleva is not None:
                acc = self._soltar_en_hueco(pos, orient, {obj_pos})
                if acc is not None:
                    return acc
            acc = self._ir_junto_y(pos, orient, obj_pos, "pickup")
            if acc is not None:
                return acc

        # 2. Si hay una puerta con llave bloqueada por un obstáculo (BlockedUnlockPickup)
        for p_llave in puertas_llave:
            obst = self._obstaculo_de_puerta(p_llave)
            if obst is not None:
                if lleva is not None and lleva != "bola":
                    acc = self._soltar_en_hueco(pos, orient, {p_llave, obst})
                    if acc is not None:
                        return acc
                if lleva is None:
                    acc = self._ir_junto_y(pos, orient, obst, "pickup")
                    if acc is not None:
                        return acc
            # Si lleva una bola obstructora y la puerta sigue cerrada, soltarla lejos de la puerta
            if lleva == "bola":
                acc = self._soltar_en_hueco(pos, orient, {p_llave, *((p_llave[0] + dx, p_llave[1] + dy) for dx, dy in DIRECCIONES)})
                if acc is not None:
                    return acc

        # 3. Abrir puerta con llave si lleva llave
        if lleva == "llave":
            for p_llave in puertas_llave:
                acc = self._ir_junto_y(pos, orient, p_llave, "toggle")
                if acc is not None:
                    return acc

        # 4. Coger llave si existe y no la lleva
        if lleva != "llave" and llaves:
            if lleva is not None:
                acc = self._soltar_en_hueco(pos, orient, set(llaves))
                if acc is not None:
                    return acc
            acc = self._ir_junto_y(pos, orient, llaves[0], "pickup")
            if acc is not None:
                return acc

        # 5. Abrir puertas cerradas sin llave o cajas (ObstructedMaze-1Dl esconde llave en caja)
        for pc in puertas_cerradas:
            acc = self._ir_junto_y(pos, orient, pc, "toggle")
            if acc is not None:
                return acc
        for cj in cajas_extra:
            acc = self._ir_junto_y(pos, orient, cj, "toggle")
            if acc is not None:
                return acc

        # 6. Exploración hacia frontera no visitada
        caminables = self._caminables() | {pos}
        frontera = {p for p in caminables if p not in self.visitadas}
        if frontera:
            camino = _bfs(pos, frontera, caminables)
            if camino is not None and len(camino) >= 2:
                sig = camino[1]
                deseada = (sig[0] - pos[0], sig[1] - pos[1])
                return "forward" if orient == deseada else _giro_hacia(orient, deseada)

        return self.rng.choice(["left", "right", "forward"])


def ejecutar_episodio_minigrid(entorno: str, semilla: int) -> Dict[str, Any]:
    """Ejecuta un episodio del techo en un entorno MiniGrid."""
    mundo = MundoMiniGrid(entorno=entorno)
    mundo.reiniciar(semilla)
    obj_clase = mundo.objetivo[1] if mundo.objetivo is not None else "caja"
    agente = AgenteSubobjetivosMiniGrid(objetivo_clase=obj_clase, semilla=semilla)
    max_pasos = int(getattr(mundo.env, "max_steps", 576))
    pasos = 0
    while not mundo.terminado() and pasos < max_pasos:
        obs = mundo.observar()
        prim = agente.decidir(obs)
        mundo.ejecutar_primitivas([prim])
        pasos += 1
    diag = mundo.diagnostico()
    return {
        "entorno": entorno,
        "semilla": semilla,
        "exito": bool(mundo.saciado),
        "pasos": mundo.t,
        "causa_fin": diag.get("causa_fin"),
    }
