"""Navegación y búsqueda de materiales por el mapa local de cuadrícula (D16)."""

from typing import Any, Collection, Dict, List, Optional, Tuple, cast

from ida.nucleo.arquitectura import Contexto
from ida.cuerpos.cuadricula.geometria import _manhattan
from ida.cuerpos.cuadricula.memoria import MapaCuadricula
from ida.nucleo.pieza import Pieza

MAX_RUTA_MAPA = 40         # pasos máximos de una ruta por el mapa local hasta algo recordado
MAX_RUTA_VISTO = 200       # D24: pasos máximos de la vuelta a lo visto (todo el mapa local)
MAX_RODEO = 4              # D24: pasos de lado que se dan por un obstáculo antes de cambiar de rumbo
RUMBOS_RECIENTES = 2       # D24: los últimos rumbos, que no se vuelven a elegir si hay otro
FRANJA_RUMBO = (range(1, 16), (-3, 0, 3))   # D24: casillas (hacia delante, de lado) con las que se mira cuánto se ha visto hacia un rumbo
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
                clase_v = mem.casillas.get(v)
                if v in previo or v == aqui or mem.transitable(clase_v) is not True or ctx.memoria.peligrosa(str(clase_v)):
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


def ir_a_la_frontera(ctx: Contexto, persiste: Optional[Tuple[int, int]] = None) -> Optional[Tuple[Tuple[int, int], int]]:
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
    permiten (affordances; Gibson, 1979).

    **Fase 2, paso 0c, iteración 2 (persistencia).** ``persiste``: la casilla contigua elegida en el latido anterior,
    que el cuerpo da solo en el modo en que el motor solo gira (``Cuadricula.paso_que_persiste``). Si también es primer
    paso de una ruta de la misma longitud mínima hasta un destino, se devuelve ella: el primer paso no cambia de lado
    cuando, al girar, cambia la frontera. Cede en cuanto deja de ser un mejor paso. Con None, la búsqueda de siempre."""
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

    al_lado = next(((aqui[0] + dx, aqui[1] + dy) for dx, dy in VECINAS if probar((aqui[0] + dx, aqui[1] + dy))), None)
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
                if v in previo or v == aqui:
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
    if persiste is not None and persiste != primero and abs(persiste[0] - aqui[0]) + abs(persiste[1] - aqui[1]) == 1:
        def permitida(p: Tuple[int, int]) -> bool:
            clase = mem.casillas.get(p)
            return mem.transitable(clase) is True and not ctx.memoria.peligrosa(str(clase))

        def destino(p: Tuple[int, int]) -> bool:
            return probar(p) or (permitida(p) and frontera(p))

        if d == 1:
            optima = destino(persiste)
        elif not permitida(persiste) or destino(persiste):
            optima = False
        else:   # desde ella, un destino en d − 1 pasos, con las mismas reglas y sin volver a la casilla propia
            vistos, capa, optima = {aqui, persiste}, [persiste], False
            for _ in range(d - 1):
                nueva = []
                for x, y in capa:
                    for dx, dy in VECINAS:
                        v = (x + dx, y + dy)
                        if v in vistos:
                            continue
                        vistos.add(v)
                        if destino(v):
                            optima = True
                            break
                        if permitida(v):
                            nueva.append(v)
                    if optima:
                        break
                if optima:
                    break
                capa = nueva
        if optima:
            return persiste, d
    return primero, d


# --- D24 (encargo 88): volver a lo visto y formas de buscar -----------------------------------------------------------
def _mapa(ctx: Contexto) -> Optional[MapaCuadricula]:
    if not ctx.con_experiencia or not ctx.memoria.tiene_seccion("cuadricula"):
        return None
    return cast(MapaCuadricula, ctx.memoria.seccion("cuadricula"))


def ir_a_lo_visto(ctx: Contexto, clases: Collection[str], borde: bool = False, pasos: Optional[int] = None,
                  entrar: bool = False) -> Optional[Tuple[Tuple[int, int], int, str]]:
    """(casilla siguiente, pasos, clase) hacia la casilla vista más cercana, por casillas transitables y no peligrosas, de
    una de ``clases``, a ``pasos`` o menos (por defecto, ``MAX_RUTA_VISTO``). El destino no tiene que ser transitable: basta
    llegar a su lado; con ``entrar`` (D27), sí, y no peligroso. Con ``borde``, solo son destino las que lindan con una casilla
    nunca vista. None si no hay ruta."""
    mem, aqui = _mapa(ctx), _pos_propia(ctx)
    if mem is None or aqui is None:
        return None
    casillas = mem.casillas
    tope = MAX_RUTA_VISTO if pasos is None else pasos
    pasable: Dict[str, bool] = {}
    if entrar:
        clases = {c for c in clases if mem.transitable(c) is True and not ctx.memoria.peligrosa(c)}
    previo: Dict[Tuple[int, int], Tuple[int, int]] = {}
    capa, d = [aqui], 0
    while capa and d < tope:
        d += 1
        siguiente = []
        for p in capa:
            for dx, dy in VECINAS:
                v = (p[0] + dx, p[1] + dy)
                clase = casillas.get(v)
                if clase is None or v in previo or v == aqui:
                    continue
                if clase in clases and (not borde or any((v[0] + a, v[1] + b) not in casillas for a, b in VECINAS)):
                    primero = v
                    if p != aqui:
                        primero = p
                        while previo[primero] != aqui:
                            primero = previo[primero]
                    return primero, d, clase
                if clase not in pasable:
                    pasable[clase] = mem.transitable(clase) is True and not ctx.memoria.peligrosa(clase)
                if pasable[clase]:
                    previo[v] = p
                    siguiente.append(v)
        capa = siguiente
    return None


def lo_visto_mas_cerca(ctx: Contexto, clases: Collection[str]) -> Optional[Tuple[Tuple[int, int], str]]:
    """(casilla, clase) de la casilla vista de una de ``clases`` a menos distancia Manhattan, haya o no ruta, o None."""
    mem, aqui = _mapa(ctx), _pos_propia(ctx)
    if mem is None or aqui is None:
        return None
    return min(((p, c) for p, c in mem.casillas.items() if c in clases), key=lambda pc: _manhattan(aqui, pc[0]), default=None)


def entorno_visto(ctx: Contexto, radio: int) -> Dict[Any, str]:
    """Casilla -> clase de lo visto en el cuadrado de lado 2·``radio`` + 1 centrado en el cuerpo."""
    mem, aqui = _mapa(ctx), _pos_propia(ctx)
    if mem is None or aqui is None:
        return {}
    lado = range(-radio, radio + 1)
    return {p: mem.casillas[p] for dx in lado for dy in lado if (p := (aqui[0] + dx, aqui[1] + dy)) in mem.casillas}


def seguir_rumbo(ctx: Contexto, estado: Optional[Dict[str, Any]], lugares: List[Pieza]) -> Optional[Dict[str, Any]]:
    """Avanzar en línea recta (contrato en ``Cuerpo.seguir_rumbo``). Si el paso del rumbo está cerrado, da como mucho
    ``MAX_RODEO`` pasos de lado, por el mismo lado mientras pueda, hasta que el rumbo se abre; si no se abre o no puede ir de
    lado, elige otro rumbo y **se queda con él**: entre los abiertos que no son de los ``RUMBOS_RECIENTES`` (o entre todos),
    el que lleva hacia donde menos ha visto (``FRANJA_RUMBO``) y, a igualdad, al azar.

    Estado: ``rumbo``, ``lado`` (por dónde rodea), ``rodeo`` (pasos de lado dados), ``rodeando`` (si el
    último paso era de lado), ``en`` (dónde estaba), ``usados`` (los
    últimos rumbos) y ``lugar`` (el paso siguiente)."""
    aqui = _pos_propia(ctx)
    if aqui is None:
        return None
    abiertos: Dict[Tuple[int, int], str] = {}
    for lugar in lugares:
        pos = lugar.carga.get("datos", {}).get("pos")
        if isinstance(pos, (list, tuple)) and len(pos) == 2:
            paso = (int(pos[0]) - aqui[0], int(pos[1]) - aqui[1])
            if paso in VECINAS:
                abiertos[paso] = lugar.id
    if not abiertos:
        return None
    previo = estado or {}
    usados = list(previo.get("usados", []))
    rumbo, lado = previo.get("rumbo"), previo.get("lado")
    if rumbo is not None:
        if rumbo in abiertos:
            return {"rumbo": rumbo, "lado": lado, "rodeo": 0, "rodeando": False, "en": aqui, "usados": usados, "lugar": abiertos[rumbo]}
        # Un paso de lado cuenta cuando el cuerpo lo ha dado, no cada vez que se propone
        rodeo = previo["rodeo"] + int(previo["rodeando"] and previo["en"] != aqui)
        lado = lado or (rumbo[1], rumbo[0])
        if rodeo < MAX_RODEO:
            for d in (lado, (-lado[0], -lado[1])):
                if d in abiertos:
                    return {"rumbo": rumbo, "lado": d, "rodeo": rodeo, "rodeando": True, "en": aqui, "usados": usados,
                            "lugar": abiertos[d]}
    mem = _mapa(ctx)
    casillas = mem.casillas if mem is not None else {}

    def visto(r: Tuple[int, int]) -> int:
        return sum((aqui[0] + r[0] * k + r[1] * j, aqui[1] + r[1] * k + r[0] * j) in casillas
                   for k in FRANJA_RUMBO[0] for j in FRANJA_RUMBO[1])

    candidatos = [r for r in VECINAS if r in abiertos and r not in usados] or [r for r in VECINAS if r in abiertos]
    menos = min(visto(r) for r in candidatos)
    rumbo = ctx.azar.eleccion([r for r in candidatos if visto(r) == menos])
    return {"rumbo": rumbo, "lado": None, "rodeo": 0, "rodeando": False, "en": aqui,
            "usados": [*usados, rumbo][-RUMBOS_RECIENTES:], "lugar": abiertos[rumbo]}
