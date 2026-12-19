"""¿Cuántos sucesos caben con la consolidación? Todos valiosos y de piezas distintas (el peor caso), con la regla del diseño: un
repaso por latido de calma al elegido que antes caduca, +150 latidos cada uno. Cada suceso vivo gasta un latido
de vida por latido, y entran 150 por suceso y 150 por repaso: en equilibrio, 150·(r + p) vivos, con r los sucesos por latido y p
la fracción de calma. El máximo es mayor, porque al principio se acumula vida. Uso: python cota.py"""
import heapq
import random

for p in (0.25, 0.4, 0.6, 1.0):
    for cada in (1, 5, 20):
        rng, vivos, mx, fin = random.Random(1), [], 0, []
        for t in range(20000):
            while vivos and vivos[0] < t:
                heapq.heappop(vivos)
            if t % cada == 0:
                heapq.heappush(vivos, t + 150)
            if vivos and rng.random() < p:
                heapq.heappush(vivos, heapq.heappop(vivos) + 150)
            mx = max(mx, len(vivos))
            if t >= 10000:
                fin.append(len(vivos))
        print(f"calma {p:.2f}, un suceso cada {cada:2d} latidos: máximo de vivos {mx}; media desde el latido 10 000, {sum(fin) / len(fin):.0f} (150·(r + p) = {150 * (1 / cada + p):.0f})")
