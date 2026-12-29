"""Pistas (D24, encargo 88): qué terreno suele estar cerca de lo que sacia cada necesidad. Dueño: ``Localizacion``.

Para cada necesidad y clase de terreno, cuántos sitios de esa clase se han visto y cuántos tenían a ``RADIO`` o menos algo
que la sacia. Solo clases y necesidades, nunca posiciones: por eso vale en otra vida, en otro mapa, y se hereda. Los sitios
ya contados se recuerdan solo durante la vida, para no contarlos dos veces.

Biología: aprendizaje de los indicios del entorno que predicen el alimento (aprendizaje contextual; Rescorla y Wagner, 1972).
Rasgo del arquetipo que la modula: ninguno.
"""

from typing import Any, Dict, List, Optional, Set, cast

from ida.core.memoria.memoria_episodica import MemoriaEpisodica
from ida.nucleo.arquitectura import Contexto
from ida.nucleo.memoria import Seccion
from ida.nucleo.vocabulario import Relacion

SECCION = "pistas"
CONFIANZA_SACIA = 0.55   # la que ya exige ``RecordarComida`` para ir a por algo
SATISFACE_MIN = 0.3      # el de ``Apetencia``


def clases_que_sacian(ctx: Contexto, necesidad: str) -> Dict[str, float]:
    """Clase -> confianza, de lo que se cree que sacia ``necesidad`` y no se sabe peligroso. Si varias necesidades comparten
    «nutritivo», solo las clases que satisfacen esa (sección «satisface»)."""
    nutritivas = [n.nombre for n in ctx.perfil.necesidades if n.rasgo == "nutritivo"]
    if necesidad not in nutritivas:
        return {}
    por_necesidad = MemoriaEpisodica.MEMORIA_POR_NECESIDAD and len(nutritivas) > 1
    satisface: Optional[Any] = ctx.memoria.seccion("satisface") if ctx.memoria.tiene_seccion("satisface") else None
    clases: Dict[str, float] = {}
    for (clase, relacion), p in ctx.memoria.saber.items():
        if relacion != Relacion.NUTRITIVO or (c := p.confianza_en(ctx.latido)) < CONFIANZA_SACIA:
            continue
        if ctx.memoria.demostrada(clase, Relacion.PELIGROSO, ctx.latido):
            continue
        if por_necesidad and (satisface is None or (satisface.satisfaccion(clase) or {}).get(necesidad, 0.0) < SATISFACE_MIN):
            continue
        clases[clase] = c
    return clases


class Pistas(Seccion):
    orden_legado = 10       # al final: la forma de las demás partes no cambia
    CADA = 5                # latidos entre dos cuentas (coste)
    RADIO = 3               # qué es «cerca», en distancia del cuerpo
    MIN_VISTOS = 10         # sitios vistos de una clase para fiarse de ella
    MIN_FRACCION = 0.3      # fracción mínima con algo que sacia cerca
    SOBRE_BASE = 2.0        # y al menos estas veces la fracción de todo lo visto

    def __init__(self) -> None:
        self.cuenta: Dict[str, Dict[str, List[int]]] = {}   # necesidad -> clase -> [con lo que sacia cerca, vistos]
        self._contados: Dict[str, Set[Any]] = {}            # de esta vida: no pasa al legado

    def contar(self, ctx: Contexto) -> None:
        """Cuenta los sitios vistos a ``RADIO`` o menos del cuerpo que aún no había contado. Lo llama su dueño."""
        if not self.activa:
            return
        cerca = ctx.espacio.entorno_visto(ctx, self.RADIO)
        alrededor = ctx.espacio.entorno_visto(ctx, 2 * self.RADIO) if cerca else {}
        for n in ctx.perfil.necesidades:
            sacian = clases_que_sacian(ctx, n.nombre) if cerca else {}
            if not sacian:
                continue
            fuentes = [q for q, clase in alrededor.items() if clase in sacian]
            contados, tabla = self._contados.setdefault(n.nombre, set()), self.cuenta.setdefault(n.nombre, {})
            for p, clase in cerca.items():
                if clase in sacian or p in contados:
                    continue
                contados.add(p)
                x = tabla.setdefault(clase, [0, 0])
                x[0] += any(cast(float, ctx.espacio.distancia(p, q)) <= self.RADIO for q in fuentes)
                x[1] += 1

    def buenas(self, necesidad: str) -> Set[str]:
        """Las clases de terreno que son pista de lo que sacia ``necesidad``."""
        tabla = self.cuenta.get(necesidad, {})
        base = sum(x[0] for x in tabla.values()) / max(1, sum(x[1] for x in tabla.values()))
        umbral = max(self.MIN_FRACCION, self.SOBRE_BASE * base)
        return {clase for clase, x in tabla.items() if x[1] >= self.MIN_VISTOS and x[0] / x[1] > umbral}

    def legado(self, ahora: int) -> Dict[str, Any]:
        tablas = {n: {c: list(x) for c, x in t.items()} for n, t in self.cuenta.items() if t}
        return {SECCION: tablas} if tablas else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        """Suma las cuentas del linaje a las suyas (con ``tasa`` menor que 1, esa fracción de cada una)."""
        if not self.activa:
            return 0
        k = 0
        for necesidad, tabla in legado.get(SECCION, {}).items():
            for clase, (con, vistos) in tabla.items():
                x = self.cuenta.setdefault(str(necesidad), {}).setdefault(str(clase), [0, 0])
                x[0] += round(int(con) * tasa)
                x[1] += round(int(vistos) * tasa)
                k += 1
        return k
