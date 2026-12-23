# Hito 2 del núcleo v2: explorar, temer y sobrevivir (encargos 70 y 70-B)

**Fecha:** 23/12/2026. **Rama:** `nucleo/v2-h2`. **Estado:** las tres piezas están hechas; **no se ha lanzado la medida formal**. Room-Monster (65,0 %) y la pradera (268,1 pasos) no llegan a los umbrales del 70-B, y Diego pidió esperar a su aviso.

Todas las cifras son de orientación: semilla 33 (desarrollo, no validación), plazo lógico 40 y 0 latidos cortados en todos los lotes. Las tareas de cuadrícula se midieron con `python -m herramientas.arnes probar hito1|hito2 --procesos 3` (4 linajes × 60 vidas, vidas 41–60). FourRooms, Room-15x15 y la pradera, con un guion fuera del repositorio (`tmp/e70/medir.py`, que llama a `medir_tarea` del arnés): las dos primeras con 4 × 60 y vidas 41–60, la pradera con `MundoPradera(manual=False)`, 4 × 50 y vidas 31–50. Cada columna mide una instantánea del código. Los lotes `base`, `p1` y `p2` se solaparon en parte en la máquina porque mi guion tomaba el turno en una carpeta equivocada; lo corregí. Con plazo lógico y 0 latidos cortados, las cifras no dependen de la carga.

## Qué aportó cada pieza

| Tarea | Base (`origin/main`) | + 1 recorrer | + 2 peligro (regla del 70) | + 3 necesidades | + regla del 70-B |
| --- | ---: | ---: | ---: | ---: | ---: |
| KeyRoom-S5 (hito 1) | 96,2 | 98,8 | 98,8 | 96,2 | 96,2 |
| DoorKey-8x8 (hito 1) | 100,0 | 97,5 | 97,5 | 100,0 | 100,0 |
| UnlockPickup (hito 1) | 80,0 | 87,5 | 87,5 | 83,8 | 83,8 |
| LavaGapS7 (umbral 85) | 2,5 | 3,8 | **100,0** | 100,0 | 100,0 |
| Room-Monster-15x15 (umbral 66) | 56,2 | 55,0 | 57,5 | 57,5 | **65,0** |
| FourRooms | 45,0 | **83,8** | 83,8 | 83,8 | 83,8 |
| Room-15x15 | 37,5 | **87,5** | 87,5 | 80,0 | 80,0 |
| Pradera v2, pasos | 248,0 | — | 264,6 | 272,4 | 268,1 |

Ninguna tarea del hito 1 cae más de 5 puntos frente a la base (la peor diferencia es DoorKey, −2,5, en las piezas 1 y 2). La pieza 1 casi duplica FourRooms y Room-15x15; la 2 resuelve LavaGap. La 3 cuesta 7,5 puntos en Room-15x15 (MiniHack declara `COMER`, y `comer:<clase>` añade actos inútiles) y añade 4 a 8 pasos en la pradera. La regla del 70-B sube Room-Monster 7,5 puntos.

## Pradera con los dos núcleos (versión final, vidas 31–50)

| Núcleo | Pasos, media [IC 95 %] | Por linaje | Muertes en 80 vidas |
| --- | --- | --- | --- |
| Actual | 363,6 [60,0; 667,2] | 649,0 · 266,1 · 251,6 · 287,8 | sed 58, hambre 11, lobo 10 |
| v2 | 268,1 [248,5; 287,6] | 254,6 · 266,1 · 267,2 · 284,4 | sed 68, lobo 12 |

El umbral del 70-B es la media de la IdA actual menos 50, es decir, 313,6 pasos, y v2 se queda 45,5 pasos por debajo. La media de la actual la sube un solo linaje (649); en los otros tres, v2 vive lo mismo o más.

**De qué muere v2:** de sed. Hay dos causas, medidas en el linaje 1:
1. **Teme lo que le sacia.** En los 4 linajes acaba temiendo `rio` (0,33) y `arbusto_con_bayas` (0,33), además de `lobo` (0,67). Un lobo muerde mientras el cuerpo da un paso hacia el río, y la regla (b) del 70-B culpa a la cosa del paso antes que al agente contiguo. La penalización de 0,33 hace que casi nunca elija `ir:rio` ni `comer:rio`.
2. **No explora lo nuevo.** Con el peligro apagado sigue muriendo de sed (unos 290 pasos). Junto al río, `comer:rio` vale ~0,36 (Q 0,11 más novedad 0,25) y los actos ya probados ~0,95. Con temperatura 0,03, un acto nunca probado no compite con los valores inflados por el arranque de TD. Este problema es del núcleo del encargo 68, no de las piezas de este encargo.

## Clases temidas por linaje (vida 60, regla del 70-B)

| Tarea | L1 | L2 | L3 | L4 |
| --- | --- | --- | --- | --- |
| Room-Monster | monstruo 0,42 · escalera_arriba 0,33 · cadaver 0,08 | monstruo 0,50 · escalera_arriba 0,17 | monstruo 0,58 · escalera_arriba 0,17 · arma 0,17 · **escalera 0,17** | monstruo 0,50 · escalera_arriba 0,17 · arma 0,17 · cadaver 0,17 |
| Pradera (vida 50) | lobo 0,67 · **arbusto_con_bayas 0,33 · rio 0,33** | igual | igual | igual |

En negrita, las clases que sacian una necesidad o son la meta. En Room-Monster, `escalera_arriba` es la casilla de salida: se la culpa por estar el cuerpo encima cuando muerde el monstruo.

## Variantes probadas (semilla 33)

| Variante | LavaGap | Room-Monster | Pradera v2 |
| --- | ---: | ---: | ---: |
| Regla del 70-B (entregada) | 100,0 | 65,0 | 268,1 |
| Sin aprender el sueño como un solo acto | 100,0 | 65,0 | 252,1 |
| Mínimo de un agente 0 (en vez de 0,2) | 100,0 | 65,0 | 268,1 |
| Corte del camino en 0,25 (en vez de 0,5) | 100,0 | 66,2 | 258,2 |
| Corte del camino en 0,75 | 100,0 | 65,0 | 268,1 |
| Con un agente cerca, culparlo a él salvo llegada encima (no entregada) | 100,0 | 62,5 | 256,1 |

El mínimo de 0,2 para los agentes y el corte de 0,5 vienen del prototipo (`fusion2.py`, clase `Pel`) y no se apoyan en ningún principio; por eso se miden como variantes. Con la semilla 33, el mínimo no cambia nada (las cifras son idénticas). Con el corte en 0,25, Room-Monster llega a 66,2 %, justo en el umbral, pero la pradera baja 10 pasos; elegir ese corte por esta cifra sería afinarlo para la semilla de desarrollo. Culpar primero al agente cercano, que era mi hipótesis para el miedo al río, empeora las dos tareas: es un resultado negativo.

## Lo que añadí y no estaba en el encargo

- **El sueño se aprende como un solo acto** (`ValorActos`). El acto que lleva a dormir se aprende al despertar, con todo lo que bajó el impulso. Sin esto, solo cuenta el primer latido dormido. Variante en la tabla.
- **`siento:` no entra en la `firma`.** Si entrara, el test del cansancio de lo inútil del encargo 68 fallaría, porque la firma son los rasgos *percibidos*.
- **`comer` se ofrece también en MiniGrid y MiniHack,** porque los dos declaran `COMER`. El hito 1 no cae.

## Auditoría de generalidad (D20)

- **Componentes:** 0 nuevos (85 antes y después en el mapa). `ValorPresente` pasa a aprender y es dueño de la nueva sección de Memoria «peligro». **Piezas propias de mundo:** 0 cambios. No he tocado `ida/mundos/`.
- **Parámetros nuevos, todos con su valor del encargo:**
  - en `Repertorio`: `DANO_EVITAR` 0,5, `ALCANCE_CUERPO` 1, `PASO_AGENTE` 1, `CERCA_AGENTE` = 1 + 1 y `APRIETA` 0,5;
  - en `ValorPresente`: `DANO_MINIMO_AGENTE` 0,2;
  - la ablación `"peligro"` en `ABLACIONES_V2`.
- **Pureza:** ninguna regla nombra cosas de un mundo; lo comprueba `test_ninguna_regla_del_hito_2_nombra_cosas_de_un_mundo`. Todo llega por la Onda, la Memoria o el cuerpo.
- **Rasgo del arquetipo:** el neuroticismo modula el peso del peligro en el valor (2 · neuroticismo).
- **Base tocada, con el permiso de D23:**
  - `ida/nucleo/mundo.py`: la ablación;
  - `ida/core/memoria/valor_actos.py`: el sueño;
  - `ida/s1/reaccionar/valor_presente.py`: el peligro;
  - `ida/cuerpos/cuadricula/core/sentir/repertorio.py`: las tres piezas.
  Con el núcleo `"actual"` no se monta ninguna de estas piezas, y la equivalencia da OK.

## Puerta

| Punto | Estado |
| --- | --- |
| 1. `EQUIVALENCIA: OK` con `"actual"` | Cumplido: `herramientas/equivalencia.py` da OK en minimo, archivos, crafter, ajedrez y snake (Windows, 23/12/2026) |
| 2. Suite completa, `ruff`, `mypy ida` | `tests/test_nucleo_v2.py`: 38 pasan y 1 se salta. `ruff` y `mypy` sin errores. Suite completa: 2673 pasan, 20 se saltan, 1 xfail, ningún fallo |
| 3. Ninguna tarea del hito 1 cae más de 5 puntos | Cumplido (la peor, −2,5) |
| 4. 0 latidos cortados | Cumplido en todos los lotes |
