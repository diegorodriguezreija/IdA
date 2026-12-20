# Fase 2, paso 4 (encargo 37): la consolidación. Informe de la parada

> Rama `conducta/consolidacion`. 20/12/2026. Para el director, el revisor y el autor. Diseño, predicciones y decisiones: [`DISENO.md`](DISENO.md). Informe anterior al mecanismo: [`INFORME_PREVIO.md`](INFORME_PREVIO.md).
>
> **Resultado: el paso 4 no cumple.** La puerta (b) en las celdas largas no pasa: +1,267 [1,224; 1,310] frente al paso 3, con umbral 1,25 y +1,37 predicho (p = 0,69). La disociación y la selección sí pasan. Con una puerta fallida la medición se ha parado: no se han medido los puntos posteriores y **la variante reservada 5120–5129 no se ha usado**. No se fusiona.

## 1. Qué hay y qué falta

**La consolidación funciona, pero menos de lo predicho.** A los 300 latidos, el paso 3 no recuerda nada (K_R 0,00 y −0,01) y la rama sí (1,15 y 1,37).

**Aparece una conducta que la simulación no tenía.** En el 5 % de las respuestas, IdA recoge una pieza bien y después gira en el sitio hasta que se agota la ventana (§4). Explica una parte del fallo, no todo.

## 2. Las puertas, en el orden del encargo

| Punto | Qué | Predicho | Medido |
|---|---|---|---|
| A | F2-16: el arnés ve la memoria episódica | Falla con `ACTIVA = False` | Falla solo en la vida nueva, con 1074 diferencias |
| B | Tests, ruff y mypy 2.5.0 | — | 2459 pasan y 1 se omite; sin errores |
| C.1 | P1, interruptor apagado | OK | `EQUIVALENCIA: OK`, incluida la vida nueva |
| C.2 | Contadores | Umbral, 0 | 0 cambios del umbral (§5) |
| C.3 | Identidad de la fase 1, 10 vidas por prueba y semilla | Idéntica | 600 de 600 idénticas a `main` |
| **C.4** | **(b) en las largas frente al paso 3, > 1,25** | +1,37 | **+1,267 [1,224; 1,310]: no pasa** |
| C.4 | Disociación: interacción, margen 0,10 | +0,556 | +0,596 [0,576; 0,615], pasa |
| C.4 | Disociación: (b) en las cortas frente a sin episódica, > 1,25 | +1,54 | +1,379 [1,338; 1,419], pasa |
| C.4 | Selección, tres largas, frente al control al azar | +0,095 | +0,068 [0,060; 0,076], pasa |
| C.4 | Ablación (`CONSOLIDA = False`), 120 vidas | Idéntica al paso 3 | 120 de 120 |
| C.5 | Hito del paso 2, 120 vidas (medido antes que C.4) | Pasa | Pasa (§6) |
| C.5 | Prueba del paso 3 | +1,57 | **No medido** |
| C.6 | Interferencia proactiva en la prueba del paso 4 | Sube, +0,05 → +0,20 | Sube, +0,059 → +0,222 |
| C.6, C.7 | Capacidad limitada e interferencia en la cámara | No aparece; +0,62 | **No medido** |
| C.8 | Humo de Crafter y MiniGrid | Sin mejora | **No medido** |
| C.9 | Equivalencia con el mecanismo encendido | Cambia la vida nueva | **No medido** |
| C.10 | Variante reservada | — | **No medida; semillas sin gastar** |

Todo con plazo lógico 40, 3 procesos y **0 latidos cortados**. Semillas 31 y 32.

**Ocupación máxima del almacén (cota, 256):**

| Medida | Máximo |
|---|---|
| Prueba del paso 4: rama · control al azar · paso 3 | 27 · 28 · 22 |
| Hito del paso 2 | 27 |
| Fase 1 | 22 |
| Cámara, contadores | 54 |
| Crafter, 5000 pasos | 10 |

La cota no ha actuado en ninguna.

## 3. La prueba del paso 4

360 vidas por grupo, pareadas; en las diferencias entran 356.

| K_R | (2,c) | (2,l) | (2,c)+ | **(2,l)+** | (4,c)+ | **(4,l)+** | Interf. proactiva |
|---|---|---|---|---|---|---|---|
| Sin episódica | 1,60 | 1,08 | 0,01 | 0,01 | 0,02 | −0,02 | +0,01 |
| Paso 3 | 1,57 | 1,07 | 1,42 | 0,00 | 2,24 | −0,01 | +0,06 |
| **Rama** | 1,53 | 1,14 | 1,21 | **1,15** | 1,58 | **1,37** | +0,22 |
| Rama, predicho | 1,38 | 1,18 | 1,25 | 1,20 | 1,83 | 1,55 | +0,20 |
| Control al azar | 1,54 | 0,79 | 1,22 | 1,09 | 1,58 | 1,37 | +0,21 |

c, demora corta; l, larga; +, con sucesos. Validez cumplida: anulados, 5,9 % como máximo.

- **El fallo está sobre todo en la carga 4:** 1,37 en la larga, con 1,55 predicho, y 1,58 en la corta, con 1,83. Con carga 2 la diferencia es de 0,05.
- **Las dos semillas difieren:** +1,311 con la 31 y +1,224 con la 32. Ninguna pasa por separado.
- **No parece mala suerte del muestreo.** En 10 réplicas simuladas de 360 vidas, (b) fue de 1,333 a 1,397; lo medido queda por debajo de todas.
- **Consolidar cuesta en las cortas más de lo previsto.** Frente a sin episódica, el paso 3 da +1,81 y la rama +1,38. Se pierden 0,44; la simulación predecía 0,20.
- **La selección viene de la celda sin sucesos:** 1,14 frente a 0,79. En (4, larga, +) elegir lo valioso o al azar da lo mismo (1,37). Encaja con la decisión 7: la firma prueba que elegir sirve, no que sea decisivo.

## 4. Por qué falla

**Análisis posterior y exploratorio,** con los datos ya medidos y 12 vidas reproducidas con una traza de solo lectura. No cambia el veredicto. En `m/diagnostico/`.

### a. El vaivén

| Respuestas que agotan la ventana sin completar las elecciones | |
|---|---|
| Prueba del paso 4, rama | 460 de 8454 (5,4 %), en 261 de las 360 vidas |
| Prueba del paso 4, control al azar | 341 de 8443 (4,0 %) |
| Prueba del paso 4, paso 3 | 12 de 8389 (0,1 %) |
| Hito del paso 2: rama · paso 3 · sin memorias | 49 de 2839 · 23 de 2861 · 0 de 2827 |

**Qué hace.** En los 13 casos de las 12 primeras vidas de la semilla 31, tras la última elección alterna entre dos lugares vecinos, girando sin avanzar, entre 26 y 53 latidos. Son 13 de 13.

**Por qué,** en el caso seguido paso a paso (vida 1, ensayo 20). Una caja recordada vale distinto según se vea o no:

| | De frente a la caja cercana | De espaldas a ella |
|---|---|---|
| Cómo compite | Como cosa a distancia 1: 0,635 · (1 − 1/16) = 0,595 | Como lugar: su casilla está a distancia 0 de ella, 0,635 |
| El otro lugar, que acerca a una caja más reciente | 0,631 | 0,631 |
| Decide | Irse: se gira | Volver: se gira |

Los dos valores salen de `Valoracion.orden_cosa` y `orden_lugares` (`ida/s1/sentir/valoracion.py:165` y `:197`), y la comparación, de `_vale_mas_lejos` (`ida/s1/reaccionar/estrategias/alimentarse.py:399`). **Es anterior a este paso:** esas reglas no han cambiado y ya pasaba en el hito del paso 3. La consolidación lo hace frecuente porque mantiene muchas cajas recordadas a la vez. Que los otros 12 casos tengan la misma causa se deduce de su conducta; no se han seguido valor a valor.

**Cuánto pesa en (b):**

| (b) en las largas | Media |
|---|---|
| Medida | +1,267 |
| Con esas respuestas completadas como las que empezaron igual | +1,310 |
| Con esas respuestas completadas sin ningún error (cota superior) | +1,401 |

La estimación intermedia recupera 0,04 de los 0,10 que faltan. **Arreglar el vaivén no asegura pasar:** con una media simulada de +1,31, (b) pasó 1 de 10 veces con 240 vidas; con 360 no se ha simulado.

### b. Lo que queda sin explicar

Faltan unos 0,06. **Hipótesis, sin comprobar:** lo repasado casi no caduca y estorba. Cada suceso valioso recibe 10 repasos de media, y cada uno le da 150 latidos. En la vida seguida, en el latido 1476, seguían guardadas cajas de los latidos 211 y 306, con 18 repasos. El aumento de la interferencia proactiva va en la misma dirección, pero el simulador ya incluye ese efecto y predecía +0,20: falta saber por qué cuesta más en IdA con carga 4.

## 5. El mecanismo y sus contadores

- **Regla:** despierto y con el afecto CALMA, un repaso por latido al suceso valioso que antes caduca. Con n repasos dura 150·(1 + n) latidos.
- **Dónde:** `ida/nucleo/memoria/episodios.py` y `ida/core/memoria/memoria_episodica.py`. Interruptor, `CONSOLIDA`.

| Contadores | Prueba del paso 4 | Prueba del paso 3 | Prueba del paso 2 | Cámara | Crafter |
|---|---|---|---|---|---|
| Latidos | 16 880 | 16 435 | 4417 | 1410 | 4849 |
| Repasos | 6181 | 5653 | 1153 | 1056 | 101 |
| Cambia el valor de los lugares | 1191 | 1347 | 981 | 0 | 0 |
| Cambia el lugar elegido | 126 | 205 | 35 | 0 | 0 |
| Cambia el valor de una cosa | 2444 | 2705 | 1235 | 10 | 0 |
| Añade o cambia algo que no se ve | 950 | 1099 | 983 | 0 | 1 |
| **Cambia el umbral** | **0** | **0** | **0** | **0** | **0** |
| Repasos sin calma, dormido, de no valiosos o más de uno por latido | 0 | 0 | 0 | 0 | 0 |

3 vidas por prueba; en Crafter, 5000 pasos. Allí solo 172 latidos son de calma, y 38 de 63 sucesos valiosos no reciben ningún repaso.

**Repasos por suceso valioso** en la prueba del paso 4: 10,2 de media; 990 de 70 210 se quedan sin ninguno.

**Un fallo en los contadores del paso 3.** `fase2_paso3/contadores.py:30` distingue las vidas por `id(ctx.memoria)`, que Python reutiliza. Sus recuentos de latidos pueden quedarse cortos. No afecta a sus puertas. Los de este paso están corregidos.

## 6. El hito del paso 2, con todo encendido

| | Paso 3 | Predicho | Rama |
|---|---|---|---|
| (b) ΔK_R | +2,69 | +2,47 | +2,42, pasa |
| C_carga | +0,23 | +0,225 | +0,31, aparece |
| C_demora | +0,35 | +0,406 | +0,42, aparece |
| Pendiente | −0,033 | −0,043 | −0,057 [−0,067; −0,047], pasa |
| Interferencia proactiva | +0,19 | +0,130 | +0,13 |

## 7. D18 y D20

| | Antes | Después |
|---|---|---|
| Componentes y estrategias | — | 0 nuevos |
| Piezas propias de un mundo | — | 0 nuevas |
| Parámetros | — | 0 nuevos; un interruptor de ablación |

**Las tres preguntas de D18:**

1. **Fenómeno y referencia:** la reactivación hipocampal en vigilia (Carr, Jadhav y Frank, 2011) y la disociación entre demora corta y larga (McGaugh).
2. **Sentido en otro mundo:** sí, donde haya calma. En Crafter casi no la hay.
3. **Aprende de la experiencia:** sí, solo conserva lo vivido.

Se atribuiría al Core (Memoria). **D20:** el código no nombra ningún mundo ni clase (`tests/test_pureza.py`). Rasgo del arquetipo que lo modula: ninguno.

## 8. Límites

1. La selección apenas importa cuando sobra la calma (decisión 7).
2. La recencia no se demuestra (decisión 9): la interferencia proactiva sube.
3. La disociación está en parte construida: sin repasos, a los 300 latidos no queda nada.
4. El sueño queda fuera. D2 del paso 3 preveía allí la misma regla (F2-20).
5. No hay medida de ningún mundo fuera del laboratorio, salvo los contadores de Crafter.

## 9. Lo que hay que decidir

**Recomendación: no fusionar, arreglar antes el vaivén en un paso propio desde `main` y volver entonces a la prueba.**

| | Opción | A favor | En contra |
|---|---|---|---|
| 1 | **Arreglar el vaivén (F2-19) y repetir la prueba (recomendada)** | Es un defecto real y anterior, que también afecta al paso 3 | No asegura pasar. Hay que volver a simular con el coste de la carga 4 y fijar la regla antes de medir |
| 2 | Revisar la regla de repaso para que lo viejo acabe saliendo (F2-18) | Ataca la interferencia proactiva | Es un diseño nuevo; la causa está sin comprobar |
| 3 | Aparcar la rama | Nada que arreglar ahora | La fase 2 se cierra sin consolidación |

**No se recomienda bajar el umbral ni añadir vidas a esta prueba:** sería cambiar la regla después de ver el resultado.

Si se repite, hay que decidir también **con qué semillas:** 31 y 32 ya se han visto con este mecanismo.

## 10. Cómo repetirlo

Desde la raíz; `m/` es `datos/evaluacion/fase2_paso4/m/`. Rutas absolutas.

| Medida | Orden |
|---|---|
| Un lote | `bash m/lanzar.sh <ordenes> <árbol> <salida>` |
| La prueba del paso 4 | `bash m/lote_p4.sh <árbol de la rama> <árbol del paso 3> <salida>` |
| Las puertas | `m/analiza_p4.py m/paso4 <salida.json>` |
| Ocupación | `m/ocupacion.py <carpeta del lote>` |
| Identidades | `fase2_paso3/identidad.py <a> <b>` |
| Hito | `fase2_paso2/hito/analiza_hito.py` y `fase2_paso3/pendiente.py` |
| Diagnóstico | `m/diagnostico/destinos.py`, `censuradas.py` y `efecto_censura.py`, con `m/paso4`; `vaiven.py 31 12 1 20`, con `IDA_RAIZ` en el árbol de la rama |

**Árboles:** la rama, `5f0ac799`; el paso 3, `2b2b4914` (el organismo de `main` con el aparato nuevo). Las condiciones sin episódica, sin repasos y al azar las pone `m/medir.py` sobre el árbol de la rama.
