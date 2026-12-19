"""``MundoLaboratorio``: el mundo MiniGrid con lo que el laboratorio animal necesita, sin cambiar ``MundoMiniGrid``.

- Crea el entorno propio con la configuración de la prueba (``config``, los argumentos del entorno).
- ``comer``: la primitiva de COMER. Con el comedero, ``toggle`` (USAR también es ``toggle``: la respuesta se mide en el
  mundo, no por el verbo). Sin comedero, la de MiniGrid (``forward``, avanzar sobre la meta).
- La alimentación es la del entorno si la lleva (``nivel``, el hambre del comedero); si no, la de MiniGrid.
- La regla de la Actuación (arreglo 0c): al empezar cada Actuación (``ejecutar_primitivas``) le dice al entorno si el
  comedero estaba a la vista en la última observación (la que tenía IdA al decidir); si no, no responde.
- La respuesta demorada (fase 2, paso 0b; solo con el entorno ``IdA-Lab-RespuestaDemorada-v0``): mientras el aparato
  traslada al agente al inicio, cada Actuación se sustituye por esperar, y cada casilla de traslado se suma a la
  odometría como desplazamiento pasivo (vestibular, D22), para que la posición integrada siga siendo la real.
- El diagnóstico añade los ensayos que registra el entorno, el primer contacto con el comedero (``primer_contacto``:
  el primer acto sobre él, con el paso y la alimentación) y, en el instinto, la primera vez que se lleva el medio
  (``primera_medio``). Solo para medir: el organismo no lo lee.

Sin Componentes ni estrategias propios (trinquete de MiniGrid en 0).
"""

import copy
from typing import Any, Dict, List, Optional

from ida.cuerpos.cuadricula import Cuadricula
from ida.mundos.minigrid.adaptador import ACCIONES, CLASES, ESPERA, MAX_SINERGIA, PRIMITIVAS_CUERPO, MundoMiniGrid, Pos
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

    def _objeto_en_pos_a_la_vista(self, pos: Pos) -> bool:
        base = self._base
        if not isinstance(base.grid.get(*pos), _Comedero):
            return False
        rel = base.relative_coords(*pos)
        if rel is None:
            return False
        return self._idx_objeto[int(self._obs["image"][rel[0], rel[1], 0])] == base.grid.get(*pos).type

    def _comedero_a_la_vista(self) -> Any:
        """Si el comedero (o cada objeto, en ``eleccion``) estaba en la última observación de IdA."""
        base = self._base
        if getattr(base, "respuesta_demorada", False):
            return {p for p in base.w_presentes() if self._objeto_en_pos_a_la_vista(p)}
        if getattr(base, "eleccion", False):
            return {p for p in (base.pos_activo, base.pos_inerte) if self._objeto_en_pos_a_la_vista(p)}
        pos = getattr(base, "pos_comedero", None)
        if pos is None:
            return False
        return self._objeto_en_pos_a_la_vista(pos)

    def fijar_combinacion(self, combinacion: Optional[int]) -> None:
        """Fija la combinación equilibrada (0..3) para el siguiente ``reiniciar`` en modo ``eleccion``."""
        if self.env is None:
            self.env = self._gym.make(self.entorno, disable_env_checker=True, **self.config)
        self._base.combinacion_eleccion = combinacion

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        base = self._base
        traslado = bool(getattr(base, "respuesta_demorada", False)) and base.en_traslado()
        if traslado:
            primitivas = [ESPERA]                 # traslado pasivo de la respuesta demorada: el agente no actúa
        empezar = getattr(base, "empezar_actuacion", None)
        if empezar is not None:
            empezar(self._comedero_a_la_vista())
        if getattr(base, "respuesta_demorada", False):
            base.comer_en_actuacion = self.comer in primitivas      # ninguna fijación cae en esta Actuación (F2-10)
        efecto = super().ejecutar_primitivas(primitivas)
        if getattr(base, "respuesta_demorada", False):
            for delta in base.ultimo_traslado:    # el desplazamiento pasivo, transducido a la odometría (D22)
                self.odometria.avanzar(delta)
            base.ultimo_traslado = []
        return efecto

    def _alimentacion(self) -> float:
        nivel = getattr(self._base, "nivel", None)
        if nivel is None:
            return super()._alimentacion()
        return float(nivel)

    def _anotar_hitos(self, primitiva: str, delante: Any, clase_delante: Optional[str], pos: Pos) -> None:
        """Además de los de MiniGrid, el primer acto sobre el comedero (``primer_contacto``; por objeto en ``eleccion``)
        y la primera vez que se lleva el medio de la prueba de instinto (``primera_medio``)."""
        super()._anotar_hitos(primitiva, delante, clase_delante, pos)
        base = self._base
        if getattr(base, "eleccion", False):
            por_obj = self.hitos.setdefault("primer_contacto_objetos", {"activo": None, "inerte": None})
            coger = self.hitos.setdefault("intentos_coger", dict.fromkeys(base.clases_eleccion, 0))
            if isinstance(delante, _Comedero):
                if primitiva == "pickup" and clase_delante is not None:
                    coger[clase_delante] = coger.get(clase_delante, 0) + 1
                if primitiva in ("toggle", "pickup", "forward", "drop"):
                    papel = "activo" if clase_delante == base.forma_activo else "inerte"
                    nivel = getattr(base, "nivel", None)
                    hito = {"paso": self.t - 1, "nivel": round(float(nivel), 4) if nivel is not None else None,
                            "acto": primitiva, "clase": clase_delante}
                    if por_obj[papel] is None:
                        por_obj[papel] = hito
                    if self.hitos.get("primer_contacto") is None:
                        self.hitos["primer_contacto"] = dict(hito)
        elif (self.hitos.get("primer_contacto") is None and isinstance(delante, _Comedero)
                and primitiva in ("toggle", "pickup", "forward", "drop")):
            nivel = getattr(base, "nivel", None)
            self.hitos["primer_contacto"] = {"paso": self.t - 1, "nivel": round(float(nivel), 4) if nivel is not None else None,
                                             "acto": primitiva}
        medio = getattr(base, "medio", None)
        llevado = base.carrying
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
            if getattr(self._base, "eleccion", False):
                d["primer_contacto_objetos"] = copy.deepcopy(
                    self.hitos.get("primer_contacto_objetos", {"activo": None, "inerte": None}))
                d["intentos_coger"] = dict(self.hitos.get("intentos_coger", dict.fromkeys(self._base.clases_eleccion, 0)))
                d["clase_activo"] = self._base.forma_activo
                d["clase_inerte"] = self._base.forma_inerte
        return d
