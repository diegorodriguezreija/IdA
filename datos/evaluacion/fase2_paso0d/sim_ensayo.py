"""Fase 2, paso 0d (diseño, D6): simulación a nivel de ensayo de la decisión por encuentro frente a la tasa por latido.

Sin el organismo: solo la fórmula. No importa nada de ``ida``.

- ``main``: una decisión por encuentro, con probabilidad ``v``, que se mantiene todo el encuentro (``_sorteo``,
  ``ida/s1/reaccionar/estrategias/alimentarse.py:92-106``).
- Rama: en cada latido sin compromiso, probabilidad ``h(v) = 1 − (1 − v)^(1/τ)`` de empezar a responder; un «sí»
  compromete hasta el final del encuentro (DISENO.md, D2 y D4).

La escala está fijada en DISENO.md (D4) antes de ejecutar esto: τ = ``Perfil.latidos_por_episodio`` = 6
(``ida/nucleo/mundo.py:299``). Las demás τ salen solo como información y no vuelven a la escala.

Para cada (τ, v, L), con L la duración del encuentro en latidos:
- P(sin respuesta) cerrada, (1 − h)^L, y por Monte Carlo (``N_ENSAYOS`` encuentros, semilla 31);
- la latencia esperada en latidos (el índice del primer «sí», 0 = el primer latido), condicionada a responder;
- el τ máximo con el que P(sin respuesta) ≤ 21 % (la puerta P2).

Uso: sim_ensayo.py [SALIDA.json]
"""

import json
import math
import random
import sys
from typing import Dict, List, Optional, Tuple

TAU_FIJADA = 6                                   # D4: Perfil.latidos_por_episodio (ida/nucleo/mundo.py:299)
TAUS_INFORMACION = (1, 3, 8, 10)                 # D4: otras constantes del organismo, solo como información
VALORES = (0.5, 0.75)                            # D6: v tras la primera comida (DIAGNOSTICO, 1a/1b) y 0,75
VENTANAS: Dict[str, Tuple[int, ...]] = {
    "eleccion_camara (4 pasos = 4 latidos)": (4,),
    "respuesta_demorada_camara (48 pasos = 48 latidos; solo información)": (48,),
    "eleccion_laboratorio (16 pasos = 8 a 16 latidos; solo información)": (8, 16),
}
UMBRAL_P2 = 0.21
N_ENSAYOS = 200_000
SEMILLA = 31


def tasa(v: float, tau: float) -> float:
    """h(v): la probabilidad por latido de empezar a responder. Monótona; 0 con v ≤ 0 y 1 con v ≥ 1."""
    if v <= 0.0:
        return 0.0
    if v >= 1.0:
        return 1.0
    return 1.0 - (1.0 - v) ** (1.0 / tau)


def cerrada(v: float, tau: float, L: int) -> Tuple[float, Optional[float]]:
    """P(sin respuesta en L latidos) y la latencia esperada si responde (índice del primer «sí»)."""
    h = tasa(v, tau)
    q = 1.0 - h
    p_no = q ** L
    if p_no >= 1.0:
        return p_no, None
    lat = sum(k * h * q ** k for k in range(L)) / (1.0 - p_no)
    return p_no, lat


def monte_carlo(v: float, tau: float, L: int, rng: random.Random) -> Tuple[float, Optional[float]]:
    """La misma cuenta por simulación de encuentros latido a latido, con el compromiso asimétrico."""
    h = tasa(v, tau)
    sin, latencias = 0, []
    for _ in range(N_ENSAYOS):
        comprometido = False
        for k in range(L):
            if comprometido:            # un «sí» se mantiene: no hay vaivén en la decisión
                break
            if rng.random() < h:
                comprometido = True
                latencias.append(k)
        if not comprometido:
            sin += 1
    return sin / N_ENSAYOS, (sum(latencias) / len(latencias) if latencias else None)


def tau_maxima(v: float, L: int, umbral: float = UMBRAL_P2) -> float:
    """El τ más alto con (1 − v)^(L/τ) ≤ umbral."""
    return L * math.log(1.0 - v) / math.log(umbral)


def main() -> None:
    rng = random.Random(SEMILLA)
    filas: List[Dict[str, object]] = []
    for nombre, Ls in VENTANAS.items():
        for L in Ls:
            for v in VALORES:
                filas.append({"ventana": nombre, "L": L, "v": v, "modelo": "main (por encuentro)",
                              "p_sin_respuesta": round(1.0 - v, 4), "latencia": 0.0})
                for tau in (TAU_FIJADA,) + TAUS_INFORMACION:
                    p, lat = cerrada(v, tau, L)
                    pm, latm = monte_carlo(v, tau, L, rng)
                    filas.append({"ventana": nombre, "L": L, "v": v,
                                  "modelo": f"tasa, tau={tau}" + (" (FIJADA)" if tau == TAU_FIJADA else " (información)"),
                                  "h": round(tasa(v, tau), 4), "p_sin_respuesta": round(p, 4),
                                  "p_sin_respuesta_mc": round(pm, 4),
                                  "latencia": None if lat is None else round(lat, 3),
                                  "latencia_mc": None if latm is None else round(latm, 3)})
    p2, _ = cerrada(0.5, TAU_FIJADA, 4)
    resumen = {
        "tau_fijada": TAU_FIJADA,
        "p2_prevista_v05_eleccion_camara": round(p2, 4),
        "umbral_p2": UMBRAL_P2,
        "supera_p2": p2 > UMBRAL_P2,
        "tau_maxima_que_cumple_p2_v05_L4": round(tau_maxima(0.5, 4), 4),
        "tau_maxima_que_cumple_p2_v075_L4": round(tau_maxima(0.75, 4), 4),
        "n_ensayos_mc": N_ENSAYOS,
        "semilla_mc": SEMILLA,
    }
    # Información para P3 (no es puerta): probabilidad de responder en la ventana de 4 latidos según v.
    curva = [{"v": v, "main": round(v, 4),
              **{f"tau={t}": round(1.0 - cerrada(v, t, 4)[0], 4) for t in (TAU_FIJADA,) + TAUS_INFORMACION}}
             for v in (0.05, 0.1, 0.2, 0.3, 0.5, 0.75, 0.9)]
    salida = {"resumen": resumen, "filas": filas, "respuesta_en_4_latidos_segun_v": curva}
    for f in filas:
        print(f"{f['ventana'][:28]:28s} L={f['L']:2d} v={f['v']:.2f} {f['modelo']:30s} "
              f"P(sin)={f['p_sin_respuesta']:.4f}" + (f" mc={f['p_sin_respuesta_mc']:.4f}" if "p_sin_respuesta_mc" in f else "")
              + f" lat={f['latencia']}")
    print(json.dumps(resumen, ensure_ascii=False))
    for c in curva:
        print(c)
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as fh:
            json.dump(salida, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
