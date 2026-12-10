# Fase 1, bloque 1, iteración 2 · Etapa 1, segunda validación (fuerza de los sintéticos por ventana): PARADA

- Medido el 10/12/2026, de 12:31 a 12:34.
- Commit `3ece1d4`, con el árbol limpio.
- Semillas 31 y 32, 60 vidas por condición, plazo lógico 40, 0 latidos cortados.
- Solo los sintéticos.
- Hashes: MiniGrid `453a0c35543f…` (iteración 7); cámara `7ba6faaa0b4c…` (iteración 4).
- Lanzador: `lanzar_it2_etapa1b.sh`.

**Puerta: no pasa en ninguno de los dos mundos** (`INSTRUMENTO: NO VALE`).

| mundo | positivo | borrado | habituación | azar |
|---|---|---|---|---|
| MiniGrid | no cumple (adquisición y recuperación) | no cumple (adquisición) | cumple | cumple |
| cámara | no cumple (adquisición y recuperación) | no cumple (adquisición) | cumple | cumple |

Según la decisión del director, no se ha probado nada más y no se han hecho las etapas 2, 3 ni 4.

## El cambio validado

- **La regla:** cada sintético fija su probabilidad de responder en una ventana, q = q_min + (q_max − q_min)·fuerza, y la reparte entre los n pasos de la ventana: q_paso = 1 − (1 − q)^(1/n). El valor de n es 14 en MiniGrid y 4 en la cámara.
- **Comprobación:** un test verifica que la probabilidad por ventana es q en los dos mundos y en la variante.
- **El azar** sigue siendo la política uniforme por paso, como la referencia.
- **Sin cambios:** la ventana, el margen, la definición de respuesta y el mundo.

## Firmas

| mundo | agente | adquisición | extinción | recuperación: larga − corta · normal − sin efecto | veredictos |
|---|---|---|---|---|---|
| MiniGrid | positivo | 0,029 [−0,034; 0,092], p 0,45 | 0,075, p 0,0017 | 0,000 · −0,001 | no · sí · no |
| MiniGrid | borrado | 0,029, p 0,45 | 0,096, p 0,0008 | 0,000 · −0,008 | no · sí · no |
| MiniGrid | habituación | 0,088, p 0,005 | 0,000 | 0,206 · 0,000 | sí · no · no |
| MiniGrid | azar | 0,008 | 0,000 | 0,000 · 0,000 | no · no · no |
| cámara | positivo | disc. 0,092 (p Holm 0,004) · subida 0,050 (p Holm 0,034) | 0,167 | 0,022 · 0,092 | no · sí · no |
| cámara | borrado | disc. 0,092 · subida 0,050 | 0,171 | 0,017 · 0,051 | no · sí · no |
| cámara | habituación | disc. −0,367 · subida −0,192 | 0,000 | 0,172 · 0,000 | no · no · no |
| cámara | azar | disc. −0,021 · subida −0,025 | 0,000 | 0,000 · 0,000 | no · no · no |

## Tasa por ventana de cada sintético y condición

Tasa de respuesta por ventana (media de 60 vidas por condición; semillas 31 y 32; commit 3ece1d4).

| mundo | sintético | condición | A_fin | B_fin | D_ini |
|---|---|---|---|---|---|
| minigrid | positivo | normal | 0.075 | 0.058 | 0.067 |
| minigrid | positivo | efecto_continuo | 0.075 | 0.133 | 0.178 |
| minigrid | positivo | pausa_corta | 0.075 | 0.058 | 0.067 |
| minigrid | positivo | sin_efecto | 0.021 | 0.013 | 0.022 |
| minigrid | borrado | normal | 0.075 | 0.037 | 0.039 |
| minigrid | borrado | efecto_continuo | 0.075 | 0.133 | 0.178 |
| minigrid | borrado | pausa_corta | 0.075 | 0.037 | 0.039 |
| minigrid | borrado | sin_efecto | 0.021 | 0.013 | 0.022 |
| minigrid | habituacion | normal | 0.133 | 0.125 | 0.306 |
| minigrid | habituacion | efecto_continuo | 0.133 | 0.125 | 0.306 |
| minigrid | habituacion | pausa_corta | 0.133 | 0.125 | 0.100 |
| minigrid | habituacion | sin_efecto | 0.133 | 0.125 | 0.306 |
| minigrid | azar | normal | 0.054 | 0.058 | 0.050 |
| minigrid | azar | efecto_continuo | 0.054 | 0.058 | 0.050 |
| minigrid | azar | pausa_corta | 0.054 | 0.058 | 0.050 |
| minigrid | azar | sin_efecto | 0.054 | 0.058 | 0.050 |
| camara | positivo | normal | 0.100 | 0.033 | 0.111 |
| camara | positivo | efecto_continuo | 0.100 | 0.200 | 0.211 |
| camara | positivo | pausa_corta | 0.100 | 0.033 | 0.089 |
| camara | positivo | sin_efecto | 0.025 | 0.025 | 0.011 |
| camara | borrado | normal | 0.100 | 0.029 | 0.067 |
| camara | borrado | efecto_continuo | 0.100 | 0.200 | 0.211 |
| camara | borrado | pausa_corta | 0.100 | 0.029 | 0.050 |
| camara | borrado | sin_efecto | 0.025 | 0.025 | 0.011 |
| camara | habituacion | normal | 0.075 | 0.046 | 0.206 |
| camara | habituacion | efecto_continuo | 0.075 | 0.046 | 0.206 |
| camara | habituacion | pausa_corta | 0.075 | 0.046 | 0.033 |
| camara | habituacion | sin_efecto | 0.075 | 0.046 | 0.206 |
| camara | azar | normal | 0.333 | 0.375 | 0.333 |
| camara | azar | efecto_continuo | 0.333 | 0.375 | 0.333 |
| camara | azar | pausa_corta | 0.333 | 0.375 | 0.333 |
| camara | azar | sin_efecto | 0.333 | 0.375 | 0.333 |

## Lectura (aritmética comprobada; la interpretación, sin verificar)

**Por qué no hay adquisición.** Con la fuerza por ventana, q_min = 0,02 es la probabilidad de responder en una ventana antes de aprender nada. La probabilidad de al menos una respuesta reforzada en los 12 ensayos de A, cuando aún no se ha aprendido nada, es 1 − (1 − q_min)^12:

| tasa por ventana sin aprender | en los 12 ensayos de A | situación |
|---|---|---|
| 0,020 | 0,215 | ahora, en los dos mundos |
| 0,078 | 0,623 | antes en la cámara (q por paso con 4 pasos), cuando validaba |
| 0,246 | 0,966 | antes en MiniGrid con 14 pasos |

Los sintéticos casi no llegan a la primera comida, así que la adquisición no aparece. Sin adquisición, la extinción es pequeña y la recuperación no tiene de dónde salir.

**Sin verificar:** q_min y q_max se fijaron como probabilidades por paso, con la ventana de 4 pasos (historia de la especificación, iteración 2), y pasar a una q por ventana cambia su significado. Lo que cabría hacer, para que lo decida el director:

- fijar q_min y q_max por ventana con su propio argumento (por ejemplo, la línea base por ventana de las iteraciones validadas, 0,078);
- o alargar la fase A.

No se ha probado ninguna de las dos.
