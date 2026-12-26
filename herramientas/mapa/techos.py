"""Jugadores guionizados (techos) para ``minimo``, ``snake`` (simulado) y ``pradera``.

Pueden hacer trampas leyendo el estado interno del adaptador/entorno porque solo sirven
como vara de medir para el mapa de cobertura (encargo 81). Ningún paquete de ``ida/``
importa este módulo.
"""

from __future__ import annotations

from collections import deque
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.minimo import MundoMinimo
from ida.mundos.pradera import MundoPradera
from ida.mundos.pradera.entorno import DIRECCIONES as PRADERA_DIRS
from ida.mundos.pradera.entorno import MAX_NECESIDAD, RIO
from ida.mundos.snake import MundoSnake
from ida.mundos.snake.adaptador import ALTO as SNAKE_ALTO
from ida.mundos.snake.adaptador import ANCHO as SNAKE_ANCHO
from ida.mundos.snake.adaptador import DIRECCIONES as SNAKE_DIRS
from ida.mundos.snake.adaptador import OPUESTAS as SNAKE_OPUESTAS
from ida.mundos.snake.adaptador import espacio_libre
from ida.nucleo.soma import Soma
from ida.nucleo.vocabulario import Verbo

Pos = Tuple[int, int]


def _manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


# ---------------------------------------------------------------------------
# 1. Techo de `minimo`
# ---------------------------------------------------------------------------
def ejecutar_techo_minimo(semilla: int, tope_latidos: int = 1000) -> Dict[str, Any]:
    """Jugador guionizado para ``MundoMinimo`` con las mismas reglas de ``Soma``.

    Conoce la posición exacta de todas las bayas y lobos (hace trampas):
    - Nunca come setas.
    - Ataca al lobo si está adyacente y tiene vitalidad >= 30; si no, huye a la
      casilla vecina más lejana al lobo.
    - En calma, camina hacia la baya más cercana (evitando acercarse al lobo) y
      la come en cuanto está adyacente.
    - Duerme brevemente si ``descanso < 50`` y el lobo está lejos (distancia >= 4).
    """
    mundo = MundoMinimo()
    mundo.reiniciar(semilla)
    soma = Soma()
    actos_por_tipo: Dict[str, int] = {}
    causa_muerte: Optional[str] = None
    latidos = 0

    for _ in range(tope_latidos):
        latidos += 1
        soma.metabolismo()
        if not soma.esta_vivo:
            causa_muerte = "hambre"
            break

        verbo, objetivo = _decidir_minimo(mundo, soma)
        tipo = verbo.value
        actos_por_tipo[tipo] = actos_por_tipo.get(tipo, 0) + 1

        if verbo == Verbo.DORMIR:
            soma.dormido = True
        else:
            soma.dormido = False

        ef = mundo.ejecutar(verbo, objetivo, {})
        if ef.delta:
            soma.aplicar(ef.delta)
        if ef.muerte or not soma.esta_vivo:
            causa_muerte = ef.causa or ("hambre" if soma.alimentacion <= 0.0 else "vitalidad")
            break

    llego_al_tope = causa_muerte is None and latidos >= tope_latidos
    punt = mundo.puntuacion()
    return {
        "semilla": int(semilla),
        "latidos": latidos,
        "latidos_cortados": 0,
        "pasos": int(mundo.t),
        "causa_muerte": causa_muerte,
        "llego_al_tope": llego_al_tope,
        "ofrece_actos_v2": True,
        "actos_por_tipo": dict(sorted(actos_por_tipo.items())),
        "metrica_principal": latidos,
        "metrica_mundo": {
            "latidos_vividos": latidos,
            "bayas": int(punt["bayas"]),
            "setas": int(punt["setas"]),
        },
    }


def _decidir_minimo(mundo: MundoMinimo, soma: Soma) -> Tuple[Verbo, str]:
    pos = mundo.pos
    lobos_vivos = [l for l in mundo.lobos if l["vivo"]]
    dist_lobo = min((_manhattan(pos, l["pos"]) for l in lobos_vivos), default=99)

    # Si un lobo está adyacente: atacarlo (50% de ahuyentarlo 30 latidos; huir en 9×9 acaba en esquina)
    for l in lobos_vivos:
        if _manhattan(pos, l["pos"]) <= 1:
            return Verbo.ATACAR, str(l["id"])

    # Dormir solo si hace falta y el lobo está lejos
    if soma.dormido and soma.descanso < 85.0 and dist_lobo >= 3 and soma.alimentacion >= 35.0:
        return Verbo.DORMIR, ""
    if soma.descanso < 45.0 and dist_lobo >= 4 and soma.alimentacion >= 40.0:
        return Verbo.DORMIR, ""

    # Comer baya adyacente (maximiza supervivencia y bayas comidas)
    bayas = [(cid, c["pos"]) for cid, c in mundo.cosas.items() if c["clase"] == "baya"]
    bayas.sort(key=lambda it: (_manhattan(pos, it[1]), it[0]))
    if bayas and _manhattan(pos, bayas[0][1]) <= 1:
        return Verbo.COMER, bayas[0][0]

    # Si hay un lobo muy cerca (dist == 2) y poca vitalidad, alejarse hacia el centro
    if dist_lobo <= 2 and soma.vitalidad < 40.0:
        return _huir_minimo(mundo, lobos_vivos)

    # Moverse hacia la baya más cercana evitando pegarse al lobo
    if bayas:
        objetivo_pos = bayas[0][1]
        mejor_celda: Optional[Pos] = None
        mejor_clave: Optional[Tuple[int, int, int, int]] = None
        for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0)):
            nx, ny = pos[0] + dx, pos[1] + dy
            if not (0 <= nx < mundo.tam and 0 <= ny < mundo.tam):
                continue
            d_lobo = min((_manhattan((nx, ny), l["pos"]) for l in lobos_vivos), default=99)
            peligro_inmediato = 1 if d_lobo <= 1 else 0
            d_baya = _manhattan((nx, ny), objetivo_pos)
            clave = (peligro_inmediato, d_baya, -d_lobo, nx * mundo.tam + ny)
            if mejor_clave is None or clave < mejor_clave:
                mejor_clave = clave
                mejor_celda = (nx, ny)
        if mejor_celda is not None:
            return Verbo.MOVER, f"celda_{mejor_celda[0]}_{mejor_celda[1]}"

    return Verbo.ESPERAR, ""


def _huir_minimo(mundo: MundoMinimo, lobos_vivos: List[Dict[str, Any]]) -> Tuple[Verbo, str]:
    pos = mundo.pos
    mejor: Optional[Pos] = None
    mejor_d = -1
    for dx, dy in ((0, -1), (0, 1), (1, 0), (-1, 0)):
        nx, ny = pos[0] + dx, pos[1] + dy
        if not (0 <= nx < mundo.tam and 0 <= ny < mundo.tam):
            continue
        d = min((_manhattan((nx, ny), l["pos"]) for l in lobos_vivos), default=99)
        if d > mejor_d:
            mejor_d = d
            mejor = (nx, ny)
    if mejor is not None:
        return Verbo.MOVER, f"celda_{mejor[0]}_{mejor[1]}"
    return Verbo.ESPERAR, ""


# ---------------------------------------------------------------------------
# 2. Techo de `snake` (simulado=1)
# ---------------------------------------------------------------------------
def _bfs_camino_snake(inicio: Pos, meta: Pos, bloqueadas: Set[Pos]) -> Optional[List[Pos]]:
    if inicio == meta:
        return [inicio]
    cola: deque[Pos] = deque([inicio])
    previo: Dict[Pos, Optional[Pos]] = {inicio: None}
    while cola:
        x, y = cola.popleft()
        for dx, dy, _ in SNAKE_DIRS.values():
            nx, ny = x + dx, y + dy
            p = (nx, ny)
            if not (0 <= nx < SNAKE_ANCHO and 0 <= ny < SNAKE_ALTO):
                continue
            if p in previo:
                continue
            if p != meta and p in bloqueadas:
                continue
            previo[p] = (x, y)
            if p == meta:
                camino = [p]
                cur: Optional[Pos] = (x, y)
                while cur is not None:
                    camino.append(cur)
                    cur = previo[cur]
                camino.reverse()
                return camino
            cola.append(p)
    return None


def _simular_y_comprobar_cola(cuerpo: List[Pos], camino: List[Pos], come_al_final: bool) -> bool:
    """Comprueba si tras seguir ``camino`` la cabeza todavía puede alcanzar la cola."""
    sim = list(cuerpo)
    for idx in range(1, len(camino)):
        nueva = camino[idx]
        if come_al_final and idx == len(camino) - 1:
            sim = [nueva] + sim
        else:
            sim = [nueva] + sim[:-1]
    cabeza_fin = sim[0]
    cola_fin = sim[-1]
    bloqueadas = set(sim[:-1])
    return _bfs_camino_snake(cabeza_fin, cola_fin, bloqueadas) is not None


def _decidir_snake(mundo: MundoSnake) -> str:
    cabeza = mundo.cabeza
    cuerpo = mundo.cuerpo
    comida = mundo.comida
    ocupadas = set(cuerpo[:-1])

    # 1. Si hay camino BFS a la comida y tras comerla la cola sigue siendo alcanzable, ir a por ella
    if comida is not None:
        camino = _bfs_camino_snake(cabeza, comida, ocupadas)
        if camino is not None and len(camino) >= 2:
            if _simular_y_comprobar_cola(cuerpo, camino, come_al_final=True):
                sig = camino[1]
                for k, (dx, dy, _) in SNAKE_DIRS.items():
                    if (cabeza[0] + dx, cabeza[1] + dy) == sig and k != SNAKE_OPUESTAS.get(mundo.direccion):
                        return k

    # 2. Si no es seguro ir directo a la comida, elegir el vecino seguro con más espacio libre
    #    y que mantenga acceso a la cola (desempatando por mayor distancia a la comida o cola).
    cola_pos = cuerpo[-1]
    candidatos: List[Tuple[int, int, int, str]] = []
    for k, (dx, dy, _) in SNAKE_DIRS.items():
        if k == SNAKE_OPUESTAS.get(mundo.direccion):
            continue
        nx, ny = cabeza[0] + dx, cabeza[1] + dy
        if not (0 <= nx < SNAKE_ANCHO and 0 <= ny < SNAKE_ALTO):
            continue
        p = (nx, ny)
        come = comida is not None and p == comida
        colision = set(cuerpo) if come else ocupadas
        if p in colision:
            continue
        sim = ([p] + cuerpo) if come else ([p] + cuerpo[:-1])
        ve_cola = 1 if _bfs_camino_snake(sim[0], sim[-1], set(sim[:-1])) is not None else 0
        libre = espacio_libre(p, set(sim[:-1]), limite=SNAKE_ANCHO * SNAKE_ALTO)
        d_cola = _manhattan(p, cola_pos)
        candidatos.append((ve_cola, libre, d_cola, k))

    if candidatos:
        candidatos.sort(key=lambda t: (t[0], t[1], t[2]), reverse=True)
        return candidatos[0][3]
    return mundo.direccion


def ejecutar_techo_snake(semilla: int, tope_latidos: int = 1000) -> Dict[str, Any]:
    """Jugador guionizado para ``MundoSnake(simulado=True)`` (BFS seguro hacia comida + seguimiento de cola)."""
    mundo = MundoSnake(simulado=True)
    mundo.reiniciar(semilla)
    soma = Soma()
    actos_por_tipo: Dict[str, int] = {}
    causa_muerte: Optional[str] = None
    latidos = 0
    pasos = 0

    for _ in range(tope_latidos):
        latidos += 1
        soma.metabolismo()
        if not soma.esta_vivo:
            causa_muerte = "hambre"
            break

        direccion = _decidir_snake(mundo)
        actos_por_tipo["mover"] = actos_por_tipo.get("mover", 0) + 1
        ef = mundo.ejecutar(Verbo.MOVER, f"dir_{direccion}", {})
        pasos += 1
        if ef.delta:
            soma.aplicar(ef.delta)
        if mundo.terminado() or ef.muerte or not soma.esta_vivo:
            causa_muerte = mundo.causa_muerte or ef.causa or "hambre"
            break

    llego_al_tope = causa_muerte is None and not mundo.terminado() and latidos >= tope_latidos
    punt = mundo.puntuacion()
    return {
        "semilla": int(semilla),
        "latidos": latidos,
        "latidos_cortados": 0,
        "pasos": pasos,
        "causa_muerte": causa_muerte,
        "llego_al_tope": llego_al_tope,
        "ofrece_actos_v2": True,
        "actos_por_tipo": dict(sorted(actos_por_tipo.items())),
        "metrica_principal": int(punt["puntos"]),
        "metrica_mundo": {
            "puntos": int(punt["puntos"]),
            "pasos": pasos,
            "longitud": int(punt["longitud"]),
        },
    }


# ---------------------------------------------------------------------------
# 3. Techo de `pradera`
# ---------------------------------------------------------------------------
_DIR_A_ACCION: Dict[Pos, str] = {
    (-1, 0): "move_left",
    (1, 0): "move_right",
    (0, -1): "move_up",
    (0, 1): "move_down",
}


def _bfs_pradera(
    env: Any,
    inicio: Pos,
    objetivos_adyacentes: Set[Pos],
    peligro: Set[Pos],
    max_nodos: int = 4000,
) -> Optional[Pos]:
    """Primer paso desde ``inicio`` hacia una casilla adyacente a algún objetivo en ``objetivos_adyacentes``."""
    for dx, dy in PRADERA_DIRS:
        if (inicio[0] + dx, inicio[1] + dy) in objetivos_adyacentes:
            return inicio
    cola: deque[Pos] = deque([inicio])
    primer_paso: Dict[Pos, Pos] = {}
    visitados: Set[Pos] = {inicio}
    nodos = 0
    while cola and nodos < max_nodos:
        x, y = cola.popleft()
        nodos += 1
        for dx, dy in PRADERA_DIRS:
            nx, ny = x + dx, y + dy
            p = (nx, ny)
            if p in visitados:
                continue
            if p in objetivos_adyacentes:
                return primer_paso.get((x, y), p)
            if p in peligro or not env.es_transitable(p):
                continue
            visitados.add(p)
            primer_paso[p] = primer_paso.get((x, y), p)
            cola.append(p)
    return None


def _decidir_pradera(env: Any, celdas_rio: Set[Pos]) -> str:
    if env.dormido:
        return "noop"

    pos = env.pos
    lobos = env.lobos
    dist_lobo = min((_manhattan(pos, l.pos) for l in lobos), default=99)

    # 1. Evitar lobos cercanos (distancia <= 4)
    if dist_lobo <= 4:
        mejor_accion = "noop"
        mejor_score = (-1, -1)
        for dx, dy in PRADERA_DIRS:
            np = (pos[0] + dx, pos[1] + dy)
            if not env.es_transitable(np):
                continue
            d_min = min((_manhattan(np, l.pos) for l in lobos), default=99)
            en_arida = 1 if env.terreno[np[0]][np[1]] == "arida" else 0
            score = (d_min, en_arida)
            if score > mejor_score:
                mejor_score = score
                mejor_accion = _DIR_A_ACCION[(dx, dy)]
        if mejor_accion != "noop":
            return mejor_accion

    # Casillas a evitar en rutas (adyacentes a lobos)
    peligro: Set[Pos] = set()
    for l in lobos:
        lx, ly = l.pos
        for dx in range(-2, 3):
            for dy in range(-2, 3):
                if abs(dx) + abs(dy) <= 2:
                    peligro.add((lx + dx, ly + dy))

    # 2. Dormir con urgencia si la energía es crítica y no hay lobo encima
    if env.energia <= 2 and dist_lobo >= 5:
        return "sleep"

    # 3. Beber si agua <= 6 (más urgente que comida porque baja más rápido)
    if env.agua <= 6 and env.agua <= env.comida:
        accion = _ir_o_interactuar_pradera(env, celdas_rio, peligro)
        if accion is not None:
            return accion

    # 4. Comer si comida <= 6
    if env.comida <= 6:
        arbustos_con_bayas = {
            p for p, a in env.arbustos.items() if a.bayas(env.paso, env.reposicion) > 0
        }
        if arbustos_con_bayas:
            accion = _ir_o_interactuar_pradera(env, arbustos_con_bayas, peligro)
            if accion is not None:
                return accion

    # 5. Dormir si energía <= 4 y ningún lobo cerca
    if env.energia <= 4 and dist_lobo >= 6:
        return "sleep"

    # 5. Si falta algo de agua o comida, rellenar preventivamente
    if env.agua < MAX_NECESIDAD:
        accion = _ir_o_interactuar_pradera(env, celdas_rio, peligro)
        if accion is not None:
            return accion
    if env.comida < MAX_NECESIDAD:
        arbustos_con_bayas = {
            p for p, a in env.arbustos.items() if a.bayas(env.paso, env.reposicion) > 0
        }
        if arbustos_con_bayas:
            accion = _ir_o_interactuar_pradera(env, arbustos_con_bayas, peligro)
            if accion is not None:
                return accion

    return "noop"


def _celdas_rio(env: Any) -> Set[Pos]:
    return {
        (x, y)
        for x in range(env.lado)
        for y in range(env.lado)
        if env.terreno[x][y] == RIO
    }


def _ir_o_interactuar_pradera(env: Any, objetivos: Set[Pos], peligro: Set[Pos]) -> Optional[str]:
    pos = env.pos
    # Si ya estamos mirando a un objetivo, interactuar
    delante = env.casilla_delante()
    if delante is not None and delante in objetivos:
        return "do"
    # Si un objetivo está adyacente, girarse hacia él (move_* orienta aunque no sea transitable)
    for dx, dy in PRADERA_DIRS:
        if (pos[0] + dx, pos[1] + dy) in objetivos:
            return _DIR_A_ACCION[(dx, dy)]
    # Si no, caminar un paso hacia el objetivo más cercano
    sig = _bfs_pradera(env, pos, objetivos, peligro)
    if sig is not None and sig != pos:
        d = (sig[0] - pos[0], sig[1] - pos[1])
        if d in _DIR_A_ACCION:
            return _DIR_A_ACCION[d]
    return None


def ejecutar_techo_pradera(semilla: int, tope_latidos: int = 3000) -> Dict[str, Any]:
    """Jugador guionizado para ``MundoPradera(manual=False)`` con conocimiento completo del mapa."""
    mundo = MundoPradera(manual=False)
    mundo.reiniciar(semilla)
    env = mundo.env
    celdas_rio = _celdas_rio(env)
    actos_por_tipo: Dict[str, int] = {}
    latidos = 0

    for _ in range(tope_latidos):
        if env.terminado:
            break
        latidos += 1
        accion = _decidir_pradera(env, celdas_rio)
        actos_por_tipo[accion] = actos_por_tipo.get(accion, 0) + 1
        env.step(accion)
        mundo.t = env.paso

    causa_muerte = env.causa_muerte
    llego_al_tope = causa_muerte is None and (env.paso >= env.longitud or latidos >= tope_latidos)
    punt = mundo.puntuacion()
    return {
        "semilla": int(semilla),
        "latidos": latidos,
        "latidos_cortados": 0,
        "pasos": int(env.paso),
        "causa_muerte": causa_muerte,
        "llego_al_tope": llego_al_tope,
        "ofrece_actos_v2": True,
        "actos_por_tipo": dict(sorted(actos_por_tipo.items())),
        "metrica_principal": int(env.paso),
        "metrica_mundo": {
            "pasos": int(env.paso),
            "bayas_comidas": int(punt["bayas_comidas"]),
        },
    }


TECHOS_DISPONIBLES = {
    "minimo": ejecutar_techo_minimo,
    "snake": ejecutar_techo_snake,
    "pradera": ejecutar_techo_pradera,
}


def ejecutar_techo(mundo: str, semilla: int, tope_latidos: int) -> Dict[str, Any]:
    if mundo not in TECHOS_DISPONIBLES:
        raise ValueError(
            f"No hay jugador guionizado de techo para {mundo!r} "
            f"(disponibles: {', '.join(TECHOS_DISPONIBLES)})."
        )
    return TECHOS_DISPONIBLES[mundo](semilla, tope_latidos=tope_latidos)
