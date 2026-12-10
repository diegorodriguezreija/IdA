# Fase 1, bloque 1, iteración 2 · Etapa 1, tercera validación (controles positivos calibrados): PASA

Medido el 10/12/2026 (13:47 a 13:50) con el commit `0682294` (árbol limpio), semillas 31 y 32, 60 vidas por condición, plazo lógico 40, 0 latidos cortados. Cambio validado: el positivo y el de borrado con q_min 0,2 y q_max 0,9 por ventana (decisión del director: un control positivo consigue su primera comida en al menos el 90 % de las vidas de A; 1 − 0,8^12 = 0,93). Los instrumentos de la etapa: azar por vida en la cámara, ventana geométrica de 14 pasos en MiniGrid y fuerza de los sintéticos por ventana. **INSTRUMENTO: OK en los dos mundos**: los cuatro sintéticos cumplen su criterio.

| mundo | agente | adquisición | extinción | recuperación (larga − corta · normal − sin efecto) | veredictos |
|---|---|---|---|---|---|
| minigrid (df70e24c1ff5…) | positivo | 0.583 | 0.512 | 0.217 · 0.233 | sí · sí · sí |
| minigrid (df70e24c1ff5…) | borrado | 0.583 | 0.671 | 0.000 · 0.025 | sí · sí · no |
| minigrid (df70e24c1ff5…) | habituacion | 0.087 | 0.000 | 0.206 · 0.000 | sí · no · no |
| minigrid (df70e24c1ff5…) | azar | 0.008 | 0.000 | 0.000 · 0.000 | no · no · no |
| camara (a37e1072d127…) | positivo | disc. 0.429 · subida 0.287 | 0.537 | 0.278 · 0.271 | sí · sí · sí |
| camara (a37e1072d127…) | borrado | disc. 0.429 · subida 0.287 | 0.613 | 0.000 · -0.026 | sí · sí · no |
| camara (a37e1072d127…) | habituacion | disc. -0.367 · subida -0.192 | 0.000 | 0.172 · 0.000 | no · no · no |
| camara (a37e1072d127…) | azar | disc. -0.021 · subida -0.025 | 0.000 | -0.000 · 0.000 | no · no · no |
