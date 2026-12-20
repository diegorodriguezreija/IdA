# Fase 2, paso 4: informe de la parada previa al mecanismo

**19/12/2026, encargo 36.** Para el director y el autor. El diseño completo está en `DISENO.md`; se confirmó (`75f5c7c0`) antes de leer los datos de R0, del piloto y de R2, y después de ejecutar R1. El mecanismo no está escrito.

> **Resultado: el aparato es válido y `main` falla donde debe.** R0, R1, R2 y el piloto cumplen. La prueba del paso 4 puede hacerse, con tres avisos:
> 1. El control al azar previsto en B.4 no sirve y hay que cambiarlo.
> 2. El margen de la puerta (b) es de 0,12: con 240 vidas pasa 9 de 10 veces en la simulación; con 360, 10 de 10.
> 3. En Crafter solo el 3,7 % de los latidos son de calma: allí la consolidación actuaría poco.

## 1. Qué entra en el almacén (B.0)

10 vidas de IdA por condición, semillas 31 y 32, plazo lógico 40, 0 latidos cortados.

- **Solo COMER.** Ningún suceso dañino.
- **Los nulos entran, pero sin sucesos vacíos casi no hay:** 265 frente a 1958 valiosos en 10 vidas, y son errores de respuesta, salvo 9 sobre la pared. Con 2 vacíos por ensayo son 589 frente a 1928.
- **Se guardan todas las recogidas de la muestra:** 2,00 y 4,00 por ensayo.

**Consecuencia:** sin vacíos, elegir al azar es casi elegir lo valioso, y la firma de selección no tendría qué medir.

## 2. La calma (B.1)

Es la condición de E6 (`ida/s2/sentir/recuerdo.py`, `_repasar`). En el laboratorio se reduce al afecto CALMA, porque la potencia libre nunca bajó de 0,79.

- **En las celdas largas hay de sobra:** con 2 vacíos, 84 latidos por ensayo como mínimo y medianas de 104 a 130. Ningún ensayo largo se queda sin calma. No hay que parar.
- **Llega enseguida:** un latido de mediana tras cada suceso.
- **En Crafter es escasa** (una medida: semilla 31, 5000 pasos, 22 vidas, 0 cortados): 3,7 % de los latidos. De 81 sucesos, 33 no llegan a ver un latido de calma antes de que acabe la vida o la medida; los demás esperan 23 de mediana. El mecanismo no está parado allí, pero lo que se vea en el laboratorio no se puede extrapolar.

## 3. Los sucesos vacíos: 2 (B.2)

| Recogidas con más de 150 latidos al responder, celdas cortas | 0 vacíos | 2 vacíos | 4 vacíos |
|---|---|---|---|
| Vidas reales, (2,+) y (4,+) | 0 y 0 % | 0 y 0,6 % | 26 y 37 % |
| Simulado | 0 y 0 % | 0,3 y 1,3 % | 40 y 52 % |

**La regla del encargo admite varias lecturas.** «En todas las celdas» no la cumple ningún número con el paso 3, porque en las largas caduca todo; con el paso 4 la cumplen los tres. Se ha aplicado a las cortas y sin consolidar, porque el paso 3 es la lesión y debe conservarlas. Con 2 vacíos, las largas separan el paso 4 del paso 3: K_R de 1,20 y 1,55 frente a 0.

## 4. Las firmas y su potencia (B.3)

Simulado, 10 réplicas, 2 vacíos.

| | Media | 120 vidas | 240 vidas |
|---|---|---|---|
| (b) en las largas, sobre 1,25 | +1,37 | 5/10 | 9/10 |
| (b) en las cortas, sobre 1,25 | +1,54 | 10/10 | 10/10 |
| Firma 1, disociación (interacción) | +0,556 | 10/10 | 10/10 |
| Firma 2, control de B.4 | −0,009 | 0/10 | 0/10 |
| Firma 2, control propuesto | +0,035 | 7/10 | 9/10 |
| Firma 2, control propuesto y las tres celdas largas | +0,095 | 10/10 | 10/10 |

- **El control de B.4 es nulo por construcción.** Elegía entre los sucesos nuevos del primer latido de calma, y casi siempre hay uno solo. El propuesto elige el mismo número, en el mismo latido, entre todos los guardados aún sin elegir.
- **La interacción sola no basta:** también la da un agente sin memoria. El veredicto exige además (b) en las cortas.

**El riesgo del margen.** Más vidas lo reducen (`sim/potencia_b.txt`, simulado después del diseño):

| Vidas | 120 | 240 | 360 | 480 |
|---|---|---|---|---|
| (b) largas pasa | 5/10 | 9/10 | 10/10 | 10/10 |

No protegen si IdA codifica menos: con el 85 % la media baja a +1,31 (1/10 con 240 vidas) y con el 70 %, a +1,21. Hoy codifica el 100 %, y en el paso 3 se midió +1,74 con +1,68 predicho.

## 5. Las dos predicciones nuevas (B.4)

| | Predicción | Por qué |
|---|---|---|
| Capacidad limitada de la episódica sin distancia (cámara) | **No aparece.** C_carga −0,19, igual que en el paso 3 | La competición no cambia el orden entre recuerdos, y sin distancia decide el orden. Límite declarado |
| Interferencia proactiva en la cámara | **No baja:** +0,62 | El mecanismo no la reduce |

En la prueba del paso 4 la interferencia proactiva **sube** (de +0,05 a +0,20); en el hito baja (de +0,175 a +0,130). Lo esperado biológicamente, que baje, no se cumple en general.

**En la cámara esa medida no refleja interferencia.** IdA atiende a 7 cosas (`ida/sistemas/piezas.py:10`) y hay 9 ranuras. Esa regla sola predice los 413 errores del paso 3, sin excepciones.

## 6. La regresión prevista

Simulado con el paso 4: el hito conserva (b) (+2,47), C_carga (+0,225), C_demora (+0,406) y la pendiente (−0,043), 10 de 10 en todas. La prueba del paso 3 sigue pasando (+1,57, 10 de 10).

## 7. El aparato

| | Qué | Resultado |
|---|---|---|
| R0 | Especificaciones de los pasos 2 y 3, 26 lotes de 10 vidas, frente a `6b837031` | **260 de 260 vidas idénticas** |
| R1 | Una vida de IdA, y además las 30 del piloto | Todo a la vista al abrir; 0 aristas no contiguas; 0 fijaciones en el paso de un COMER; calma donde se esperaba (10 de las 30 vidas son las de B.1, idénticas) |
| R2 | 8 sintéticos, 5 réplicas de 120 vidas | **Los 32 veredictos esperados, 5 de 5**; 0 cortados |
| Piloto de `main` | 30 vidas, plazo 40 | **Válido** (abajo) |

**R2 también prueba la firma con las tres celdas largas:** +0,146 para el que elige lo valioso, 5 de 5; 0 de 5 para otro elector al azar (`r/r2/tabla.txt`).

| Piloto, K_R | (2,c) | (2,l) | (2,c)+ | (2,l)+ | (4,c)+ | (4,l)+ |
|---|---|---|---|---|---|---|
| Predicho | 1,23 | 1,04 | 1,37 | 0,01 | 2,11 | 0,00 |
| **Medido** | 1,65 | 1,07 | 1,39 | 0,04 | 2,06 | 0,02 |

Anulados, 4,2 % como máximo (límite, 20 %). Interferencia proactiva, +0,04 (predicho, +0,05). **La celda (2, corta, sin sucesos) sale más alta de lo predicho** (1,65 frente a 1,23): es la parte que el simulador ya predecía peor en el paso 3. No entra en ninguna puerta.

## 8. Antes → ahora

| | Antes (B.4 y B.5 del paso 3) | Ahora |
|---|---|---|
| Sucesos vacíos | 4 | 2 |
| Calma en la demora | 0,5, sin calma entre sucesos | 0,36–0,45, y también entre sucesos |
| Control de la selección | Entre los sucesos nuevos | Entre los guardados sin elegir |
| Selección predicha | +0,109 | +0,035; +0,095 con las tres largas |
| (b) largas y margen | +1,40 a +1,42; 0,15–0,17 | +1,37; 0,12 |
| Potencia con 240 vidas | 10/10 | 9/10 |
| Veredicto de la firma 1 | La interacción | La interacción y (b) en las cortas |
| Cota de 256 | No actúa | Puede actuar con un suceso en casi cada latido |

Los motivos, en `DISENO.md`, D.

## 9. Lo que hay que decidir

| | Recomendación |
|---|---|
| 1. El control de la selección | Aprobar el propuesto |
| 2. Las celdas de la selección | Las tres largas. Se vio en la simulación, así que debe fijarse antes de medir IdA. Hoy el aparato juzga dos |
| 3. Número de vidas | 360 (180 por semilla) en lugar de 240 |
| 4. Lectura de la regla de los vacíos | La usada: cortas, sin consolidar |
| 5. La interferencia proactiva de la cámara | Dejar de leerla como memoria |
| 6. La calma en Crafter | Saber antes de implementar que allí actuará poco. No cambiar la condición de calma por ello |

Además, F2-16 (el arnés de equivalencia no cubre la memoria episódica) está previsto entre este diseño y la implementación.

## 10. Comprobaciones

| | Resultado |
|---|---|
| `python -m pytest -q` | 2450 pasan, 1 se omite |
| `ruff check ida tests` | Sin avisos |
| `mypy ida` (2.5.0) | Sin errores, 205 ficheros |
| `herramientas/equivalencia.py` | `EQUIVALENCIA: OK`, sin regenerar |
| `git diff --stat 6b837031 -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` | Vacío: no se ha tocado la base |

**Semillas usadas:** 31 y 32. 5120–5129 no se ha usado y las herramientas la rechazan fuera de la variante.

**No se guardan** los datos crudos de R0, R2, el piloto ni la simulación; sus resúmenes, sí. `.gitignore` tiene una línea más para esta carpeta, como en los pasos anteriores.

## 11. Cómo repetirlo

| | Orden |
|---|---|
| Lotes | `bash datos/evaluacion/fase2_paso3/lanzar.sh <ordenes> <árbol> <salida>`, con las listas de `r/` |
| R0 | `fase2_paso3/identidad.py <main> <rama>` |
| R1 | `fase2_paso3/r/r1.py <ficheros>` |
| Piloto y R2 | `laboratorio_rd.py resumen --prueba respuesta_demorada_consolidacion --mundo minigrid --datos <carpeta>` (R2, con `--replicas 5`); `r/r2/tabla.py` |
| Calma en Crafter | `calma_mundo.py herramientas/evaluar_crafter.py --sin-herencia --semilla 31 --pasos 5000 --plazo-logico 40 --quiet --salida <fichero>` |
| Simulación | `DISENO.md`, al final; `sim/potencia_b.py <carpeta> 120 240 360 480` |

**Árboles:** la rama, `bf4cea96`; `main`, `6b837031`.
