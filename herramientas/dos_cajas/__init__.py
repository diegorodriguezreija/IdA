"""El mundo de las dos cajas (encargo 105). Es un instrumento de medida: no es parte de IdA y por eso vive fuera de ``ida/``.

    from herramientas.dos_cajas import MundoDosCajas
    MundoDosCajas(tipo="EXAMEN", linaje=3)
"""

from herramientas.dos_cajas.mundo import LIMITES, TIPOS, MundoDosCajas, contenido_de, necesidad_de

__all__ = ["LIMITES", "TIPOS", "MundoDosCajas", "contenido_de", "necesidad_de"]
