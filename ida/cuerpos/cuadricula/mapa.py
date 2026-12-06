"""Navegación y búsqueda de materiales por el mapa local de cuadrícula (D16)."""

from typing import Dict, FrozenSet, Optional, Tuple, cast

from ida.nucleo.arquitectura import Contexto
from ida.cuerpos.cuadricula.memoria import MapaCuadricula

MAX_RUTA_MAPA = 40         # pasos máximos de una ruta por el mapa local hasta algo recordado
VECINAS = ((1, 0), (-1, 0), (0, 1), (0, -1))


def _pos_propia(ctx: Contexto) -> Optional[Tuple[int, int]]:
    """Posición propia si la ubicación lleva coordenadas al final (``<nombre>_x_y``); si no, None."""
    partes = ctx.ubicacion().rsplit("_", 2)
    if len(partes) == 3 and partes[1].lstrip("-").isdigit() and partes[2].lstrip("-").isdigit():
        return int(partes[1]), int(partes[2])
    return None


def ir_por_el_mapa(
    ctx: Contexto, clase: str, confianza: float = 0.5, excluir: frozenset = frozenset(),
    evitar: FrozenSet[Tuple[int, int]] = frozenset(),
) -> Optional[Tuple[Tuple[int, int], int, Tuple[int, int]]]:
    """La casilla siguiente hacia la recordada de ``clase`` más cercana por el mapa local de la memoria (paso 3),
    con el coste en pasos de la ruta hasta quedar al lado y la casilla objetivo ``(x, y)``. La ruta solo pasa por
    casillas de clases que se sabe transitables. None sin posiciones, sin mapa, sin ninguna recordada a menos de
    ``MAX_RUTA_MAPA`` pasos o si ya está al lado."""
    if not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    mem = cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))
    aqui = _pos_propia(ctx)
    if aqui is None or not ctx.con_experiencia or not mem.casillas:
        return None
    objetivos = {p for p, c in mem.casillas.items() if c == clase and f"{clase}@{p[0]}_{p[1]}" not in excluir}
    if not objetivos:
        return None
    junto = {(x + dx, y + dy): (x, y) for x, y in sorted(objetivos) for dx, dy in VECINAS}
    if aqui in junto:
        return None
    previo: Dict[Tuple[int, int], Tuple[int, int]] = {}
    frontera, d, llegada = [aqui], 0, None
    while frontera and llegada is None and d < MAX_RUTA_MAPA:
        d += 1
        siguiente = []
        for x, y in frontera:
            for dx, dy in VECINAS:
                v = (x + dx, y + dy)
                clase_v = mem.casillas.get(v)
                if (v in previo or v == aqui or v in evitar
                        or mem.transitable(clase_v) is not True or ctx.memoria.peligrosa(str(clase_v))):
                    continue
                previo[v] = (x, y)
                if v in junto:
                    llegada = v
                    break
                siguiente.append(v)
            if llegada is not None:
                break
        frontera = siguiente
    if llegada is None:
        return None
    primero = llegada
    while previo[primero] != aqui:
        primero = previo[primero]
    x, y = junto[llegada]
    return (primero, d, (x, y))


def ir_a_la_frontera(
    ctx: Contexto, evitar: FrozenSet[Tuple[int, int]] = frozenset()
) -> Optional[Tuple[Tuple[int, int], int]]:
    """Paso 4 (B2, exploración hacia la frontera): la casilla siguiente hacia la casilla conocida más cercana por el mapa
    local que linda con lo no visto (una vecina que nunca se ha visto), y los pasos hasta ella. La ruta solo pasa por
    casillas de clases que se sabe transitables, como ``ir_por_el_mapa``, y con el mismo tope (``MAX_RUTA_MAPA``). None
    sin posiciones o sin mapa, si ya se está en la frontera (entonces basta mirar alrededor) o si no hay ninguna al
    alcance. Biología: búsqueda de información hacia lo que falta por ver; lo ya visto no atrae (inhibición de retorno).

    **Paso 4b, probar lo no probado.** También es destino una casilla vista de una clase que el cuerpo nunca ha pisado
    ni ha visto cerrada al paso (``MapaCuadricula.no_probada``) y que la memoria no tiene por peligrosa
    (``Memoria.peligrosa``: por el manual o por la experiencia). La ruta llega a ella por casillas transitables y el
    último paso es entrar: el intento es la prueba, y lo que pase se aprende como el efecto de cualquier movimiento. Si
    hay una al lado, se prueba antes de mirar alrededor. Biología: exploración de objetos nuevos y aprendizaje de lo que
    permiten (affordances; Gibson, 1979)."""
    if not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    mem = cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))
    aqui = _pos_propia(ctx)
    if aqui is None or not ctx.con_experiencia or not mem.casillas:
        return None

    def frontera(p: Tuple[int, int]) -> bool:
        return any((p[0] + dx, p[1] + dy) not in mem.casillas for dx, dy in VECINAS)

    def probar(p: Tuple[int, int]) -> bool:
        clase = mem.casillas.get(p)
        return mem.no_probada(clase) and not ctx.memoria.peligrosa(str(clase))

    al_lado = next(((aqui[0] + dx, aqui[1] + dy) for dx, dy in VECINAS
                    if (aqui[0] + dx, aqui[1] + dy) not in evitar and probar((aqui[0] + dx, aqui[1] + dy))), None)
    if al_lado is not None:
        return al_lado, 1
    if frontera(aqui):
        return None
    previo: Dict[Tuple[int, int], Tuple[int, int]] = {}
    frontera_bfs, d, llegada = [aqui], 0, None
    while frontera_bfs and llegada is None and d < MAX_RUTA_MAPA:
        d += 1
        siguiente = []
        for x, y in frontera_bfs:
            for dx, dy in VECINAS:
                v = (x + dx, y + dy)
                if v in previo or v == aqui or v in evitar:
                    continue
                if probar(v):
                    previo[v] = (x, y)
                    llegada = v
                    break
                clase_v = mem.casillas.get(v)
                if mem.transitable(clase_v) is not True or ctx.memoria.peligrosa(str(clase_v)):
                    continue
                previo[v] = (x, y)
                if frontera(v):
                    llegada = v
                    break
                siguiente.append(v)
            if llegada is not None:
                break
        frontera_bfs = siguiente
    if llegada is None:
        return None
    primero = llegada
    while previo[primero] != aqui:
        primero = previo[primero]
    return primero, d
