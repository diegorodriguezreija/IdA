# Cierre de la fase 2, primer tiempo: el panel de rendimiento. Informe

> Encargo 42, parte C. Medido el 20/12/2026, de 15:45 a 22:08, en la rama `datos/cierre-fase2`. Se compara la rama (`main` `61ee4699` tal cual) con la ablación (el mismo commit con `MemoriaTrabajo.ACTIVA`, `MemoriaEpisodica.ACTIVA` y `Alimentarse.GANANCIA_NETA` en `False`, en una copia sin commit). Diseño, predicciones y reglas: [`DISENO.md`](DISENO.md), subido antes de medir (commits `6af73ae0` y el de los guiones).
>
> Este informe da datos, no el diagnóstico de la alarma: ese lo escriben el director y el revisor.

## 1. El panel

| Celda | Predicción | Medido | Veredicto con la regla fijada |
|---|---|---|---|
| MiniGrid KeyCorridorS3R2 | No inferior, por identidad | 800 de 800 episodios idénticos; éxito 277/800 en las dos versiones | **No inferior por identidad** |
| MiniGrid KeyCorridorS3R3 | Ídem | 800 de 800 idénticos; 214/800 | **No inferior por identidad** |
| MiniGrid BlockedUnlockPickup | Ídem | 800 de 800 idénticos; 0/800 | **No inferior por identidad** |
| MiniGrid UnlockPickup | Ídem | 800 de 800 idénticos; 800/800 | **No inferior por identidad** |
| MiniGrid ObstructedMaze-1Dl | Ídem | 800 de 800 idénticos; 800/800 | **No inferior por identidad** |
| Ajedrez | No inferior, por identidad | 3 de 3 vidas idénticas latido a latido; también iguales a la referencia de la invariancia | **No inferior por identidad** |
| Snake (simulado) | Ídem | 3 de 3 vidas idénticas; iguales a la referencia | **No inferior por identidad** |
| MemoryS7 (informativa) | Plano | 400 de 400 episodios idénticos; 205/400 en las dos, 51,2 % [46,4; 56,1] (Wilson) | Sin veredicto (la HOJA no fija umbral ni potencia) |
| Crafter | Sin mejora; no inferior | Vida: razón Hodges–Lehmann 0,996, IC del log [−0,0133; 0,0078], p = 0,59. Score: Δ −0,16 pp [−0,37; 0,06], p = 0,15. Holm: 0,59 y 0,30 | **SIN MEJORA**, no inferior en las dos medidas |
| Pradera (informativa) | Poca mejora: más eficiencia y más vueltas a lo recordado, menos visitas en vano, vida no inferior, menos muertes por una necesidad ya satisfecha | Ver §3: solo la vuelta a lo recordado mejora con un IC que excluye el 0; las visitas en vano aumentan, con un IC que también excluye el 0 | Sin veredicto (informativa) |

0 latidos cortados en todas las ejecuciones (plazo lógico 40; ajedrez y Snake con el reloj congelado de `herramientas/invariancia.py`). Todas las ejecuciones terminaron con salida 0.

## 2. Puerta de cierre: ¿algún mundo ajeno mejora?

**No.** En los mundos ajenos (MiniGrid, ajedrez, Snake, MemoryS7 y Crafter), la rama es idéntica a la ablación episodio a episodio en todo menos Crafter. En Crafter da SIN MEJORA, sin diferencia significativa en ninguna de las dos medidas. Es lo predicho: según el punto 6 de la HOJA_MEDIO_PLAZO salta la alarma del punto c. El diagnóstico queda pendiente (director y revisor).

La pradera no es un mundo ajeno: está diseñada por nosotros y es informativa.

## 3. La pradera, en detalle

Semillas 6000–6009, 30 vidas cada una, semilla de vida = semilla × 1000 + k (6 000 000 a 6 009 029); 3 lobos, reposición 60, con manual, como mucho 3000 pasos. 300 pares. Rama − ablación, media pareada por vida e IC 95 % por bootstrap estratificado por semilla (10 000 réplicas, percentiles, semilla 42). 122 de 300 vidas cambian de trayectoria (huella); 76 cambian de duración.

| Medida | Rama | Ablación | Diferencia [IC 95 %] | Predicción | Signo frente a lo predicho |
|---|---|---|---|---|---|
| Eficiencia (bayas por 100 pasos despierta) | 1,208 | 1,257 | −0,049 [−0,138; 0,039] | Más | Contrario; el IC incluye el 0 |
| Vuelta a lo recordado (vueltas/llegadas, cociente de totales) | 0,280 (361/1289) | 0,207 (335/1615) | +0,073 [+0,035; +0,116] | Más | El predicho; el IC excluye el 0 |
| … media pareada de las 148 vidas que tienen llegadas en las dos | 0,189 | 0,155 | +0,033 [+0,004; +0,063] | Más | El predicho |
| Visitas en vano (por 100 pasos despierta) | 0,0259 | 0,0179 | +0,0079 [+0,0021; +0,0144] | Menos | **Contrario; el IC excluye el 0** (22 pares distintos) |
| Tiempo hasta la siguiente comida | sin datos | sin datos | no calculable | Sin predicción | Ver límites (§6) |
| Vida (pasos) | 532,8 | 547,4 | −14,6 [−54,1; +24,5] | No inferior, sin margen fijado | Signo negativo; sin margen no hay regla. Mediana 289 en las dos |
| Muerte por una necesidad ya satisfecha (proporción) | 0,307 (92) | 0,333 (100) | −0,027 [−0,057; +0,003] | Menos | El predicho; el IC incluye el 0 |
| … de sed habiendo bebido | 0,153 (46) | 0,157 (47) | −0,003 [−0,033; +0,027] | | |
| … de hambre habiendo comido | 0,153 (46) | 0,177 (53) | −0,023 [−0,057; +0,010] | | |

Causas de muerte (de 300): rama, sed 176, hambre 83, lobo 25, ninguna 16; ablación, sed 175, hambre 82, lobo 27, ninguna 16. Las 16 vidas sin causa llegan en las dos versiones a los 3000 pasos. Agotamiento: 0. Vidas que llegan a beber: 165 y 167; que llegan a comer: 150 y 158. Mordiscos recibidos: 70 y 78.

Llegadas a arbustos con bayas: rama, 361 vueltas a lo recordado, 236 descubrimientos y 692 a la vista (1289); ablación, 335, 269 y 1011 (1615). La rama sube en el cociente sobre todo porque tiene 319 llegadas a la vista menos; en vueltas a lo recordado gana 26.

No se corrige por el número de medidas (DISENO, §3.5).

### 3.1. Entre la última vez que bebió o comió y la muerte

De las muertes por una necesidad ya satisfecha (rama 92: 46 de sed y 46 de hambre; ablación 100: 47 y 53), desde el último trago o la última baya hasta la muerte:

| | Rama | Ablación |
|---|---|---|
| Pasos, media | 321,6 | 330,1 |
| Vidas en las que el recurso volvió a entrar en la vista | 28 de 92 (85 entradas) | 33 de 100 (88) |
| Latidos con el recurso a la vista, media por vida | 30,2 | 40,9 |
| Vidas que tuvieron el recurso a la vista con el nivel ya a 0 | 12 (758 latidos) | 15 (960 latidos) |
| Latidos dormida, media | 76,5 | 77,5 |
| Casillas distintas, media | 61,8 | 59,7 |
| Verbos (latidos) | ESPERAR 15 617, MOVER 8643, DORMIR 4318, COMER 888 (de 29 466) | ESPERAR 17 020, MOVER 9810, DORMIR 4965, COMER 1063 (de 32 858) |
| Estrategia ganadora, las más frecuentes | ninguna 19 829, explorar 5871, alimentarse por sed 1446, recordar comida por hambre 664, alimentarse por hambre 646, huir 535 | ninguna 21 866, explorar 6253, alimentarse por sed 2036, recordar comida 795, alimentarse por hambre 697, huir 651 |
| Latidos en que la memoria cambia algo / cambia una elección | 6613 (91 vidas) / 391 (55 vidas) | 0 / 0 |

El registro por latido de las 600 vidas está en `datos/pradera/<versión>/pradera_<semilla>.json.gz` (campo `registro`; columnas en `medir_panel.py`, función `pradera`).

## 4. Contadores de la memoria (solo en la rama)

De solo lectura (DISENO, §4). Cada lectura de `Valoracion` y cada elección se repiten sin las memorias, y también sin la episódica (sufijo `_ep`).

| | Crafter (7 semillas × 230 000 pasos) | Pradera (300 vidas) |
|---|---|---|
| Vidas / latidos | 5559 / 1 561 108 | 300 / 157 522 |
| Latidos en que cambia algo leído | 354 069 (22,7 %) | 31 437 (20,0 %) |
| … por la episódica | 241 631 | 22 738 |
| Latidos en que cambia una elección | 46 429 (3,0 %) | 2767 (1,8 %) |
| … y se ejecuta (esa estrategia gana) | 10 051 (0,64 %) | 2570 (1,6 %) |
| … elecciones que cambian por la episódica | 1734 | 289 |
| Vidas con alguna elección cambiada | 2947 de 5559 | 150 de 300 |
| Desglose de elecciones: ir a lo recordado / entre cosas a la vista / recordar comida | 30 816 / 13 702 / 2361 | 1433 / 988 / 380 |
| Latidos con un candidato recordado | 77 764 | 3913 |
| Guardados en la memoria de trabajo | 31 556 | 7070 |
| Sucesos episódicos: valiosos / dañinos / nulos; salidas | 31 556 / 4666 / 2745; 16 796 | 7070 / 1 / 125; 6100 |

Por semilla de Crafter (latidos, cambia algo, elecciones, ejecutadas): 125: 223 158, 47 572, 6705, 1285; 126: 223 037, 52 471, 6226, 1441; 127: 223 055, 51 140, 7008, 1563; 128: 222 992, 50 551, 6448, 1314; 129: 222 946, 50 793, 7009, 1571; 130: 222 838, 49 262, 5863, 1246; 131: 223 082, 52 280, 7170, 1631.

En MiniGrid, MemoryS7, ajedrez y Snake ninguna elección cambia en ninguna vida (0 de 4000, 0 de 400 y 0 de 6). Sí se guardan sucesos: «nulos» en KeyCorridor (1469 en S3R2, 1276 en S3R3) y en BlockedUnlockPickup (829); 5 «valiosos» en las vidas de Snake.

`elecciones` incluye el contador nuevo `elige_a_la_vista` y no es comparable con las cifras de los pasos 2 y 3 (DISENO, §6).

## 5. Lo que no salió como se predijo

1. **Pradera, visitas en vano:** se predijo menos y salen más en la rama: +0,0079 por 100 pasos despierta [+0,0021; +0,0144], con 22 pares distintos.
2. **Pradera, eficiencia del forrajeo:** se predijo más y sale −0,049 [−0,138; +0,039]; el IC incluye el 0.
3. **Pradera, vida:** signo negativo, −14,6 pasos [−54,1; +24,5]; la mediana es igual (289). La predicción «no inferior» no tiene margen fijado y no puede juzgarse.
4. **Pradera, tiempo hasta la siguiente comida:** no hay ningún dato en las 600 vidas (en ninguna se registra un tiempo tras agotarse una mancha). No se ha averiguado por qué; no se ha tocado el entorno.
5. **Crafter, logros:** la comparación informativa de los 22 logros (`evaluar_d17_conducta`, alcance «paso») no se calculó, porque la herramienta exige exactamente 3 pares de semillas y aquí hay 7. No se ha modificado la herramienta.

Todo lo demás salió como se predijo: identidad en MiniGrid, ajedrez y Snake; MemoryS7 plano (idéntico, 205/400, la misma cifra que la línea base de `PASO_EXITO_MOVER.md`); Crafter sin mejora y no inferior; en la pradera, más vuelta a lo recordado y, con el IC incluyendo el 0, menos muertes por una necesidad ya satisfecha. La señal de desarrollo anotada en DISENO, §6 (rama peor que la ablación en la pradera con las semillas 31–33) no se reproduce con este tamaño: la diferencia de vida es −14,6 pasos con un IC que incluye el 0.

## 6. Límites

- **La ablación no apaga los pasos 0b a 0d** (navegación con el mapa cambiante, el «no» que caduca). El panel mide las memorias, no toda la fase 2.
- **MemoryS7** se midió con las semillas de desarrollo 31–32, no con semillas de fin de fase (DISENO, §3.3).
- **Ajedrez y Snake:** solo las 6 vidas cortas de la invariancia (36 a 65 latidos), con el reloj congelado.
- **Pradera:** el bucle es `Organismo.vivir` y no el del piloto (DISENO, §6). Siete medidas sin corregir por multiplicidad. El cociente de la vuelta a lo recordado mezcla vidas de distinta longitud. Para la vida no hay margen de no inferioridad fijado.
- **Contadores:** se repite cada lectura con las memorias apagadas sin propagar el cambio a los latidos siguientes. Una «elección cambiada» es una elección distinta en ese latido, no una vida distinta.
- **Crafter:** la rama tiene 5552 vidas completas y la ablación 5520. El análisis compara vidas independientes, como en el paso 2.

## 7. Semillas gastadas y reproducción

- **Gastadas en este encargo, una sola vez:** MiniGrid 89–92 (5 tareas × rama y ablación), Crafter 125–131 (rama y ablación) y pradera 6000–6009 (rama y ablación). Antes se comprobó que no había datos previos con ellas. Desarrollo (no reservadas): 31–33.
- **Orden de medición:** `python datos/evaluacion/fase2_cierre/lanzar.py <árbol rama> <árbol ablación> <carpeta temporal>`. El árbol de la rama es un worktree de `61ee4699` y el de la ablación, el mismo con las tres líneas cambiadas. Cada orden concreta queda en `lanzar.py` y en `datos/<celda>/<versión>/log_*.txt`; el registro del lanzador, en `datos/lanzador.log`.
- **Análisis:** `python datos/evaluacion/fase2_cierre/analiza_panel.py datos/evaluacion/fase2_cierre/datos datos/evaluacion/fase2_cierre/resultados_panel.json`. Todas las cifras de este informe salen de `resultados_panel.json`.
- Equipo: i5-7400, 4 hilos, Windows 10; 3 procesos a la vez. Crafter tardó de 4175 a 4380 s por ejecución.
