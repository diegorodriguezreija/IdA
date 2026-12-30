"""Adaptador de la pradera 2 al contrato ``Mundo`` de IdA (encargo 92).

Reutiliza ``MundoPradera`` (percepción, odometría, manual estricto, cuerpo de cuadrícula y acciones), sustituyendo el
entorno por ``EntornoPradera2`` y el horizonte por 6000 pasos.
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List

from ida.cuerpos.cuadricula.odometria import Odometria
from ida.mundos.opciones import opcion
from ida.mundos.pradera.adaptador import MundoPradera, _t, cargar_manual
from ida.mundos.pradera2.entorno import (
    LOBOS_DEFECTO,
    LONGITUD_DEFECTO,
    REPOSICION_DEFECTO,
    EntornoPradera2,
)
from ida.mundos.pradera2.perfil import PERFIL_PRADERA2

OPCIONES_PRADERA2 = [
    opcion(
        "lobos",
        "entero",
        LOBOS_DEFECTO,
        _t("Lobos", "Wolves"),
        _t("Número de lobos en el mapa (entre 1 y 5; 3 de partida).", "Number of wolves on the map (1 to 5; 3 default)."),
        min=1,
        max=5,
    ),
    opcion(
        "reposicion",
        "entero",
        REPOSICION_DEFECTO,
        _t("Reposición de bayas", "Berry regrowth"),
        _t(
            f"Pasos para recuperar 1 baya en un arbusto ({REPOSICION_DEFECTO} por defecto).",
            f"Steps to regrow 1 berry on a bush ({REPOSICION_DEFECTO} default).",
        ),
        min=1,
        max=2000,
    ),
    opcion(
        "longitud",
        "entero",
        LONGITUD_DEFECTO,
        _t("Longitud de la vida", "Episode length"),
        _t("Máximo de pasos por vida (6000 = 20 días).", "Maximum steps per life (6000 = 20 days)."),
        min=100,
        max=1000000,
    ),
    opcion(
        "manual",
        "booleano",
        True,
        _t("Manual", "Manual"),
        _t(
            "Carga al nacer los tres hechos estrictos de la pradera (río, arbusto con bayas y lobo).",
            "Loads at birth the three strict facts of the meadow (river, berry bush, and wolf).",
        ),
    ),
]


class MundoPradera2(MundoPradera):
    nombre = "pradera2"
    perfil = PERFIL_PRADERA2

    def __init__(
        self,
        lobos: Any = LOBOS_DEFECTO,
        reposicion: Any = REPOSICION_DEFECTO,
        longitud: Any = LONGITUD_DEFECTO,
        manual: Any = True,
        **_: Any,
    ) -> None:
        self.n_lobos = int(lobos)
        self.reposicion = int(reposicion)
        self.longitud = int(longitud)
        self.usar_manual = manual is True or str(manual).lower() in ("1", "si", "sí", "true", "estricto")
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env: EntornoPradera2 = EntornoPradera2(
            n_lobos=self.n_lobos,
            reposicion=self.reposicion,
            longitud=self.longitud,
        )
        self.t = 0
        self.odometria = Odometria()
        self.correcciones = []
        self._avance = None
        self._nacimiento = (0, 0)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES_PRADERA2)

    def puntuacion(self) -> Dict[str, Any]:
        base = super().puntuacion()
        base["necesidades_a_cero"] = list(self.env.necesidades_a_cero)
        return base
