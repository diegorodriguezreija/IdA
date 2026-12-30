"""El cuerpo: constantes vitales, química e indicadores generales (el ritmo del latido lo fija ``Regulacion``)."""

from dataclasses import dataclass, field
from typing import Dict, Optional, Tuple

from ida.nucleo.pieza import acotar
from ida.nucleo.vocabulario import Afecto

VITALES = ("vitalidad", "alimentacion", "energia", "descanso")


@dataclass
class Soma:
    vitalidad: float = 100.0
    alimentacion: float = 80.0
    energia: float = 90.0
    descanso: float = 90.0
    dopamina: float = 35.0        # «querer»: sube con el error de predicción positivo, vuelve a 35
    placer: float = 20.0          # «disfrutar»: sube al comer, baja solo
    estres: float = 0.05          # en [0, 1]
    dormido: bool = False
    afecto: Afecto = Afecto.CALMA
    cargando: Optional[str] = None             # clase de lo que lleva encima
    indicadores: Dict[str, float] = field(default_factory=lambda: {"peligro": 0.0, "tension": 0.0, "calma": 1.0})
    vitales_propios: Tuple[str, ...] = ()      # constantes que marca el mundo (no el metabolismo)
    agotado_previo: bool = False               # el latido anterior agotó la amplitud

    DOPAMINA_BASAL = 35.0
    HAMBRE_CRITICA = 15.0

    # --- estado -------------------------------------------------------------
    @property
    def esta_vivo(self) -> bool:
        return self.vitalidad > 0.0

    def valores(self) -> Dict[str, float]:
        return {k: round(getattr(self, k), 2) for k in VITALES + ("dopamina", "placer")} | {"estres": round(self.estres, 3)}

    @property
    def valencia(self) -> float:
        """Valencia del estado afectivo, en [−1, 1] (decisión 9): lo agradable (placer) menos la tensión
        (estrés). 0 con placer y estrés nulos."""
        return acotar(self.placer / 100.0 - self.estres, -1.0, 1.0)

    def hambre(self) -> float:
        """Urgencia de alimentarse, en [0, 1]."""
        return acotar((70.0 - self.alimentacion) / 70.0)

    def cansancio(self) -> float:
        return acotar((60.0 - self._reserva_de_sueño()) / 60.0)

    # --- cambios ------------------------------------------------------------
    def metabolismo(self) -> None:
        """Desgaste y recuperación de un latido. No toca las constantes que marca el mundo."""
        def cambia(nombre: str, delta: float) -> None:
            if nombre not in self.vitales_propios:
                setattr(self, nombre, acotar(getattr(self, nombre) + delta, 0.0, 100.0))

        if self.dormido:
            cambia("descanso", +4.0)
            cambia("energia", +3.0)
            if self.alimentacion >= 25.0:
                cambia("vitalidad", +1.0)
        else:
            cambia("alimentacion", -(0.5 + (0.3 if self.cargando else 0.0)))
            cambia("descanso", -0.3)
            cambia("energia", +0.3 if self.alimentacion > 20.0 else -1.0)
            if self.alimentacion >= 60.0 and self.descanso >= 50.0:
                cambia("vitalidad", +0.5)
        if self.alimentacion <= 0.0:
            cambia("vitalidad", -2.0)
        self.placer = acotar(self.placer - 1.0, 0.0, 100.0)
        self.dopamina = acotar(self.dopamina - 0.15 * (self.dopamina - self.DOPAMINA_BASAL), 0.0, 100.0)

    def aplicar(self, delta: Dict[str, float]) -> None:
        for nombre, d in delta.items():
            if nombre in VITALES:
                setattr(self, nombre, acotar(getattr(self, nombre) + d, 0.0, 100.0))
        if delta.get("alimentacion", 0.0) > 0:
            self.placer = acotar(self.placer + 2.0 * delta["alimentacion"], 0.0, 100.0)
            if self.placer >= 60.0:
                self.estres = acotar(self.estres * 0.5)

    def sincronizar(self, vitales: Dict[str, float]) -> None:
        """Copia las constantes que marca el mundo (p. ej. salud y comida de un juego)."""
        for nombre, valor in vitales.items():
            if nombre in VITALES:
                setattr(self, nombre, acotar(valor, 0.0, 100.0))

    def error_prediccion(self, rpe: float) -> None:
        """Dopamina: sube o baja con el error de predicción de recompensa."""
        self.dopamina = acotar(self.dopamina + rpe, 0.0, 100.0)

    # --- indicadores y afecto ----------------------------------------------
    def actualizar_indicadores(self, peligro: float, tension: float, novedad: float) -> None:
        """Los tres indicadores generales (peligro, tensión, calma), con el arousal como base."""
        urgencia = max(peligro, self.hambre() if self.alimentacion <= self.HAMBRE_CRITICA else 0.0)
        self.estres = acotar(0.7 * self.estres + 0.3 * urgencia)
        calma = acotar(1.0 - max(peligro, tension, self.estres))
        self.indicadores = {"peligro": round(peligro, 3), "tension": round(tension, 3), "calma": round(calma, 3)}
        if self.dormido:
            self.afecto = Afecto.DORMIDO
        elif peligro >= 0.75:
            self.afecto = Afecto.PANICO if self.estres >= 0.6 else Afecto.MIEDO
        elif peligro >= 0.4 or self.alimentacion <= self.HAMBRE_CRITICA:
            self.afecto = Afecto.ALERTA
        elif self.cansancio() >= 0.6:
            self.afecto = Afecto.CANSANCIO
        elif novedad >= 0.6:
            self.afecto = Afecto.CURIOSIDAD
        else:
            self.afecto = Afecto.CALMA

    # --- dopamina tónica (paso 3) ------------------------------------------
    # Dopamina tónica: la tasa media de progreso por latido que obtiene el organismo (en las unidades del progreso de una
    # estrategia, decisión 16). Es el ritmo esperado frente al que se agota una conducta (Charnov, 1976; Niv y
    # colaboradores, 2007). El Core la inicia con ``Perfil.ritmo_esperado_estrategia`` y la mueve con ``aprender_ritmo``.
    dopamina_tonica: float = 0.02

    # Paso de la media móvil de la dopamina tónica por latido: una ventana de unos 100 latidos, la vida de unas tres
    # conductas sin progreso (10 de gracia y 20 hasta agotarse, decisión 16), mucho más lenta que la vuelta de la
    # fásica a su basal (0,15 por latido): la tasa media del entorno, no la del último intento.
    TASA_TONICA = 0.01

    # M6-2: curiosidad = progreso de aprendizaje reciente, la media móvil del saber nuevo por latido (pares que la memoria
    # aprende más sorpresas), con la misma ventana que la dopamina tónica (``TASA_TONICA``). Arranca en 1: sin progreso
    # previo no habría exploración inicial; decae si el mundo deja de enseñar y una sorpresa la reaviva (progreso de
    # aprendizaje como recompensa intrínseca: Oudeyer, Kaplan y Hafner, 2007; búsqueda de información: Gottlieb y
    # colaboradores, 2013; Kidd y Hayden, 2015). En [0, 1].
    curiosidad: float = 1.0

    def aprender_curiosidad(self, nuevo: float) -> None:
        """M6-2: media móvil del saber nuevo de este latido (acotado a [0, 1])."""
        self.curiosidad += self.TASA_TONICA * (min(1.0, max(0.0, nuevo)) - self.curiosidad)

    def aprender_ritmo(self, ritmo: float) -> None:
        """Dopamina tónica: media móvil del progreso por latido de la conducta ejecutada (0 si no progresó ni hubo
        conducta). Es la tasa media de recompensa del entorno (Niv y colaboradores, 2007): el listón del teorema del valor
        marginal (Charnov, 1976)."""
        self.dopamina_tonica += self.TASA_TONICA * (max(0.0, ritmo) - self.dopamina_tonica)

    @property
    def sueño_ineludible(self) -> bool:
        """El cuerpo agotado (energía o descanso en 5 o menos): se duerme, haga lo que haga la mente. Lo propone el Core;
        ``Hipotesis`` (S3, D25) lo lee para no empezar nada."""
        return self._reserva_de_sueño() <= 5.0

    # D26 (``Perfil.cansancio_de_descanso``): el cansancio sale solo del descanso, para un cuerpo cuya energía es otra cosa
    # (combustible, no sueño). Apagado, del mínimo de los dos.
    cansancio_de_descanso: bool = False

    def _reserva_de_sueño(self) -> float:
        return self.descanso if self.cansancio_de_descanso else min(self.energia, self.descanso)
