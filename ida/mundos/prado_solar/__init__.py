"""El prado solar (encargo 98): robot fotovoltaico en un mapa 96 × 96 con rocas, árboles y sombras móviles."""

from ida.mundos.prado_solar.adaptador import MundoPradoSolar
from ida.mundos.prado_solar.entorno import EntornoPradoSolar
from ida.mundos.prado_solar.perfil import PERFIL_PRADO_SOLAR

__all__ = ["EntornoPradoSolar", "MundoPradoSolar", "PERFIL_PRADO_SOLAR"]
