"""La pradera: mundo de forrajeo de la fase 2 (``docs/propuestas/pradera.md``). Sin dependencias."""

from ida.mundos.pradera.adaptador import MundoPradera
from ida.mundos.pradera.entorno import EntornoPradera
from ida.mundos.pradera.perfil import PERFIL_PRADERA

__all__ = ["EntornoPradera", "MundoPradera", "PERFIL_PRADERA"]
