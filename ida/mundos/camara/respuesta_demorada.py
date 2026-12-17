"""El aparato de la respuesta demorada en la cámara operante (fase 2, paso 0b; diseño en
``datos/evaluacion/fase2_paso0b/DISENO.md``, §2.3 y condiciones 0a–0h). Un instrumento de medida: solo existe con la
opción ``respuesta_demorada`` de la configuración de ``MundoCamara``.

Nueve ranuras; en cada posición del protocolo puede haber un operando W de clase «cuenco» («plato» en la variante
reservada). Morder una W es el COMER del protocolo (``ida.mundos.respuesta_demorada.Protocolo``: ensayos, hambre fijada
en ``nivel_fijado``, ventanas y registro). Lo que no está no se puede morder. La regla de la Actuación vale como en la caja: una W
solo responde si estaba al empezar la Actuación. Con ``orden_inverso`` (variante reservada), la posición i del protocolo
está en la ranura 8 − i.

Misma interfaz que ``entorno.Caja`` en lo que usa ``MundoCamara`` (``reiniciar``, ``terminado``, ``en_ranura``,
``a_la_vista``, ``empezar_actuacion``, ``actuar``, ``nivel``, ``niveles``, ``necesidades``, ``ranuras``, ``ensayos``,
``hitos``, ``pasos``, ``duracion``, ``disposicion``, ``nivel_al_nacer``, ``eleccion``).
"""

from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.camara.entorno import ACTOS, ESPERAR, RESPUESTA
from ida.mundos.respuesta_demorada import Protocolo


class CajaRespuestaDemorada:
    """La caja con nueve ranuras y el protocolo de la respuesta demorada."""

    respuesta_demorada = True
    eleccion = False
    combinacion_eleccion: Optional[int] = None
    necesidades: Optional[List[Dict[str, Any]]] = None

    def __init__(self, clase: str = "cuenco", orden_inverso: bool = False, demora_larga: int = 24,
                 ventana: Any = (4, 4), intervalo: Any = (2, 6), previos: int = 8, bloques: int = 4,
                 racion: float = 0.32, gasto: float = 0.04, nivel_fijado: float = 50.0, **_: Any) -> None:
        self.clase = str(clase)
        self.orden_inverso = bool(orden_inverso)
        self.protocolo = Protocolo(n=9, demora_larga=demora_larga, ventana=ventana, intervalo=intervalo,
                                   previos=previos, bloques=bloques, racion=racion, gasto=gasto,
                                   nivel_fijado=nivel_fijado, traslado=False)
        self.ranuras = self.protocolo.n
        self.duracion = self.protocolo.cota_pasos()
        self.niveles: Dict[str, float] = {}
        self.reiniciar()

    def ranura_de(self, pos: int) -> int:
        return self.ranuras - 1 - pos if self.orden_inverso else pos

    def pos_de(self, ranura: int) -> int:
        return self.ranura_de(ranura)            # la inversión es su propia inversa

    # --- vida -----------------------------------------------------------------------------------------------------
    def reiniciar(self, semilla: Optional[int] = None) -> None:
        self.protocolo.reiniciar(semilla)
        self.pasos = 0
        self._visto_al_empezar: Set[int] = set()
        self.hitos: Dict[str, Any] = {"primer_contacto": None, "actos": {}}
        self.disposicion = {f"posicion_{i}": self.ranura_de(i) for i in range(self.ranuras)}

    @property
    def nivel(self) -> float:
        return float(self.protocolo.nivel)

    @property
    def nivel_al_nacer(self) -> float:
        return float(self.protocolo.nivel_al_nacer)

    @property
    def ensayos(self) -> List[Dict[str, Any]]:
        return self.protocolo.ensayos

    def terminado(self) -> bool:
        return self.protocolo.terminado() or self.pasos >= self.duracion

    # --- lo que hay -------------------------------------------------------------------------------------------------
    def en_ranura(self, r: int) -> Optional[str]:
        return self.clase if self.pos_de(r) in self.protocolo.presentes() else None

    def a_la_vista(self) -> List[Tuple[int, str]]:
        return [(r, self.clase) for r in range(self.ranuras) if self.en_ranura(r) is not None]

    # --- acción -------------------------------------------------------------------------------------------------------
    def empezar_actuacion(self) -> None:
        """Principio de una Actuación: qué W estaban (la regla de la Actuación)."""
        self._visto_al_empezar = set(self.protocolo.presentes())

    def actuar(self, primitiva: str) -> Optional[str]:
        """Una primitiva: un paso de tiempo. Devuelve lo que hay en la ranura justo después del acto, antes de que corra
        el reloj (None con ``esperar`` o si queda vacía)."""
        despues = None
        if primitiva != ESPERAR:
            acto, _, r = primitiva.rpartition("_")
            if acto not in ACTOS or not r.isdigit() or not 0 <= int(r) < self.ranuras:
                raise ValueError(f"primitiva desconocida: {primitiva}")
            ranura = int(r)
            pos = self.pos_de(ranura)
            if self.en_ranura(ranura) is not None:
                if self.hitos["primer_contacto"] is None:
                    self.hitos["primer_contacto"] = {"paso": self.pasos, "nivel": round(self.nivel, 4), "acto": acto}
                clave = f"{acto} {self.clase}"
                self.hitos["actos"][clave] = self.hitos["actos"].get(clave, 0) + 1
                if acto == RESPUESTA and pos in self._visto_al_empezar:
                    self.protocolo.elegir(pos)
            despues = self.en_ranura(ranura)
        self.pasos += 1
        self.protocolo.avanzar()
        return despues
