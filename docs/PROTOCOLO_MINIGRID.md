# Protocolo de medición de MiniGrid

> Paso 2 de `HOJA_DE_RUTA.md`. Redacción del arquitecto principal con la revisión doble del segundo arquitecto, **aprobado por el autor (3/12/2026)**. Se aprueba antes de medir nada con las semillas de validación. Una vez aprobado, solo se cambia con una entrada nueva en el registro de `DISENO_COMPONENTES.md` y antes de mirar los datos a los que afecta.

## 1. Para qué

Todo G1–G3 se diagnosticó y se midió con la semilla 31. Las cifras de MiniGrid (DoorKey al 100 %) solo valen para esa semilla hasta que se midan con semillas que no se han usado para desarrollar (no negociable 16). Este protocolo fija, antes de mirar: qué semillas y qué tareas se usan para qué, cómo se mide, qué cuenta como sobreajuste y cómo se decide si un paso mejora o no empeora.

## 2. Configuración fija

Toda medición de MiniGrid usa `herramientas/evaluar_minigrid.py` con `--plazo-logico 40`, el tope normal de 20 latidos por paso (el de la herramienta; el tope de 5 solo se usa para diagnosticar y nunca para medir), sin herencia y con el arquetipo Equilibrado. Tres configuraciones: **con manual**, **sin manual** (`--sin-manual`) y **azar** (`--azar`). Cada JSON se sube al repositorio (no negociable 7).

**Episodios por tarea:**

| Semilla | Episodios | Por qué |
|---|---|---|
| 31 | 50 | Ya medida así (`g3b_final_*_31.json`, tope de 20 latidos por paso, comprobado en sus JSON); se mantiene para comparar con lo anterior |
| 32 | 200 | Control de desarrollo no mirado, con la misma precisión que una semilla de validación |
| Cada semilla de validación | 200 | 400 por tarea en validación; con tasas cerca del 100 %, 50 episodios dan intervalos demasiado anchos |

## 3. Semillas

| Uso | Semillas | Qué se puede hacer |
|---|---|---|
| Desarrollo | 31 y 32 | Todo: diagnosticar, mirar episodios, ajustar. La 32 no se ha usado hasta ahora |
| Validación (primer par) | 41 y 42 | Solo en las puertas de un paso y solo con cifras agregadas por tarea. **No se miran los episodios** (ni `fallos` ni hitos) |
| Validación (segundo par) | 43 y 44 | Sustituyen a 41 y 42 cuando estas se gasten (regla 3.2) |
| Validación (tercer par) | 51 y 52 | Paso 4c |
| Reservadas de MiniGrid | **3000–3009** | Solo G5, una vez, con su protocolo propio. La herramienta las rechaza |

Las semillas 1000–1009 son las de M7 de Crafter y las 2000–2009 las reservadas de Crafter; MiniGrid no usa ninguna de las dos.

**3.1. Un fallo en validación se diagnostica en desarrollo.** Si una puerta falla en validación, el diagnóstico se hace con las semillas 31 y 32. Mirar episodios de 41 o 42 las convierte en semillas de desarrollo: se anota en `HOJA_DE_RUTA.md` y se abre el par siguiente.

**3.2. Renovación.** El par 41–42 se usa en las puertas de los pasos 2 a 4 de la hoja de ruta. A partir del paso 5 (M6) se usa el par 43–44. Así ninguna semilla de validación decide más de cuatro pasos seguidos. El par 41–42 decidió los pasos 2, 3, 4 y 4b (límite alcanzado). El paso 4c usa el par 51–52, declarado aquí antes de medir. El par 43–44 sigue reservado para M6 (paso 5).

**3.3. Dos intentos por puerta.** Un paso que falla su puerta de validación puede corregirse (diagnosticando en desarrollo) y volver a medirse una vez. Si falla la segunda, se cierra como resultado negativo y se documenta.

## 4. Tareas

| Nivel | Tareas de desarrollo | Tareas reservadas | Qué mide la reservada |
|---|---|---|---|
| 1 · Navegación | Empty-5x5, Empty-8x8, Empty-16x16, FourRooms | `MiniGrid-MultiRoom-N2-S4-v0` | Tarea distinta (habitaciones encadenadas por puertas) |
| 2 · Objetos | DoorKey-5x5, 6x6 y 8x8, Unlock, UnlockPickup, KeyCorridorS3R1, S3R2 y S3R3 *(salió de reservadas el 22/12/2026)* | `MiniGrid-DoorKey-16x16-v0` | **Escala:** la misma tarea, más grande |
| 3 · Peligro | Las que fije el diseño de G4 (LavaGap, DistShift, Dynamic-Obstacles) | `MiniGrid-LavaCrossingS9N1-v0` | Tarea distinta (cruzar ríos de lava) |
| 3 · Peligro | | `MiniGrid-LavaCrossingS9N2-v0` | Reservada nueva (7/12/2026, paso del linaje) para el futuro bloque C: herencia sin manual sobre lava. Nunca se ha ejecutado |
| 4 · Memoria | La que fije el diseño de G4 (Memory) | `MiniGrid-MemoryS13Random-v0` | Escala y posición inicial al azar |
| 5 · Difícil | `MiniGrid-BlockedUnlockPickup-v0` *(salió de reservadas el 22/12/2026)* | `MiniGrid-ObstructedMaze-1Dl-v0`, `MiniGrid-LockedRoom-v0` | Generalización a planes largos con obstáculos |

> **22/12/2026 (decisión del autor):** `MiniGrid-KeyCorridorS3R3-v0` y `MiniGrid-BlockedUnlockPickup-v0` salen de `TAREAS_RESERVADAS` de G5 (G5 está cerrado y ambas ya se usaron en pilotos y en el cierre de la fase 2). Las demás tareas reservadas (`MultiRoom-N2-S4`, `DoorKey-16x16`, `LavaCrossingS9N1`, `LavaCrossingS9N2`, `MemoryS13Random`, `ObstructedMaze-1Dl` y `LockedRoom`) se mantienen reservadas.

En KeyCorridorS3R3 hay riesgo de suelo: si S3R2 sigue en el 2 %, saldrá cerca de 0. Se mantiene porque los pasos 4 a 6 atacan precisamente S3R2, y esta reservada dirá si lo resuelto generaliza.

**4.1. Las tareas reservadas no se ejecutan con el organismo hasta G5.** La herramienta las rechaza salvo con `--reservada`, que solo se usa en G5. Ahora solo se comprueba que están registradas en la versión instalada de MiniGrid, con el azar (sin organismo).

**4.2. El manual no se escribe para una tarea reservada, salvo su misión.** La misión es la señal que recibe todo agente en cada episodio (`obs["mission"]`), y el adaptador solo reconoce plantillas exactas del manual: una tarea reservada con misión desconocida fracasaría por construcción y no mediría nada. Por eso, **una sola vez y ahora, antes de cualquier ejecución con el organismo**, se declara la plantilla de misión de cada tarea reservada que no case ya con una del manual:
- solo la plantilla, el verbo y el objetivo final, con la cita literal de la documentación de MiniGrid y su lugar;
- **sin `pasos` ni requisitos nuevos** (cómo resolverla no se declara);
- clase `tarea` (D19);
- si una misión no tiene un objetivo final que se pueda expresar con los verbos y las clases que ya existen, no se declara y se anota: esa tarea fracasará por la misión, y así se informará en G5.

Las misiones de las tareas de memoria se declaran en el diseño de G4 para su tarea de desarrollo y sirven también a la reservada si la plantilla es la misma.

**4.3. Cambios del adaptador para una tarea reservada.** Si en G5 una tarea reservada necesita algo más del adaptador, se cambia, se anota como cambio para una tarea no trabajada y se informa junto a la cifra.

## 5. Sobreajuste: la medición de G1–G3 en validación (puerta del paso 2)

Con el código de `main` y las tres configuraciones, en los niveles 1 y 2 (solo las tareas de desarrollo): semilla 32 y semillas 41 y 42, con los episodios del apartado 2. La semilla 31 ya está medida.

**Regla, por tarea y con manual:** la caída es la tasa de la semilla 31 menos la de validación (41 + 42, 400 episodios). Hay **sobreajuste** si la caída es de 10 puntos o más **y** el IC 95 % de la diferencia de dos proporciones independientes no incluye el 0. Método: Newcombe (1998a), método 10 (intervalos de Wilson combinados).

- **Sin sobreajuste en ninguna tarea:** la puerta se cumple y, desde ahí, las cifras oficiales de MiniGrid son las de validación.
- **Con sobreajuste en alguna tarea:** se diagnostica con las semillas 31 y 32 y se informa. La puerta se cumple con el diagnóstico escrito; arreglarlo es un paso nuevo de la hoja de ruta.
- La semilla 32 se informa aparte. No decide, pero si se aleja de la 31 tanto como la validación, apunta a que el problema es de variabilidad y no de ajuste a la 31.
- Con 11 tareas, una marca falsa al 95 % es esperable. Por eso una marca obliga a diagnosticar, no a deshacer.

## 6. Puertas de los pasos siguientes (comparación pareada)

Para comparar una versión nueva con su referencia en las mismas semillas y episodios (mismos mapas), por tarea, con los 400 episodios de validación:

- **Mejora** en una tarea: más éxitos que la referencia y prueba exacta de McNemar (binomial sobre los episodios discordantes) con p < 0,05 bilateral.
- **No inferioridad** en el resto: el límite inferior del IC 95 % de la diferencia pareada (nueva − referencia) es mayor que −5 puntos. Método: Newcombe (1998b), método 10 para proporciones pareadas (intervalos de Wilson combinados con corrección por la correlación).
- Las puertas de la hoja de ruta que dicen «mejora en validación» usan estas dos reglas: mejora en la tarea nombrada y no inferioridad en todas las demás tareas de desarrollo de los niveles 1 y 2.
- Para M6 (paso 6), «por encima del azar» es: el límite inferior del IC 95 % de Wilson de la tasa sin manual está por encima del límite superior del azar en esa misma tarea y semillas.
- **Inferior y no concluyente (4/12/2026).** Una tarea que no es no inferior es **INFERIOR** si el límite superior del IC es menor que 0, o si McNemar da p < 0,05 con menos éxitos en la versión nueva; si no, es **NO CONCLUYENTE** (el IC cruza el margen de −5 puntos sin ser inferior). Las dos dejan la puerta sin cumplir; solo la segunda da derecho a la ampliación.
- **Ampliación (4/12/2026).** Si una tarea sale NO CONCLUYENTE, se amplía una sola vez, en las dos versiones, a 400 episodios por semilla de validación (800 pareados), con las mismas semillas y solo cifras agregadas. Con los 800: NO INFERIOR si el límite inferior del IC pareado es ≥ −5 pp; si no, la puerta no se cumple y el paso se cierra como resultado negativo. Las semillas 43 y 44 no se tocan.
- **Coste tolerado (4/12/2026).** Una tarea NO CONCLUYENTE tras la ampliación, que no sea INFERIOR (ni por el IC ni por McNemar; definición completa en este apartado), no bloquea un paso que da MEJORA en al menos otra tarea. Se anota como coste a vigilar en `HOJA_DE_RUTA.md`. Una tarea INFERIOR siempre bloquea; D17 en Crafter sigue siendo obligatoria.
- **Pasos de conducta:** las dos fases de muestra y los bloques de semillas de [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) sustituyen, en esos pasos, a la ampliación única.

Referencias de los métodos: Newcombe, R. G. (1998a). Interval estimation for the difference between independent proportions: comparison of eleven methods. *Statistics in Medicine*, 17, 873–890. Newcombe, R. G. (1998b). Improved confidence intervals for the difference between binomial proportions based on paired data. *Statistics in Medicine*, 17, 2635–2650.

## 7. Herramientas

Antes de medir, cambios en `herramientas/` (no en la base) y en el mundo:

1. **`evaluar_minigrid.py`:** las semillas reservadas pasan a ser 3000–3009 (las 1000–1009 dejan de estar reservadas para MiniGrid, pero no se usan). Rechaza las tareas reservadas del apartado 4 salvo con `--reservada` (solo G5).
2. **`resumen_minigrid.py`** (nuevo): lee los JSON y escribe, por tarea, las tasas con su IC de Wilson y el veredicto del apartado 5 (sobreajuste) o del 6 (mejora, no inferioridad y por encima del azar), calculado por la herramienta con los métodos nombrados. Así quien mide no interpreta. Para las comparaciones pareadas, empareja los episodios por su semilla de episodio (`semilla` de cada fila).
3. **Manual de MiniGrid (D19):** cada hecho declara su clase, `invariante` o `tarea` (apartado 8), con un test que lo exige; y las plantillas de misión de las tareas reservadas (regla 4.2).

## 8. Clasificación del manual de MiniGrid y corrección de D19

| Hecho | Qué dice | Clase |
|---|---|---|
| P01 | La meta alimenta (hambre) | invariante |
| P02 | La lava es peligrosa | invariante |
| R01 | USAR una puerta con llave requiere la llave | tarea |
| R02, R03, R04 | COGER llave, caja o bola da ese objeto | tarea |
| M01 a M06 | Qué pide cada misión y sus pasos | tarea |
| Misiones nuevas de las reservadas (regla 4.2) | Qué pide cada misión, sin pasos | tarea |
| N01 a N04 | Notas | sin clase (no son hechos) |

**Corrección de D19.** El texto aprobado define los invariantes del nicho como «regularidades estables en todas las tareas de un mundo», pero pone «la llave abre la puerta» como regla de tarea, y en MiniGrid eso se cumple en todas las tareas. En `docs/DISENO_COMPONENTES.md`, D19, las dos primeras viñetas se sustituyen por estas tres:

- **Invariantes del nicho:** lo que concierne a la homeostasis y a la integridad del propio cuerpo: qué alimenta, qué daña, cómo moverse («la lava mata», «la meta alimenta»). Son candidatos a instinto: su sitio natural es el cuerpo o los previos del organismo.
- **Reglas de tarea:** las relaciones instrumentales entre objetos, es decir, medios y fines: qué abre qué, qué está detrás de qué («la llave abre la puerta», «la caja está tras la puerta con llave»), aunque se cumplan en todo el mundo. Son candidatas a cultura: lo que se enseña. Van en el manual, declaradas y con cita literal; sin cita, no se declaran y se aprenden.
- Es una convención para clasificar y medir, no una frontera biológica exacta: existe conocimiento innato de los objetos (Spelke y Kinzler, 2007) y aprendizaje social de lo que alimenta (Galef y Wigmore, 1983).

## 9. Qué sale del paso 2

- Este protocolo en `docs/PROTOCOLO_MINIGRID.md`, enlazado desde `HOJA_DE_RUTA.md` y `DISENO_MINIGRID.md` (sección 5.4).
- Las herramientas del apartado 7, con tests.
- El manual clasificado, las misiones de las reservadas y D19 corregida.
- Los JSON de la semilla 32 y de validación (41 y 42) de los niveles 1 y 2, en las tres configuraciones, y el informe de sobreajuste generado por `resumen_minigrid.py`.
- `HOJA_DE_RUTA.md` actualizada con las cifras oficiales de validación y el veredicto (la redacta el arquitecto principal).
