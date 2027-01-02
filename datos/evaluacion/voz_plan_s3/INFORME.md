# Encargo 106: que un plan de S3 pueda hablar (D29)

2/1/2027. Rama `nucleo/voz-plan-106`, desde `main` (`eb7e66ea`). Medido en `8c293ee6`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

- **«sin regla»:** la Proactiva del 103, con la regla neutralizada desde el medidor.
- **«con regla»:** la misma, con la regla.
- **«sin Proactiva»:** `probar_hipotesis` sin `proactiva_s3`.

## Resultado

**Pasan las seis puertas.** No se ha ajustado nada. 0 latidos cortados en los nueve lotes.

| Puerta | Resultado [IC 95 %] | Se pedía | Pasa |
| --- | --- | --- | --- |
| A. Apagado | `EQUIVALENCIA: OK`. Idéntico a `main` en 30 casos (semilla 31). pytest: 3114 en verde, 0 fallos, 22 saltados, 1 fallo esperado | Idéntico y en verde | Sí |
| B. Dos cajas, semilla 7151 | 69 → **80 de 80** exámenes: 86,2 → 100 %, **+13,8 puntos [6,2; 22,5]** | ≥ 90 % y no menos que sin ella | Sí |
| C. Pradera, semilla 7152, vidas 6-10 | 1643,9 → 1617,0 pasos: **−26,9 [−158,8; +115,6]** | ≥ −100 | Sí |
| D. Crafter, semillas 7153 y 7154 | Score 23,80 → 24,17: **+0,36 [−0,91; +1,60]** | ≥ −1 | Sí, pero no mide la regla |
| E. Room-Monster, semilla 7155 | 81,9 → 85,7 % de éxito: **+3,9 puntos [2,3; 5,4]** | ≥ −5 | Sí |
| F. Urgencias | 0 cambios en 118 776 latidos en que gana una urgencia | 0 | Sí |

C, D y E miran la estimación, como fija el encargo. Todas las predicciones se cumplen.

**Qué demuestran y qué no:**

- **La regla mejora las dos cajas y Room-Monster.** Los dos intervalos excluyen el 0.
- **En la pradera no está demostrado que no cueste.** El intervalo llega a −158,8, por debajo de los −100 que se admitían.
- **En Crafter la regla no habló en ninguna de las 576 vidas.** La puerta D compara la Proactiva entera con su ausencia: es otra réplica de la puerta C del 103, no una medida de la regla.

## Cuándo habla

«Habla»: latidos en que S3 decide y sin la regla habría callado.

| | Veces | Por vida | Vidas en que habla | Linajes en que habla |
| --- | ---: | ---: | ---: | ---: |
| Dos cajas | 634 | 0,66 | 330 de 960 | 40 de 40 |
| Room-Monster | 647 | 0,67 | 362 de 960 | 24 de 24 |
| Pradera | 59 | 0,25 | 25 de 240 | 15 de 24 |
| Crafter | 0 | 0 | 0 de 576 | 0 de 48 |

En la pradera, los 9 linajes en que no habla son idénticos en los dos grupos. En los otros 15, una sola intervención cambia el resto del linaje, y de ahí sale la anchura del intervalo: por linaje, la diferencia va de −789 a +915 pasos.

## Dos cajas

| | Aciertan / abren / exámenes | Con hambre | Con sed |
| --- | --- | --- | --- |
| sin regla | 69 / 71 / 80 | 33 de 40 | 36 de 40 |
| con regla | 80 / 80 / 80 | 40 de 40 | 40 de 40 |
| sin regla, efectos intercambiados | 1 / 70 / 80 | 0 de 40 | 1 de 40 |
| con regla, efectos intercambiados | 0 / 80 / 80 | 0 de 40 | 0 de 40 |

Sin la regla, casi todos los fallos son exámenes en que no abre ninguna caja (9 de 11). Con ella las abre todas. Al intercambiar los efectos elige siempre la otra caja: la elección sale de lo aprendido. Suben 9 linajes y no baja ninguno.

## Pradera: lobos y mordiscos

120 vidas por grupo (las 6-10). No es puerta.

| | sin regla | con regla | Diferencia por vida [IC 95 %] |
| --- | ---: | ---: | --- |
| Muertes por lobo | 41 | 41 | 0,00 [−0,09; +0,08] |
| Mordiscos | 189 | 175 | −0,12 [−0,43; +0,17] |
| Muertes por sed / hambre / agotamiento | 21 / 11 / 0 | 21 / 12 / 1 | |
| Llegan vivas al final | 47 | 45 | |

## Crafter

| Score, sin Proactiva → con ella y la regla | | Diferencia [IC 95 %] |
| --- | --- | --- |
| Las 12 vidas, dos semillas (la puerta) | 23,80 → 24,17 | +0,36 [−0,91; +1,60] |
| Semilla 7153 | 23,66 → 24,41 | +0,75 [−0,87; +2,43] |
| Semilla 7154 | 23,76 → 23,67 | −0,09 [−1,68; +1,36] |
| Vidas 1-6 | 22,87 → 23,71 | +0,84 [−0,65; +2,08] |
| Vidas 7-12 | 24,55 → 24,56 | 0,00 [−2,15; +2,28] |

La bajada que dio la semilla 7141 en el 103 (−1,39 en las vidas 7-12) no aparece con estas dos. Tampoco hay mejora demostrada: todos los intervalos incluyen el 0.

## Room-Monster

Mejoran 18 linajes y empeoran 2. Éxito en las vidas 1-20, 80,2 → 84,6 %; en las 21-40, 83,5 → 86,9 %.

## Urgencias (puerta F)

En cada latido de las vidas sin la regla se repite la decisión de `Hipotesis` con ella. Suma de los grupos sin la regla de B, C y E y de los cuatro lotes con la semilla 31:

| Quién gana hoy | Latidos | Cambian con la regla | Cambiarían sin la marca en S1 |
| --- | ---: | ---: | ---: |
| S1 hacia lo que cree que sacia | 64 541 | 0 | **6869** |
| S2 o S3 con déficit de 0,35 o más | 28 881 | 0 | 0 |
| Seguridad, reflejo o Core | 24 803 | 0 | 0 |
| Sueño | 551 | 0 | 0 |
| No urgente: una prueba marcada | 4402 | 1079 | 1081 |
| No urgente: otra | 16 146 | 2859 | 2859 |

- **La última columna es la razón de la marca en S1.** El encargo cita la condición de `_corta`. Sola no basta: cuando S1 se mueve, la clase de su propuesta es la del suelo, y «no sé si alimenta» sale cierto también cuando va hacia comida conocida. Con esa lectura F no pasaría.
- **«Otra»** son latidos en que gana la exploración y otro candidato solo prueba. Lo he comprobado en las dos cajas con la semilla 31; en los demás mundos no lo he desglosado.

## Cuánto cuesta

| Con regla frente a sin regla, durante la medida | Latidos por segundo | Potencia por latido |
| --- | --- | --- |
| Dos cajas | 362,8 → 369,4 | 2,26 → 2,27 |
| Pradera | 135,9 → 139,0 | 8,81 → 8,74 |
| Room-Monster | 128,8 → 129,1 | 5,25 → 5,24 |

No se aprecia coste añadido. Sigue abierta la deuda del 103: planear no cuesta atención ni potencia.

## Lo que queda dicho del código

- **`_explorar_efectos` lleva la marca, pero hoy no tiene efecto.** Solo prueba con metas pendientes, y con ellas S3 calla igual que antes, como pide el encargo.
- **`Prevision` no cambia.** Ya planeaba en esos latidos; hay una prueba que lo comprueba.

## Límites

- Una semilla por puerta (dos en Crafter), ya gastadas: 7151 a 7155.
- B llega al techo del examen: no permite distinguir entre versiones mejores.
- F comprueba los latidos vividos sin la regla. En las vidas con ella las situaciones pueden ser otras.
- La regla está detrás de `proactiva_s3`, que sigue apagado por defecto. La herencia de «efectos» sigue provisional hasta el encargo 107.

## Sobriedad (D18) y generalidad (D20)

| | Antes | Después |
| --- | ---: | ---: |
| Componentes nuevos | 0 | 0 |
| Estrategias nuevas | 0 | 0 |
| Piezas propias de un mundo nuevas | 0 | 0 |
| Parámetros e interruptores nuevos | 0 | 0 |

- **Contrato:** un campo, `Propuesta.prueba`, apagado por defecto. Solo llega al origen de la acción con `proactiva_s3`.
- **Rasgo del arquetipo que la modula:** ninguno.
- **Generalidad:** nada nombra clases de un mundo. Hay mejora demostrada en dos mundos (dos cajas y Room-Monster), ninguna demostrada en la pradera y ningún dato en Crafter.
- **Las tres preguntas de D18:** no busca Score. Sirve a S3: que lo que ya sabe llegue a la conducta cuando los demás solo prueban.

## Cómo repetirlo

```
python datos/evaluacion/voz_plan_s3/medir_106.py --puerta C --salida CARPETA_TEMPORAL --procesos 2
python datos/evaluacion/voz_plan_s3/medir_106.py --puerta C --resumir datos/evaluacion/voz_plan_s3/C
```

Las demás: `B`, `D1`, `D2`, `E` y `F_monster` (en WSL), `F_pradera`, `F_crafter` y `F_cajas`. Para la puerta D, `--puerta D --resumir datos/evaluacion/voz_plan_s3/D`. Los resúmenes están en `resumen_*.json`.
