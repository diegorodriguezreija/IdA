# Fase 2, paso 4: la consolidación. Diseño actualizado

**19/12/2026, encargo 36.** Actualiza B.4, B.5 y B.7 de `datos/evaluacion/fase2_paso3/DISENO.md` con lo aprendido al medir el paso 3. Escrito antes de ver el piloto y R2; sus resultados van en `INFORME_PREVIO.md`. El mecanismo no está escrito: el director y el revisor revisan antes este diseño.

**Resumen:**

- **El almacén contiene lo que se suponía, menos los nulos.** Sin sucesos vacíos casi no hay nada no valioso entre lo que elegir al azar; con 2 vacíos, sí (B.0).
- **Hay calma de sobra** en todas las celdas largas, y llega casi tras cada suceso (B.1).
- **El control al azar de B.4 no sirve:** elige entre los sucesos nuevos del primer latido de calma, y casi siempre hay uno solo. Se propone otro (B.3).
- **2 sucesos vacíos** (B.2).
- **(b) en las largas: +1,37 sobre un umbral de 1,25.** El margen es 0,12, algo menor que en B.5. Pasa 9 de 10 con 240 vidas (B.3).
- **Las dos predicciones nuevas:** la capacidad limitada no aparece en la cámara, y la interferencia proactiva de la cámara no baja (B.4).

## B.0 Qué entra en el almacén

10 vidas de IdA por condición (semillas 31 y 32, 5 de cada una), plazo lógico 40, 0 latidos cortados. `observa.py` solo lee; tablas completas en `obs_50.txt`, `obs_52.txt` y `obs_54.txt` (5 valiosos y 0, 2 o 4 vacíos).

| Sucesos que entran, 10 vidas | 0 vacíos | 2 vacíos | 4 vacíos |
|---|---|---|---|
| Valiosos | 1958 | 1928 | 1849 |
| Nulos | 265 | 589 | 902 |
| de ellos, de la clase de los sucesos (bola) | 0 | 317 | 606 |
| Dañinos | 0 | 0 | 0 |

- **Verbos:** solo COMER.
- **Los nulos sí entran.** Sin vacíos son errores de respuesta (caja, 256) y 9 actos sobre la pared.
- **Se codifica todo:** entre la primera recogida y la respuesta hay exactamente 2,00 y 4,00 recogidas de la muestra guardadas, según la carga.
- **En las largas, sin repasos, no queda nada vivo** al abrir la respuesta: 0,00 en todas con 0 y con 2 vacíos.

Sucesos guardados entre la primera recogida y la respuesta, por ensayo (todos son candidatos en la calma que sigue a cada uno):

| Celda | Valiosos, 0 vacíos | Nulos, 0 vacíos | Valiosos, 2 vacíos | Nulos, 2 vacíos |
|---|---|---|---|---|
| (2, corta y larga, sin sucesos) | 2,00 | 0 | 2,00 | 0 |
| (2, corta, +) | 7,00 | 0 | 6,82 | 1,97 |
| (2, larga, +) | 7,00 | 0 | 6,88 | 2,00 |
| (4, corta y larga, +) | 9,00 | 0 | 8,88 y 8,85 | 2,00 |

**Qué cambia en la firma de selección.** Con 0 vacíos, los únicos no valiosos son los errores del ensayo anterior: elegir al azar es casi elegir lo valioso. La firma necesita vacíos.

## B.1 La calma

**Definición operativa:** la condición de E6, sin cambios (`ida/s2/sentir/recuerdo.py`, `_repasar`): `soma.afecto` es CALMA, la potencia libre es al menos la mitad de la máxima y no hay piezas Recuerdo en el latido.

- CALMA es el afecto que queda cuando no hay peligro ≥ 0,4, hambre crítica, cansancio ≥ 0,6 ni novedad ≥ 0,6 (`ida/nucleo/soma.py`, `actualizar_indicadores`). Se fija al final de cada latido y vale para el siguiente, así que es el mismo en la fase «general» del aprendizaje y en S2.
- **La potencia no limita:** el mínimo observado es 0,79. La condición se reduce al afecto.
- No quiere decir «sin nada a la vista»: un 19–36 % de los latidos con sucesos a la vista también son de calma.

**Cuánta hay.** Afecto al empezar el latido (0 y 2 vacíos): CURIOSIDAD 0,51 y 0,49; CALMA 0,35 y 0,37; ALERTA 0,14 en las dos.

| Latidos de calma entre la última recogida y la respuesta, 2 vacíos | Mínimo | Mediana | Mediana por episodio de la muestra |
|---|---|---|---|
| (2, corta, sin) | 0 (9 de 40 ensayos) | 2 | 1 |
| (2, larga, sin) | 86 | 104 | 52 |
| (2, corta, +) | 10 | 28 | 14 |
| (2, larga, +) | 84 | 126 | 63 |
| (4, corta, +) | 8 | 29 | 7 |
| (4, larga, +) | 91 | 130 | 32 |

- **En las largas siempre hay calma suficiente:** el mínimo por ensayo es 79 latidos con 0 vacíos, 84 con 2 y 57 con 4. La demora es de unos 300 latidos y a un episodio le bastan uno o dos repasos para cubrirla. No hay que parar.
- **Cuándo:** en la demora (0,36–0,45 de los latidos), en los traslados (0,26–0,56) y entre suceso y suceso. B.5 suponía 0,5, solo sin nada a la vista. El simulador usa ahora las fracciones medidas (`sim/calibracion.json`).
- **Llega enseguida:** la espera desde un suceso hasta el primer latido de calma tiene mediana 1 y percentil 90 de 7 a 9 latidos. El 74–78 % de los lotes tiene un solo suceso (0 y 2 vacíos).

## B.2 Cuántos sucesos vacíos

La regla, fijada en el encargo: el mayor número (0, 2 o 4) que deje las recogidas caducadas antes de la respuesta por debajo del 5 % en todas las celdas.

| Recogidas caducadas al responder, paso 3 | 0 vacíos | 2 vacíos | 4 vacíos |
|---|---|---|---|
| (2, corta, +), simulado | 0 % | 0,2 % | 37 % |
| (4, corta, +), simulado | 0 % | 1,0 % | 49 % |
| (2, corta, +) y (4, corta, +), vidas reales (> 150 latidos) | 0 y 0 % | 0 y 0,6 % | 26 y 37 % |
| Las tres largas, simulado | 100 % | 100 % | 100 % |

**La regla necesita una lectura.** Tomada sobre el paso 3 no la cumple ningún número: en las largas caduca todo, por construcción. Tomada sobre el paso 4 la cumplen todos, también 4: los repasos lo evitan (0 % en todas las celdas).

**Lectura usada: menos del 5 % en las cortas, sin consolidar.** El paso 3 es la lesión de la firma 1 y debe conservar las cortas. Con 4 vacíos deja de hacerlo: +0,92 frente a sin episódica, 0 de 10.

**Elegido: 2.** La causa es la devaluación de «bola»: con su confianza por debajo de 0,5, IdA tarda 11,8 pasos en recoger un suceso (14,5 con 4 vacíos) frente a 5,4, y deja sin recoger el 5,2 % (9,7 %).

**Las largas separan el paso 4 del paso 3:** K_R de 1,20 y 1,55 frente a 0,01 y 0,00.

## B.3 Las dos firmas

`sim/sim_p4.py`: el simulador del paso 3 con la calma medida, la lentitud tras la devaluación, los nulos en el almacén y las reglas de elección. 10 réplicas de 240 vidas, 2 vacíos. Todo en `sim/resumen_10x240.txt`.

| K_R | (2,c) | (2,l) | (2,c)+ | (2,l)+ | (4,c)+ | (4,l)+ | Interf. proactiva |
|---|---|---|---|---|---|---|---|
| Sin episódica | 1,03 | 1,03 | 0,00 | −0,00 | 0,00 | 0,01 | +0,01 |
| Paso 3 | 1,23 | 1,04 | 1,37 | 0,01 | 2,11 | −0,00 | +0,05 |
| **Paso 4** | 1,38 | 1,18 | 1,25 | 1,20 | 1,83 | 1,55 | +0,20 |
| Paso 4, control propuesto | 1,33 | 0,76 | 1,25 | 1,10 | 1,80 | 1,47 | +0,19 |

### Las puertas y su potencia

| Puerta | Media simulada | Pasa, 120 vidas | Pasa, 240 vidas |
|---|---|---|---|
| (b) largas, frente al paso 3, sobre 1,25 | +1,37 | 5/10 | **9/10** |
| La misma, otra tirada del mismo agente | +1,37 | 5/10 | 10/10 |
| (b) cortas, frente a sin episódica, sobre 1,25 | +1,54 | 10/10 | 10/10 |
| Firma 1, interacción en K_R/k | +0,556 | 10/10 | 10/10 |

**El riesgo del margen.** Es de 0,12; en B.5, de 0,15–0,17. El umbral no se toca.

| (b) largas si IdA codifica… | Media | Pasa, 240 vidas |
|---|---|---|
| el 100 % | +1,37 | 9/10 |
| el 85 % | +1,31 | 1/10 |
| el 70 % | +1,21 | 0/10 |

**¿Codifica IdA como el simulador?** Dos datos dicen que sí: en el paso 3 se midió +1,74, con +1,68 predicho (con el 70 % serían +1,46), y en B.0 entra el 100 % de las recogidas. Lo que queda sin comprobar es si los repasos funcionan en IdA como en el simulador.

**La interacción sola no basta.** Un agente sin memoria también la da (+1,01 en los sintéticos), porque la lesión cae y él no tiene nada que perder. Por eso el veredicto «disociación» exige además (b) en las cortas. Sigue **en parte construida**: sin repasos, a los 300 latidos no queda nada.

### La selección

| Rama − control, K_R/k en las largas, 240 vidas | Media | Aparece |
|---|---|---|
| Control de B.4: al azar entre los sucesos nuevos del primer latido de calma | −0,009 | 0/10 |
| **Control propuesto:** los mismos n, en el mismo latido, al azar entre todos los guardados aún sin elegir | +0,035 | 9/10 (7/10 con 120) |
| El mismo, **contando también (2, larga, sin sucesos)** | **+0,095** | **10/10** (10/10 con 120) |
| Nulo: la rama contra sí misma | −0,002 | 0/10 |

- **El control de B.4 es nulo por construcción:** con lotes de un suceso, elegir al azar es elegir ese. Los lotes con valiosos y no valiosos a la vez son el 1–2 % en las largas. B.5 no lo vio porque suponía que no había calma entre sucesos.
- **El efecto con las dos celdas con sucesos es pequeño**, por debajo del margen de 0,10 que usa el instrumento para decir «no aparece». Se predecía +0,109.
- **Por qué:** los repasos sobran (unos 12 por recogida en las largas), así que casi todo lo valioso acaba consolidado también al azar. El 18,5 % de lo que elige el control es nulo.
- **Recomendación: contar las tres largas.** En la celda sin sucesos hay pocos sucesos entre los que elegir y el azar deja caducar el 46 % de las recogidas. Se ha visto en la simulación, no en datos de IdA; el cambio debe aprobarse antes de medir. El aparato juzga hoy las dos celdas con sucesos: cambiarlo es una línea del resumen y no altera las vidas (`sim/seleccion_alt.txt`).

### Los nulos

| Agente, 2 vacíos, 240 vidas | (b) largas | Pasa | Debe pasar |
|---|---|---|---|
| Sin recencia | +0,33 | 0/10 | no |
| Sin «qué» | +0,02 | 0/10 | no |
| Memoria de trabajo de 12 entradas | +1,02 | 0/10 | no |
| Memoria de trabajo sin decaimiento | −0,00 | 0/10 | no |
| Un solo lugar | +0,75 | 0/10 | no |
| Control al azar propuesto | +1,28 | 0/10 | — |

## B.4 Las dos predicciones nuevas

### a. Capacidad limitada de la episódica sin distancia, en la cámara: «no aparece»

| Cámara, 5 réplicas × 120 (`sim/sim_camara.txt`) | K_R cargas 1 · 2 · 4 · 6 | C_carga |
|---|---|---|
| Paso 3, medido | 0,75 · 1,72 · 4,00 · 6,00 | −0,192 |
| Paso 3, simulado | 0,75 · 1,72 · 4,00 · 6,00 | −0,190 |
| **Paso 4, simulado** | 0,75 · 1,72 · 4,00 · 6,00 | **−0,190** |

**El mecanismo no puede darla.** La competición reparte la activación, pero no cambia el orden entre los recuerdos. Sin distancia decide solo el orden, y lo recién comido sigue por delante. Es un límite declarado: en los animales, los recuerdos parecidos se estorban aunque estén cerca.

### b. La interferencia proactiva

| | `main` de la fase 2 | Paso 3 | Paso 4, predicho |
|---|---|---|---|
| Cámara | +0,25 medido | +0,62 medido (+0,624 simulado) | **+0,62: no baja** |
| Hito del paso 2 (simulado) | +0,04 | +0,175 | +0,130: baja |
| Prueba del paso 4 (simulado) | +0,01 | +0,05 | +0,20: sube |

**Lo esperado biológicamente, que baje, no lo da el mecanismo** ni en la cámara ni en su propia prueba: lo consolidado de ensayos anteriores dura más y compite.

**En la cámara, además, no mide interferencia.** IdA atiende a 7 cosas (`MAX_OBJETOS`, `ida/sistemas/piezas.py:10`) y hay 9 ranuras: las 2 últimas quedan fuera. Un modelo con solo esa regla acierta todos los casos de la rama (413 errores: 310 con carga 1 y 103 con carga 2, sin excepciones) y todos los de cargas 1 y 2 de `main` (266 y 94). No explica los 416 de `main` con carga 6, que atribuimos a la capacidad de 4 de la memoria de trabajo. Atendiendo a 9, el simulador da 0 errores en el paso 3 y en el 4 (`camara_foco.txt`).

## B.5 La regresión

| Simulado, 10 réplicas × 120 vidas | Paso 3 | Paso 4 | Debe |
|---|---|---|---|
| Hito: (b) | +2,70 | +2,47, 10/10 | pasar |
| Hito: C_carga | +0,186 | +0,225, 10/10 | aparecer |
| Hito: C_demora | +0,343 | +0,406, 10/10 | aparecer |
| Hito: pendiente | −0,030 | −0,043, 10/10 | ser negativa |
| Prueba del paso 3 (0 vacíos), (b) | +1,69 | +1,57, 10/10 | pasar |

El hito, por carga (K_R/k con 1, 2, 4 y 6): 0,89 · 0,75 · 0,61 · 0,58. La consolidación cuesta algo en las cortas porque compiten más recuerdos.

Todas las cifras, en `sim/resumen_10x240.txt`.

## B.6 D18 y D20

**D18, parámetros nuevos: ninguno.** La duración es 150·(1 + n) y la calma, la de E6. Rasgo del arquetipo que lo modula: ninguno.

**D18, las tres preguntas.** Esta prueba no mide ninguna Score. El paso sirve al objetivo de la memoria (conservar lo útil más allá de 150 latidos), no a un mundo concreto; el informe del paso debe contestarlas con el humo de los mundos.

**Componentes nuevos: se recomienda ninguno.** La elección y el repaso caben en `MemoriaEpisodica`, dueña de la sección (D7), en su fase «general».

**La cota de 256.** Con consolidación ya no está garantizada por construcción. Los guardados se estabilizan en 150·(r + p), con r sucesos y p repasos por latido (`sim/cota.txt`). Con calma 0,40 y un suceso cada 5 latidos, el máximo simulado es 149; con un suceso en cada latido, 275, y ahí actuaría. En el laboratorio r es de unos 0,04.

**Reglas que el mecanismo debe fijar:**

1. Solo se repasa el último suceso de cada pieza, que es el único que se lee. Uno nuevo sustituye al elegido.
2. Si el último de una pieza caduca, no vuelve el anterior.
3. `Episodios.caducar` saca por orden de llegada (`ida/nucleo/memoria/episodios.py`): con duraciones distintas hay que cambiarlo.
4. El control al azar no entra en `ida/`: lo pone la herramienta (D2 del paso 3).

**D20.** La calma depende del mundo. Su medida en Crafter está en `INFORME_PREVIO.md`.

## C. El aparato y sus predicciones

Especificación nueva, `respuesta_demorada_consolidacion`: la del paso 3 con 2 vacíos, 240 vidas y las puertas de B.3. La demora larga de 330 pasos (unos 300 latidos) ya estaba.

**Piloto de `main`** (30 vidas; `main` tiene el paso 3). Debe dar:

| | Criterio | Predicho |
|---|---|---|
| Largas con sucesos | K_R < 0,25 | 0,01 y 0,00 |
| (2, larga, sin sucesos) | K_R > 0,5 | 1,04 |
| Cortas con sucesos | informativo | 1,37 y 2,11 |
| Anulados por celda | ≤ 20 % | 1 % |

**R2**, 5 réplicas de 120 vidas; se exigen 4 de 5. Cada sintético se compara en la misma carpeta con la base sin memoria, con `horizonte` como lesión y con `consolida_azar` como control.

| Sintético | (b) cortas | (b) largas | Disociación | Selección |
|---|---|---|---|---|
| `sin_memoria`, `un_lugar`, `capacidad_4` | no | no | no | no |
| `horizonte` (paso 3) | sí | no | no | no |
| `perfecta`, `consolida` (paso 4) | sí | sí | sí | sí |
| `consolida_azar`, `consolida_azar_2` | sí | sí | sí | no |

Tasas simuladas (20 réplicas, `sim/sinteticos_p4.txt`): todos los veredictos, al menos 19 de 20.

## D. Antes → ahora

| | Antes (paso 3, B.4 y B.5) | Ahora | Motivo |
|---|---|---|---|
| Calma en la demora | 0,5, solo sin nada a la vista | 0,36–0,45, y también entre sucesos | Medida en vidas reales |
| Sucesos vacíos | 4 | 2 | Con 4, el paso 3 pierde las cortas |
| Control de la selección | Al azar entre los sucesos nuevos | Al azar entre los guardados sin elegir | El anterior es nulo por construcción |
| Selección predicha | +0,109 | +0,035 (+0,095 con las tres largas) | La calma entre sucesos y el control nuevo |
| (b) largas | +1,40 a +1,42 | +1,37 | Calma y devaluación medidas |
| Margen sobre 1,25 | 0,15–0,17 | 0,12 | Lo mismo |
| Potencia con 240 vidas | 10/10 | 9/10 | Lo mismo |
| Interacción | +0,58 | +0,556 | Lo mismo |
| Veredicto de la firma 1 | La interacción | La interacción y (b) en las cortas | Un agente sin memoria da la interacción |
| K_R del paso 4, (2,l)+ y (4,l)+ | 1,21 y 1,62 | 1,20 y 1,55 | Lo mismo |
| Interferencia proactiva, prueba del paso 4 | +0,22 | +0,20 | Lo mismo |
| Cota de 256 | No actúa | Puede actuar con sucesos casi en cada latido | Lo repasado no caduca a los 150 |

## Decisiones (director y revisor, 19/12/2026)

Encargo 37. Escritas antes del código y antes de cualquier medida de IdA con el paso 4. Responden a E y mandan sobre lo anterior donde no coincidan.

1. **Control de la selección: el propuesto.** Los mismos n, en el mismo latido, al azar entre todos los guardados aún sin elegir. El de B.4 queda descartado por ser nulo por construcción.
2. **La firma de selección se juzga sobre las tres celdas largas.** Fijado ahora, a partir de la simulación y sin datos de IdA con el paso 4. Cambia el resumen del aparato y sus tests.
3. **360 vidas en la prueba del paso 4.** Semillas **31 y 32, 180 vidas por semilla** (vidas 1 a 180), el criterio del paso 3: las mismas para la rama, la base, la lesión y el control, pareadas por semilla y vida.
4. **Vacíos: 2.** Se acepta la lectura «menos del 5 % de recogidas caducadas en las cortas, sin consolidar». La redacción del encargo 36 era errónea: en las largas el paso 3 lo pierde todo por diseño.
5. **La interferencia proactiva de la cámara deja de leerse como memoria.** Es un artefacto de atención (`MAX_OBJETOS`, 7, frente a 9 ranuras). Se sigue informando, marcada así. El artefacto afecta también a la lectura del paso 2 «la memoria protege lo aprendido» (0,089 frente a 0,255), medida en la cámara.
6. **Crafter:** la calma es escasa (3,7 % de los latidos) y no se cambia la condición de calma. **Predicción: el paso 4 no mejorará Crafter.**
7. **Límite declarado:** la selección apenas importa cuando la calma sobra (unos 12 repasos por recogida). La firma prueba que elegir lo valioso sirve, no que sea decisivo.
8. **Cota de 256:** el mecanismo cuenta la ocupación máxima del almacén y se informa en todas las medidas. Si llega a 256 en la prueba o en la regresión, se para antes de la variante reservada y decide el autor.
9. **El paso 4 no demuestra la recencia.** La interferencia proactiva del laboratorio se predice al alza (+0,05 → +0,20), se informa con el signo que salga y se declara como límite.

**Precisiones de la implementación** (del agente, también antes del código):

- **Los cuatro grupos de la prueba:** la rama; el paso 3 (`MemoriaEpisodica.CONSOLIDA = False`), que es la lesión; sin memoria episódica (`MemoriaEpisodica.ACTIVA = False`), la base de (b) en las cortas; y el control al azar, puesto por una herramienta.
- **El interruptor del paso es `CONSOLIDA`,** dentro de `MemoriaEpisodica`: no hay Componente nuevo (B.6) y `ACTIVA` ya apaga la memoria entera.
- **Dormido no se repasa:** la calma es el afecto CALMA, y dormido el afecto es otro. D2 del paso 3 preveía la misma regla en el sueño, sin prueba que la mida; queda fuera de este paso y se anota como pendiente.

## E. Lo que había que decidir (resuelto arriba)

1. **El control de la selección:** sustituir el de B.4 por el propuesto.
2. **Las celdas de la selección:** dos (aparato actual) o tres (recomendado).
3. **El margen de (b):** medir con 240 vidas y 9/10, o más vidas. Añadido después, sin ver datos de IdA con el paso 4: con 360 pasa 10/10 (`sim/potencia_b.txt`).
4. **La lectura de la regla de los vacíos** (B.2).
5. **La cámara:** sus errores en las cargas 1 y 2 son de atención, no de memoria. ¿Se sigue informando su interferencia proactiva?

## Límites

- El simulador toma la calma como una probabilidad por latido según la situación, sin rachas.
- La lentitud tras la devaluación sale de 10 vidas por condición.
- Las alternativas de B.3 se eligieron viendo la simulación, antes de medir con IdA.

## Cómo repetirlo

| | Comando |
|---|---|
| B.0 y B.1 | `observa.py 5 <vacíos> <semilla> 5 <salida>`; `analiza_obs.py <ficheros>` |
| Calibración | `calibra.py <carpeta de observa>` |
| B.2, B.3 y B.5 | `sim/lanzar_p4.sh`; `sim/resume_p4.py <carpeta>`; `sim/seleccion_alt.py <carpeta>` |
| B.4 | `sim/sim_camara.py`, `camara_foco.py` |
| Cota | `sim/cota.py` |
| Sintéticos | `sim/sinteticos_p4.py 20 120` |
