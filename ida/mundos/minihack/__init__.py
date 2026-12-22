"""MiniHack: la prueba de generalidad del cierre de la fase 2 (encargo 63). Depende de ``minihack`` y ``nle`` (solo Linux)."""

from ida.mundos.minihack.adaptador import TAREAS, MundoMiniHack, cargar_manual
from ida.mundos.minihack.perfil import PERFIL_MINIHACK

__all__ = ["MundoMiniHack", "PERFIL_MINIHACK", "TAREAS", "cargar_manual"]
