"""Adaptador de la pradera 2 al contrato ``Mundo`` de IdA (encargos 92 y 94).

Soporta ``cuerpo="simple"`` (por defecto, trazas idénticas a ``origin/main``) y ``cuerpo="cascada"`` (energía y descanso
separados de 0 a 9, microsueños en calma y necesidad ``cansancio`` leyendo ``descanso``).
"""

from __future__ import annotations

import copy
from typing import Any, Dict, List, Optional

from ida.cuerpos.cuadricula.odometria import Odometria
from ida.mundos.opciones import opcion
from ida.mundos.pradera.adaptador import MundoPradera, _t, cargar_manual
from ida.mundos.pradera2.entorno import (
    CUERPOS_PRADERA2,
    CUERPO_DEFECTO,
    LOBOS_DEFECTO,
    LONGITUD_DEFECTO,
    MAX_NECESIDAD,
    REPOSICION_DEFECTO,
    EntornoPradera2,
)
from ida.mundos.pradera2.perfil import PERFIL_PRADERA2, PERFIL_PRADERA2_CASCADA
from ida.nucleo.mundo import Efecto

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
    opcion(
        "cuerpo",
        "opcion",
        CUERPO_DEFECTO,
        _t("Cuerpo", "Body"),
        _t(
            "Simple: presión de sueño y reserva unificadas en energía. Cascada: descanso y energía separados con microsueños en calma.",
            "Simple: sleep pressure and reserve unified in energy. Cascade: separate rest and energy with calm-only microsleeps.",
        ),
        valores=list(CUERPOS_PRADERA2),
        etiquetas_valores={
            "simple": _t("Simple (energía única)", "Simple (unified energy)"),
            "cascada": _t("En cascada (descanso y energía separados)", "Cascade (separate rest and energy)"),
        },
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
        cuerpo: Any = CUERPO_DEFECTO,
        **_: Any,
    ) -> None:
        cuerpo_str = str(cuerpo).strip()
        if cuerpo_str not in CUERPOS_PRADERA2:
            raise ValueError(f"cuerpo debe ser uno de {CUERPOS_PRADERA2}, recibido {cuerpo!r}")
        self.cuerpo = cuerpo_str
        self.perfil = PERFIL_PRADERA2_CASCADA if self.cuerpo == "cascada" else PERFIL_PRADERA2
        self.n_lobos = int(lobos)
        self.reposicion = int(reposicion)
        self.longitud = int(longitud)
        self.usar_manual = manual is True or str(manual).lower() in ("1", "si", "sí", "true", "estricto")
        self._manual: Dict[str, Any] = cargar_manual() if self.usar_manual else {}
        self.env: EntornoPradera2 = EntornoPradera2(
            n_lobos=self.n_lobos,
            reposicion=self.reposicion,
            longitud=self.longitud,
            cuerpo=self.cuerpo,
        )
        self.t = 0
        self.odometria = Odometria()
        self.correcciones = []
        self._avance = None
        self._nacimiento = (0, 0)

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES_PRADERA2)

    def _vitales(self) -> Dict[str, float]:
        if self.cuerpo != "cascada":
            return super()._vitales()
        escala = 100.0 / MAX_NECESIDAD
        return {
            "vitalidad": self.env.salud * escala,
            "alimentacion": min(self.env.comida, self.env.agua) * escala,
            "energia": self.env.energia * escala,
            "descanso": self.env.descanso * escala,
            "comida": self.env.comida * escala,
            "agua": self.env.agua * escala,
        }

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        if self.cuerpo != "cascada":
            return super().ejecutar_primitivas(primitivas)
        antes = {
            "salud": self.env.salud,
            "comida": self.env.comida,
            "agua": self.env.agua,
            "energia": self.env.energia,
            "descanso": self.env.descanso,
        }
        self._avance = None
        ejecutadas = 0
        delante_antes: Optional[Dict[str, Any]] = None
        for primitiva in primitivas:
            if self.env.terminado:
                break
            delante_antes = self._cosa_delante()
            res = self.env.step(primitiva)
            ejecutadas += 1
            self.t = self.env.paso
            if primitiva.startswith("move_"):
                self._avance = bool(res["avance"])
                if self._avance:
                    self.odometria.avanzar(self.env.orientacion)

        ef = self._efecto(antes)
        ef.medidas = {
            "inventario_antes": {},
            "inventario_despues": {},
            "objetos": [],
            "ejecutadas": ejecutadas,
            "delante_antes": delante_antes,
            "delante_despues": self._cosa_delante(),
        }
        return ef

    def _efecto(self, antes: Dict[str, int]) -> Efecto:
        if self.cuerpo != "cascada":
            return super()._efecto(antes)
        escala = 100.0 / MAX_NECESIDAD
        delta: Dict[str, float] = {
            "vitalidad": (self.env.salud - antes["salud"]) * escala,
            "alimentacion": (min(self.env.comida, self.env.agua) - min(antes["comida"], antes["agua"])) * escala,
            "energia": (self.env.energia - antes["energia"]) * escala,
            "descanso": (self.env.descanso - antes["descanso"]) * escala,
            "comida": (self.env.comida - antes["comida"]) * escala,
            "agua": (self.env.agua - antes["agua"]) * escala,
        }
        if self.env.comida > antes["comida"] or self.env.agua > antes["agua"]:
            delta["alimentacion"] = max(
                delta["alimentacion"],
                max(self.env.comida - antes["comida"], self.env.agua - antes["agua"]) * escala,
            )
        delta = {k: round(v, 2) for k, v in delta.items() if v}
        return Efecto(True, delta, causa=None, obtenido=None, muerte=self.env.salud <= 0)

    def puntuacion(self) -> Dict[str, Any]:
        base = super().puntuacion()
        base["necesidades_a_cero"] = list(self.env.necesidades_a_cero)
        return base

    def vista(self) -> str:
        texto = super().vista()
        if self.cuerpo == "cascada":
            return texto + f" descanso {self.env.descanso}"
        return texto
