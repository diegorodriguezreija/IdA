"""``MundoLaboratorio``: el mundo MiniGrid con lo que el laboratorio animal necesita, sin cambiar ``MundoMiniGrid``.

- Crea el entorno propio con la configuración de la prueba (``config``, los argumentos del entorno).
- ``comer``: la primitiva de COMER. Con el comedero, ``toggle`` (USAR también es ``toggle``: la respuesta se mide en el
  mundo, no por el verbo). Sin comedero, la de MiniGrid (``forward``, avanzar sobre la meta).
- La alimentación es la del entorno si la lleva (``nivel``, el hambre del comedero); si no, la de MiniGrid.
- La regla de la Actuación (arreglo 0c): al empezar cada Actuación (``ejecutar_primitivas``) le dice al entorno si el
  comedero estaba a la vista en la última observación (la que tenía IdA al decidir); si no, no responde.
- El diagnóstico añade los ensayos que registra el entorno, el primer contacto con el comedero (``primer_contacto``:
  el primer acto sobre él, con el paso y la alimentación) y, en el instinto, la primera vez que se lleva el medio
  (``primera_medio``). Solo para medir: el organismo no lo lee.

Sin Componentes ni estrategias propios (trinquete de MiniGrid en 0).
"""

import copy
from typing import Any, Dict, List, Optional

from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.minigrid.adaptador import ACCIONES, CLASES, MAX_SINERGIA, PRIMITIVAS_CUERPO, MundoMiniGrid, Pos
from ida.mundos.minigrid.laboratorio.entornos import _Comedero, registrar_entornos
from ida.nucleo.mundo import Efecto, Registro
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

    def _comedero_a_la_vista(self) -> bool:
        """Si el comedero estaba en la última observación (la casilla con su tipo en la imagen que recibió IdA)."""
        base = self._base
        pos = getattr(base, "pos_comedero", None)
        if pos is None or not isinstance(base.grid.get(*pos), _Comedero):
            return False
        rel = base.relative_coords(*pos)
        if rel is None:
            return False
        return self._idx_objeto[int(self._obs["image"][rel[0], rel[1], 0])] == base.grid.get(*pos).type

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        empezar = getattr(self._base, "empezar_actuacion", None)
        if empezar is not None:
            empezar(self._comedero_a_la_vista())
        return super().ejecutar_primitivas(primitivas)

    def _alimentacion(self) -> float:
        nivel = getattr(self._base, "nivel", None)
        if nivel is None:
            return super()._alimentacion()
        return float(nivel)

    def _anotar_hitos(self, primitiva: str, delante: Any, clase_delante: Optional[str], pos: Pos) -> None:
        """Además de los de MiniGrid, el primer acto sobre el comedero (``primer_contacto``) y la primera vez que se lleva
        el medio de la prueba de instinto (``primera_medio``)."""
        super()._anotar_hitos(primitiva, delante, clase_delante, pos)
        if (self.hitos.get("primer_contacto") is None and isinstance(delante, _Comedero)
                and primitiva in ("toggle", "pickup", "forward", "drop")):
            nivel = getattr(self._base, "nivel", None)
            self.hitos["primer_contacto"] = {"paso": self.t - 1, "nivel": round(float(nivel), 4) if nivel is not None else None,
                                             "acto": primitiva}
        medio = getattr(self._base, "medio", None)
        llevado = self._base.carrying
        if (medio is not None and self.hitos.get("primera_medio") is None and llevado is not None
                and CLASES.get(str(llevado.type)) == medio):
            self.hitos["primera_medio"] = self.t

    def diagnostico(self) -> Dict[str, Any]:
        d = super().diagnostico()
        d["primera_medio"] = self.hitos.get("primera_medio")
        ensayos = getattr(self._base, "ensayos", None)
        if ensayos is not None:
            d["ensayos"] = copy.deepcopy(list(ensayos))
            d["primer_contacto"] = copy.deepcopy(self.hitos.get("primer_contacto"))
        return d
