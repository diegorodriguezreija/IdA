"""Perfiles de la pradera 2: cuerpo simple (por defecto) y cuerpo en cascada (encargo 94)."""

import dataclasses

from ida.mundos.pradera.perfil import PERFIL_PRADERA
from ida.nucleo.mundo import Necesidad

PERFIL_PRADERA2 = dataclasses.replace(PERFIL_PRADERA)

# En el cuerpo en cascada (punto 5 del encargo 94), la necesidad de cansancio lee el descanso.
PERFIL_PRADERA2_CASCADA = dataclasses.replace(
    PERFIL_PRADERA,
    necesidades=(
        Necesidad("hambre", ("comida",), 95.0, "nutritivo"),
        Necesidad("sed", ("agua",), 95.0, "nutritivo"),
        Necesidad("cansancio", ("descanso",), 60.0),
        Necesidad("salud", ("vitalidad",), 100.0),
    ),
)
