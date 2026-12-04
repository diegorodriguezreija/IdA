"""Navegación y búsqueda de materiales por el mapa local de cuadrícula (D16)."""

from typing import Dict, Optional, Tuple, cast

from ida.nucleo.arquitectura import Contexto
from ida.nucleo.vocabulario import Verbo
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
    ctx: Contexto, clase: str, confianza: float = 0.5, excluir: frozenset = frozenset()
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
                if v in previo or v == aqui or mem.transitable(mem.casillas.get(v)) is not True:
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


def ir_a_la_frontera(ctx: Contexto) -> Optional[Tuple[Tuple[int, int], int]]:
    """Paso 4 (B2), 4b y M6-3: la casilla siguiente hacia el mejor destino de la exploración y los pasos hasta él
    (``mejor_destino``), o None."""
    destino = mejor_destino(ctx)
    return None if destino is None else (destino[0], destino[1])


def mejor_destino(ctx: Contexto) -> Optional[Tuple[Tuple[int, int], int, Optional[str]]]:
    """Paso 4 (B2, exploración hacia la frontera): la casilla siguiente hacia la casilla conocida que linda con lo no
    visto (una vecina que nunca se ha visto), los pasos hasta ella y None. La ruta solo pasa por casillas de clases que
    se sabe transitables, como ``ir_por_el_mapa``, y con el mismo tope (``MAX_RUTA_MAPA``). None sin posiciones o sin
    mapa, si ya se está en la frontera (entonces basta mirar alrededor) o si no hay ninguna al alcance. Biología:
    búsqueda de información hacia lo que falta por ver; lo ya visto no atrae (inhibición de retorno).

    **Paso 4b, probar lo no probado.** También es destino una casilla vista de una clase cuyo paso no se ha probado y que
    la memoria no tiene por peligrosa (``Memoria.peligrosa``); entonces el tercer valor es su clase. La ruta llega a ella
    por casillas transitables y el último paso es entrar: el intento es la prueba (affordances; Gibson, 1979).

    **M6-3, probar por valor.** Cada destino vale incertidumbre × curiosidad / (1 + pasos hasta él): la frontera, 1 (lo
    no visto); una prueba, lo que la memoria no sabe de pisar su clase (``Memoria.incertidumbre`` de MOVER, la vista
    única de M6-1); la curiosidad es la del soma (M6-2). Gana el de más valor (a igual valor, el más cercano, como
    antes); probar deja de tener prioridad absoluta: estar ya en la frontera vale más que una prueba al lado. Con
    peligro a la vista no se prueba."""
    if not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    mem = cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))
    aqui = _pos_propia(ctx)
    if aqui is None or not ctx.con_experiencia or not mem.casillas:
        return None
    curiosidad = float(getattr(ctx.soma, "curiosidad", 1.0))
    peligro_a_la_vista = any(p.rasgo("peligro") > 0.0 for p in ctx.onda.ev("Exterocepcion").values())

    def frontera(p: Tuple[int, int]) -> bool:
        return any((p[0] + dx, p[1] + dy) not in mem.casillas for dx, dy in VECINAS)

    def incertidumbre(p: Tuple[int, int]) -> float:
        """Lo que vale probar a pisar la casilla ``p`` (0 si no es una prueba)."""
        clase = mem.casillas.get(p)
        if peligro_a_la_vista or not clase or ctx.memoria.peligrosa(str(clase)):
            return 0.0
        return ctx.memoria.incertidumbre(Verbo.MOVER, str(clase))

    if frontera(aqui):          # vale curiosidad / (1 + 0): ningún otro destino lo supera
        return None
    mejor: Optional[Tuple[float, Tuple[int, int], Optional[str]]] = None
    previo: Dict[Tuple[int, int], Tuple[int, int]] = {}
    capa, d = [aqui], 0
    while capa and d < MAX_RUTA_MAPA:
        d += 1
        if mejor is not None and mejor[0] >= curiosidad / (1 + d):    # lo que quede más lejos no puede valer más
            break
        siguiente = []
        for x, y in capa:
            for dx, dy in VECINAS:
                v = (x + dx, y + dy)
                if v in previo or v == aqui:
                    continue
                u = incertidumbre(v)
                if u > 0.0:                          # una prueba: se entra en ella, no se pasa por ella
                    previo[v] = (x, y)
                    valor = u * curiosidad / (1 + d)
                    if mejor is None or valor > mejor[0]:
                        mejor = (valor, v, mem.casillas.get(v))
                    continue
                if mem.transitable(mem.casillas.get(v)) is not True:
                    continue
                previo[v] = (x, y)
                if frontera(v):
                    valor = curiosidad / (1 + d)
                    if mejor is None or valor > mejor[0]:
                        mejor = (valor, v, None)
                siguiente.append(v)
        capa = siguiente
    if mejor is None:
        return None
    primero = mejor[1]
    pasos = 1
    while previo[primero] != aqui:
        primero = previo[primero]
        pasos += 1
    return primero, pasos, mejor[2]
