"""El mundo de las gemelas (encargo 107), para medir la terquedad. Es un instrumento de medida: no es parte de IdA y por eso
vive fuera de ``ida/``.

    from herramientas.gemelas import MundoGemelas
    MundoGemelas(tipo="EXAMEN", variante="ATASCADA")
"""

from herramientas.gemelas.mundo import LIMITE, TIPOS, VARIANTES, MundoGemelas

__all__ = ["LIMITE", "TIPOS", "VARIANTES", "MundoGemelas"]
