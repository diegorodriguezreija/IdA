"""Puzles de varios pasos sobre MiniGrid (encargo 102, parte pública). Son un instrumento de medida: no son parte de IdA
y por eso viven fuera de ``ida/``. Importar este paquete los registra en gymnasium; también vale pedirlos con su módulo:

    MundoMiniGrid(entorno="herramientas.puzles:IdA-Puzle-DosLlaves-v0", contrato=2)
"""

from herramientas.puzles.entornos import IDS, registrar_entornos

registrar_entornos()

__all__ = ["IDS", "registrar_entornos"]
