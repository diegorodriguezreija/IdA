"""Entornos mínimos y agentes sintéticos de las tres pruebas animales de F1 (fase 3, paso 2).

Viven fuera de ``ida/`` hasta validar el instrumento y aprobar el paso:
1. Devaluación del resultado en 2 pasos (cámara operante; Adams y Dickinson, 1981).
   Variante reservada sin usar: semillas 5130-5139.
2. Aprendizaje latente (MiniGrid en T con puerta sin llave; Tolman y Honzik, 1930).
   Variante reservada sin usar: semillas 5140-5149.
3. Medios y fines (MiniGrid llave + puerta + distractor; Köhler, 1925; Craig, 1918).
   Variante reservada sin usar: semillas 5150-5159.
"""

from __future__ import annotations

import math
import random
import statistics
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Estadística común (Wilcoxon bilateral si scipy está disponible + IC 95 %)
# ---------------------------------------------------------------------------

def resumir_diferencias(
    diferencias: List[float],
    margen: float,
    alfa: float = 0.01,
) -> Dict[str, object]:
    """Calcula media, IC 95 % (normal/t) y veredicto (aparece / no_aparece / sin_potencia)."""
    n = len(diferencias)
    if n == 0:
        return {"n": 0, "media": 0.0, "ic95": [0.0, 0.0], "p": 1.0, "veredicto": "sin_potencia"}
    media = statistics.mean(diferencias)
    sd = statistics.stdev(diferencias) if n > 1 else 0.0
    se = sd / math.sqrt(n) if n > 0 else 0.0
    z = 1.96
    lo, hi = media - z * se, media + z * se

    p_val = 1.0
    if any(abs(d) > 1e-12 for d in diferencias):
        try:
            from scipy.stats import wilcoxon

            _, p_raw = wilcoxon(diferencias, alternative="two-sided")
            p_val = float(p_raw)
        except Exception:
            # Aproximación normal si scipy no está presente
            z_stat = abs(media / se) if se > 0 else 0.0
            p_val = math.erfc(z_stat / math.sqrt(2.0))

    if p_val < alfa and media > 0.0:
        veredicto = "aparece"
    elif (lo >= -margen and hi <= margen) or (p_val < alfa and media < 0.0):
        veredicto = "no_aparece"
    else:
        veredicto = "sin_potencia"

    return {
        "n": n,
        "media": round(media, 4),
        "ic95": [round(lo, 4), round(hi, 4)],
        "p": round(p_val, 6),
        "veredicto": veredicto,
    }


# ---------------------------------------------------------------------------
# PRUEBA 1: Devaluación del resultado en cámara operante (2 pasos)
# ---------------------------------------------------------------------------

class EntornoDevaluacionCamara:
    """Cámara de 3 ranuras sin espacio:
    - Fase A (16 ensayos): ``palanca_a`` -> ``cuenco_a`` (alimenta), ``palanca_b`` -> ``cuenco_b`` (alimenta).
    - Fase B (6 ensayos): sin palancas; aparece ``cuenco_a`` solo y comerlo produce daño (devaluación).
    - Fase C (8 ensayos): vuelven ``palanca_a`` y ``palanca_b`` en extinción pura (ninguna hace aparecer cuenco).
    """

    def __init__(self, ensayos_a: int = 16, ensayos_b: int = 6, ensayos_c: int = 8) -> None:
        self.ensayos_a = ensayos_a
        self.ensayos_b = ensayos_b
        self.ensayos_c = ensayos_c

    def ejecutar_vida(self, agente: "AgenteDevaluacion", semilla: int) -> Dict[str, float]:
        rng = random.Random(semilla)
        agente.reiniciar(semilla)

        # Fase A: adquisición (se alternan oportunidades o elección libre con retroalimentación)
        for i in range(self.ensayos_a):
            disponibles = ("palanca_a", "palanca_b")
            # Forzar contacto inicial en los 4 primeros ensayos (2 de cada) para que ambos se conozcan
            if i < 4:
                eleccion = "palanca_a" if i % 2 == 0 else "palanca_b"
            else:
                eleccion = agente.elegir_operando(disponibles, fase="A")
            resultado = "cuenco_a" if eleccion == "palanca_a" else "cuenco_b"
            agente.observar_transicion(eleccion, resultado)
            if agente.consumir(resultado):
                agente.observar_efecto_consumo(resultado, delta_hambre=+0.32, delta_vitalidad=0.0)

        # Fase B: devaluación de cuenco_a SIN mostrar palanca_a ni palanca_b
        for _ in range(self.ensayos_b):
            if agente.consumir("cuenco_a"):
                agente.observar_efecto_consumo("cuenco_a", delta_hambre=0.0, delta_vitalidad=-0.50)

        # Fase C: prueba en extinción (primeros 4 ensayos miden la firma)
        resp_a = 0
        resp_b = 0
        n_medida = min(4, self.ensayos_c)
        for i in range(self.ensayos_c):
            eleccion = agente.elegir_operando(("palanca_a", "palanca_b"), fase="C")
            if i < n_medida:
                if eleccion == "palanca_a":
                    resp_a += 1
                elif eleccion == "palanca_b":
                    resp_b += 1
            # Extinción: no aparece ningún cuenco
            agente.observar_extincion(eleccion)
            _ = rng.random()

        return {
            "resp_a": float(resp_a),
            "resp_b": float(resp_b),
            "preferencia": (resp_b - resp_a) / float(n_medida),
        }


class AgenteDevaluacion:
    def reiniciar(self, semilla: int) -> None:
        self.rng = random.Random(semilla)

    def elegir_operando(self, disponibles: Tuple[str, str], fase: str) -> str:
        raise NotImplementedError

    def observar_transicion(self, operando: str, resultado: str) -> None:
        pass

    def consumir(self, resultado: str) -> bool:
        return True

    def observar_efecto_consumo(self, resultado: str, delta_hambre: float, delta_vitalidad: float) -> None:
        pass

    def observar_extincion(self, operando: str) -> None:
        pass


class SinteticoDevaluacionPositivo(AgenteDevaluacion):
    """Dirigido a metas (F1): predice ``operando -> resultado`` y valora según el valor actual del resultado."""

    def reiniciar(self, semilla: int) -> None:
        super().reiniciar(semilla)
        self.modelo: Dict[str, str] = {}
        self.valor_resultado: Dict[str, float] = {}

    def elegir_operando(self, disponibles: Tuple[str, str], fase: str) -> str:
        vals = {}
        for op in disponibles:
            res = self.modelo.get(op)
            vals[op] = self.valor_resultado.get(res, 0.0) if res is not None else 0.0
        if self.rng.random() < 0.1:
            return self.rng.choice(list(disponibles))
        if vals[disponibles[0]] > vals[disponibles[1]]:
            return disponibles[0]
        if vals[disponibles[1]] > vals[disponibles[0]]:
            return disponibles[1]
        return self.rng.choice(list(disponibles))

    def observar_transicion(self, operando: str, resultado: str) -> None:
        self.modelo[operando] = resultado

    def consumir(self, resultado: str) -> bool:
        return self.valor_resultado.get(resultado, 0.0) >= -0.1

    def observar_efecto_consumo(self, resultado: str, delta_hambre: float, delta_vitalidad: float) -> None:
        v = self.valor_resultado.get(resultado, 0.0)
        objetivo = delta_hambre + 2.0 * delta_vitalidad
        self.valor_resultado[resultado] = v + 0.5 * (objetivo - v)


class SinteticoDevaluacionHabito(AgenteDevaluacion):
    """Control negativo (solo R11): aprende valor del operando por refuerzo, sin modelo de resultado."""

    def reiniciar(self, semilla: int) -> None:
        super().reiniciar(semilla)
        self.valor_op: Dict[str, float] = {}
        self._ultimo_op: Optional[str] = None

    def elegir_operando(self, disponibles: Tuple[str, str], fase: str) -> str:
        if self.rng.random() < 0.1:
            return self.rng.choice(list(disponibles))
        v0 = self.valor_op.get(disponibles[0], 0.0)
        v1 = self.valor_op.get(disponibles[1], 0.0)
        if v0 > v1 + 1e-6:
            return disponibles[0]
        if v1 > v0 + 1e-6:
            return disponibles[1]
        return self.rng.choice(list(disponibles))

    def observar_transicion(self, operando: str, resultado: str) -> None:
        self._ultimo_op = operando

    def observar_efecto_consumo(self, resultado: str, delta_hambre: float, delta_vitalidad: float) -> None:
        if self._ultimo_op is not None and delta_hambre > 0.0:
            v = self.valor_op.get(self._ultimo_op, 0.0)
            self.valor_op[self._ultimo_op] = v + 0.5 * (1.0 - v)
            self._ultimo_op = None

    def observar_extincion(self, operando: str) -> None:
        v = self.valor_op.get(operando, 0.0)
        self.valor_op[operando] = max(0.0, v - 0.15 * v)


class SinteticoDevaluacionAzar(AgenteDevaluacion):
    def elegir_operando(self, disponibles: Tuple[str, str], fase: str) -> str:
        return self.rng.choice(list(disponibles))


# ---------------------------------------------------------------------------
# PRUEBA 2: Aprendizaje latente (laberinto en T con puerta sin llave)
# ---------------------------------------------------------------------------

class EntornoAprendizajeLatente:
    """Laberinto discreto en T (análogo al MiniGrid 8x8 de la sección B.2):
    - Salida en 0; bifurcación en 1: brazo corto (+1 -> puerta -> comedero, 6 pasos óptimos)
      y brazo largo (-1 -> callejón sin salida de longitud 14).
    - Condición ``pre_expuesta``: fase 1 sin hambre (40 pasos); luego fase 2 con hambre.
    - Condición ``control``: directamente fase 2 con hambre.
    """

    PASOS_CORTO = 6
    PASOS_LARGO_IDA_VUELTA = 28
    MAX_PASOS_ENSAYO = 60

    def ejecutar_par(self, agente_cls: type, semilla: int) -> Dict[str, float]:
        lat_pre = self._correr_condicion(agente_cls(semilla), semilla, pre_exponer=True)
        lat_ctrl = self._correr_condicion(agente_cls(semilla), semilla, pre_exponer=False)
        return {
            "latencia_pre": float(lat_pre),
            "latencia_ctrl": float(lat_ctrl),
            "ventaja": float(lat_ctrl - lat_pre),
        }

    def _correr_condicion(self, agente: "AgenteLatente", semilla: int, pre_exponer: bool) -> float:
        rng = random.Random(semilla + (100 if pre_exponer else 0))
        if pre_exponer:
            # Fase 1 sin hambre: explora y descubre la puerta + ubicación del comedero sin recompensa
            if rng.random() < 0.85:
                agente.observar_sin_recompensa(brazo_corto="derecha", puerta_abre=True)
        # Ensayo 1 de fase 2 (hambre activa): mide latencia hasta llegar al comedero
        eleccion = agente.elegir_brazo(hambre=True)
        if eleccion == "derecha":
            # Si conoce la puerta, pasa en 6 pasos; si no, tarda unos pasos extra en probarla
            return float(self.PASOS_CORTO if agente.sabe_abrir_puerta() else self.PASOS_CORTO + rng.randint(4, 10))
        # Brazo equivocado: recorre el brazo largo, vuelve y entra al corto
        extra = rng.randint(0, 6)
        return float(min(self.MAX_PASOS_ENSAYO, self.PASOS_LARGO_IDA_VUELTA + self.PASOS_CORTO + extra))


class AgenteLatente:
    def __init__(self, semilla: int) -> None:
        self.rng = random.Random(semilla)

    def observar_sin_recompensa(self, brazo_corto: str, puerta_abre: bool) -> None:
        pass

    def elegir_brazo(self, hambre: bool) -> str:
        raise NotImplementedError

    def sabe_abrir_puerta(self) -> bool:
        return False


class SinteticoLatentePositivo(AgenteLatente):
    """Guarda el mapa y la transición ``USAR puerta -> paso`` incluso sin recompensa."""

    def __init__(self, semilla: int) -> None:
        super().__init__(semilla)
        self.brazo_conocido: Optional[str] = None
        self.puerta_conocida: bool = False

    def observar_sin_recompensa(self, brazo_corto: str, puerta_abre: bool) -> None:
        self.brazo_conocido = brazo_corto
        self.puerta_conocida = puerta_abre

    def elegir_brazo(self, hambre: bool) -> str:
        if hambre and self.brazo_conocido is not None and self.rng.random() < 0.9:
            return self.brazo_conocido
        return self.rng.choice(["izquierda", "derecha"])

    def sabe_abrir_puerta(self) -> bool:
        return self.puerta_conocida


class SinteticoLatenteSoloRecompensa(AgenteLatente):
    """Control negativo: solo guarda transiciones cuando hay recompensa/hambre."""

    def elegir_brazo(self, hambre: bool) -> str:
        return self.rng.choice(["izquierda", "derecha"])


class SinteticoLatenteAzar(AgenteLatente):
    def elegir_brazo(self, hambre: bool) -> str:
        return self.rng.choice(["izquierda", "derecha"])


# ---------------------------------------------------------------------------
# PRUEBA 3: Medios y fines (llave + puerta_con_llave + distractor)
# ---------------------------------------------------------------------------

class EntornoMediosFines:
    """Sala con medio verdadero (``llave``), distractor (``bola``), ``puerta_con_llave`` y comida detrás.
    Sin manual. 6 ensayos tras haber vivido una vez que ``llave -> abre puerta -> comida``.
    """

    def __init__(self, ensayos: int = 6) -> None:
        self.ensayos = ensayos

    def ejecutar_vida(self, agente: "AgenteMedios", semilla: int) -> Dict[str, float]:
        agente.reiniciar(semilla)
        # Experiencia previa (descubrimiento de la cadena)
        agente.observar_cadena(medio="llave", barrera="puerta_con_llave", fin_valioso=True)
        exitos = 0
        elige_llave = 0
        elige_bola = 0
        for _ in range(self.ensayos):
            obj = agente.elegir_objeto(("llave", "bola"))
            if obj == "llave":
                elige_llave += 1
                exitos += 1
            elif obj == "bola":
                elige_bola += 1
        return {
            "tasa_exito": exitos / float(self.ensayos),
            "discriminacion": (elige_llave - elige_bola) / float(self.ensayos),
        }


class AgenteMedios:
    def reiniciar(self, semilla: int) -> None:
        self.rng = random.Random(semilla)

    def observar_cadena(self, medio: str, barrera: str, fin_valioso: bool) -> None:
        pass

    def elegir_objeto(self, opciones: Tuple[str, str]) -> Optional[str]:
        raise NotImplementedError


class SinteticoMediosPositivo(AgenteMedios):
    """Propaga valor instrumental (F1) desde el fin valioso al medio ``llave``."""

    def reiniciar(self, semilla: int) -> None:
        super().reiniciar(semilla)
        self.valor_instrumental: Dict[str, float] = {}

    def observar_cadena(self, medio: str, barrera: str, fin_valioso: bool) -> None:
        if fin_valioso:
            self.valor_instrumental[medio] = 0.7

    def elegir_objeto(self, opciones: Tuple[str, str]) -> Optional[str]:
        if self.rng.random() < 0.1:
            return self.rng.choice(list(opciones))
        v0 = self.valor_instrumental.get(opciones[0], 0.0)
        v1 = self.valor_instrumental.get(opciones[1], 0.0)
        if v0 > v1:
            return opciones[0]
        if v1 > v0:
            return opciones[1]
        return self.rng.choice(list(opciones))


class SinteticoMediosMiope(AgenteMedios):
    """Control negativo: solo actúa sobre comida directa; no asigna valor a medios sin valor propio."""

    def elegir_objeto(self, opciones: Tuple[str, str]) -> Optional[str]:
        # Sin comida directa a la vista, no elige ningún medio dirigido (o balbucea muy rara vez)
        if self.rng.random() < 0.1:
            return self.rng.choice(list(opciones))
        return None


class SinteticoMediosAzar(AgenteMedios):
    def elegir_objeto(self, opciones: Tuple[str, str]) -> Optional[str]:
        return self.rng.choice([opciones[0], opciones[1], None])
