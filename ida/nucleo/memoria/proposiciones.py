"""Proposiciones, registros y expectativas: lo que el Core aprende del efecto de la acción anterior (D7, sección del
Core: proposiciones, registros verbo × clase y expectativa del latido siguiente)."""

import math
from dataclasses import dataclass, field
from typing import TYPE_CHECKING, Dict, List, Optional, Set, Tuple, cast

from ida.nucleo.mundo import CON_EFECTO, SIN_EFECTO
from ida.nucleo.pieza import acotar
from ida.nucleo.vocabulario import EstadoSaber, Relacion, Verbo


# ---------------------------------------------------------------------------
# Conocimiento formal (lenguaje interno de S3)
# ---------------------------------------------------------------------------
class Proposicion:
    """«<clase> <relación>», con confianza ponderada por fuente de evidencia."""

    CONFIRMACIONES_MINIMAS = 3
    CONFIANZA_DEMOSTRADA = 0.7
    LATIDOS_SIN_REFUTAR = 30
    DECAY = 0.05             # bloque E, E4: caducidad por noche de c_exp (reducción nocturna ×0,95)
    DANO_SATURA = 10.0       # pérdida de vitalidad con la que el arousal de daño llega a 1 (el doble de un envenenamiento grave)

    # Fase 1, bloque 1, iteración 2: R11 (la ley del efecto) va en el VALOR DE LA ACCIÓN (``Registro``, por verbo y clase) y
    # la creencia sigue su curso (``confirmar``: +0,15 × (1 − c_exp), como en main; una comida sola no la lleva al umbral,
    # R7). R2 (la extinción como aprendizaje nuevo) es la misma en los dos: un fallo no resta de lo excitatorio, alimenta
    # lo inhibitorio, que se debilita con el tiempo. Constantes del módulo (``TASA_ERROR``, ``TAU_INHIBICION``), aquí con
    # su nombre de antes para la creencia. Interruptores de las ablaciones, en esta clase: ``LEY_DEL_EFECTO`` (False: sin
    # valor de la acción) e ``INHIBICION`` (False: el borrado de antes, en la creencia y en el valor).
    TASA_INHIBICION: float = 0.0       # se fija tras la clase (= TASA_ERROR, R2 simétrica de R11)
    TAU_INHIBICION: float = 0.0        # se fija tras la clase (en latidos vividos, el reloj del organismo)
    LEY_DEL_EFECTO = True    # R11 (False: sin valor de la acción; ablación)
    INHIBICION = True        # R2 (False: el borrado de antes; ablación)
    APETITO_ESPECIFICO = True  # paso 1c: valor de acción, preferencia y «saciado» por necesidad (False: ablación)
    PREVIO_SIN_ACUMULAR = True  # paso 3 (R4): el peso de linaje no se suma entre generaciones (False: ablación sin_previo)
    # Paso 4 de la fase 1 (F1-10, el miedo preparado): lo PELIGROSO, heredado o vivido, no decae por el paso de las
    # generaciones (R4) ni por el tiempo (R10), y la curiosidad no lo vuelve a probar (``requisito.temida``). Se aprende de
    # una vez (R6) y resiste la extinción: la evitación no se extingue sin exposición al daño, y el miedo a lo que fue
    # peligroso en la historia de la especie es «preparado» (Seligman, 1971; Öhman y Mineka, 2001). Lo refutado por la
    # propia experiencia (R2) sí cuenta: lo que cambia es que no se desvanece solo. False: ablación ``sin_miedo_preparado``.
    MIEDO_PREPARADO = True
    # Paso 4 de la fase 1 (R10, el olvido): lo vivido que no se vuelve a confirmar se recupera peor con el tiempo, y lo
    # guardado se conserva (ahorro). Ver ``recuperacion``. False: ablación ``sin_r10``.
    OLVIDO = True
    # Encargo 54a: lo olvidado tampoco pesa (``excitatoria_en``). False: ablación (el peso de las confirmaciones no decae, y
    # lo vivido y olvidado diluye lo dicho y lo heredado hasta por debajo de lo que se creía antes de vivirlo).
    OLVIDO_ENTERO = True
    TAU_OLVIDO: float = 0.0            # se fija tras la clase (en latidos vividos)

    def __init__(
        self,
        sujeto: str,
        relacion: Relacion,
        confianza: float = 0.3,
        confirmaciones: int = 0,
        refutaciones: int = 0,
        ultima_refutacion: int = -10**9,
        heredada: bool = False,
        actualizada: int = 0,
        c_aut: Optional[float] = None,
        w_aut: float = 0.0,
        c_exp: Optional[float] = None,
    ):
        self.sujeto = sujeto
        self.relacion = relacion
        self.c_exp = c_exp if c_exp is not None else confianza
        self.confirmaciones = confirmaciones
        self.refutaciones = refutaciones
        self.ultima_refutacion = ultima_refutacion
        self.heredada = heredada
        self.actualizada = actualizada
        self.c_aut = c_aut
        self.w_aut = w_aut
        self.decay = self.DECAY   # metadato decay (decisión 7): lo usa la reducción nocturna (E4)
        # Paso del linaje (L2): el previo heredado de lo no demostrado (confianza y peso), como la autoridad del manual,
        # y, si se heredó demostrada, cuántas confirmaciones y qué confianza trajo (solo para el legado siguiente).
        self.c_her: Optional[float] = None
        self.w_her = 0.0
        self.previas = 0
        self.c_previas = 0.0
        self.w_previas = 0.0
        # Paso T: la evidencia (propia o del linaje) ha quedado demostrada alguna vez: en esta vida (confirmaciones o
        # trauma) o en un antepasado (llegó en el legado como demostrada, o como previo que lo estuvo).
        self.evidencia_demostrada = False
        # R2 (fase 1, bloque 1): lo inhibitorio, aparte de lo excitatorio, y el latido de su último cálculo. No se hereda:
        # la extinción es de esta vida.
        self.inhibicion = 0.0
        self.t_inhibicion = 0
        # R10 (paso 4): lo que había antes de la primera confirmación de esta vida (el previo, lo heredado o lo dicho: no
        # se olvida), el latido de la última confirmación y las consolidaciones del descanso. No se heredan.
        self.c_base: Optional[float] = None
        self.t_confirmacion = 0
        self.consolidadas = 0

    # Paso T (la experiencia corrige el testimonio). Dueño: ``Proposicion``. Umbral de creencia: una proposición se cree
    # con confianza ≥ 0,5; es el mismo umbral de ``Memoria.peligrosa`` y de ``Valoracion.cree`` (no es nuevo ni se ajustó
    # midiendo). La evidencia y el manual se contradicen cuando quedan a lados distintos de él.
    UMBRAL_CREENCIA = 0.5

    def _confianza_evidencia(self) -> float:
        """La confianza de la evidencia sola: la experiencia de esta vida y el previo del linaje, sin el manual."""
        if self.w_her > 0.0 and self.c_her is not None:
            w_exp = float(1 + self.confirmaciones + self.refutaciones)
            return (w_exp * self.c_exp + self.w_her * self.c_her) / (w_exp + self.w_her)
        return self.c_exp

    def evidencia_manda(self) -> bool:
        """Paso T: la evidencia demostrada (``evidencia_demostrada``) sostiene la proposición (confianza de la evidencia
        ≥ ``UMBRAL_CREENCIA``) y el manual la niega (``c_aut`` por debajo). Entonces el manual no cuenta: es un previo
        (D19), no una verdad. Mientras la evidencia no esté demostrada, o si deja de sostener la proposición, el manual
        cuenta como siempre. Biología: el aprendizaje social se usa con incertidumbre y se abandona ante la experiencia
        propia contraria (Laland, 2004; Galef, 1995)."""
        return (self.evidencia_demostrada and self.c_aut is not None and self.w_aut > 0.0
                and self.c_aut < self.UMBRAL_CREENCIA <= self._confianza_evidencia())

    def _con_autoridad(self) -> bool:
        return self.c_aut is not None and self.w_aut > 0.0 and not self.evidencia_manda()

    @property
    def practica(self) -> int:
        """R10: las confirmaciones de esta vida (sin las ``previas`` de la herencia) y las consolidaciones del descanso."""
        return max(0, self.confirmaciones - self.previas) + self.consolidadas

    def c_exp_en(self, ahora: int) -> float:
        """R10: la experiencia de esta vida que se recupera en ``ahora`` (perezoso, sin mutar). Lo que la vida añadió sobre
        lo que había antes (``c_base``) se recupera × ``recuperacion``; lo guardado (``c_exp``) no cambia. Lo peligroso
        (``preparada``, F1-10), lo que no tiene confirmaciones de esta vida y lo que bajó (las refutaciones) no decaen."""
        if self.c_base is None or not self._decae():
            return self.c_exp
        return self.c_base + (self.c_exp - self.c_base) * recuperacion(ahora - self.t_confirmacion, self.practica)

    def _decae(self) -> bool:
        """R10: si lo que la vida añadió a esta proposición se olvida (ver ``c_exp_en``)."""
        return self.OLVIDO and not self.preparada and self.c_base is not None and self.c_exp > self.c_base

    def excitatoria_en(self, ahora: int) -> float:
        """La confianza sin lo inhibitorio en ``ahora``: como ``excitatoria`` con la experiencia recuperada (R10).

        Encargo 54a (``OLVIDO_ENTERO``): lo que se olvida es lo que la vida cambió en la confianza, no solo en ``c_exp``.
        Va de la confianza guardada a la de antes de vivirlo (``c_base``, sin el peso de las confirmaciones de esta vida),
        con la fracción que se recupera. Así lo olvidado no diluye lo dicho ni lo heredado: nunca queda por debajo de las
        dos. Sin manual ni herencia da lo mismo que recuperar ``c_exp``."""
        if not self.OLVIDO_ENTERO or self.c_base is None or not self._decae():
            return self._excitatoria(self.c_exp_en(ahora), self._w_exp())
        antes = self._excitatoria(self.c_base, self._w_exp() - max(0, self.confirmaciones - self.previas))
        return antes + (self.excitatoria - antes) * recuperacion(ahora - self.t_confirmacion, self.practica)

    def _w_exp(self) -> float:
        """El peso de la experiencia frente al manual y a la herencia: el previo, las confirmaciones y las refutaciones."""
        return float(1 + self.confirmaciones + self.refutaciones)

    def inhibicion_en(self, ahora: int) -> float:
        """R2: lo inhibitorio debilitado hasta ``ahora`` (decaimiento perezoso, sin mutar)."""
        if not self.inhibicion:
            return 0.0
        inh, _ = decaer(self.inhibicion, self.t_inhibicion, ahora)
        return inh

    def confianza_en(self, ahora: int, recuperada: bool = True) -> float:
        """R2: la confianza neta en ``ahora``, con lo inhibitorio debilitado hasta ``ahora`` y, R10, con la experiencia
        que se recupera en ``ahora`` (``recuperada`` False: con la guardada; la usa el legado)."""
        inh = self.inhibicion_en(ahora)
        exc = self.excitatoria_en(ahora) if recuperada else self.excitatoria
        return max(0.0, exc - inh) if inh else exc

    @property
    def confianza(self) -> float:
        """La confianza neta con la inhibición guardada (sin decaer); para lectura en un instante, usar ``confianza_en``."""
        return max(0.0, self.excitatoria - self.inhibicion) if self.inhibicion else self.excitatoria

    @confianza.setter
    def confianza(self, valor: float) -> None:
        self.c_exp = valor

    @property
    def excitatoria(self) -> float:
        """La confianza sin lo inhibitorio (R2): la experiencia, el previo heredado y el manual."""
        return self._excitatoria(self.c_exp, self._w_exp())

    def _excitatoria(self, c_exp: float, w_exp: float) -> float:
        """``excitatoria`` con la experiencia ``c_exp`` y su peso ``w_exp`` (lo guardado o, R10, lo que se recupera)."""
        if self.w_her > 0.0 and self.c_her is not None:   # L2: el previo heredado, una fuente más
            num, den = w_exp * c_exp + self.w_her * self.c_her, w_exp + self.w_her
            if self._con_autoridad():
                num, den = num + self.w_aut * cast(float, self.c_aut), den + self.w_aut
            return num / den
        if not self._con_autoridad():
            return c_exp
        return (w_exp * c_exp + self.w_aut * cast(float, self.c_aut)) / (w_exp + self.w_aut)

    def estado(self, ahora: int, recuperada: bool = True) -> EstadoSaber:
        """El estado del saber en ``ahora``. R10: con lo que se recupera; con ``recuperada`` False, con lo guardado (el
        legado transmite lo que la vida aprendió, no lo que recuerda al morir)."""
        c = self.confianza_en(ahora, recuperada)
        if self.refutaciones > 0 and c < 0.15:
            return EstadoSaber.REFUTADA
        if (
            self.confirmaciones >= self.CONFIRMACIONES_MINIMAS
            and c >= self.CONFIANZA_DEMOSTRADA
            and ahora - self.ultima_refutacion > self.LATIDOS_SIN_REFUTAR
        ):
            return EstadoSaber.DEMOSTRADA
        return EstadoSaber.HIPOTESIS

    def asegurar_confianza(self, minimo: float) -> None:
        """Paso del linaje (L1): sube ``c_exp`` lo justo para que la confianza combinada llegue a ``minimo`` (acotada a 1),
        aunque otra fuente (la autoridad del manual) la baje. Lo usa el atajo del trauma: lo que mató queda demostrado de
        una vez también cuando el manual dice lo contrario. Sin otras fuentes no cambia nada (``c_exp`` ya es la confianza)."""
        w_otras, s_otras = 0.0, 0.0
        if self._con_autoridad():   # paso T: si la evidencia manda, el manual ya no cuenta
            w_otras, s_otras = self.w_aut, self.w_aut * cast(float, self.c_aut)
        if self.c_her is not None and self.w_her > 0.0:
            w_otras, s_otras = w_otras + self.w_her, s_otras + self.w_her * self.c_her
        if self.confianza >= minimo or w_otras <= 0.0:
            return
        w_exp = float(1 + self.confirmaciones + self.refutaciones)
        self.c_exp = acotar((minimo * (w_exp + w_otras) - s_otras) / w_exp + 1e-9)

    def evidencia_linaje(self, peso: float, tocada: bool) -> Tuple[float, float]:
        """Paso del linaje (L2): lo que esta proposición deja al linaje, como (confianza, peso). Es la evidencia de la
        experiencia, sin la autoridad del manual (que cada generación vuelve a leer):
        - lo que trajo de los antepasados: el previo (``c_her``, ``w_her``) y, si se heredó demostrada, la confianza y el
          peso de linaje con que llegó (``c_previas``, ``w_previas``);
        - más lo de esta vida (confirmaciones y refutaciones propias, sin las ``previas`` de la herencia), con ``peso``
          cada una: lo heredado pesa menos que lo vivido.
        Lo heredado se atenúa (×``peso``) en la generación que ``tocada`` (actuó sobre la clase) y no la confirmó: la
        extinción necesita exposición; lo que se evita sin tocarlo no se extingue (Mowrer, 1947; Solomon y Wynne, 1954).
        Lo que se toca y nunca se confirma se atenúa hasta desaparecer (lo decide ``Memoria.legado``). F1-10: lo peligroso
        (``preparada``) no se atenúa así; solo baja si la propia experiencia lo refuta.

        R4 (``PREVIO_SIN_ACUMULAR``, paso 3 de la fase 1): el peso no se acumula entre generaciones. Es el mayor entre lo
        que llegó (atenuado como arriba) y lo de esta vida, no su suma: el legado transmite lo que la vida del donante
        mostró, y lo heredado que no se vuelve a mostrar no sube (con la regla de arriba, baja si se toca). La confianza
        sigue mezclando las dos fuentes con sus pesos. Sin herencia (nada llegó) da lo mismo que la suma."""
        w_ant = self.w_her + self.w_previas
        c_ant = ((self.w_her * (self.c_her or 0.0) + self.w_previas * self.c_previas) / w_ant) if w_ant > 0.0 else 0.0
        confirmadas = max(0, self.confirmaciones - self.previas)
        if confirmadas == 0 and tocada and not self.preparada:   # F1-10: lo peligroso no se atenúa por tocarlo
            w_ant *= peso
        propias = peso * (confirmadas + self.refutaciones)
        w = w_ant + propias
        if w <= 0.0:
            return 0.0, 0.0
        c = (w_ant * c_ant + propias * self.c_exp) / w
        return (c, max(w_ant, propias)) if self.PREVIO_SIN_ACUMULAR else (c, w)

    @property
    def preparada(self) -> bool:
        """F1-10 (``MIEDO_PREPARADO``): si es un miedo, que no se desvanece solo (R4 y R10): la relación PELIGROSO."""
        return self.MIEDO_PREPARADO and self.relacion == Relacion.PELIGROSO

    def confirmar(self, ahora: int) -> None:
        """La confianza sube despacio. Paso T: si la evidencia sola cumple ya el criterio de lo demostrado (sin el
        manual), queda anotado (``evidencia_demostrada``).

        R10 (el ahorro): lo guardado sube con lo que falta a lo que se recupera, 0,15 × (1 − recuperado), y la
        recuperación vuelve a lo guardado: lo olvidado se reaprende más deprisa que lo nuevo (Ebbinghaus, 1885; Bjork y
        Bjork, 1992). Sin olvido, recuperado = guardado y es la regla de siempre."""
        if self.c_base is None:
            self.c_base = self.c_exp
        recuperado = self.c_exp_en(ahora)
        self.confirmaciones += 1
        self.c_exp = acotar(self.c_exp + 0.15 * (1.0 - recuperado))
        self.t_confirmacion = ahora
        self._anotar_confirmacion(ahora)

    def decaer_inhibicion(self, ahora: int) -> None:
        """R2: lo inhibitorio se debilita con el tiempo, ×exp(−Δt / ``TAU_INHIBICION``), con Δt en latidos vividos (el
        reloj del organismo); lo excitatorio, no."""
        self.inhibicion, self.t_inhibicion = decaer(self.inhibicion, self.t_inhibicion, ahora)

    def efecto_valioso(self, ahora: int) -> None:
        """El efecto valioso llegó: la creencia sigue su curso (``confirmar``, despacio: una comida sola no la lleva al
        umbral, R7). Lo que el efecto enseña con el error de predicción va al valor de la acción (``Registro.reforzar``)."""
        self.decaer_inhibicion(ahora)
        self.confirmar(ahora)

    def sin_efecto_valioso(self, ahora: int, persistencia: float = 0.5) -> None:
        """R2: el efecto valioso no llegó. Es evidencia en contra sin borrar lo aprendido: lo inhibitorio crece con lo
        que se esperaba (la confianza neta), × ``TASA_INHIBICION`` × (1,5 − ``persistencia``); si no se esperaba nada,
        no se aprende nada. Con ``INHIBICION`` apagado (ablación), la refutación de antes (el borrado).

        Iteración 2: sin adquisición no hay extinción. Si no hay nada aprendido ni dicho (ninguna confirmación de esta vida,
        ni manual, ni herencia: solo el previo de 0,3), el fallo es evidencia en contra con el curso de main (``refutar``).
        R2 protege lo aprendido; no convierte un primer fallo en una inhibición del previo."""
        if not self.INHIBICION or not self._con_algo_aprendido():
            self.refutar(ahora)
            return
        self.decaer_inhibicion(ahora)
        esperado = self.confianza_en(ahora)    # R10: lo que se esperaba es lo que se recuerda
        self.refutaciones += 1
        self.ultima_refutacion = ahora
        self.actualizada = ahora
        self.inhibicion += self.TASA_INHIBICION * (1.5 - acotar(persistencia)) * esperado

    def _con_algo_aprendido(self) -> bool:
        """Iteración 2 (R2): si hay algo aprendido o dicho que la extinción deba proteger: confirmaciones de esta vida, el
        manual (``c_aut``) o la herencia (``c_her``)."""
        return (self.confirmaciones - self.previas > 0 or (self.c_aut is not None and self.w_aut > 0.0)
                or (self.c_her is not None and self.w_her > 0.0))

    def _anotar_confirmacion(self, ahora: int) -> None:
        self.actualizada = ahora
        if (self.confirmaciones >= self.CONFIRMACIONES_MINIMAS
                and self._confianza_evidencia() >= self.CONFIANZA_DEMOSTRADA
                and ahora - self.ultima_refutacion > self.LATIDOS_SIN_REFUTAR):
            self.evidencia_demostrada = True

    def marcar_dano(self, perdida_vitalidad: float) -> None:
        """Un recuerdo de daño caduca menos cuanto mayor fue el daño: decay = DECAY × (1 − arousal de daño),
        con arousal de daño = pérdida / DANO_SATURA acotado a [0, 1]. Se queda el menor decay visto."""
        arousal = acotar(perdida_vitalidad / self.DANO_SATURA)
        self.decay = min(self.decay, round(self.DECAY * (1.0 - arousal), 6))

    def refutar(self, ahora: int) -> None:
        """...y baja más rápido."""
        self.refutaciones += 1
        self.c_exp = acotar(self.c_exp * 0.7 - 0.05)
        self.ultima_refutacion = ahora
        self.actualizada = ahora

    def aplicar_autoridad(self, veredicto: str, confianza_fuente: float, peso_fuente: float, ahora: int) -> None:
        """Aplica testimonio externo de autoridad. Modula c_aut y w_aut."""
        if veredicto == "afirma":
            c_val = acotar(confianza_fuente)
        elif veredicto == "niega":
            c_val = acotar(1.0 - confianza_fuente)
        else:
            return
        if self.c_aut is None:
            self.c_aut = c_val
            self.w_aut = max(0.0, peso_fuente)
        else:
            w_total = self.w_aut + peso_fuente
            if w_total > 0:
                self.c_aut = (self.w_aut * self.c_aut + peso_fuente * c_val) / w_total
                self.w_aut = w_total
        self.actualizada = ahora

    def texto(self, ahora: int) -> str:
        partes_origen = []
        if self.heredada:
            partes_origen.append("heredada")
        if self.c_aut is not None and self.w_aut > 0.0:
            partes_origen.append("autoridad")
        if self.c_her is not None and self.w_her > 0.0:
            partes_origen.append("previo")
        origen = f", {', '.join(partes_origen)}" if partes_origen else ""
        return f"«{self.sujeto} {self.relacion.value}» ({self.estado(ahora).value}{origen}, {self.confianza_en(ahora):.2f})"

    def __repr__(self) -> str:
        return f"Proposicion({self.sujeto!r}, {self.relacion!r}, confianza={self.confianza:.3f})"

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Proposicion):
            return False
        return (
            self.sujeto == otro.sujeto
            and self.relacion == otro.relacion
            and self.confirmaciones == otro.confirmaciones
            and self.refutaciones == otro.refutaciones
            and self.heredada == otro.heredada
            and round(self.confianza, 4) == round(otro.confianza, 4)
        )


# Fase 1, bloque 1, iteración 2 (3b): los parámetros de R11 y R2, fijados antes de medir y con su argumento; ninguno sale
# del control sintético de la prueba (alfa 0,3, beta 0,35 y tau 150 pasos) ni de los datos de IdA.
# - ``TASA_ERROR`` = 0,5: cuánto del error de predicción se aprende de una vez, en el valor de la acción (R11) y en lo
#   inhibitorio (R2). La mitad: ni se ignora un efecto (0) ni lo fija uno solo (1); es el punto medio sin más información.
#   Es el valor de ``TASA_EXCITACION`` de la iteración 1, escogido antes de medir con este mismo argumento. R2 es simétrica
#   de R11 («un fallo también cuenta», HOJA_MEDIO_PLAZO, R2): la misma tasa para los dos signos del error, sin un
#   parámetro más.
# - ``TAU_INHIBICION`` = 100 latidos vividos (iteración 3, etapa A): el tiempo del organismo (los latidos vividos, el mismo
#   reloj que el resto de la memoria), no las primitivas del Motor (que no corren mientras el organismo espera). Igual a
#   ``REPASO_VENTANA`` = 100 latidos (``mecanismos.py``: lo que la memoria de IdA considera «reciente»). Referente: la
#   extinción es aprendizaje dependiente del contexto temporal (Bouton, 2004); la inhibición domina dentro del contexto
#   reciente y se debilita al salir de él (recuperación espontánea, Pavlov, 1927). No sale del sintético (150) ni de datos.
TASA_ERROR = 0.5
TAU_INHIBICION_LATIDOS = 100.0
Proposicion.TASA_INHIBICION = TASA_ERROR
Proposicion.TAU_INHIBICION = TAU_INHIBICION_LATIDOS

# Paso 4 de la fase 1 (R10, el olvido), fijado antes de medir y con su argumento; no sale del control sintético ni de datos
# de IdA:
# - ``TAU_OLVIDO`` = 150 latidos vividos: el horizonte de antigüedad que la memoria ya usaba para olvidar una hipótesis
#   sin actualizar (``_olvidar_hipotesis``: 150 latidos). Es la constante de una confirmación aislada; cada confirmación
#   de esta vida y cada consolidación del descanso la alargan, τ = ``TAU_OLVIDO`` × (1 + práctica): lo más practicado se
#   olvida más despacio (Ebbinghaus, 1885; la ley de Jost) y la recuperación vuelve a lo guardado con cada uso (Bjork y
#   Bjork, 1992).
TAU_OLVIDO_LATIDOS = 150.0
Proposicion.TAU_OLVIDO = TAU_OLVIDO_LATIDOS


def recuperacion(dt: int, practica: int) -> float:
    """R10: qué fracción de lo aprendido se recupera ``dt`` latidos después del último uso, con ``practica`` usos y
    consolidaciones: exp(−dt / (``TAU_OLVIDO`` × (1 + práctica))). Sin práctica o sin ``OLVIDO``, 1."""
    if not Proposicion.OLVIDO or practica <= 0 or dt <= 0:
        return 1.0
    return math.exp(-dt / (Proposicion.TAU_OLVIDO * (1.0 + practica)))


def decaer(inhibicion: float, t: int, reloj: int) -> Tuple[float, int]:
    """R2: lo inhibitorio debilitado de ``t`` a ``reloj`` (×exp(−Δt / ``TAU_INHIBICION``)) y el nuevo instante."""
    if inhibicion > 0.0 and reloj > t:
        inhibicion *= math.exp(-(reloj - t) / Proposicion.TAU_INHIBICION)
        if inhibicion < 1e-4:
            inhibicion = 0.0
    return inhibicion, max(t, reloj)


@dataclass
class Registro:
    """Recuerdo agregado de hacer ``verbo`` sobre una ``clase``: cuántas veces y con qué balance medio.

    Fase 1, bloque 1, iteración 2, R11: el **valor de la acción** (``valor``, en [0, 1]): lo que se espera que haga subir
    una necesidad nutritiva hacer ``verbo`` sobre la clase (el control habitual frente al dirigido a la meta: Dickinson,
    1985; Daw, Niv y Dayan, 2005). Sube con el error de predicción, ``TASA_ERROR`` × (1 − neto), cuando el acto sació, y
    lo inhibitorio (R2) crece con lo esperado cuando el acto se ejecutó con evidencia y no sació; lo inhibitorio se
    debilita con el tiempo (``TAU_INHIBICION``, reloj del cuerpo). El neto (``neto``) es la probabilidad de emitir el acto
    en cada encuentro con la clase mientras la necesidad esté activa (operador lineal de Bush y Mosteller, 1951). Es de
    esta vida: no va al legado. ``intentos``: los actos de esta vida sobre la clase, ejecutados o no (3c-c)."""

    n: int = 0
    suma: float = 0.0
    ultimo: int = 0
    # R11 (fase 1, bloque 1): qué necesidad concreta subió con el efecto de este par, cuántas veces (aunque hoy solo se
    # use para saber si el par produjo un efecto valioso; paso 1c, F1-4).
    necesidades: Dict[str, int] = field(default_factory=dict)
    saciaron: int = 0     # R2: veces que el par hizo subir una necesidad nutritiva (su acto ya tiene una expectativa)
    valor: float = 0.0
    inhibicion: float = 0.0
    t_inhibicion: int = 0
    intentos: int = 0
    # Paso 1c (apetito específico): valor de la acción e inhibición por necesidad (necesidad -> (valor, inhibicion, t))
    # e intentos por necesidad activa, para que el hábito y el primer contacto distingan necesidades.
    por_necesidad: Dict[str, Tuple[float, float, int]] = field(default_factory=dict)
    intentos_necesidad: Dict[str, int] = field(default_factory=dict)
    # R10 (paso 4, el olvido): el latido del último refuerzo y cuántos hubo (en el valor y por necesidad: necesidad ->
    # (latido, refuerzos)) y las consolidaciones del descanso. El valor guardado se conserva; el que se recupera decae.
    t_valor: int = 0
    refuerzos: int = 0
    consolidadas: int = 0
    refuerzos_necesidad: Dict[str, Tuple[int, int]] = field(default_factory=dict)

    def recordado_en(self, reloj: int, necesidad: Optional[str] = None) -> float:
        """R10, iteración 2: la fracción que se recupera en ``reloj`` de lo aprendido al hacer el acto (la de su valor; la
        de ``necesidad`` si esa necesidad tiene refuerzos). 1 si no hubo refuerzo: lo que no sació no se olvida aquí."""
        if necesidad is not None and necesidad in self.refuerzos_necesidad:
            t, n = self.refuerzos_necesidad[necesidad]
            return recuperacion(reloj - t, n + self.consolidadas)
        if self.refuerzos <= 0:
            return 1.0
        return recuperacion(reloj - self.t_valor, self.refuerzos + self.consolidadas)

    def valor_en(self, reloj: int, necesidad: Optional[str] = None) -> float:
        """R10: el valor de la acción que se recupera en ``reloj`` (perezoso, sin mutar): lo guardado ×
        ``recuperacion`` desde el último refuerzo, con los refuerzos y las consolidaciones como práctica. Con
        ``necesidad``, el de esa necesidad (0 si no hay)."""
        if necesidad is None:
            return self.valor * recuperacion(reloj - self.t_valor, self.refuerzos + self.consolidadas)
        entrada = self.por_necesidad.get(necesidad)
        if entrada is None:
            return 0.0
        t, n = self.refuerzos_necesidad.get(necesidad, (reloj, 0))
        return entrada[0] * recuperacion(reloj - t, n + self.consolidadas)

    @property
    def media(self) -> float:
        return self.suma / self.n if self.n else 0.0

    def neto(self, reloj: int, necesidad: Optional[str] = None) -> float:
        """El valor de la acción menos lo inhibitorio, este debilitado hasta ``reloj`` (sin guardarlo).
        Paso 1c: con ``necesidad`` y ``por_necesidad`` poblado (y ``APETITO_ESPECIFICO`` activo), devuelve el valor
        neto para esa necesidad (0 si este par solo ha servido a otra necesidad)."""
        if necesidad is not None and Proposicion.APETITO_ESPECIFICO and self.por_necesidad:
            entrada = self.por_necesidad.get(necesidad)
            if entrada is None:
                return 0.0
            _, inh, t = entrada
            inh_d, _ = decaer(inh, t, reloj)
            return max(0.0, self.valor_en(reloj, necesidad) - inh_d)
        inhibicion, _ = decaer(self.inhibicion, self.t_inhibicion, reloj)
        return max(0.0, self.valor_en(reloj) - inhibicion)

    def reforzar(self, reloj: int, necesidades: Tuple[str, ...] = ()) -> None:
        """R11: el acto sació. El valor sube con el error de predicción (1 − neto). Sin ``LEY_DEL_EFECTO``, nada.
        Paso 1c: refuerza también ``por_necesidad`` para cada necesidad concreta que subió.
        R10 (el ahorro): el error se mide con el valor que se recupera y se suma a lo guardado; el refuerzo devuelve la
        recuperación a lo guardado. Sin olvido, recuperado = guardado y es la regla de siempre."""
        if not Proposicion.LEY_DEL_EFECTO:
            return
        self.inhibicion, self.t_inhibicion = decaer(self.inhibicion, self.t_inhibicion, reloj)
        self.valor = acotar(self.valor + TASA_ERROR * (1.0 - max(0.0, self.valor_en(reloj) - self.inhibicion)))
        self.t_valor, self.refuerzos = reloj, self.refuerzos + 1
        for nec in necesidades:
            recuperado = self.valor_en(reloj, nec)
            v, inh, t = self.por_necesidad.get(nec, (0.0, 0.0, reloj))
            inh, t = decaer(inh, t, reloj)
            v = acotar(v + TASA_ERROR * (1.0 - max(0.0, recuperado - inh)))
            self.por_necesidad[nec] = (v, inh, t)
            self.refuerzos_necesidad[nec] = (reloj, self.refuerzos_necesidad.get(nec, (reloj, 0))[1] + 1)

    def sin_refuerzo(self, reloj: int, persistencia: float = 0.5, necesidades: Tuple[str, ...] = ()) -> None:
        """R2: el acto se ejecutó con evidencia y no sació. Lo inhibitorio crece con lo esperado (el neto) ×
        ``TASA_ERROR`` × (1,5 − ``persistencia``), como en la creencia; sin lo esperado no se aprende nada. Sin
        ``INHIBICION`` (ablación), el borrado de Rescorla y Wagner: el valor baja ``TASA_ERROR`` × lo esperado."""
        if not Proposicion.LEY_DEL_EFECTO:
            return
        self.inhibicion, self.t_inhibicion = decaer(self.inhibicion, self.t_inhibicion, reloj)
        esperado = max(0.0, self.valor_en(reloj) - self.inhibicion)     # R10: lo que se esperaba es lo que se recuerda
        if Proposicion.INHIBICION:
            self.inhibicion += TASA_ERROR * (1.5 - acotar(persistencia)) * esperado
        else:
            self.valor = acotar(self.valor - TASA_ERROR * esperado)
        objetivo = necesidades if necesidades else tuple(self.por_necesidad)
        for nec in objetivo:
            if nec not in self.por_necesidad:
                continue
            recuperado = self.valor_en(reloj, nec)
            v, inh, t = self.por_necesidad[nec]
            inh, t = decaer(inh, t, reloj)
            esp = max(0.0, recuperado - inh)
            if Proposicion.INHIBICION:
                inh += TASA_ERROR * (1.5 - acotar(persistencia)) * esp
            else:
                v = acotar(v - TASA_ERROR * esp)
            self.por_necesidad[nec] = (v, inh, t)


@dataclass
class Expectativa:
    """Predicción proactiva: «si hago <verbo> sobre <clase>, el balance será <signo>»."""

    latido: int
    verbo: Verbo
    clase: str
    esperado: float


@dataclass
class Aprendizaje:
    """Lo que el Core aprendió al contrastar la acción anterior con el presente (para la consola). ``valiosos``,
    ``sin_valor`` y ``peligrosos``: las clases, con su verbo, a las que se aplicó en este efecto el juicio de
    ``valioso()``, ``sin_valor()`` o la confirmación de PELIGROSO (fase 2, paso 2: lo lee ``MemoriaTrabajo``, sin
    repetir el juicio)."""

    textos: List[str] = field(default_factory=list)
    sorpresa: bool = False
    rpe: float = 0.0
    valiosos: List[Tuple[str, Optional[Verbo]]] = field(default_factory=list)
    sin_valor: List[Tuple[str, Optional[Verbo]]] = field(default_factory=list)
    peligrosos: List[str] = field(default_factory=list)
    subieron: Tuple[str, ...] = ()



def _signo(x: float, margen: float = 0.25) -> int:
    return 0 if abs(x) < margen else (1 if x > 0 else -1)


class Proposiciones:
    """Parte de la ``Memoria`` (fachada en ``almacen.py``): conocimiento formal, recuerdos agregados por (verbo, clase) y
    la expectativa de la acción que se va a ejecutar, con su aprendizaje (el cuarteto ``ei → ef``)."""

    saber: Dict[Tuple[str, Relacion], Proposicion]
    registros: Dict[Tuple[Verbo, str], Registro]
    expectativa: Optional[Expectativa]
    aciertos: int
    fallos: int
    reabiertos: Set[Tuple[Verbo, str]]     # M6-1 (``almacen.py``)
    reloj: int                             # R2 (iteración 2): el último reloj del cuerpo visto por ``aprender`` (``almacen.py``)
    ultimo_descanso: int                   # R10 (paso 4): el latido del último descanso (``almacen.py``)
    tocadas: Set[str]                      # paso del linaje, L2 (``almacen.py``)
    estando: Dict[Tuple[str, str], int]    # D28 (``almacen.py``)
    estando_dicho: Set[Tuple[str, str]]    # D28 (``almacen.py``)

    if TYPE_CHECKING:
        @property
        def activa(self) -> bool: ...

    # --- conocimiento ----------------------------------------------------------
    def proposicion(self, clase: str, relacion: Relacion, crear: bool = False) -> Optional[Proposicion]:
        clave = (clase, relacion)
        if clave not in self.saber and crear:
            self.saber[clave] = Proposicion(clase, relacion)
        return self.saber.get(clave)

    def recuerdo_probada(self, clase: str, relacion: Relacion, ahora: int, necesidad: Optional[str] = None) -> float:
        """R10, iteración 2 (la recuperación espontánea de lo habituado): cuánto se recuerda en ``ahora`` haber probado
        ``clase``. 0 si no se ha probado (``probada``); si se probó, la fracción que se recupera de lo aprendido al
        comerla (``Registro.recordado_en``), 1 sin registro o sin olvido."""
        if not self.probada(clase, relacion, necesidad=necesidad):
            return 0.0
        r = self.registros.get((Verbo.COMER, clase)) if relacion == Relacion.NUTRITIVO else None
        return r.recordado_en(ahora, necesidad) if r is not None else 1.0

    def probada(self, clase: str, relacion: Relacion, necesidad: Optional[str] = None) -> bool:
        """Fase 1, bloque 1 (el primer contacto): si la experiencia de esta vida ya ha dado evidencia, a favor o en contra,
        de que ``clase`` tiene ``relacion``. Lo que solo dice el manual o el linaje no cuenta como probado.

        Iteración 2, 3c-c: para NUTRITIVO cuenta también el intento. Un COMER de esta vida sobre la clase, ejecutado o no,
        con evidencia o sin ella (``Registro.intentos``), la deja probada: lo que no se pudo hacer o no se pudo observar no
        se vuelve a probar.
        Paso 1c: con ``necesidad`` y ``APETITO_ESPECIFICO`` activo, para NUTRITIVO comprueba si se probó con esa necesidad
        activa (``Registro.intentos_necesidad``), para que probar algo con una necesidad saciada no impida probarlo cuando
        esa necesidad aparece."""
        if relacion == Relacion.NUTRITIVO and necesidad is not None and Proposicion.APETITO_ESPECIFICO:
            r = self.registros.get((Verbo.COMER, clase))
            if r is not None and r.intentos_necesidad:
                return r.intentos_necesidad.get(necesidad, 0) > 0
        p = self.saber.get((clase, relacion))
        if p is not None and (p.confirmaciones - p.previas + p.refutaciones) > 0:
            return True
        r = self.registros.get((Verbo.COMER, clase)) if relacion == Relacion.NUTRITIVO else None
        return r is not None and r.intentos > 0

    def valor_accion(self, verbo: Verbo, clase: str, ahora: Optional[int] = None,
                     necesidad: Optional[str] = None) -> float:
        """R11 (iteración 2) y paso 1c: el valor neto de hacer ``verbo`` sobre ``clase`` (``Registro.neto``), para
        ``necesidad`` si se especifica, con lo inhibitorio debilitado hasta ``ahora`` (o ``self.reloj``). 0 sin registro."""
        if not self.activa or not clase:
            return 0.0
        r = self.registros.get((verbo, clase))
        return r.neto(self.reloj if ahora is None else ahora, necesidad=necesidad) if r is not None else 0.0

    def sacian_estando(self, necesidad: str) -> Set[str]:
        """D28: las clases que sacian ``necesidad`` por estar encima: las que lo dice el manual y las que la aliviaron, con el
        cuerpo quieto sobre ellas, al menos ``Proposicion.CONFIRMACIONES_MINIMAS`` veces."""
        return ({c for c, n in self.estando_dicho if n == necesidad}
                | {c for (c, n), k in self.estando.items() if n == necesidad and k >= Proposicion.CONFIRMACIONES_MINIMAS})

    def demostrada(self, clase: str, relacion: Relacion, ahora: int) -> bool:
        p = self.saber.get((clase, relacion))
        return p is not None and p.estado(ahora) == EstadoSaber.DEMOSTRADA

    def conocimiento(self, ahora: int) -> List[str]:
        orden = sorted(self.saber.values(), key=lambda p: (-p.confianza_en(ahora), p.sujeto))
        return [p.texto(ahora) for p in orden]

    # --- dimensión activa: recuerdos -------------------------------------------
    def recordar(self, verbo: Verbo, clase: str) -> Tuple[float, int]:
        r = self.registros.get((verbo, clase))
        return (r.media, r.n) if r else (0.0, 0)

    def sesgo(self, verbo: Verbo, clase: str, ahora: int) -> Tuple[float, float]:
        """Sesgo de la experiencia sobre un candidato: (activa, proactiva), cada uno en [-1, 1].

        - Activa: el balance medio que dejó hacer esto mismo antes.
        - Proactiva: lo que se sabe (proposiciones) sobre la clase del objetivo.
        """
        if not self.activa or not clase:
            return 0.0, 0.0
        media, n = self.recordar(verbo, clase)
        activa = math.tanh(media / 5.0) * min(1.0, n / 3.0) if n else 0.0
        proactiva = 0.0
        nutr = self.saber.get((clase, Relacion.NUTRITIVO))
        pelig = self.saber.get((clase, Relacion.PELIGROSO))
        if verbo == Verbo.COMER and nutr is not None:
            estado = nutr.estado(ahora)
            proactiva += nutr.confianza_en(ahora) if estado == EstadoSaber.DEMOSTRADA else (-0.5 if estado == EstadoSaber.REFUTADA else 0.0)
        if verbo in (Verbo.MOVER, Verbo.COMER, Verbo.COGER) and pelig is not None:
            if pelig.estado(ahora) == EstadoSaber.DEMOSTRADA:
                proactiva -= pelig.confianza_en(ahora)
        return activa, acotar(proactiva, -1.0, 1.0)

    # --- el cuarteto: aprender del efecto de la acción anterior --------------
    def aprender(
        self,
        verbo: Optional[Verbo],
        clase: str,
        delta: Dict[str, float],
        causa: Optional[str],
        obtenido: Optional[str],
        exito: bool,
        ahora: int,
        mortal: bool = False,
        sacia: bool = False,
        sobre: Optional[str] = None,
        juicio: Optional[str] = None,
        sin_evidencia: Optional[str] = None,
        subieron: Tuple[str, ...] = (),
        persistencia: float = 0.5,
        activas: Tuple[str, ...] = (),
        quieta_en: Optional[str] = None,
    ) -> Aprendizaje:
        """Contrasta lo que hizo (``ei``) con lo que le pasó al cuerpo (``ev``).

        Paso del linaje (L3): ``sacia`` dice si con esta acción bajó una necesidad que sacia lo nutritivo (la decide el
        Organismo con las necesidades del Perfil); ``sobre`` es la clase de la cosa sobre la que se actuó
        (``actuador.sobre_que``). Con cualquier verbo que no sea COMER, si la necesidad bajó, se confirma ``sobre``
        NUTRITIVO, con la misma confirmación que COMER: la bajada de la necesidad es la prueba, como el progreso de la
        frustración (paso 3). COMER sigue como antes.

        Fase 1, paso 1 (el juicio del efecto): ``juicio`` es el del cuerpo (``Efecto.juicio``: no ejecutada, sin efecto o
        con efecto; None si el cuerpo no juzga, y entonces todo sigue con ``exito``). Cada relación se juzga con el efecto
        que predice: NUTRITIVO, que suba una necesidad nutritiva (COMER ejecutado sobre la cosa sin que suba la refuta,
        salvo con ``sin_evidencia``); UTIL, cualquier cambio observable (COGER o USAR sin efecto no la confirman). Lo no
        ejecutado no es evidencia. Cuánto sube o baja la confianza no cambia (``confirmar`` y ``refutar``).

        Fase 1, bloque 1 (R11 y R2): la evidencia de NUTRITIVO se aprende con ``efecto_valioso`` y ``sin_efecto_valioso``
        (``Proposicion``): lo excitatorio, con el error de predicción; lo inhibitorio, aparte, y se debilita con el tiempo.
        La evidencia depende del efecto, no del verbo: un verbo que no es COMER y que ya hizo subir una necesidad
        nutritiva sobre esa clase (``Registro.necesidades``), ejecutado sobre ella sin que suba, es evidencia en contra
        (antes solo COMER refutaba). ``subieron``: las necesidades que subieron con este efecto (las guarda el registro
        del par); ``persistencia``: el rasgo del arquetipo que modula lo inhibitorio.

        Iteración 2 (R11 como valor de la acción): el efecto valioso confirma la creencia con su curso (``confirmar``) y
        refuerza el valor del par (``Registro.reforzar``); el fallo con evidencia alimenta lo inhibitorio de los dos.
        ``reloj``: el tiempo del cuerpo (primitivas ejecutadas) con el que se debilita lo inhibitorio; sin él, ``ahora``.
        Cada acto sobre una clase cuenta como intento de esta vida (``Registro.intentos``, 3c-c).

        D28: ``quieta_en`` es la clase del suelo sobre el que el cuerpo estuvo quieto sin actuar sobre nada (None si no, o con
        el interruptor apagado). Si alivió una necesidad nutritiva (``subieron`` y ``activas``), esa clase sacia estando
        (``estando``) y confirma NUTRITIVO. Que no alivie no es evidencia en contra: el sitio pudo cambiar."""
        ap = Aprendizaje(subieron=tuple(subieron))
        if not self.activa:
            return ap
        self.reloj = ahora
        d_vit = delta.get("vitalidad", 0.0)
        if causa and causa != clase:
            d_vit = max(0.0, d_vit)       # el daño lo causó otra cosa: no se atribuye a esta acción
        balance = d_vit + 0.5 * delta.get("alimentacion", 0.0) + 0.25 * delta.get("energia", 0.0)

        if verbo is not None:   # L2: las clases sobre las que se ha actuado en esta vida (la exposición)
            self.tocadas.update(c for c in (clase, sobre) if c)

        # R11 (d) y R2: si este par ya hizo subir una necesidad nutritiva (antes de este efecto)
        previo_sobre = self.registros.get((verbo, sobre)) if verbo is not None and sobre else None
        ya_sacio = previo_sobre is not None and previo_sobre.saciaron > 0

        # Dimensión activa: recuerdo agregado de (verbo, clase)
        if verbo is not None and clase:
            r = self.registros.setdefault((verbo, clase), Registro())
            r.n += 1
            r.intentos += 1
            r.suma += balance
            r.ultimo = ahora
            for nombre in subieron:
                r.necesidades[nombre] = r.necesidades.get(nombre, 0) + 1
            for nombre in activas:
                r.intentos_necesidad[nombre] = r.intentos_necesidad.get(nombre, 0) + 1
            if sacia:
                r.saciaron += 1

        # Conocimiento formal a partir de la agencia
        perdida = max(0.0, -delta.get("vitalidad", 0.0))

        def confirmar(c: str, rel: Relacion) -> None:
            p = cast(Proposicion, self.proposicion(c, rel, crear=True))
            antes = p.estado(ahora)
            p.confirmar(ahora)
            if rel == Relacion.PELIGROSO:
                ap.peligrosos.append(c)
                if perdida > 0.0:
                    p.marcar_dano(perdida)
            if p.estado(ahora) != antes:
                ap.textos.append(f"ahora sabe {p.texto(ahora)}")

        def refutar(c: str, rel: Relacion) -> None:
            p = cast(Proposicion, self.proposicion(c, rel, crear=True))
            antes = p.estado(ahora)
            p.refutar(ahora)
            if p.estado(ahora) != antes:
                ap.textos.append(f"duda de {p.texto(ahora)}")

        def valioso(c: str, v: Verbo) -> None:            # R11: la creencia, con su curso; el valor del acto, con el error
            p = cast(Proposicion, self.proposicion(c, Relacion.NUTRITIVO, crear=True))
            antes = p.estado(ahora)
            p.efecto_valioso(ahora)
            self.registros.setdefault((v, c), Registro()).reforzar(ahora, necesidades=subieron)
            ap.valiosos.append((c, v))
            if p.estado(ahora) != antes:
                ap.textos.append(f"ahora sabe {p.texto(ahora)}")

        def sin_valor(c: str, v: Verbo) -> None:          # R2, en la creencia y en el valor del acto
            p = cast(Proposicion, self.proposicion(c, Relacion.NUTRITIVO, crear=True))
            antes = p.estado(ahora)
            p.sin_efecto_valioso(ahora, persistencia)
            self.registros.setdefault((v, c), Registro()).sin_refuerzo(ahora, persistencia, necesidades=activas)
            ap.sin_valor.append((c, v))
            if p.estado(ahora) != antes:
                ap.textos.append(f"duda de {p.texto(ahora)}")

        nutre = delta.get("alimentacion", 0.0) > 0.0 or delta.get("energia", 0.0) > 0.0
        if verbo == Verbo.COMER and clase and exito:
            if nutre:
                valioso(clase, verbo)
            else:
                sin_valor(clase, verbo)
            if d_vit <= -1.0:
                confirmar(clase, Relacion.PELIGROSO)
                if d_vit <= -5.0:   # aversión gustativa: un envenenamiento grave se aprende casi de una vez
                    confirmar(clase, Relacion.PELIGROSO)
        elif (verbo == Verbo.COMER and clase and juicio in (SIN_EFECTO, CON_EFECTO) and not nutre
              and sin_evidencia is None):
            # Paso 1: NUTRITIVO predice que suba una necesidad nutritiva. COMER ejecutado sobre la cosa sin que suba
            # la refuta, aunque la cosa cambie o desaparezca; no, si ese efecto no se podía observar (``sin_evidencia``)
            sin_valor(clase, verbo)
        if sacia and verbo is not None and verbo != Verbo.COMER and sobre:
            valioso(sobre, verbo)
        elif (Proposicion.INHIBICION and not sacia and verbo is not None and verbo != Verbo.COMER and sobre and ya_sacio
              and juicio in (SIN_EFECTO, CON_EFECTO) and sin_evidencia is None):
            # R2, la evidencia depende del efecto (F1-5): el acto que ya sació, ejecutado sin que suba la necesidad
            sin_valor(sobre, verbo)
        aliviadas = [nec for nec in subieron if nec in activas] if quieta_en else []
        if quieta_en and aliviadas:   # D28
            for nec in aliviadas:
                self.estando[(quieta_en, nec)] = self.estando.get((quieta_en, nec), 0) + 1
            valioso(quieta_en, Verbo.ESPERAR)
        if causa:
            confirmar(causa, Relacion.PELIGROSO)
            if mortal:   # trauma: lo que mató queda demostrado de una vez (y puede pasar al linaje)
                p = cast(Proposicion, self.proposicion(causa, Relacion.PELIGROSO, crear=True))
                p.confirmaciones = max(p.confirmaciones, Proposicion.CONFIRMACIONES_MINIMAS)
                p.confianza = max(p.confianza, Proposicion.CONFIANZA_DEMOSTRADA)
                p.evidencia_demostrada = True   # paso T: el trauma es una demostración de una vez
                p.asegurar_confianza(Proposicion.CONFIANZA_DEMOSTRADA)
        if verbo in (Verbo.COGER, Verbo.USAR) and exito and juicio in (None, CON_EFECTO) and (obtenido or clase):
            confirmar(obtenido or clase, Relacion.UTIL)   # paso 1: «útil» lo confirma cualquier cambio observable

        # Dimensión proactiva: validar la expectativa del latido anterior
        exp = self.expectativa
        if exp is not None and verbo == exp.verbo and clase == exp.clase:
            ap.rpe = balance - exp.esperado
            if _signo(balance) == _signo(exp.esperado):
                self.aciertos += 1
                ap.textos.append(f"esperaba {exp.esperado:+.1f} y obtuvo {balance:+.1f}: acierto")
            else:
                self.fallos += 1
                ap.sorpresa = True
                ap.textos.append(f"esperaba {exp.esperado:+.1f} y obtuvo {balance:+.1f}: sorpresa")
        if verbo is not None and clase:     # M6-1: una sorpresa reabre el par; probarlo sin sorpresa lo cierra
            if ap.sorpresa:
                self.reabiertos.add((verbo, clase))
            else:
                self.reabiertos.discard((verbo, clase))
        self.expectativa = None
        return ap

    def proyectar(self, verbo: Verbo, clase: str, ahora: int) -> Optional[Expectativa]:
        """Anota la expectativa de la acción que se va a ejecutar, si hay recuerdo en que basarla."""
        if not self.activa or not clase or verbo == Verbo.MOVER:
            self.expectativa = None           # moverse depende de todo lo demás: no se predice
            return None
        media, n = self.recordar(verbo, clase)
        if n == 0 or _signo(media) == 0:      # solo se anota lo que predice algo
            self.expectativa = None
            return None
        self.expectativa = Expectativa(ahora, verbo, clase, media)
        return self.expectativa

    def peligrosa(self, clase: str, ahora: Optional[int] = None) -> bool:
        """Paso 6: si la memoria tiene la clase por peligrosa (``Relacion.PELIGROSO`` del manual o de la experiencia, no
        refutada). Es lo que da el previo de su daño."""
        p = self.saber.get((clase, Relacion.PELIGROSO))
        t = self.reloj if ahora is None else ahora
        return p is not None and p.estado(t) != EstadoSaber.REFUTADA and p.confianza_en(t) >= 0.5

    def _consolidar_descanso(self, ahora: int) -> int:
        """R10 (paso 4): el descanso consolida lo que se usó desde el anterior: cada proposición confirmada (salvo lo
        peligroso, que no decae) y cada valor de acción reforzado desde el último descanso suma una consolidación a su
        práctica, y se olvida más despacio (la consolidación en el sueño de lo usado durante la vigilia: Stickgold, 2005;
        Diekelmann y Born, 2010). Devuelve cuántas consolidó. Sin ``OLVIDO``, nada."""
        n = 0
        if Proposicion.OLVIDO:
            for p in self.saber.values():
                if p.c_base is not None and not p.preparada and p.t_confirmacion > self.ultimo_descanso:
                    p.consolidadas += 1
                    n += 1
            for r in self.registros.values():
                if r.refuerzos > 0 and r.t_valor > self.ultimo_descanso:
                    r.consolidadas += 1
                    n += 1
        self.ultimo_descanso = ahora
        return n

    def _olvidar_hipotesis(self, ahora: int) -> int:
        """Olvido de hipótesis por antigüedad (sin reducción nocturna): lo demostrado no se olvida. R10 no lo cambia: se
        poda con lo guardado (``excitatoria``), así que lo inhibido (R2) y lo olvidado con ahorro no se podan."""
        olvidadas = 0
        for clave, p in list(self.saber.items()):
            estado = p.estado(ahora)
            if estado == EstadoSaber.DEMOSTRADA:
                continue
            if estado == EstadoSaber.HIPOTESIS and ahora - p.actualizada > 150 and p.excitatoria < 0.4:   # R2: lo inhibido no se olvida
                del self.saber[clave]
                olvidadas += 1
        return olvidadas

    def _olvidar_registros(self, ahora: int) -> int:
        recuerdos_olvidados = 0
        for clave_r, r in list(self.registros.items()):
            if r.n == 1 and abs(r.media) < 0.5 and ahora - r.ultimo > 200:
                del self.registros[clave_r]
                recuerdos_olvidados += 1
        return recuerdos_olvidados
