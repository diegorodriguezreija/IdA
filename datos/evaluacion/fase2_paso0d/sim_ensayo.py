"""Fase 2, paso 0d (diseño, D6, iteración 2): simulación a nivel de ensayo de «el no caduca» (renovación) frente a ``main``.

Sin el organismo: solo la fórmula. No importa nada de ``ida``.

- ``main``: una decisión por encuentro, con probabilidad ``x``, que se mantiene todo el encuentro (``_sorteo``,
  ``ida/s1/reaccionar/estrategias/alimentarse.py:92-106``).
- Rama (DISENO.md, D2): al empezar el encuentro se sortea una vez con ``x``, como en ``main``. Un «no» dura τ latidos
  desde que se sorteó; si el encuentro continúa, se vuelve a sortear en los latidos τ, 2τ, … Un «sí» compromete.
  Con ``x`` constante, P(sin respuesta en un encuentro continuo de D latidos) = (1 − x)^⌈D/τ⌉.

La escala está fijada en DISENO.md (D4) antes de ejecutar esto: τ = ``Perfil.latidos_por_episodio`` = 6
(``ida/nucleo/mundo.py:299``). τ = 8 (``Perfil.corto_plazo``, ``ida/nucleo/mundo.py:300``) sale solo como información.
La iteración 1 (la tasa continua con conservación, descartada) está en el commit ``f16c70d``.

Para cada (τ, x, D):
- P(sin respuesta), cerrada y por Monte Carlo (``N_ENSAYOS`` encuentros, semilla 31);
- la latencia esperada en latidos si responde (el latido del «sí»: 0, τ, 2τ, …);
- el número esperado de extracciones de ``ctx.azar`` en el encuentro (``main``: 1).

Uso: sim_ensayo.py [SALIDA.json]
"""

import json
import math
import random
import sys
from typing import Dict, List, Optional, Tuple

TAU_FIJADA = 6                     # D4: Perfil.latidos_por_episodio (ida/nucleo/mundo.py:299)
TAUS_INFORMACION = (8,)            # Perfil.corto_plazo (ida/nucleo/mundo.py:300), solo sensibilidad
VALORES = (0.35, 0.5, 0.75)
DURACIONES = (4, 6, 7, 12, 48)     # 4: ventana de la elección de la cámara; 48: muestra de la respuesta demorada
N_ENSAYOS = 200_000
SEMILLA = 31


def sorteos(D: int, tau: int) -> int:
    """Cuántas veces se puede sortear en un encuentro continuo de D latidos: en 0, τ, 2τ, … < D."""
    return math.ceil(D / tau)


def cerrada(x: float, tau: int, D: int) -> Tuple[float, Optional[float], float]:
    """P(sin respuesta), latencia esperada si responde y extracciones esperadas."""
    m = sorteos(D, tau)
    q = 1.0 - x
    p_no = q ** m
    lat = None if p_no >= 1.0 else sum(k * tau * x * q ** k for k in range(m)) / (1.0 - p_no)
    extracciones = sum(q ** k for k in range(m))          # se extrae en el k-ésimo plazo si los k anteriores dieron «no»
    return p_no, lat, extracciones


def monte_carlo(x: float, tau: int, D: int, rng: random.Random) -> Tuple[float, Optional[float], float]:
    """La misma cuenta latido a latido: el «no» caduca a los τ latidos de sortearse; el «sí» compromete."""
    sin, latencias, extr = 0, [], 0
    for _ in range(N_ENSAYOS):
        decision, t_sorteo = None, 0
        for t in range(D):
            if decision is None or (decision is False and t - t_sorteo >= tau):
                decision, t_sorteo = rng.random() < x, t
                extr += 1
                if decision:
                    latencias.append(t)
            if decision:
                break
        if not decision:
            sin += 1
    return sin / N_ENSAYOS, (sum(latencias) / len(latencias) if latencias else None), extr / N_ENSAYOS


def main() -> None:
    rng = random.Random(SEMILLA)
    filas: List[Dict[str, object]] = []
    for D in DURACIONES:
        for x in VALORES:
            filas.append({"D": D, "x": x, "modelo": "main", "p_sin_respuesta": round(1.0 - x, 4),
                          "latencia": 0.0, "extracciones": 1.0})
            for tau in (TAU_FIJADA,) + TAUS_INFORMACION:
                p, lat, ex = cerrada(x, tau, D)
                pm, latm, exm = monte_carlo(x, tau, D, rng)
                filas.append({"D": D, "x": x, "modelo": f"renovacion tau={tau}" + (" (FIJADA)" if tau == TAU_FIJADA else " (información)"),
                              "p_sin_respuesta": round(p, 4), "p_sin_respuesta_mc": round(pm, 4),
                              "latencia": None if lat is None else round(lat, 3),
                              "latencia_mc": None if latm is None else round(latm, 3),
                              "extracciones": round(ex, 4), "extracciones_mc": round(exm, 4)})
    identidad = [f for f in filas if f["modelo"] != "main" and int(str(f["D"])) <= int(str(f["modelo"]).split("=")[1].split()[0])]
    resumen = {
        "tau_fijada": TAU_FIJADA,
        "identicos_a_main_si_D_le_tau": all(f["p_sin_respuesta"] == round(1.0 - float(str(f["x"])), 4)
                                            and f["extracciones"] == 1.0 for f in identidad),
        "p2c_prevision_D48": {str(x): round(cerrada(x, TAU_FIJADA, 48)[0], 4) for x in VALORES},
        "n_ensayos_mc": N_ENSAYOS,
        "semilla_mc": SEMILLA,
    }
    for f in filas:
        print(f"D={f['D']:2d} x={f['x']:.2f} {f['modelo']:30s} P(sin)={f['p_sin_respuesta']:.4f}"
              + (f" mc={f['p_sin_respuesta_mc']:.4f}" if "p_sin_respuesta_mc" in f else "")
              + f" lat={f['latencia']} extr={f['extracciones']}")
    print(json.dumps(resumen, ensure_ascii=False))
    if len(sys.argv) > 1:
        with open(sys.argv[1], "w", encoding="utf-8") as fh:
            json.dump({"resumen": resumen, "filas": filas}, fh, ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
