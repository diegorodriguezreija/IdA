"""Condición previa del paso 3 (director, 19/12/2026): la pendiente de K_R/k sobre las cargas 2, 4 y 6 (demora 4) en el
aparato del paso 2, por vida (mínimos cuadrados), con su intervalo, y la puerta «pendiente < 0» con α = 0,01 (Wilcoxon,
la prueba del instrumento). Tasa de paso con 120 vidas y 100 réplicas. Uso: python pendiente_c.py <agente> [réplicas]
"""
import math
import random
import statistics as st
import sys

import sim_ep as S

Z99 = 2.6173      # t de Student, 119 grados de libertad, bilateral 99 %


def pendiente(y2, y4, y6):
    """Mínimos cuadrados en 2, 4 y 6: Σ(x − 4)·y / Σ(x − 4)²."""
    return (-2 * y2 + 0 * y4 + 2 * y6) / 8


if __name__ == "__main__":
    agente, R, V = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100, 120
    medias, semi, pasa = [], [], 0
    for rep in range(R):
        sem = (9000 + rep) * 100000
        xs = []
        for i in range(V):
            fs = S.vida(S.AGENTES[agente](random.Random(sem + i + 7919)), random.Random(sem + i), "hito")
            y = [S.por_celda(fs, (k, 4, 0)) for k in (2, 4, 6)]
            if None not in y:
                xs.append(pendiente(y[0] / 2, y[1] / 4, y[2] / 6))
        c = S.s.cm(xs, 0.10)
        medias.append(st.mean(xs)); semi.append(Z99 * st.stdev(xs) / math.sqrt(len(xs)))
        pasa += c["p"] < S.s.ALFA and c["media"] < 0
    print(f"{agente}: {R} réplicas × {V} vidas; pendiente media {st.mean(medias):+.4f} por unidad de carga "
          f"(réplicas de {min(medias):+.4f} a {max(medias):+.4f}); semianchura del intervalo del 99 % ±{st.mean(semi):.4f}; "
          f"pasa {pasa}/{R}")
