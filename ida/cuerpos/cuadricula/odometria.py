"""Integración de trayectoria del cuerpo cuadrícula (G2, ``docs/DISENO_MINIGRID.md``, sección 5.2): una biblioteca del
cuerpo, no un Componente.

El cuerpo lleva su posición en un **marco propio**: el origen es donde nació y los ejes son los de su brújula (el rumbo
que da la propiocepción, como ``obs["direction"]`` en MiniGrid o la orientación en Crafter). Suma cada avance que tuvo
éxito según su propiocepción (rumbo y resultado del movimiento) y pasa lo que ve, en coordenadas relativas al cuerpo, a
ese marco. Biología: integración de trayectoria (células de lugar y de rejilla; O'Keefe, 1971; Hafting, Fyhn, Molden,
Moser y Moser, 2005). Robot: odometría.

**Corrección de la deriva con lo que se ve.** Recuerda la clase de cada casilla vista, en su marco. En cada
observación compara lo visto con lo recordado en la posición integrada y en las vecinas hasta ``RADIO_CORRECCION``. Si
en la integrada no coincide al menos ``1 − UMBRAL_DERIVA`` de lo que ya conocía, y hay una sola posición alternativa en
la que coincide todo, con ``MIN_REFERENCIAS`` casillas conocidas o más, se corrige a ella. Con una propiocepción
exacta (MiniGrid, Crafter) la posición integrada coincide siempre con lo visto, salvo lo que el propio mundo cambia
(una piedra picada, una mesa colocada), que es poco: no corrige nunca. La pieza existe para un cuerpo con deriva (el
robot). Parámetros, con dueño aquí:

- ``RADIO_CORRECCION`` = 1: la deriva que se busca en una observación; un paso de cuadrícula.
- ``UMBRAL_DERIVA`` = 0,5: solo se corrige si en la posición integrada falla la mitad o más de lo conocido; lo que el
  mundo cambia entre dos visitas queda muy por debajo.
- ``MIN_REFERENCIAS`` = 8: casillas conocidas que deben coincidir en la alternativa, para no corregir con poca prueba.

**Percepción activa (G3).** Un cuerpo que gira y ve solo por delante no ve las casillas vecinas que quedan fuera de su
vista (al nacer, la de detrás; después, lo que deja a su espalda, como una llave recordada junto a él). ``por_ver()``
las da, en el marco propio: el adaptador las ofrece como lugares «por ver», y la búsqueda (con su novedad: máxima si
nunca se han visitado) puede girarse hacia ellas para mirar, como un animal mueve la cabeza para ver lo que le falta
(percepción activa; Gibson, 1966; Findlay y Gilchrist, 2003). Si al girarse resulta ocupada, el avance falla y ya queda
a la vista. Sin parámetros.
"""

from typing import Dict, Iterable, List, Optional, Tuple

Pos = Tuple[int, int]


class Odometria:
    RADIO_CORRECCION = 1
    UMBRAL_DERIVA = 0.5
    MIN_REFERENCIAS = 8

    def __init__(self) -> None:
        self.nacer()

    def nacer(self) -> None:
        """Una vida nueva: el origen del marco es donde nace."""
        self.posicion: Pos = (0, 0)
        self.mapa: Dict[Pos, str] = {}
        self.correcciones = 0

    def avanzar(self, rumbo: Pos) -> None:
        """Un avance que tuvo éxito, hacia ``rumbo`` (vector unitario en los ejes de la brújula)."""
        self.posicion = (self.posicion[0] + int(rumbo[0]), self.posicion[1] + int(rumbo[1]))

    def en_marco(self, relativa: Pos) -> Pos:
        """De la posición relativa al cuerpo (en los ejes de la brújula) al marco propio."""
        return (self.posicion[0] + int(relativa[0]), self.posicion[1] + int(relativa[1]))

    @staticmethod
    def _contraste(mapa: Dict[Pos, str], base: Pos, vistas: Dict[Pos, str]) -> Tuple[int, int]:
        """(conocidas, distintas) de lo visto frente a lo recordado si el cuerpo estuviera en ``base``."""
        conocidas = distintas = 0
        for (dx, dy), clase in vistas.items():
            recordada = mapa.get((base[0] + dx, base[1] + dy))
            if recordada is not None:
                conocidas += 1
                distintas += recordada != clase
        return conocidas, distintas

    def por_ver(self, a_la_vista: Iterable[Pos]) -> List[Pos]:
        """Las casillas vecinas de la posición propia (cuatro direcciones) que no están ahora a la vista (``a_la_vista``,
        en el marco propio): las que nunca se han visto y las que se vieron y han quedado fuera de la vista."""
        x, y = self.posicion
        vistas = set(a_la_vista)
        return [v for v in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)) if v not in vistas]

    def percibir(self, vistas: Dict[Pos, str]) -> Optional[Pos]:
        """Contrasta lo visto (posición relativa -> clase), corrige la deriva si procede y lo recuerda en el marco.
        Devuelve la corrección aplicada, o None."""
        correccion: Optional[Pos] = None
        conocidas, distintas = self._contraste(self.mapa, self.posicion, vistas)
        if conocidas and distintas >= self.UMBRAL_DERIVA * conocidas:
            r = self.RADIO_CORRECCION
            buenas = []
            for ox in range(-r, r + 1):
                for oy in range(-r, r + 1):
                    if (ox, oy) == (0, 0):
                        continue
                    base = (self.posicion[0] + ox, self.posicion[1] + oy)
                    n, m = self._contraste(self.mapa, base, vistas)
                    if n >= self.MIN_REFERENCIAS and m == 0:
                        buenas.append((ox, oy))
            if len(buenas) == 1:
                correccion = buenas[0]
                self.posicion = (self.posicion[0] + correccion[0], self.posicion[1] + correccion[1])
                self.correcciones += 1
        for rel, clase in vistas.items():
            self.mapa[self.en_marco(rel)] = clase
        return correccion
