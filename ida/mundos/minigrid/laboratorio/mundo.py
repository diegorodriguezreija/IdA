"""``MundoLaboratorio``: el mundo MiniGrid con lo que el laboratorio animal necesita, sin cambiar ``MundoMiniGrid``.

- Crea el entorno propio con la configuración de la prueba (``config``, los argumentos del entorno).
- ``comer``: la primitiva de COMER. Con el comedero, ``toggle`` (USAR también es ``toggle``: la respuesta se mide en el
  mundo, no por el verbo). Sin comedero, la de MiniGrid (``forward``, avanzar sobre la meta).
- La alimentación es la del entorno si la lleva (``nivel``, el hambre del comedero); si no, la de MiniGrid.
- El diagnóstico añade los ensayos que registra el entorno. Solo para medir: el organismo no lo lee.

Sin Componentes ni estrategias propios (trinquete de MiniGrid en 0).
"""

import copy
from typing import Any, Dict, Optional

from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.minigrid.adaptador import ACCIONES, MAX_SINERGIA, PRIMITIVAS_CUERPO, MundoMiniGrid
from ida.mundos.minigrid.laboratorio.entornos import registrar_entornos
from ida.nucleo.mundo import Registro
from ida.nucleo.vocabulario import Verbo


class MundoLaboratorio(MundoMiniGrid):
    def __init__(self, entorno: str, config: Optional[Dict[str, Any]] = None, comer: str = "forward", **_: Any) -> None:
        if comer not in ACCIONES:
            raise ValueError(f"primitiva de COMER desconocida: {comer}")
        registrar_entornos()
        super().__init__(entorno=entorno)
        self.config = copy.deepcopy(dict(config or {}))
        self.comer = comer

    def reiniciar(self, semilla: Optional[int]) -> None:
        if self.env is None:
            self.env = self._gym.make(self.entorno, disable_env_checker=True, **self.config)
        super().reiniciar(semilla)

    def registro(self) -> Registro:
        primitivas = dict(PRIMITIVAS_CUERPO)
        primitivas[Verbo.COMER.value] = self.comer
        return Registro(cuerpo=Cuadricula(max_sinergia=MAX_SINERGIA, locomocion="giro", primitivas=primitivas))

    def _alimentacion(self) -> float:
        nivel = getattr(self._base, "nivel", None)
        if nivel is None:
            return super()._alimentacion()
        return float(nivel)

    def diagnostico(self) -> Dict[str, Any]:
        d = super().diagnostico()
        ensayos = getattr(self._base, "ensayos", None)
        if ensayos is not None:
            d["ensayos"] = copy.deepcopy(list(ensayos))
        return d
