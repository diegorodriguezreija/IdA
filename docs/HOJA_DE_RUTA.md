# Hoja de ruta de IdA

> **Este documento manda sobre el orden de trabajo.** Si otro documento da otro orden, manda este. El rumbo a medio plazo (fases, reglas del conocimiento y pruebas animales) está en [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), y cada paso de esta hoja dice a qué fase y a qué regla sirve. El *qué* y el *cómo* de cada decisión siguen en [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md); las tareas abiertas, con su detalle, en [`PENDIENTES.md`](PENDIENTES.md); las puertas, en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) (modelo ligero: apartados 8 y 9).
>
> Reescrita en la limpieza de la documentación (8/12/2026). La hoja anterior, con el detalle de la fase B, G4a, G5, el linaje y T, está en [`historico/HOJA_DE_RUTA_FASE_B_G5.md`](historico/HOJA_DE_RUTA_FASE_B_G5.md). Se actualiza al cerrar cada paso.

## Dónde estamos

- **Cifras vigentes:** [`RESULTADOS_VIGENTES.md`](RESULTADOS_VIGENTES.md). Crafter, evaluación reservada 20,74 % por semilla (20,80 % con todos los episodios); MiniGrid, evaluación reservada de G5; linaje, evaluación reservada (aprende a evitar la lava, corrige el hecho falso y transfiere; la herencia empeora DoorKey y Unlock).
- **Hecho y en `main`:** fase B de MiniGrid (G1–G3, frustración, exploración y M6), G4a, G5, el linaje (L1, L2 y L3), T (lo demostrado manda sobre el manual) y la herencia de control; la fase 1, el modelo de conocimiento (R11, R2, el apetito específico, R3 y R4, R10 y el instrumento de adquisición por elección), cerrada el 14/12/2026.
- **Ahora:** la fase 1 está cerrada (14/12/2026), con F1-8 como excepción ([`datos/evaluacion/cierre_fase1/INFORME.md`](../datos/evaluacion/cierre_fase1/INFORME.md), sección 6). Siguiente: preparar la fase 2 (la memoria), según [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md).

## Parada de diseño

| # | Qué | Estado |
|---|---|---|
| 1 | Hoja a medio plazo, mapa de la arquitectura, ideas g–l de VISION y modelo ligero de puertas | **Hecho** (8/12/2026, `b73e878`) |
| 2 | Limpieza de la documentación: tres capas (visión, guía viva y registro en `historico/`), una página de resultados vigentes y esta hoja reescrita | **Hecho** (8/12/2026, `33dff2b`) |
| 3 | Guía de entrada para personas y agentes; `AGENTS.md` más corto; `CITATION.cff` al día | **Hecho** (8/12/2026, `6aeb7ad`) |

Lo que no quepa en el plazo pasa a [`PENDIENTES.md`](PENDIENTES.md).

## Fase 1 · El modelo de conocimiento

Pasos del modelo ligero de puertas ([`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartado 8). Cada paso que toque la memoria empieza por la pregunta de lo apagado, y cada mecanismo del Core se mueve a un Componente antes de cambiarlo ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), 5.0).

| # | Paso | Regla | Prueba dirigida | Estado |
|---|---|---|---|---|
| 0 | **Laboratorio animal:** armazón común de mundos diminutos sobre MiniGrid (lanzador, resumen con firma, ablación y variante) y las pruebas de extinción e instinto | — | Tests; sin cambio de conducta (equivalencia idéntica) | **Hecho** (`28a919d`; paso 0b, el aviso del comedero: `5048a0e`) |
| 1 | **El juicio del efecto:** USAR sin efecto no cuenta como éxito (B16), y COMER sin efecto refuta NUTRITIVO cuando la primitiva se ejecutó con el objeto delante (hoy el Motor lo juzga fracaso y `aprender` no lo refuta). Errores de medida del cuerpo de cuadrícula, compartido con Crafter | — | Firmas; D17 si Crafter cambia (previsible) | **Hecho** (`56b5442`). D17 con 119–121: cumple (Δ +0,01 pp). MiniGrid: control de humo (modo rápido); 61–62 sin usar |
| 0c | **El aviso del comedero, sin estado oculto:** el comedero alimenta solo si estaba a la vista al empezar la Actuación; se quita el aviso, que IdA no percibe | — | Sintéticos; `atribuciones_ajenas` en 0 | **Hecho** (bloque 1, `3b9e478`) |
| C | **La cámara operante:** un segundo mundo para las pruebas animales, sin espacio y con un cuerpo propio | — | Las pruebas de extinción en los dos mundos | **Hecho** (bloque 1, `3b9e478`) |
| 1b | **La ley del efecto:** lo que produjo un efecto valioso tiende a repetirse. Parte del sesgo de la experiencia que ya aplica el Tribunal (`Memoria.sesgo`), que hoy no genera conducta. Antes, F1 (expectativas) y E1. Se diseña junto con R2 | R11 | Adquisición del comedero, sin asistir | **Hecho** (bloque 1, `3b9e478`) |
| 2 | **Extinción como aprendizaje nuevo:** un fallo cuenta como evidencia en contra, sin borrar lo aprendido. Antes, E5 | R2 | Extinción y recuperación espontánea en la condición sin asistir (la asistida es la extinción de una creencia dicha y no sirve de puerta) | **Hecho** (bloque 1, `3b9e478`) |
| 1c | **Cada relación sabe qué necesidad satisface:** hoy NUTRITIVO no distingue el hambre de la sed (en Crafter, casi el 9 % de los pasos son beber con la sed llena). Después del hito | — | Por fijar | **Hecho** (`39090d0`). La premisa era en parte falsa (PENDIENTES, F1-4) |
| 3 | **Herencia como previo que se desvanece**, desde la rama `conducta/linaje-l2c` (parte A) más la atenuación de lo heredado sin demostrar. Antes, explicar el cambio de `s3.estrategias_completadas` en 31h | R3, R4 | Instinto y superstición; linajes en DoorKey y Unlock | **Hecho** (`e5180e2`) |
| 4 | **El olvido:** decaimiento continuo y descanso por mundo. Antes, E1, E2 y E4 | R10 | Curva del olvido | **Hecho** (`1f4a64b`) |
| 0d | **La adquisición por elección:** un operando activo y uno inerte que aparecen y se retiran juntos; la adquisición se mide por las respuestas repetidas, sin la primera a cada objeto. Instrumento, sin cambio de conducta | — | Nulos simétricos y positivo con latencias controladas; IdA y sus ablaciones; variantes reservadas | **Hecho** (`9db91d8`; informe `datos/evaluacion/fase1_paso0d/`) |
| 5b | **La regla del primer contacto (F1-8):** la probabilidad de probar lo nuevo se multiplica por la urgencia de la necesidad | — | Las pruebas animales con el instrumento de 0d; MiniGrid 89–92 y Crafter 125–131 frente a `5048a0e` | **No pasa** (juicio del 14/12/2026: fallan A1 y A2 en las pruebas animales; rama aparcada). F1-8 queda como excepción |
| 5 | **Cierre de la fase:** MiniGrid de fin de fase, control de Crafter, sensibilidad al arquetipo y evaluación reservada nueva del linaje | — | Apartado 8.3 de PUERTAS | **Cerrada** (14/12/2026), con F1-8 como excepción (informe de cierre, sección 6) |

**Bloque 1 (modo rápido):** 0c, la cámara operante, 1b y 2 van en un solo encargo. R11 guarda qué necesidad subió con cada efecto, para no cerrar el paso 1c.

R7 (bloqueo) se aplaza a la fase 3 (decisión del autor, 14/12/2026): la prueba de Kamin necesita estímulos compuestos, que no tiene ninguno de los dos mundos, y encaja con la predicción (F1) y la dopamina.

**Referencia del control de la fase 1:** el último commit de `main` antes del paso 1 (el primero que cambia la conducta): **5048a0e** (fusión de `mundo/laboratorio-0b`).

**Semillas de la fase 1** (detalle en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartados 5, 7.6 y 9):
- Crafter: desarrollo 31–33; control de humo con la semilla 31 (PUERTAS 8.4); bloque por paso solo si el director lo pide, siguiente sin usar **122–124** (119–121, gastadas en el paso 1); control de fase **91–97**; **125–131** sin usar (la regla 5b no llegó a medirse ahí).
- MiniGrid: desarrollo 31–32; control de humo con la semilla 31 (PUERTAS 8.4); pareja de validación solo si el director la pide, siguiente sin usar **63–64** (61–62, gastadas en la validación del paso 5b); fin de fase **85–88**; **89–92** sin usar (la regla 5b no llegó a medirse ahí); evaluación reservada del linaje **3110–3119**, aplazada a la fase 4.
- Pruebas animales: variantes reservadas en bloques de 10 desde la **5000**: laboratorio de MiniGrid, extinción 5000–5009, instinto 5010–5019, olvido 5060–5069 y extinción con elección **5070–5079**; cámara operante, extinción 5020–5029, apetito específico 5030–5039, instinto 5040–5049, olvido 5050–5059 y extinción con elección **5080–5089**.

## Decisiones del autor sobre el cierre (13 y 14/12/2026)

- **El linaje sale del cierre y va a la fase 4** (13/12/2026, PR #33). Las dos tareas no vistas candidatas (LavaCrossingS9N3 y LavaGapS6) dan 0 % sin manual y entre el 98,5 % y el 100 % con manual: no cumplen el criterio [10 %, 90 %] fijado antes de medir. El bloque 3110–3119 sigue sin usar.
- **R7 se aplaza a la fase 3** (ver arriba).
- **Juicio de la regla 5b, fijado antes de medir:** una sola vez, con el instrumento de 0d. Pasa si la rama mantiene en las pruebas animales los mismos veredictos que `main` y cada firma que en `main` da «aparece» conserva al menos el 50 % de su magnitud (umbral fijado el 13/12 conociendo las cifras del instrumento antiguo, entre el 45 % y el 72 %), y si en MiniGrid 89–92 ninguna tarea es INFERIOR frente a `5048a0e`. La ventaja del instinto de la cámara no cuenta como prueba (F1-12). Si DoorKey-5x5 sin manual sale NO CONCLUYENTE o INFERIOR, o si la regla no pasa limpia, no se fusiona y la fase se cierra con F1-8 como excepción.
- **Limitaciones que dirá el informe de cierre:** R3 y R4 quedan validadas en un solo mundo, el laboratorio, porque la ventaja del instinto de la cámara tiene un falso positivo (F1-12); la recuperación espontánea, solo en la cámara (F1-14).

## Hito de decisión (fijado el 10/12/2026, para el 17/12/2026)

IdA, **sin asistir**, adquiere una conducta por sus propios mecanismos y la extingue, en **dos mundos distintos** (el laboratorio de MiniGrid y la cámara operante), **con el mismo código**: las firmas de adquisición y de extinción aparecen, y desaparecen con la ablación del mecanismo. La recuperación espontánea se mide, pero no forma parte del hito.

- Si se cumple: el enfoque tiene base y el modo rápido queda validado.
- Si no se cumple, ni con la libertad del modo rápido: se replantea el enfoque, no solo el método. Lo decide el autor.

**Resultado (10/12/2026): cumplido.** En el laboratorio de MiniGrid y en la cámara operante, con el mismo código, IdA sin asistir adquiere (0,625 y discriminación 1,0) y extingue (0,379 y 0,654); sin R11 o sin el primer contacto desaparecen las firmas. En la cámara aparece además la recuperación espontánea (0,372 · 0,299), que desaparece sin R2 mientras la extinción sigue (la disociación de Bouton). Las variantes reservadas (5000–5009 y 5020–5029) pasan. Límite: demuestra independencia del mundo, del espacio y del cuerpo, no de la tarea. Informe: `datos/evaluacion/fase1_bloque1/`.

**Revisión (14/12/2026).** La adquisición del laboratorio (frente al azar) y la discriminación de la cámara no separaban aprender de responder a lo nuevo: la primera ya era «libre» para el control de habituación, y la segunda dependía de que la palanca estuviera siempre y el dispensador solo en las ventanas. Lo demostrado el 10/12 era la conducta sensible al efecto (el contraste de extinción y su ablación). El paso 0d midió la adquisición por elección, con nulos simétricos: IdA adquiere en los dos mundos (+0,55 y +0,99; variantes reservadas 5070–5079 y 5080–5089: +0,46 y +1,00), y la firma desaparece sin R11 y sin el primer contacto. El hito queda cumplido con un instrumento válido. Informe: `datos/evaluacion/fase1_paso0d/`.

## Ramas aparcadas (sin fusionar)

| Rama | Paso | Por qué no se fusionó | Se retoma en |
|---|---|---|---|
| `conducta/linaje-l2c` | L2c, parte A (lo heredado vuelve a probarse) | No pasó su puerta (DoorKey 152 frente a 169, Unlock 46 frente a 85); cambio de contabilidad en 31h sin explicar | Fase 1, paso 3 |
| `conducta/linaje-l2b` | L2b (primer intento de arreglar la herencia en DoorKey y Unlock) | Parado: la ablación mostró que la causa son los requisitos heredados con incertidumbre 0, que L2c trata | Material de la fase 1, paso 3 |
| `conducta/testimonio-meta` | M (la meta sin plan abre la búsqueda de los medios) | KeyCorridorS3R2 con manual INFERIOR (−5,8 pp) | Fase 3 (R8) |
| `conducta/meta-m2` | M2 (arreglo del coste de M) | La premisa de frustración era falsa; parado | Fase 3 (R8) |
| G4b | Resolutor de MemoryEnv | Es un resolutor de tarea, no un mecanismo general | No se fusiona; referencia para la fase 2 |
| `conducta/frontera-plan` | 5b (la frontera cede ante un plan) | Idéntica a `main` en S3R2; Crafter no cumple D17 | No se retoma |
| `conducta/f1-8-primer-contacto` | 5b (la prueba de lo nuevo crece con la privación, F1-8) | No pasó su juicio (14/12/2026): en el laboratorio, la adquisición conserva el 38 % de su magnitud y la flexibilidad del instinto se invierte (+0,40 → −0,25); cambian cuatro veredictos | Fase 3: el primer contacto como probabilidad por unidad de tiempo que crece con la urgencia |

## En paralelo (baratos, sin bloquear)

- **Sensibilidad al arquetipo:** se vigila que no caiga hacia 0 de una versión a otra; se mide en cada cierre de fase.
- **JSON de MiniGrid del otro PC:** subir desde `F:\code\IdA` los de G1, G2 y B14.
- **Snake:** T1 (revisión en tiempo real) y T2 (MiniGrid en tiempo real), según PENDIENTES.

## Horizonte (sin fecha)

Fase 2 (memoria), fase 3 (anticipación), fase 4 (individuos y linajes) y los informantes, según [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md). Más allá: BabyAI (lenguaje), gemelo digital de una habitación y robot ([`VISION.md`](VISION.md)). Las ideas de VISION, sección 8, se consultan al diagnosticar y diseñar; no son pasos.

## Reglas de trabajo

- **Cada paso, una rama;** a `main` solo con su puerta cumplida y la autorización del autor.
- **Reparto:** Flash ejecuta y mide, y copia documentos aprobados; no redacta diseño ni interpreta resultados. Opus diseña dentro de lo fijado e implementa. El arquitecto director redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Validaciones de verdad:** semillas que no se han mirado, revisiones ciegas y la comprobación del autor. La coincidencia entre agentes de la misma familia da confianza en el razonamiento, pero no es una validación independiente.
- **Atribuir con datos:** cuando una diferencia admite dos explicaciones, se mide la que las separa antes de escribirla como causa.
- **Política de datos (6/12/2026):** episodios en .json.gz; resúmenes sin comprimir. Durante una medición, los datos van a la carpeta temporal y se copian al repositorio al final.
