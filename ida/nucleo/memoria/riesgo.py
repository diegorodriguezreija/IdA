"""Riesgo del sitio (D27, encargo 99): en qué clases de suelo suele estar lo que se cree peligroso.

Es una sección de la Memoria (D7) y una pieza de la seguridad compartida entre los sistemas, como ``Susto``. Su dueño es
``Supervivencia`` (S1 · Interpretar), el único que la escribe; leerla es libre (``riesgo_de``). Solo existe con
``Perfil.riesgo_del_sitio``. De cada clase de suelo guarda cuántas casillas ha visto cerca y en cuántas había algo peligroso;
nunca posiciones, así que vale en otro mapa y el linaje la hereda, a la mitad.

Dos lecturas, por separado:
- ``riesgo`` (cuánto, la pregunta de S2): (k + ``PREVIO``) / (E + ``PREVIO``). k, las veces que lo peligroso estaba en ese
  suelo; E, las que habría si el suelo no importara. 1 es lo normal; con poca prueba se queda cerca de 1;
- ``prueba`` (con cuánta prueba, la pregunta de S3): E / (E + ``PREVIO``), de 0 a 1.

Biología: el paisaje del miedo, elegir el terreno por el riesgo aprendido (Laundré, Hernández y Altendorf, 2001).
Rasgo del arquetipo que la modula: ninguno."""

from typing import Any, ClassVar, Collection, Dict, Iterable, List, Mapping, Optional, Set, cast

from ida.nucleo.memoria.secciones import Seccion, Secciones

SECCION = "riesgo"


class Riesgo(Seccion):
    orden_legado = 10                    # al final: la forma de las demás partes no cambia
    RADIO: ClassVar[int] = 3             # hasta dónde llega un sitio (en cada eje)
    PREVIO: ClassVar[float] = 10.0       # encuentros esperados con los que la prueba vale la mitad
    MITAD: ClassVar[float] = 0.5         # un suelo es mejor si su riesgo es esta fracción, o menos, del de aquí
    PASOS: ClassVar[int] = 40            # hasta dónde se va a por un suelo mejor
    HERENCIA: ClassVar[float] = 0.5      # la parte de las cuentas que pasa a cada generación

    def __init__(self) -> None:
        self.cuenta: Dict[str, List[float]] = {}   # clase de suelo -> [con algo peligroso, vistas]

    def contar_riesgo(self, suelos: Mapping[Any, str], peligros: Iterable[Any]) -> None:
        """Suma lo visto cerca en este latido (``suelos``: posición -> clase) y lo peligroso que estaba ahí."""
        if not self.activa:
            return
        for clase in suelos.values():
            self.cuenta.setdefault(clase, [0.0, 0.0])[1] += 1
        for p in peligros:
            if p in suelos:
                self.cuenta[suelos[p]][0] += 1

    def _esperados(self, clase: str) -> float:
        """E: los encuentros que tocarían a esa clase si se repartieran según lo visto."""
        vistas = sum(x[1] for x in self.cuenta.values())
        return self.cuenta[clase][1] * sum(x[0] for x in self.cuenta.values()) / vistas if clase in self.cuenta and vistas else 0.0

    def riesgo(self, clase: str) -> float:
        return (self.cuenta.get(clase, (0.0, 0.0))[0] + self.PREVIO) / (self._esperados(clase) + self.PREVIO)

    def prueba(self, clase: str) -> float:
        e = self._esperados(clase)
        return e / (e + self.PREVIO)

    def del_sitio(self, suelos: Collection[str]) -> float:
        """El riesgo de un sitio: la media del de sus casillas (``suelos``: la clase de cada una). Sin ninguna, 1."""
        por_clase = {c: self.riesgo(c) for c in set(suelos)}
        return sum(por_clase[c] for c in suelos) / len(suelos) if suelos else 1.0

    def mejores_que(self, suelos: Collection[str]) -> Set[str]:
        """Las clases con la mitad de riesgo o menos que ese sitio. Si el sitio es peor de lo normal, la mitad de lo normal:
        un suelo solo menos malo que uno muy malo no cuenta."""
        tope = self.MITAD * min(self.del_sitio(suelos), 1.0)
        return {c for c in self.cuenta if self.riesgo(c) <= tope}

    def legado(self, ahora: int) -> Dict[str, Any]:
        return {SECCION: {c: list(x) for c, x in self.cuenta.items()}} if self.cuenta else {}

    def heredar(self, legado: Dict[str, Any], tasa: float = 1.0) -> int:
        """Suma ``HERENCIA`` (por ``tasa``) de las cuentas del linaje a las suyas."""
        if not self.activa:
            return 0
        cuentas = legado.get(SECCION) or {}
        for clase, (con, vistas) in cuentas.items():
            x = self.cuenta.setdefault(str(clase), [0.0, 0.0])
            x[0] += float(con) * self.HERENCIA * tasa
            x[1] += float(vistas) * self.HERENCIA * tasa
        return len(cuentas)


def riesgo_de(memoria: Secciones) -> Optional[Riesgo]:
    """La sección, para leerla, o None si no existe (interruptor apagado o su dueño no está montado)."""
    return cast(Riesgo, memoria.seccion(SECCION)) if memoria.tiene_seccion(SECCION) else None
