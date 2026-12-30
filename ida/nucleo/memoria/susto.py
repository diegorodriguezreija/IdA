"""Susto (D26, encargo 93): cuándo y dónde se percibió por última vez algo que la memoria tiene por peligroso.

Es una sección de la Memoria (D7). Su dueño es ``Supervivencia`` (S1 · Interpretar), el único que la escribe; leerla es
libre (``susto_de``), y es la primera pieza de una seguridad compartida entre los sistemas. Hoy la leen ``Refugiarse`` (S2) y
``Contexto.sueño_ineludible`` (el Core y ``Hipotesis``). Solo existe con ``Perfil.dormir_a_salvo``. Es de esta vida: no da
legado ni hereda. Vive en ``ida/nucleo`` porque el Core la lee y no puede importar S1 (D2).

Biología: la vigilancia que sigue a una amenaza retrasa el sueño (Lima y colaboradores, 2005, sobre el sueño y el riesgo de
depredación)."""

from dataclasses import dataclass
from typing import TYPE_CHECKING, Any, ClassVar, Hashable, Optional, cast

from ida.nucleo.memoria.secciones import Seccion, Secciones

if TYPE_CHECKING:
    from ida.nucleo.mundo import Cuerpo

SECCION = "susto"


@dataclass
class Susto(Seccion):
    latido: Optional[int] = None        # el de la última vez, o None si en esta vida no ha habido ninguno
    lugar: Optional[Hashable] = None    # posición del cuerpo (D10), o None si el cuerpo no da posiciones

    RECIENTE: ClassVar[int] = 20                # latidos que dura
    CERCA: ClassVar[int] = 8                    # distancia, la del cuerpo, a la que su sitio sigue sin ser seguro
    VITALIDAD_MINIMA: ClassVar[float] = 25.0    # con esta vitalidad o menos, el susto ya no quita el sueño

    def anotar_susto(self, ahora: int, lugar: Optional[Hashable]) -> None:
        self.latido, self.lugar = ahora, lugar

    def reciente(self, ahora: int) -> bool:
        return self.latido is not None and ahora - self.latido < self.RECIENTE

    def cerca(self, espacio: "Cuerpo", aqui: Any) -> bool:
        """Si ``aqui`` está cerca del sitio del último susto, por antiguo que sea."""
        if self.lugar is None or aqui is None:
            return False
        d = espacio.distancia(aqui, self.lugar)
        return d is not None and d < self.CERCA

    def quita_el_sueño(self, ahora: int, vitalidad: float) -> bool:
        return self.reciente(ahora) and vitalidad > self.VITALIDAD_MINIMA


def susto_de(memoria: Secciones) -> Optional[Susto]:
    """La sección, para leerla, o None si no existe (interruptor apagado o su dueño no está montado)."""
    return cast(Susto, memoria.seccion(SECCION)) if memoria.tiene_seccion(SECCION) else None
