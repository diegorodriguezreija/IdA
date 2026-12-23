# Hito 2 del núcleo v2: explorar, temer y sobrevivir (encargos 70, 70-B y 70-C)

**Fecha:** 23/12/2026. **Rama:** `nucleo/v2-h2`. **Estado:** las tres piezas del 70 y los dos cambios del 70-C están hechos; **no se ha lanzado la medida formal**, que espera al aviso de Diego (antes cambia el arnés). El 70-C quita el umbral de Room-Monster del 70-B: la próxima vuelta sirve para tener la referencia.

Todas las cifras son de orientación: semilla 33 (desarrollo, no validación), plazo lógico 40 y 0 latidos cortados en todos los lotes. Las tareas de cuadrícula se midieron con `python -m herramientas.arnes probar hito1|hito2 --procesos 3` (4 linajes × 60 vidas, vidas 41–60). FourRooms, Room-15x15 y la pradera, con un guion fuera del repositorio (`tmp/e70/medir.py`, que llama a `medir_tarea` del arnés): las dos primeras con 4 × 60 y vidas 41–60, la pradera con `MundoPradera(manual=False)`, 4 × 50 y vidas 31–50. Cada columna mide una instantánea del código. Los lotes `base`, `p1` y `p2` se solaparon en parte en la máquina porque mi guion tomaba el turno en una carpeta equivocada; lo corregí. Con plazo lógico y 0 latidos cortados, las cifras no dependen de la carga.

## Encargo 70-C: aliviar cuenta como efecto, y miedo con experiencia

Dos cambios, un commit cada uno, con sus tests:
1. **Aliviar una necesidad es un efecto** (`41ff306c`, `ValorActos`). Un acto que no cambia la firma ya no suma cansancio si el impulso bajó, salvo los de desplazarse (`recorrer`, `ir`, `alejarse`).
2. **El miedo pesa la experiencia previa** (`54d90bf4`, `ValorPresente`). Por clase, el daño esperado por contacto `d` y las veces en contacto `n`, con la regla de Rescorla y Wagner con ganancia 1/n. Sustituye al mayor daño por clase y a los puntos (b) a (d) del 70-B. Morir cuenta la vitalidad que quedaba, sin el mínimo de 0,2 para agentes.

### La tabla de A1, repetida (semilla 33; vidas 41–60, en la pradera 31–50)

| | Antes (70-B) | Entregado | Como el diff de A1 | A1 | IdA actual |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pradera, linajes 1–12, pasos | 268,1 (linajes 1–4) | **690,9** [485,2; 896,7] | 616,0 [432,7; 799,3] | 616 | 455,6 [319,7; 591,6] (A1: 456) |
| Room-Monster, linajes 1–16 | — (A1: 55) | **62,8** [54,3; 71,3] | 62,8 | 63 | — |

- **Entregado:** los dos cambios tal como los describe el encargo.
- **Como el diff de A1:** lo mismo, pero el miedo también aprende mientras el cuerpo duerme.
- **IdA actual:** con herencia. Sin herencia (481 en A1) no lo he medido.

**La diferencia con A1 está localizada.** El encargo dice «en cada paso despierto», y el diff de A1 aprende también dormido: el `Repertorio` existe durante el sueño, y un lobo cercano cuenta como contacto. Sin ese filtro, mi código da exactamente las cifras de A1: 616,0 y 62,8. Con el filtro, la pradera sube a 690,9 y Room-Monster no cambia. He entregado la versión del encargo.

En los linajes 1–4 de la versión entregada, la pradera da 732,9 [219,8; 1245,9] (linajes 949,6 · 253,9 · 840,9 · 887,1). Antes daba 268,1, y la IdA actual 363,6. Muertes en esas 80 vidas: sed 35, lobo 22, agotamiento 9, hambre 3.

Las tareas de los hitos 1 y 2 (4 linajes, `probar hito1|hito2` y el guion para FourRooms y Room-15x15) dan lo mismo que con la regla del 70-B:

| KeyRoom | DoorKey | UnlockPickup | LavaGap | Room-Monster | FourRooms | Room-15x15 |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 96,2 | 100,0 | 83,8 | 100,0 | 65,0 | 83,8 | 80,0 |

### Los linajes que no pasan de 320 pasos: ¿nunca aprenden a beber?

Medido con un guion de diagnóstico (`tmp/e70/diag2.py`) que reproduce exactamente la media de cada linaje. Cuenta las vidas 31–50.

| Versión, linaje | Pasos | Vidas en que bebe | Muertes | Miedo al final |
| --- | ---: | ---: | --- | --- |
| A1, linaje 2 | 269,1 | 0 de 20 | sed 18, lobo 2 | lobo 0,027 · rio 0,042 |
| A1, linaje 12 | 257,4 | 4 de 20 | sed 16, lobo 4 | lobo 0,019 · rio 0,016 |
| A1, linaje 10 | 292,9 | 10 de 20 | hambre 8, sed 7, lobo 5 | lobo 0,027 |
| A1, linaje 11 | 308,6 | 15 de 20 | agotamiento 6, lobo 6, hambre 4, sed 4 | lobo 0,030 |
| Entregado, linaje 2 | 253,9 | 2 de 20 | sed 17, lobo 3 | lobo 0,053 · rio 0,07 |
| Entregado, linaje 11 | 297,9 | 12 de 20 | agotamiento 10, sed 6, lobo 4 | lobo 0,029 |

- **Dos de los cuatro linajes de A1 casi nunca beben** (el 2 y el 12), y en los dos queda algo de miedo al río.
  - **Linaje 2:** el miedo al río nace en la vida 1, de un solo contacto, y en 50 vidas solo suma 6 contactos con el río. Apenas se extingue, porque si no se acerca no hay contactos inofensivos que lo bajen.
  - **Linaje 12:** el miedo al río es pequeño (0,016, tras 85 contactos) y aun así bebe en 4 vidas de 20. Ahí el miedo no basta para explicarlo; no he aislado la causa.
- **Cómo nace ese miedo (linaje 2, vida 1, versión entregada).** Muere por el lobo junto al río con 33 de vitalidad. El lobo ya tenía 24 contactos casi inofensivos, y el río era nuevo, así que el error va casi entero al río: queda con 0,28 tras un solo contacto. Es la regla funcionando como se describe (el error va a lo nuevo). La cifra encaja con la cuenta a mano: error ≈ 0,33 − 0,035, repartido con a(río) = 1 y a(lobo) = 1/24, da unos 0,29 al río.
- **Los otros dos (10 y 11) sí beben.** Mueren de hambre, de agotamiento o por el lobo: no es un problema de beber, sino de atender a la vez a las cuatro necesidades.
- **También en los linajes buenos hay vidas que no beben nunca** y mueren de sed hacia el paso 290 (5 de 20 en el linaje 1). La pradera va por vidas: unas aprenden la rutina y otras no.

### Variantes

| Quién | Variante | Resultado |
| --- | --- | --- |
| Yo | Miedo también dormido (como el diff de A1) | Pradera 616,0 frente a 690,9; Room-Monster igual (62,8) |
| A1 | Unas nueve variantes de los dos cambios en la pradera | Las cifras están en el encargo 70-C: solo aliviar da 271 pasos y solo el miedo, 365 (linajes 5–12). Hacen falta los dos |
| A1 | Persistencia de los actos | Descartada: baja UnlockPickup |
| A1 | Valor común de la situación (`VC` en el diff) | Descartada: baja UnlockPickup |
| A1 | Otro objetivo de aprendizaje (Expected SARSA, `OBJ` en el diff) | Descartada |

Las cifras de A1 son las del encargo; no las he medido yo.

### Límite conocido (declarado en D23)

Algo inofensivo muchas veces que se vuelve peligroso casi no se aprende a temer. Con 500 contactos inofensivos y un daño de 0,3, el miedo queda en 0,0006, y un test lo fija. En los animales la sorpresa devuelve la capacidad de aprender (Pearce y Hall, 1980); queda para después del hito 2.

## Historia: medidas del encargo 70 y del 70-B

Las secciones que siguen son las del informe anterior. Describen el código antes del 70-C, y se dejan como registro.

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

## Pradera con los dos núcleos (regla del 70-B, vidas 31–50)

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

- **Componentes:** 0 nuevos (85 antes y después en el mapa, también tras el 70-C). `ValorPresente` pasa a aprender y es dueño de la nueva sección de Memoria «peligro». **Piezas propias de mundo:** 0 cambios. No he tocado `ida/mundos/`.
- **Parámetros nuevos, todos con su valor del encargo:**
  - en `Repertorio`: `DANO_EVITAR` 0,5, `ALCANCE_CUERPO` 1, `PASO_AGENTE` 1, `CERCA_AGENTE` = 1 + 1 y `APRIETA` 0,5;
  - en `ValorPresente`: `DANO_MINIMO_AGENTE` 0,2, que el 70-C quita (la regla de Rescorla y Wagner con ganancia 1/n no tiene constantes);
  - en `ValorActos` (70-C): `ACTOS_DE_DESPLAZARSE`, la lista de los actos que aliviar no salva del cansancio (`recorrer`, `ir`, `alejarse`), sin umbral nuevo;
  - en la sección «peligro» (70-C): una clave más del legado, `peligro_n`, con las veces en contacto;
  - la ablación `"peligro"` en `ABLACIONES_V2`.
- **Pureza:** ninguna regla nombra cosas de un mundo; lo comprueba `test_ninguna_regla_del_hito_2_nombra_cosas_de_un_mundo`. Todo llega por la Onda, la Memoria o el cuerpo.
- **Rasgo del arquetipo:** el neuroticismo modula el peso del peligro en el valor (2 · neuroticismo).
- **Base tocada, con el permiso de D23:**
  - `ida/nucleo/mundo.py`: la ablación;
  - `ida/core/memoria/valor_actos.py`: el sueño y, en el 70-C, el alivio;
  - `ida/s1/reaccionar/valor_presente.py`: el peligro y, en el 70-C, su regla de aprendizaje;
  - `ida/cuerpos/cuadricula/core/sentir/repertorio.py`: las tres piezas.
  Con el núcleo `"actual"` no se monta ninguna de estas piezas, y la equivalencia da OK.

## Puerta (tras el 70-C)

| Punto | Estado |
| --- | --- |
| 1. `EQUIVALENCIA: OK` con `"actual"` | Cumplido: minimo, archivos, crafter, ajedrez y snake (Windows, 23/12/2026, con el turno de máquina) |
| 2. Suite completa, `ruff`, `mypy ida` | Suite completa: 2676 pasan, 20 se saltan, 1 xfail, ningún fallo (515 s). `tests/test_nucleo_v2.py`: 41 pasan y 1 se salta. `ruff` y `mypy` sin errores (221 ficheros) |
| 3. Ninguna tarea del hito 1 cae más de 5 puntos | Cumplido: igual que con el 70-B (la peor frente a la base, −2,5 en DoorKey con las piezas 1 y 2; hoy DoorKey da 100,0) |
| 4. 0 latidos cortados | Cumplido en todos los lotes |
