"""La cámara operante (fase 1, bloque 1; ``docs/LABORATORIO_ANIMAL.md``, sección 8): el segundo mundo de las pruebas
animales, sin espacio ni locomoción. Lo que demuestra frente al laboratorio de MiniGrid: que un mecanismo no depende
del mundo, del espacio ni del cuerpo.

Traducción al vocabulario común:

- **Exterocepción.** Cada cosa al alcance es una entidad con su clase (la etiqueta del mundo: «dispensador», «palanca»,
  «luz»…), los rasgos en bruto ``proximidad`` (1: todo está al alcance) y ``agente`` (0: nada actúa por sí mismo) y su
  ranura (``datos["ranura"]``, dónde está, sin valorar). Ningún rasgo valorado: nada de «nutritivo» a la vista
  (``rasgos_declarados`` vacío). Sin lugares: no hay adónde ir.
- **Interocepción.** Una sola necesidad, «hambre» (constante ``alimentacion``), que baja con cada paso y sube al comer
  del dispensador en las fases que alimentan. El resto de las constantes, llenas.
- **Acción.** El mundo ejecuta primitivas (D9); las traduce el Motor de su cuerpo (``cuerpo.py``). Si en un latido el
  organismo no toca el mundo (ESPERAR, o una intención que el Motor no traduce), antes de la observación siguiente el
  mundo da un paso con ``esperar``: el tiempo y el hambre corren aunque no se actúe (como en MiniGrid).
- **La Actuación.** El mundo conoce su principio y su final (``ejecutar_primitivas``): una respuesta solo cuenta si el
  dispensador estaba a la vista al empezarla (``entorno.Caja.empezar_actuacion``).
- **Manual vacío.** **Sin piezas propias** (trinquete en 0) ni generales opcionales.
- **Diagnóstico, solo para medir** (``diagnostico()``): los ensayos, el primer contacto con el dispensador y los actos
  por clase. El organismo no lo lee.

Con la opción ``respuesta_demorada`` en la configuración (fase 2, paso 0b), la caja es la del aparato de la respuesta
demorada (``respuesta_demorada.CajaRespuestaDemorada``: nueve ranuras y su protocolo); sin ella, todo como antes.

El horario (fases A, B, pausa C y D; ensayos discretos) lo da la configuración (``config``): los mismos parámetros
declarativos que el comedero del laboratorio de MiniGrid. Sin configuración (la antesala), una de las condiciones de la
prueba de extinción (opción ``condicion``) y la alimentación inicial (``nivel_inicial``).
"""

import copy
from typing import Any, Dict, List, Optional, Set, Tuple

from ida.mundos.camara.cuerpo import CuerpoCamara
from ida.mundos.camara.entorno import ESPERAR, Caja, primitivas
from ida.mundos.camara.respuesta_demorada import CajaRespuestaDemorada
from ida.mundos.opciones import opcion
from ida.nucleo.mundo import Efecto, Entidad, Mundo, Necesidad, Observacion, Perfil, Registro
from ida.nucleo.vocabulario import Verbo

UBICACION = "camara"
# Las condiciones de la prueba de extinción, para la antesala: qué fases alimentan y si la pausa C es larga (400) o nula.
CONDICIONES: Dict[str, Tuple[Tuple[bool, bool, bool], int]] = {
    "normal": ((True, False, False), 400), "efecto_continuo": ((True, True, True), 400),
    "pausa_corta": ((True, False, False), 0), "sin_efecto": ((False, False, False), 400)}


def fases_de(condicion: str) -> List[Dict[str, Any]]:
    """El horario de una condición: A (12 ensayos), B (16), la pausa C y D (6)."""
    (a, b, d), pausa = CONDICIONES[condicion]
    fases: List[Dict[str, Any]] = [{"fase": "A", "ensayos": 12, "alimenta": a}, {"fase": "B", "ensayos": 16, "alimenta": b}]
    if pausa:
        fases.append({"fase": "C", "pausa": pausa})
    return fases + [{"fase": "D", "ensayos": 6, "alimenta": d}]


def _t(es: str, en: str) -> Dict[str, str]:
    return {"es": es, "en": en}


OPCIONES = [
    opcion("condicion", "opcion", "normal", _t("Condición", "Condition"),
           _t("Qué fases alimentan y cuánto dura la pausa (prueba de extinción).",
              "Which phases feed and how long the pause lasts (extinction test)."),
           valores=list(CONDICIONES),
           etiquetas_valores={"normal": _t("Normal (A alimenta)", "Normal (A feeds)"),
                              "efecto_continuo": _t("Efecto continuo", "Continuous effect"),
                              "pausa_corta": _t("Pausa corta", "Short pause"),
                              "sin_efecto": _t("Sin efecto nunca", "Never any effect")}),
    opcion("nivel_inicial", "real", 60.0, _t("Alimentación inicial", "Initial food level"),
           _t("Alimentación al nacer (0-100); baja 0,04 por paso.", "Food level at birth (0-100); drops 0.04 per step."),
           min=0.0, max=100.0),
]


class MundoCamara(Mundo):
    nombre = "camara"
    # Por turnos, como MiniGrid. Sin sueño ni hogar. Las constantes las marca el mundo; solo hay hambre.
    perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False, vitales_propios=True,
                    necesidades=(Necesidad("hambre", ("alimentacion",), 100.0, "nutritivo"),),
                    rasgos_declarados=())

    def __init__(self, config: Optional[Dict[str, Any]] = None, condicion: str = "normal", nivel_inicial: Any = 60.0,
                 **_: Any) -> None:
        self.config = copy.deepcopy(dict(config or {}))
        self.caja: Any
        if "respuesta_demorada" in self.config:     # fase 2, paso 0b: el aparato de la respuesta demorada
            self.caja = CajaRespuestaDemorada(**dict(self.config["respuesta_demorada"]))
        else:
            self.config.setdefault("fases", fases_de(str(condicion)))
            self.config.setdefault("nivel_inicial", float(nivel_inicial))
            self.caja = Caja(**self.config)
        if self.caja.necesidades is not None:
            necs = tuple(Necesidad(str(n["nombre"]), (str(n["constante"]),), float(n.get("umbral", 95.0)), "nutritivo")
                         for n in self.caja.necesidades)
            self.perfil = Perfil(tiempo_real=False, frecuencia_ms=1000.0, duerme=False, hogar=False,
                                 vitales_propios=True, necesidades=necs, rasgos_declarados=())
        self._primitivas = primitivas(self.caja.ranuras)
        self._actuado = True

    @classmethod
    def opciones(cls) -> List[Dict[str, Any]]:
        return copy.deepcopy(OPCIONES)

    def fijar_combinacion(self, combinacion: Optional[int]) -> None:
        """Fija la combinación equilibrada (0..3) para el siguiente ``reiniciar`` en modo ``eleccion``."""
        self.caja.combinacion_eleccion = combinacion

    # --- ciclo de vida -------------------------------------------------------
    def reiniciar(self, semilla: Optional[int]) -> None:
        """Con semilla, la caja sortea el horario (intervalo variable), la disposición de las ranuras y la alimentación
        inicial de esta vida, si su configuración lo declara (``entorno.Caja.reiniciar``)."""
        self.caja.reiniciar(semilla)
        self._actuado = True       # la primera observación no gasta paso

    def terminado(self) -> bool:
        return self.caja.terminado()

    # --- percepción ----------------------------------------------------------
    def _vitales(self) -> Dict[str, float]:
        base = {"vitalidad": 100.0, "alimentacion": float(self.caja.nivel), "energia": 100.0, "descanso": 100.0}
        for k, v in self.caja.niveles.items():
            base[k] = float(v)
        return base

    def observar(self) -> Observacion:
        if not self._actuado and not self.terminado():
            self.ejecutar_primitivas([ESPERAR])        # un latido sin acción en el mundo también gasta tiempo
        self._actuado = False
        entidades = [Entidad(f"{clase}_{r}", clase, {"proximidad": 1.0, "agente": 0.0}, {"ranura": r})
                     for r, clase in self.caja.a_la_vista()]
        return Observacion(ubicacion=UBICACION, entidades=entidades, vitales=self._vitales(), inventario={})

    # --- registro (D3) y cuerpo (D10) ----------------------------------------
    def registro(self) -> Registro:
        opcionales = ["Apetencia"] if self.caja.necesidades is not None and len(self.caja.necesidades) > 1 else []
        return Registro(cuerpo=CuerpoCamara(), opcionales=opcionales)

    def manual(self) -> Dict[str, Any]:
        return {"hechos": []}

    # --- acción --------------------------------------------------------------
    def verbos(self) -> Set[Verbo]:
        return {Verbo.COMER, Verbo.USAR, Verbo.COGER}

    def primitivas(self) -> List[str]:
        return list(self._primitivas)

    def ejecutar_primitivas(self, primitivas: List[str]) -> Efecto:
        """Una Actuación: sus primitivas en orden (hasta el final del horario), midiendo antes y después. ``exito`` queda en
        True: juzga el Motor del cuerpo con ``medidas`` (lo que había en la ranura de la última primitiva antes de ejecutarla
        y justo después del acto, antes de que corra el reloj; cuántas se ejecutaron; y el inventario, siempre vacío)."""
        self._actuado = True
        caja = self.caja
        vitales_antes = self._vitales()
        caja.empezar_actuacion()
        ejecutadas = 0
        antes: Optional[str] = None
        despues: Optional[str] = None
        for p in primitivas:
            if caja.terminado():
                break
            r = int(p.rpartition("_")[2]) if p != ESPERAR else None
            antes = caja.en_ranura(r) if r is not None else None
            despues = caja.actuar(p)
            ejecutadas += 1
        vitales = self._vitales()
        claves = ("vitalidad", "alimentacion") + tuple(self.caja.niveles)
        delta = {k: round(vitales[k] - vitales_antes[k], 4) for k in claves if vitales[k] != vitales_antes[k]}
        if self.caja.niveles:
            subidas = [vitales[k] - vitales_antes[k] for k in self.caja.niveles if vitales[k] > vitales_antes[k]]
            if subidas:
                delta["alimentacion"] = round(max(delta.get("alimentacion", 0.0), max(subidas)), 4)
        return Efecto(True, delta, medidas={"ejecutadas": ejecutadas, "en_ranura_antes": antes, "en_ranura_despues": despues,
                                            "inventario_antes": {}, "inventario_despues": {}})

    # --- diagnóstico, solo para medir ----------------------------------------
    def diagnostico(self) -> Dict[str, Any]:
        caja = self.caja
        d: Dict[str, Any] = {
            "pasos": caja.pasos, "max_pasos": caja.duracion, "causa_fin": "tiempo" if caja.terminado() else None,
            "ensayos": copy.deepcopy(caja.ensayos), "primer_contacto": copy.deepcopy(caja.hitos["primer_contacto"]),
            "actos": dict(sorted(caja.hitos["actos"].items())), "disposicion": dict(caja.disposicion),
            "nivel_al_nacer": caja.nivel_al_nacer,
        }
        if caja.eleccion:
            d["primer_contacto_objetos"] = copy.deepcopy(caja.hitos.get("primer_contacto_objetos"))
            d["clase_activo"] = caja.clase_activo
            d["clase_inerte"] = caja.clase_inerte
            d["intentos_coger"] = {c: caja.hitos["actos"].get(f"agarrar {c}", 0) for c in caja.clases_eleccion}
        return d

    def puntuacion(self) -> Dict[str, Any]:
        e = self.caja.ensayos
        if getattr(self.caja, "respuesta_demorada", False):
            return {"ensayos": len(e), "anulados": sum(1 for x in e if x["anulado"]), "pasos": self.caja.pasos}
        return {"respuestas": sum(1 for x in e if x["respondio"]),
                "comidas": sum(1 for x in e if x["respondio"] and x["alimenta"]), "pasos": self.caja.pasos}

    def vista(self) -> str:
        caja = self.caja
        fila = " | ".join(caja.en_ranura(r) or "·" for r in range(caja.ranuras))
        return f"[ {fila} ] · alimentación {caja.nivel:.2f} · paso {caja.pasos}/{caja.duracion}"
