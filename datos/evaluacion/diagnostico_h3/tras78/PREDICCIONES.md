# Tras el encargo 78 · Predicciones antes de medir (¿muere más que el azar? y ¿se repite la caída?)

- **Fecha:** 25/12/2026, antes de ejecutar ninguna de estas medidas (ni pruebas).
- **Código:** `ida/` igual que el candidato `nucleo/v2-h2` `dec63319` (= `a6da3bb0`); en `diagnostico/h3` por merge.
- **Semilla 45** (sin usar) en todo; 100 vidas; cuentan 81–100; plazo lógico 40.
- **Autor:** el agente que implementa (Opus). IC 80 % subjetivos.

## 1. ¿Muere más que el azar? (WSL, 24 linajes; % de vidas 81–100 que mueren)

| Tarea | a) núcleo completo | b) sin aprender | c) azar de actos | d) azar de primitivas |
| --- | --- | --- | --- | --- |
| Room-Monster-15x15 | 10 [4; 18] | 14 [6; 25] | 25 [12; 40] | 30 [15; 50] |
| KeyRoom-S5 | 1 [0; 4] | 1 [0; 5] | 2 [0; 8] | 3 [0; 10] |

Criterio del examen (no cambia): IdA no debe morir en más vidas que el azar. Predigo que lo cumple en las dos tareas
frente a c) y d), con a) − c) en Room-Monster de −15 [−28; −4] puntos. En KeyRoom-S5 espero muy pocas muertes en todas
las condiciones, así que la comparación tendrá poca resolución.

## 2. ¿Se repite? (Windows, 20 linajes; éxito en 81–100)

| Condición | KeyCorridorS4R3 | KeyCorridorS3R2 |
| --- | --- | --- |
| Candidato, núcleo completo | 50 % [38; 62] | 90 % [85; 95] |
| Candidato, sin aprender | 6 % [2; 12] | 15 % [8; 25] |
| Cambio retirado del 78 (`e15c8c2c`), núcleo completo | 45 % [33; 57] | — |

Diferencia S4R3 (`e15c8c2c` − candidato): −5 [−15; +5]. Predigo que la caída de 16 puntos no se repite entera: la de la
semilla 42 estaba en el borde de lo que da el ruido entre grupos de linajes.
