"""Laboratorio animal sobre MiniGrid (fase 1, paso 0; ``docs/LABORATORIO_ANIMAL.md``): entornos propios y
``MundoLaboratorio``. Es un instrumento de medida: no cambia la conducta de IdA ni ``MundoMiniGrid``. Solo se importa
cuando se usa (``ida.mundos.minigrid`` no lo importa)."""

from ida.mundos.minigrid.laboratorio.entornos import ID_EXTINCION, ID_INSTINTO, registrar_entornos
from ida.mundos.minigrid.laboratorio.adaptador import MundoLaboratorio

__all__ = ["ID_EXTINCION", "ID_INSTINTO", "MundoLaboratorio", "registrar_entornos"]
