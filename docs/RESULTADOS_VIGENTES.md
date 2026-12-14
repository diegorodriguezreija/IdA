# Resultados vigentes de IdA

> Única página con las cifras que valen hoy (8/12/2026). Cada cifra enlaza a su informe, en [`historico/`](historico/README.md). Cuando una evaluación reservada nueva sustituya a otra, se cambia aquí y el informe viejo queda en el histórico. El objetivo de IdA es el mecanismo, no la cifra ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md)): estas cifras comprueban mecanismos y vigilan que nada se rompa.

## Crafter

| Evaluación | Score | Reward | Semillas | Informe |
|---|---|---|---|---|
| **Reservada tras la fase B** (`main`, 6/12/2026) | **20,74 % ± 0,60** por semilla, la cifra del ranking (20,80 % con todos los episodios; IC 95 % bootstrap 20,31–21,26); código `crafter-publicacion-v2` | 8,18 ± 0,19 | 2000–2009, 1 M de pasos del entorno, 3445 episodios | [`CIERRE_FASE.md`](historico/CIERRE_FASE.md#evaluación-reservada) |
| Publicada (M7, ranking de Crafter) | 17,49 % ± 0,79 por semilla (17,53 % con todos los episodios) | 7,49 ± 0,18 | 1000–1009, 1 M de pasos del entorno, 3523 episodios | [`M7_RESULTADOS.md`](historico/M7_RESULTADOS.md), [revisión R1](historico/R1_REVISION.md) |

Sin entrenamiento, con la escena simbólica y un manual de 62 hechos ([entrada declarada](historico/M7_PROTOCOLO.md#entrada-declarada-completa-tras-r1)). Crafter es ahora un control de que nada se rompe; no se persigue su Score. Reservadas aún sin usar: 4000–4009.

## Cierre de la fase 1 (14/12/2026)

Frente a `5048a0e`, la referencia de la fase ([`datos/evaluacion/cierre_fase1/INFORME.md`](../datos/evaluacion/cierre_fase1/INFORME.md)):
- **Crafter, control de fase sin herencia (91–97):** 21,30 % frente a 21,11 % (Δ +0,19 pp, IC 95 % [−0,23; +0,64]); ningún logro cambia. Con herencia: 6,78 % frente a 5,14 % (+1,63 pp).
- **MiniGrid, fin de fase (85–88):** con manual, 15 de 15 tareas no inferiores. Sin manual, DoorKey-5x5 INFERIOR (70,1 % → 50,0 %; F1-8, excepción), DoorKey-8x8 (88,4 % → 94,8 %) y Unlock (45,5 % → 51,2 %) mejoran, y el resto no es inferior.
La cifra de ranking de Crafter sigue siendo la evaluación reservada de la fase B (20,74 % ± 0,60).

## Pruebas animales (fase 1, 14/12/2026)

Cada prueba pasa con su firma, su ablación y una variante reservada medida una sola vez (`PUERTAS_CONDUCTA.md`, apartado 9). Desarrollo: semillas 31 y 32, 60 vidas por condición, IdA sin asistir. Desde el paso 0d, la adquisición se mide por elección entre un operando activo y uno inerte.

| Prueba | Laboratorio de MiniGrid | Cámara operante | Informe |
|---|---|---|---|
| Adquisición (R11), por elección | +0,55 (variante 5070–5079: +0,46) | +0,99 (variante 5080–5089: +1,00) | `datos/evaluacion/fase1_paso0d/` |
| Extinción (R2), con la elección | +0,37 (variante +0,29) | +0,70 (variante +0,67) | ídem |
| Recuperación espontánea (R2) | sin validar con la elección (F1-14) | 0,31 · 0,38 (variante 0,31 · 0,34); sin R2 desaparece | ídem |
| Apetito específico (paso 1c) | — (una sola necesidad) | preferencia +0,996 (hambre) y +0,981 (sed) | `datos/evaluacion/fase1_paso1c/` |
| Instinto (paso 3) y olvido (paso 4) | mantienen veredictos y ablaciones en el cierre (12/12) | ídem; la ventaja del instinto tiene un falso positivo (F1-12) | `datos/evaluacion/fase1_paso3/`, `datos/evaluacion/fase1_paso4/` y la rama `evaluacion/cierre-fase1` |

Las cifras del 10/12 con el aparato antiguo (adquisición 0,625; discriminación 1,0) siguen en `datos/evaluacion/fase1_bloque1/`; aquel instrumento no separaba aprender de responder a lo nuevo. Límite: demuestran independencia del mundo, del espacio y del cuerpo, no de la tarea.

## MiniGrid · evaluación reservada de G5 (semillas 3000–3009, 1000 episodios por tarea)

| Tarea | Con manual | Sin manual | Azar |
|---|---|---|---|
| Empty 5x5, 8x8 y 16x16 | 100 % | 100 % | 10,6–38,9 % |
| FourRooms | 74,6 % | 51,4 % | 3,2 % |
| DoorKey 5x5 / 6x6 / 8x8 | 100 % | 70,5 / 84,6 / 88,5 % | 2,2–8,9 % |
| Unlock | 100 % | 45,9 % | 4,7 % |
| UnlockPickup, KeyCorridorS3R1 | 100 % | 0 % | ≤ 4,8 % |
| KeyCorridorS3R2 | 36,6 % | 0 % | 0,4 % |
| LavaGapS7, DistShift1, DistShift2 | 100 % | 0 % (muere en la lava) | 2,1–2,9 % |
| Dynamic-Obstacles-8x8 | 95,6 % | 95,6 % | 0 % |
| **No vistas:** DoorKey-16x16 | 99,1 % | 93,8 % | 0,4 % |
| **No vistas:** LavaCrossingS9N1 | 99,8 % | 0 % | 0,9 % |
| **No vistas:** KeyCorridorS3R3 | 25,8 % | 0 % | 0 % |
| **No vistas:** ObstructedMaze-1Dl | 100 % | 0 % | 0,4 % |
| **No vistas:** MultiRoom-N2-S4, BlockedUnlockPickup, LockedRoom | 0–2,9 % | 0–7,1 % | 0–2,9 % |

Sin herencia, arquetipo Equilibrado, plazo lógico 40, 0 latidos cortados. Tablas completas, IC de Wilson y ablación del manual: [`G5_RESULTADOS.md`](historico/G5_RESULTADOS.md); lectura: [`CIERRE_G5.md`](historico/CIERRE_G5.md). Fuera de G5 hasta la fase de memoria: MemoryS7 y MemoryS13Random.

## Linaje · evaluación reservada (semillas 3100–3109, 10 linajes de 20 generaciones por tarea)

| Regla | Resultado |
|---|---|
| Evita la lava (sin manual) | **Sí** en LavaCrossingS9N2, LavaGapS7 y DistShift1: 0 muertes por lava en las generaciones 11–20 (p Holm 0,003) |
| Corrige el hecho falso del manual sobre la lava (P02 invertido) | **Sí** en LavaCrossingS9N2 y LavaGapS7 (p Holm 0,002) |
| Transfiere a una tarea no vista | **Sí**: LavaCrossingS9N2 |
| Aprende la tarea con herencia | Sí en las tres de lava; **no** en DoorKey-8x8 y Unlock (la herencia empeora frente al control); FourRooms sin potencia |

Detalle: [`LINAJE_RESULTADOS.md`](historico/LINAJE_RESULTADOS.md) con el protocolo [`PROTOCOLO_LINAJE.md`](PROTOCOLO_LINAJE.md).

## Defectos conocidos

- **La herencia apaga la exploración** en DoorKey y Unlock: se heredan los medios y la curiosidad deja de probarlos. Fase 1 de la hoja a medio plazo (R3 y R4).
- **Saber la meta sin los medios** empeora a IdA (con medio manual rinde peor que sin manual) y KeyCorridorS3R2 paga cada aumento de exploración. Fase 3 (R8).
- **Las supersticiones crecen** entre generaciones (un fallo nunca refuta «útil»). Fase 1 (R2 y R4).
- **MiniGrid no olvida** dentro de la vida (todo el olvido ocurre al dormir). Fase 1 (R10).
- **La identidad es débil:** el arquetipo cambia el 2–5 % de las decisiones.

## Otros mundos

Snake, el mundo de archivos y el ajedrez: cifras en el [README](../README.md#lo-conseguido) y en [`05_METRICAS_E_HITOS.md`](../doc-repositorio/05_METRICAS_E_HITOS.md). Son mundos de demostración, con pocas vidas y pocas semillas.
