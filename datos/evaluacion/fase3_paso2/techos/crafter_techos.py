"""Agentes de techo para Crafter (fase 3, paso 2, encargo 45).

NO pertenecen a ``ida/``: son referencias guionizadas para estimar el margen de mejora
de dos capacidades distintas antes de implementar F1:
- Techo 1 (``AgenteLogrosCrafter``): sigue la cadena de logros declarada en el manual.
- Techo 2 (``AgenteNocheCrafter``): anticipa la noche, busca/cierra refugio antes de
  oscurecer y nunca duerme a la intemperie.
"""

from __future__ import annotations

import collections
import random
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.crafter.adaptador import MundoCrafter
from ida.nucleo.mundo import Entidad, Observacion

Pos = Tuple[int, int]

DIRECCIONES: Tuple[Tuple[Pos, str], ...] = (
    ((-1, 0), "move_left"),
    ((1, 0), "move_right"),
    ((0, -1), "move_up"),
    ((0, 1), "move_down"),
)

TRANSITABLES_SUELO: Set[str] = {"hierba", "arena", "camino"}


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def _pos_entidad(e: Entidad) -> Optional[Pos]:
    p = e.datos.get("pos")
    if isinstance(p, (list, tuple)) and len(p) == 2:
        return (int(p[0]), int(p[1]))
    return None


def _paso_hacia(origen: Pos, destino: Pos, transitables: Set[Pos], rng: random.Random) -> str:
    """Devuelve la primitiva de movimiento que acerca ``origen`` a ``destino``."""
    opciones: List[Tuple[int, str]] = []
    for (dx, dy), accion in DIRECCIONES:
        vec = (origen[0] + dx, origen[1] + dy)
        if vec in transitables or vec == destino:
            opciones.append((_manhattan(vec, destino), accion))
    if not opciones:
        return rng.choice([a for _, a in DIRECCIONES])
    mejor = min(d for d, _ in opciones)
    candidatas = [a for d, a in opciones if d == mejor]
    return rng.choice(candidatas)


def _interactuar_adyacente(
    pos: Pos,
    orientacion: Pos,
    objetivo_pos: Pos,
    accion_interaccion: str = "do",
) -> str:
    """Si ya mira a ``objetivo_pos``, ejecuta ``accion_interaccion``; si no, gira hacia él."""
    dx = objetivo_pos[0] - pos[0]
    dy = objetivo_pos[1] - pos[1]
    if (dx, dy) == orientacion:
        return accion_interaccion
    for vec, acc in DIRECCIONES:
        if vec == (dx, dy):
            return acc
    return accion_interaccion


def _buscar_mas_cercano(obs: Observacion, pos: Pos, clases: Set[str]) -> Optional[Tuple[Entidad, Pos]]:
    mejor: Optional[Tuple[int, Entidad, Pos]] = None
    for e in obs.entidades:
        if e.clase not in clases:
            continue
        ep = _pos_entidad(e)
        if ep is None:
            continue
        d = _manhattan(pos, ep)
        if mejor is None or d < mejor[0]:
            mejor = (d, e, ep)
    return (mejor[1], mejor[2]) if mejor is not None else None


def _pos_propia(obs: Observacion) -> Pos:
    partes = obs.ubicacion.split("_")
    if len(partes) == 3 and partes[0] == "celda":
        return (int(partes[1]), int(partes[2]))
    return (0, 0)


def _transitables(obs: Observacion) -> Set[Pos]:
    res: Set[Pos] = set()
    for e in obs.entidades:
        if e.rasgos.get("lugar", 0.0) >= 0.5:
            p = _pos_entidad(e)
            if p is not None:
                res.add(p)
    return res


def _primitiva_libre(obs: Observacion, pos: Pos, rng: random.Random) -> str:
    trans = _transitables(obs)
    validas = [acc for (dx, dy), acc in DIRECCIONES if (pos[0] + dx, pos[1] + dy) in trans]
    return rng.choice(validas) if validas else rng.choice([a for _, a in DIRECCIONES])


class _BaseCrafterTecho:
    """Utilidades comunes para los techos de Crafter (sin acceso al estado oculto del juego)."""

    def __init__(self, semilla: int = 0) -> None:
        self.rng = random.Random(semilla)
        self.visitadas: collections.Counter[Pos] = collections.Counter()

    def _explorar(self, obs: Observacion, pos: Pos) -> str:
        self.visitadas[pos] += 1
        trans = _transitables(obs)
        opciones: List[Tuple[int, str]] = []
        for (dx, dy), acc in DIRECCIONES:
            vec = (pos[0] + dx, pos[1] + dy)
            if vec in trans:
                opciones.append((self.visitadas[vec], acc))
        if not opciones:
            return self.rng.choice([a for _, a in DIRECCIONES])
        min_v = min(v for v, _ in opciones)
        return self.rng.choice([a for v, a in opciones if v == min_v])

    def _ir_o_actuar(self, obs: Observacion, pos: Pos, orient: Pos, objetivo_pos: Pos, accion: str = "do") -> str:
        if _manhattan(pos, objetivo_pos) == 1:
            return _interactuar_adyacente(pos, orient, objetivo_pos, accion)
        return _paso_hacia(pos, objetivo_pos, _transitables(obs), self.rng)

    def _atender_basicas(self, obs: Observacion, pos: Pos, orient: Pos, permitir_dormir: bool) -> Optional[str]:
        vit = obs.vitales or {}
        # Defensa inmediata ante hostil adyacente
        hostil = _buscar_mas_cercano(obs, pos, {"zombi", "esqueleto"})
        if hostil is not None and _manhattan(pos, hostil[1]) == 1:
            return _interactuar_adyacente(pos, orient, hostil[1], "do")
        # Sed crítica
        if vit.get("agua", 100.0) <= 55.0:
            agua = _buscar_mas_cercano(obs, pos, {"agua"})
            if agua is not None:
                return self._ir_o_actuar(obs, pos, orient, agua[1], "do")
        # Hambre crítica
        if vit.get("comida", 100.0) <= 55.0:
            comida = _buscar_mas_cercano(obs, pos, {"vaca", "planta_madura"})
            if comida is not None:
                return self._ir_o_actuar(obs, pos, orient, comida[1], "do")
        # Energía baja (solo si se permite dormir)
        if permitir_dormir and vit.get("energia", 100.0) <= 25.0:
            return "sleep"
        return None


class AgenteLogrosCrafter(_BaseCrafterTecho):
    """Techo 1: sigue la cadena de requisitos del manual de Crafter."""

    def decidir(self, obs: Observacion) -> str:
        if obs.dormido:
            return "noop"
        pos = _pos_propia(obs)
        orient = tuple((obs.cuerpo or {}).get("orientacion", (0, 1)))
        orient_pos: Pos = (int(orient[0]), int(orient[1]))
        inv = {k: int(v) for k, v in (obs.inventario or {}).items()}

        basica = self._atender_basicas(obs, pos, orient_pos, permitir_dormir=True)
        if basica is not None:
            return basica

        mesa = _buscar_mas_cercano(obs, pos, {"mesa"})
        horno = _buscar_mas_cercano(obs, pos, {"horno"})
        cerca_mesa = mesa is not None and _manhattan(pos, mesa[1]) <= 2
        cerca_horno = horno is not None and _manhattan(pos, horno[1]) <= 2

        # 1. Madera inicial y mesa
        if inv.get("wood_pickaxe", 0) == 0:
            if inv.get("wood", 0) < 3 and mesa is None:
                arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                if arb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
            elif mesa is None and inv.get("wood", 0) >= 2:
                return "place_table"
            elif mesa is not None and not cerca_mesa:
                return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
            elif cerca_mesa and inv.get("wood", 0) >= 1:
                return "make_wood_pickaxe"

        # 2. Espada de madera si aún no tiene ninguna espada
        if inv.get("wood_sword", 0) == 0 and inv.get("stone_sword", 0) == 0 and inv.get("iron_sword", 0) == 0:
            if inv.get("wood", 0) < 1:
                arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                if arb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
            elif mesa is not None:
                if not cerca_mesa:
                    return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
                return "make_wood_sword"

        # 3. Piedra → pico y espada de piedra
        if inv.get("stone_pickaxe", 0) == 0 or inv.get("stone_sword", 0) == 0:
            if inv.get("stone", 0) < 2:
                piedra = _buscar_mas_cercano(obs, pos, {"piedra"})
                if piedra is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, piedra[1], "do")
            elif inv.get("wood", 0) < 1:
                arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                if arb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
            elif mesa is None and inv.get("wood", 0) >= 2:
                return "place_table"
            elif mesa is not None:
                if not cerca_mesa:
                    return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
                if inv.get("stone_pickaxe", 0) == 0:
                    return "make_stone_pickaxe"
                return "make_stone_sword"

        # 4. Carbón, hierro y horno
        if inv.get("iron_pickaxe", 0) == 0:
            if inv.get("coal", 0) < 1:
                carb = _buscar_mas_cercano(obs, pos, {"carbon"})
                if carb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, carb[1], "do")
            if inv.get("iron", 0) < 1:
                hierro = _buscar_mas_cercano(obs, pos, {"hierro"})
                if hierro is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, hierro[1], "do")
            if horno is None and inv.get("stone", 0) >= 4:
                return "place_furnace"
            if horno is None and inv.get("stone", 0) < 4:
                piedra = _buscar_mas_cercano(obs, pos, {"piedra"})
                if piedra is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, piedra[1], "do")
            if horno is not None and mesa is not None and inv.get("wood", 0) >= 1:
                if not cerca_horno:
                    return _paso_hacia(pos, horno[1], _transitables(obs), self.rng)
                if not cerca_mesa:
                    return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
                return "make_iron_pickaxe"

        # 5. Diamante
        diam = _buscar_mas_cercano(obs, pos, {"diamante"})
        if diam is not None:
            return self._ir_o_actuar(obs, pos, orient_pos, diam[1], "do")

        return self._explorar(obs, pos)


class AgenteNocheCrafter(_BaseCrafterTecho):
    """Techo 2: anticipa la noche (refugio antes de oscurecer, nunca duerme a la intemperie)."""

    UMBRAL_REFUGIO = 0.48
    UMBRAL_NOCHE = 0.35

    def _huecos_abiertos(self, obs: Observacion, pos: Pos) -> List[Pos]:
        trans = _transitables(obs)
        return [(pos[0] + dx, pos[1] + dy) for (dx, dy), _ in DIRECCIONES if (pos[0] + dx, pos[1] + dy) in trans]

    def decidir(self, obs: Observacion) -> str:
        if obs.dormido:
            return "noop"
        pos = _pos_propia(obs)
        orient = tuple((obs.cuerpo or {}).get("orientacion", (0, 1)))
        orient_pos: Pos = (int(orient[0]), int(orient[1]))
        inv = {k: int(v) for k, v in (obs.inventario or {}).items()}
        luz = float((obs.ambiente or {}).get("luz", 1.0))
        huecos = self._huecos_abiertos(obs, pos)
        protegido = len(huecos) == 0

        # Si está protegido de noche: dormir si hace falta energía o esperar al amanecer
        if protegido and luz < self.UMBRAL_REFUGIO:
            if (obs.vitales or {}).get("energia", 100.0) < 85.0:
                return "sleep"
            return "noop"

        # Si amaneció dentro del refugio: abrir una piedra para salir
        if protegido and luz >= self.UMBRAL_REFUGIO:
            piedra = _buscar_mas_cercano(obs, pos, {"piedra", "arbol"})
            if piedra is not None and _manhattan(pos, piedra[1]) == 1:
                return _interactuar_adyacente(pos, orient_pos, piedra[1], "do")

        # Anticipar la noche: cerrar los huecos contiguos con piedra si ya tiene material
        if luz < self.UMBRAL_REFUGIO:
            hostil = _buscar_mas_cercano(obs, pos, {"zombi", "esqueleto"})
            if hostil is not None and _manhattan(pos, hostil[1]) == 1:
                return _interactuar_adyacente(pos, orient_pos, hostil[1], "do")
            if huecos and inv.get("stone", 0) >= 1:
                return _interactuar_adyacente(pos, orient_pos, huecos[0], "place_stone")
            # Si no tiene piedra para cerrar, alejarse de hostiles y NO dormir a la intemperie
            if hostil is not None:
                trans = _transitables(obs)
                lejos = [
                    (_manhattan((pos[0] + dx, pos[1] + dy), hostil[1]), acc)
                    for (dx, dy), acc in DIRECCIONES
                    if (pos[0] + dx, pos[1] + dy) in trans
                ]
                if lejos:
                    max_d = max(d for d, _ in lejos)
                    return self.rng.choice([a for d, a in lejos if d == max_d])
            return self._explorar(obs, pos)

        # De día: atender agua/comida (sin dormir a la intemperie si la luz ya baja)
        basica = self._atender_basicas(obs, pos, orient_pos, permitir_dormir=(luz >= 0.7))
        if basica is not None:
            return basica

        # De día: asegurar pico de madera y 4 piedras para el refugio nocturno
        mesa = _buscar_mas_cercano(obs, pos, {"mesa"})
        if inv.get("wood_pickaxe", 0) == 0:
            if inv.get("wood", 0) < 3 and mesa is None:
                arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                if arb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
            elif mesa is None and inv.get("wood", 0) >= 2:
                return "place_table"
            elif mesa is not None:
                if _manhattan(pos, mesa[1]) > 2:
                    return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
                if inv.get("wood", 0) >= 1:
                    return "make_wood_pickaxe"

        if inv.get("stone", 0) < 4:
            piedra = _buscar_mas_cercano(obs, pos, {"piedra"})
            if piedra is not None:
                return self._ir_o_actuar(obs, pos, orient_pos, piedra[1], "do")

        # Si ya tiene 4 piedras y sobra día, buscar una esquina natural (menos huecos)
        if len(huecos) <= 2 and luz < 0.65:
            return "noop"
        return self._explorar(obs, pos)


class AgenteNocheCrafterV2(_BaseCrafterTecho):
    """Techo 2 mejorado: espada antes del atardecer y refugio realista aprovechando paredes/piedra.

    A diferencia de ``AgenteNocheCrafter`` (que intentaba juntar 4 piedras sin espada y
    cerrar 4 lados en campo abierto), este guion:
    1. De día consigue madera → mesa → pico de madera + espada de madera, y ≥ 2 piedras.
    2. Al acercarse el atardecer (``luz < 0,55``) busca una casilla con ≤ 2 accesos abiertos
       (rincón natural junto a árboles/piedra/agua) y cierra solo esos accesos con ``place_stone``.
    3. De noche, dentro del recinto no sale ni duerme a la intemperie; si no logró cerrarse,
       combate adyacentes con espada y nunca llama a ``sleep`` fuera del recinto.
    """

    UMBRAL_BUSCAR_RINCON = 0.55
    UMBRAL_CERRAR = 0.45

    def _huecos_abiertos(self, obs: Observacion, pos: Pos) -> List[Pos]:
        trans = _transitables(obs)
        return [(pos[0] + dx, pos[1] + dy) for (dx, dy), _ in DIRECCIONES if (pos[0] + dx, pos[1] + dy) in trans]

    def _mejor_rincon_visible(self, obs: Observacion, pos: Pos) -> Optional[Pos]:
        """Casilla transitable visible con menos vecinos transitables (rincón natural)."""
        casillas = (obs.cuerpo or {}).get("casillas") or {}
        mejor_p: Optional[Tuple[int, int, Pos]] = None
        for k, v in casillas.items():
            if str(v) not in TRANSITABLES_SUELO:
                continue
            p = (int(k[0]), int(k[1]))
            abiertos = 0
            for (dx, dy), _ in DIRECCIONES:
                vec = (p[0] + dx, p[1] + dy)
                if str(casillas.get(vec, "")) in TRANSITABLES_SUELO:
                    abiertos += 1
            if abiertos <= 2:
                cand = (abiertos, _manhattan(pos, p), p)
                if mejor_p is None or cand < mejor_p:
                    mejor_p = cand
        return mejor_p[2] if mejor_p is not None else None

    def decidir(self, obs: Observacion) -> str:
        if obs.dormido:
            return "noop"
        pos = _pos_propia(obs)
        orient = tuple((obs.cuerpo or {}).get("orientacion", (0, 1)))
        orient_pos: Pos = (int(orient[0]), int(orient[1]))
        inv = {k: int(v) for k, v in (obs.inventario or {}).items()}
        luz = float((obs.ambiente or {}).get("luz", 1.0))
        huecos = self._huecos_abiertos(obs, pos)
        protegido = len(huecos) == 0

        # 1. Dentro de un recinto cerrado
        if protegido:
            if luz < self.UMBRAL_CERRAR:
                if (obs.vitales or {}).get("energia", 100.0) < 85.0:
                    return "sleep"
                return "noop"
            # Al amanecer, abrir una piedra/árbol adyacente para salir
            bloqueo = _buscar_mas_cercano(obs, pos, {"piedra", "arbol"})
            if bloqueo is not None and _manhattan(pos, bloqueo[1]) == 1:
                return _interactuar_adyacente(pos, orient_pos, bloqueo[1], "do")

        # 2. Defensa inmediata contra hostiles adyacentes
        hostil = _buscar_mas_cercano(obs, pos, {"zombi", "esqueleto"})
        if hostil is not None and _manhattan(pos, hostil[1]) == 1:
            return _interactuar_adyacente(pos, orient_pos, hostil[1], "do")

        # 3. Atardecer / noche: refugiarse en rincón natural y cerrar accesos con piedra
        if luz < self.UMBRAL_BUSCAR_RINCON:
            if len(huecos) <= inv.get("stone", 0) and luz < self.UMBRAL_CERRAR and huecos:
                return _interactuar_adyacente(pos, orient_pos, huecos[0], "place_stone")
            rincon = self._mejor_rincon_visible(obs, pos)
            if rincon is not None and rincon != pos and len(huecos) > 1:
                return _paso_hacia(pos, rincon, _transitables(obs), self.rng)
            if hostil is not None:
                # Si tiene espada y salud alta, mantener posición o alejarse sin dormir fuera
                trans = _transitables(obs)
                lejos = [
                    (_manhattan((pos[0] + dx, pos[1] + dy), hostil[1]), acc)
                    for (dx, dy), acc in DIRECCIONES
                    if (pos[0] + dx, pos[1] + dy) in trans
                ]
                if lejos:
                    max_d = max(d for d, _ in lejos)
                    return self.rng.choice([a for d, a in lejos if d == max_d])
            if luz < self.UMBRAL_CERRAR and len(huecos) <= 2:
                return "noop"

        # 4. Necesidades básicas (solo dormir a plena luz si energía muy baja)
        basica = self._atender_basicas(obs, pos, orient_pos, permitir_dormir=(luz >= 0.75))
        if basica is not None:
            return basica

        # 5. Preparación diurna: madera → mesa → pico de madera + espada de madera → ≥ 2 piedras
        mesa = _buscar_mas_cercano(obs, pos, {"mesa"})
        tiene_espada = inv.get("wood_sword", 0) + inv.get("stone_sword", 0) + inv.get("iron_sword", 0) > 0
        if inv.get("wood_pickaxe", 0) == 0 or not tiene_espada:
            madera_nec = 4 if (mesa is None and inv.get("wood_pickaxe", 0) == 0) else 2
            if inv.get("wood", 0) < madera_nec and mesa is None:
                arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                if arb is not None:
                    return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
            elif mesa is None and inv.get("wood", 0) >= 2:
                return "place_table"
            elif mesa is not None:
                if _manhattan(pos, mesa[1]) > 2:
                    return _paso_hacia(pos, mesa[1], _transitables(obs), self.rng)
                if inv.get("wood", 0) < 1:
                    arb = _buscar_mas_cercano(obs, pos, {"arbol"})
                    if arb is not None:
                        return self._ir_o_actuar(obs, pos, orient_pos, arb[1], "do")
                if not tiene_espada:
                    return "make_wood_sword"
                if inv.get("wood_pickaxe", 0) == 0:
                    return "make_wood_pickaxe"

        if inv.get("stone", 0) < 3:
            piedra = _buscar_mas_cercano(obs, pos, {"piedra"})
            if piedra is not None:
                return self._ir_o_actuar(obs, pos, orient_pos, piedra[1], "do")

        return self._explorar(obs, pos)


def ejecutar_episodio_crafter(agente_cls: type, semilla: int, longitud: int = 10000) -> Dict[str, Any]:
    """Ejecuta un episodio completo de Crafter con un agente de techo y devuelve métricas."""
    mundo = MundoCrafter(vista="oficial", manual="estricto", longitud=longitud)
    mundo.reiniciar(semilla, longitud=longitud)
    agente = agente_cls(semilla=semilla)
    pasos = 0
    while not mundo.terminado() and pasos < longitud:
        obs = mundo.observar()
        prim = agente.decidir(obs)
        mundo.ejecutar_primitivas([prim])
        pasos += 1
    logros = sorted(k for k, v in mundo.jugador.achievements.items() if v > 0)
    causa = mundo.causa_diagnostico() if hasattr(mundo, "causa_diagnostico") else None
    return {
        "semilla": semilla,
        "pasos": mundo.t,
        "logros": logros,
        "n_logros": len(logros),
        "causa_muerte": causa or ("tiempo" if mundo.t >= longitud else "desconocida"),
        "daylight_fin": round(float(mundo.env._world.daylight), 4),
    }
