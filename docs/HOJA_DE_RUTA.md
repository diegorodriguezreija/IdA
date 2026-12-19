# Hoja de ruta de IdA

> **Este documento manda sobre el orden de trabajo.** Si otro documento da otro orden, manda este. El rumbo a medio plazo (fases, reglas del conocimiento y pruebas animales) está en [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), y cada paso de esta hoja dice a qué fase y a qué regla sirve. El *qué* y el *cómo* de cada decisión siguen en [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md); las tareas abiertas, con su detalle, en [`PENDIENTES.md`](PENDIENTES.md); las puertas, en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) (modelo ligero: apartados 8 y 9).
>
> Reescrita en la limpieza de la documentación (8/12/2026). La hoja anterior, con el detalle de la fase B, G4a, G5, el linaje y T, está en [`historico/HOJA_DE_RUTA_FASE_B_G5.md`](historico/HOJA_DE_RUTA_FASE_B_G5.md). Se actualiza al cerrar cada paso.

## Dónde estamos

- **Cifras vigentes:** [`RESULTADOS_VIGENTES.md`](RESULTADOS_VIGENTES.md). Crafter, evaluación reservada 20,74 % por semilla (20,80 % con todos los episodios); MiniGrid, evaluación reservada de G5; linaje, evaluación reservada (aprende a evitar la lava, corrige el hecho falso y transfiere; la herencia empeora DoorKey y Unlock).
- **Hecho y en `main`:** fase B de MiniGrid (G1–G3, frustración, exploración y M6), G4a, G5, el linaje (L1, L2 y L3), T (lo demostrado manda sobre el manual) y la herencia de control; la fase 1, el modelo de conocimiento (R11, R2, el apetito específico, R3 y R4, R10 y el instrumento de adquisición por elección), cerrada el 14/12/2026.
- **Ahora:** fase 2 (la memoria), paso 0: el sueño, la consolidación y la memoria de lo visto, a Componentes, sin cambio de conducta. La fase 1 se cerró el 14/12/2026, con F1-8 como excepción ([`datos/evaluacion/cierre_fase1/INFORME.md`](../datos/evaluacion/cierre_fase1/INFORME.md), sección 6).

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
- MiniGrid: desarrollo 31–32; control de humo con la semilla 31 (PUERTAS 8.4); pareja de validación solo si el director la pide, siguiente sin usar **65–66** (61–62, gastadas en la validación del paso 5b; 63–64, en el paso 0c de la fase 2); fin de fase **85–88**; **89–92** sin usar (la regla 5b no llegó a medirse ahí); evaluación reservada del linaje **3110–3119**, aplazada a la fase 4.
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

## Punto de control (15/12/2026)

**Lo que se persigue.** Reunir, como mecanismos generales, los que en la biología hacen florecer la inteligencia de los mamíferos; las cifras solo comprueban que un mecanismo funciona. Secuencia ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), sección 5): fase 1, el modelo de conocimiento (**cerrada** el 14/12/2026); fase 2, la memoria (**en curso**); fase 2b, el contexto y la generalización entre clases; fase 3, la anticipación; fase 4, individuos y linajes; después, los informantes.

**Lo que dejó la fase 1.** Validados con firma, ablación y variante reservada: R11 (adquiere en los dos mundos, medido por elección), R2 (extingue en los dos mundos; la recuperación espontánea, solo en la cámara), el apetito específico, R3 y R4 (solo en el laboratorio, por F1-12) y R10 (el olvido con ahorro). Abierto: F1-8 (a la fase 3), F1-11 (a la fase 4), F1-12 (por decidir), F1-13 y F1-14 (a la fase 2, paso 0b), R7 (a la fase 3) y el linaje 3110–3119 (a la fase 4).

**Dónde está la fase 2.** Paso 0, hecho (PR #38). Paso 0b: diseño aprobado (v2, con condiciones); la implementación de la respuesta demorada, en curso; el ahorro v2, F1-14 y la línea base de Crafter, pendientes y antes del paso 2. Después: lo apagado (paso 1), la memoria de trabajo con el hito (paso 2), la memoria episódica (paso 3), la consolidación por relevancia (paso 4) y el cierre (paso 5).

**Próximos puntos de control:** el informe de la implementación del paso 0b (si IdA de `main` puede hacer la prueba y si la validación en el mundo reproduce las simulaciones); el cierre del paso 0b; el paso 1 (si E1, E5 o E6 ya dan algo de memoria de trabajo); y el hito de la fase 2.

**Riesgos principales:** que IdA de `main` no pueda usar el aparato; que el efecto en Crafter quede por debajo de lo detectable (el 71 % de las muertes son por zombis); y que una memoria de trabajo general sea cara por latido en los mundos rápidos.

**Decisiones del autor (15/12/2026):**
- **Instrumento y mecanismo.** Desde el paso 1 de la fase 2, ningún paso de conducta abre un instrumento nuevo salvo que lo exija su hito: se reutilizan los que hay. Si un paso necesita uno, va en un paso propio y acotado (un diseño con parada y una implementación). Cada cierre de fase informa de cuántos pasos fueron de instrumento y cuántos de mecanismo. El esfuerzo principal del proyecto son los mecanismos.
- **Constantes del organismo en un registro único.** Antes de la fase 3, un paso de limpieza sin cambio de conducta (equivalencia como puerta) reúne en un solo sitio las constantes del organismo, cada una con su nombre, su valor, su Componente y su razón biológica. Son iguales en todos los mundos. Lo propio de cada mundo sigue en su Perfil (nicho y cuerpo), y un umbral cognitivo solo puede variar por mundo si se justifica como adaptación de nicho (D22) y queda declarado en el Perfil. El registro es también el sitio donde el arquetipo modulará los rasgos (HOJA_MEDIO_PLAZO, 5.0, punto 4), y la fase 3 convertirá parte de esas constantes en dependientes del estado.

## Fase 2 · La memoria (plan aprobado por el autor el 14/12/2026)

Objetivo ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), sección 5): memoria de trabajo con capacidad limitada, memoria episódica y consolidación por relevancia, diseñadas para decidir qué pasa al legado. **Prueba central: la respuesta demorada** (Hunter, 1913; Funahashi, Bruce y Goldman-Rakic, 1989), en los dos mundos. La igualación demorada pasa a la fase 3: exige una regla condicional (elegir según la muestra), y R11 aprende un valor por verbo y clase, sin contexto (`alimentarse.py:126`).

**Punto de partida (código, 14/12/2026).** IdA recuerda un solo lugar por clase, el último visto, sin decaimiento (`Lugares.registrar_donde`, llamado desde `core/latido.py`). En la cámara no recuerda la ranura: la ubicación es constante. Lo que construye la fase se justifica por su función (recordar más de una posición de la misma clase, y el «dónde» en un mundo sin espacio), no por imitar una curva: no se fabrica un decaimiento para que la curva de demora baje.

**Dos clases de «dónde».** Dónde está algo ahora: memoria de trabajo, de capacidad limitada, que se queda vieja pronto y se desplaza por lo que pasa durante la espera. Dónde suele haber algo: conocimiento de lugares consolidado con la experiencia (la parcela de forrajeo, no la presa concreta). La consolidación por relevancia (paso 4) es el paso de lo primero a lo segundo, y decide qué pasa al legado: heredar dónde suele haber algo tiene sentido; heredar dónde estaba la vaca de ayer, no. `registrar_donde` no es ninguna de las dos: la memoria de trabajo del paso 2 lo absorbe o lo sustituye. No se arregla con una lista de casillas por clase.

| # | Qué | Prueba | Estado |
|---|---|---|---|
| 0 | El sueño y la consolidación (`Memoria.consolidar` y `consolidar_dia`, llamados desde `vivir`) y la memoria de lo visto (`registrar_donde`, en `latir`), a Componentes. Sin cambio de conducta (HOJA_MEDIO_PLAZO, 5.0.2) | Equivalencia idéntica; registros del laboratorio idénticos a los de `main` | Pendiente |
| 0b | Instrumentos, sin cambio de conducta: la respuesta demorada en los dos mundos (en la cámara, el cuerpo entrega la ranura como «dónde», preferiblemente por `Cuerpo.ubicacion_de`, como la cuadrícula; D22); nulos sintéticos (sin memoria, y uno con un lugar por clase como IdA hoy) y un positivo; el arreglo de la firma del ahorro (F1-13); la recuperación del laboratorio con la elección (F1-14), si es barata. Línea base de IdA. En Crafter, con datos de `main`: la potencia de la duración de la vida, cuántas vidas llegan al límite de pasos y las medidas de diagnóstico | Puertas del instrumento | Parte 2 hecha (el ahorro v2 y la línea base de Crafter, `mundo/ahorro-crafter`; F1-14 sigue pendiente). Parte 1: el instrumento de la respuesta demorada pasa sus puertas, pero IdA de `main` no completa las muestras (B1 parado). El diagnóstico (`datos/evaluacion/fase2_paso0b/DIAGNOSTICO.md`, rama `mundo/respuesta-demorada`) encuentra dos defectos generales de IdA: pasos 0c y 0d. **Sobre `main` (17/12/2026, encargo 23):** el instrumento, fusionado sobre `main` `bee7898` (`60e0660`, rama `mundo/respuesta-demorada-sobre-main`); R0 idéntico sobre el `main` nuevo (3220/3220 vidas, 10 por prueba y semilla); el piloto de P2c vale por identidad (60/60 vidas, `datos/evaluacion/fase2_paso0b/sobre_main/`); el aparato, ajustado (`a55358b`: alimentación 20, ventanas k × p90 + c: cámara (7, 4), laboratorio (26, 8)); siguiente: B1 y B2, empezando por la comprobación del instrumento con 5 réplicas. **B1 (17/12/2026, encargo 25, rama `medicion/rd-b1`; `datos/evaluacion/fase2_paso0b/sobre_main/INFORME_B1.md`):** la comprobación del instrumento ajustado cumple (34 veredictos de 34, en 5 de 5 réplicas y en los dos mundos); B1 (`main` `c6ad37b`, 120 vidas por mundo) **para en la cámara**: anulados > 20 % en (1,0), (1,4), (1,D_L) y (2,4), entre 25,8 y 41,2 %; el laboratorio cumple (anulados ≤ 4,4 %, omisiones ≤ 0,6 %). K_R,med de `main`: −0,02 en la cámara y 0,00 en el laboratorio. La causa, trazada con 120/120 vidas idénticas: el vacío H1 con el valor de COMER inhibido por los errores de la respuesta (0,30) y el resorteo cada 6 latidos frente a ventanas de 11 y 18 pasos. M_A y M_O no se han calculado (B1 para). F2-3 cerrado: la condición asistida no existe en la extinción con elección, y `laboratorio.py` la rechaza. Siguiente: decide el autor sobre la cámara (no hay más iteraciones de encaje); después, el paso 2 (con lo apagado dentro) y el hito. **Decisión del autor (17/12/2026):** el hito de la fase 2 se juzga en el laboratorio de MiniGrid. La cámara para por una causa aritmética y conocida, no de ajuste: los errores de la respuesta devalúan W por la ley del efecto (R11 aprende un valor por verbo y clase, sin contexto; `alimentarse.py:126`). Con el resorteo cada τ = 6 latidos, ninguna ventana compatible con el tope p90 ≤ D_L evita el 12 % de muestras sin recoger. La cámara se sigue midiendo como predicción secundaria (información, no puerta), fijada antes de medir: si la rama recuerda, se equivoca menos, devalúa menos W y en la cámara anula menos ensayos que `main` y mantiene más alto el valor de W. B2 (M_A y M_O) se calcula para el laboratorio antes de que exista ninguna rama con mecanismo |
| 0c | **La navegación con el mapa cambiante.** Cuando una casilla recordada cambia de clase, el mapa se marca como cambiante y el motor solo gira, sin avanzar; si dos casillas empatan como mejor paso, el empate cambia de lado al girar y el agente se queda girando (`motor.py:153-159`, `mapa_local.py:75-79`). Aparece también en Dynamic-Obstacles-8x8 (17 de 18 aproximaciones fuera del eje; mediana de 20 pasos frente a 9). Arreglo: deshacer el empate de forma estable (persistencia), sin quitar la prudencia del modo cambiante | Eficiencia de las aproximaciones en Dynamic-Obstacles, con su éxito y sus muertes por choque como no inferioridad; equivalencia idéntica donde no se entra en el modo cambiante; regresión mínima de la fase 1 | Pendiente |
| 0d | **Las decisiones por encuentro, a una tasa por unidad de tiempo** (adelantado de la fase 3; es el rediseño del primer contacto de F1-8). Hoy el hábito y el primer contacto sortean una vez por encuentro y mantienen el resultado mientras la cosa siga a la vista, con la clase como clave (`alimentarse.py:92-115`): tras la primera comida, un «no» bloquea todas las cosas de esa clase durante el encuentro entero. Pasa en todo aprendizaje sin manual (en la elección del paso 0d falla el 42 % de los encuentros tras la primera comida). Diseño con parada: la clave del sorteo (por objeto o por clase, justificada) y la escala de la tasa, con un criterio independiente fijado antes y nunca calibrada con el piloto; fundamento: la tasa de respuesta crece con el valor del refuerzo (Herrnstein, 1970) | Regresión de las pruebas de la fase 1 (mismos veredictos y al menos el 50 % de cada magnitud); el vacío medido en la elección, con umbral fijado antes; DoorKey-5x5 sin manual no inferior a `main` (si empeora, el paso no pasa); control de humo | **Hecho, sin fusionar** (rama `conducta/tasa-por-latido`, `aa84e6d`; informe `datos/evaluacion/fase2_paso0d/INFORME.md`). El «no» caduca a los τ = 6 latidos dentro de un encuentro continuo (renovación); idéntico a `main` en encuentros de τ latidos o menos. Pasan todas las puertas: P2c, previos de la cámara anulados sin candidatos con alimentación 20, 0/480 (`main`, 74/480); P3, mismos veredictos y magnitud mínima del 80 %; P4, DoorKey-5x5 idéntico a `main` (65–66 sin gastar) |
| 1 | Lo apagado (E1, E5 y E6): cada uno se enciende y se juzga con estas pruebas; el informe dice por qué servía o no | Respuesta demorada, ahorro | Pendiente |
| 2 | La memoria de trabajo: almacenes de lo activo indexados por la pieza que los evocó (idea g), válidos para cualquier pieza; capacidad limitada y desplazamiento | **Hito**; en Crafter, la medida del aprovechamiento (la duración de la vida y la Score con Holm), después del laboratorio | Pendiente. **Nota (17/12/2026, decisión del autor tras la parada del hito de la iteración 2, antes de medir):** se deshace el recorte anterior de esta fila. El lector del índice por relación (F2-5) entra en este paso; el hito vuelve a demostrar la memoria de lo reciente y valioso, también de lo que no se ve; la medida del aprovechamiento en Crafter vuelve a este paso, después del laboratorio y de noche (`datos/evaluacion/fase2_paso2/DISENO.md`, H.13). **Nota (18/12/2026, iteración 3 excepcional, «opción B», decisión del autor antes de medir; DISENO, H.14):** la memoria sesga la competición entre candidatos (orden, v + (1 − v)·a) y no sube el valor con el que se decide responder (umbral, v); decae con τ = 150 latidos (cota superior). Previsión: identidad con `main` en las pruebas de la fase 1 con una sola fuente; **ninguna excepción de veredicto** en la regresión (se retira la de la adquisición de la cámara); la predicción secundaria de la cámara probablemente desaparece (se mide como información). Predicción del hito: ΔK_R ≈ +2,2. El aprovechamiento en Crafter, si todo cumple, con una línea base de `main` nueva (`main`, la rama y la ablación: 9 ejecuciones de 230 000 pasos), con las puertas del paso 0b (§6.3): la duración de la vida, Wilcoxon bilateral α 0,01, con la Score como no inferioridad. **Estado (18/12/2026, opción B; `datos/evaluacion/fase2_paso2/INFORME.md`, §11):** pasan los pasos 1 a 10 del orden: P1 y (e); identidad con `main` en las 18 pruebas de la fase 1 y en los 8 resúmenes de la regresión; hito ΔK_R +2,467; variante reservada 5090–5099 (gastada) +2,442 con (c); humo. **Hito cumplido** (rama `conducta/memoria-trabajo`, código de `5f02700` y `62b7332`; informe `datos/evaluacion/fase2_paso2/INFORME.md`, §11). **Crafter (18/12/2026, paso 11, §11.17): SIN MEJORA.** Semillas 31–33, 230 000 pasos, `main` `38412e0` frente a la rama; vida, razón de Hodges–Lehmann 1,000 (0,983–1,015), p 0,914; Score, Δ +0,073 pp (−0,312, +0,476), p 0,720; las dos no inferiores; ninguna mejora con Holm; ningún logro cambia; 0 latidos cortados. La atribución no aplica y la ablación real no se lanzó. Zombis, 69,8 % de las muertes (`main`, 69,2 %). Diferencia mínima detectable con la desviación de `main`: 4,0 %. Sin fusionar |
| 3 | La memoria episódica: qué, dónde y cuándo (en la cámara, «dónde» es la ranura) | Por fijar en su diseño | Pendiente |
| 4 | La consolidación por relevancia (ideas d e i), en vigilia y en el sueño: de dónde está algo a dónde suele haber algo, y qué pasa al legado | Disociación entre demora corta y larga (McGaugh) | Pendiente |
| — | **La pradera** (19/12/2026; sustituye al «campo de forrajeo» de la sección de reglas de medición): mundo grande y disperso; la comida se concentra en zonas fértiles junto a los ríos, las manchas de bayas se agotan y se reponen, y los lobos bajan a beber al río, lo que obliga a no quedarse siempre en las zonas fértiles (el «paisaje del miedo», Laundré, Hernández y Altendorf, 2001, *Canadian Journal of Zoology*, 79(8), 1401–1409; decisiones bajo riesgo de depredación, Lima y Dill, 1990, *Canadian Journal of Zoology*, 68, 619–640); vidas largas, con día y noche (para la consolidación en el sueño del paso 4). Primera versión: bayas, agua y lobos; las presas que se mueven, más adelante. Reglas: la especificación la escribe el revisor con parámetros de la literatura ecológica (reposición de las manchas, ritmo de los depredadores, teorema del valor marginal de Charnov, 1976, *Theoretical Population Biology*), la aprueba el autor y se congela antes de la primera ejecución de IdA; el director no la ve antes de congelarse; las predicciones, en el panel ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), 5.0). Se construye en paralelo a los pasos 3 y 4, en su propia carpeta; la medición del mecanismo, en el cierre | Medida principal en la fase 2: eficiencia del forrajeo (comida por paso, tiempo hasta encontrar comida tras agotar una mancha), con una presión de depredadores moderada, comprobada con un piloto de `main` antes de congelar (para que los lobos no tapen la memoria, como los zombis en Crafter) | Especificación congelada en `docs/propuestas/pradera.md` (commit `3467b9cb`). Aclaración del autor (19/12/2026), fuera del documento congelado: sin manual; "el Perfil de Crafter" se refiere solo a las necesidades y sus escalas. La calibración del piloto y la congelación final de la configuración, después (sección del piloto de la especificación) |
| 5 | Cierre de la fase | MiniGrid 89–92; Crafter 125–131; regresión de las pruebas animales de las dos fases; MemoryS7 como información; el panel de rendimiento y su puerta ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), 5.0) | Pendiente |

**Pregunta abierta (16/12/2026):** en la línea base B1, la cámara anula entre el 36 y el 50 % de los ensayos de prueba aun con la creencia ya formada, cuando el hábito ya no decide. Hay una hipótesis del agente, sin verificar, en el `DIAGNOSTICO.md`. Se mira al repetir el piloto, después de los pasos 0c y 0d. **Respuesta (17/12/2026, encargo 25, `datos/evaluacion/fase2_paso0b/sobre_main/INFORME_B1.md`, §4):** con el aparato ajustado, la creencia no está formada (confianza neta < 0,5 en el 100 % de los anulados; 0,30 de media desde el ensayo 13) y el hábito sí decide. La inhibición aparece al empezar las respuestas (0 → 0,78), lo que apoya la hipótesis del DIAGNOSTICO, aunque no se ha seguido error a error. Los anulados (38–41 % con carga 1 y 26 % con carga 2) siguen el número de resorteos de 6 latidos que caben en la ventana. **Resuelta (17/12/2026):** la causa está en `INFORME_B1.md` (el valor de W inhibido por los errores y el resorteo cada τ latidos).

**La respuesta demorada (lo concreta el paso 0b):**
- Las demoras y las cargas se intercalan al azar dentro de cada vida, no en bloques, para que el hambre y la práctica no se confundan con la demora.
- Todas las cubiertas son de la misma clase, porque R11 aprende por clase. Las posiciones correctas se reparten de forma uniforme.
- En el laboratorio, durante la espera, IdA vuelve a una posición y un rumbo fijos, contra la mediación conductual que encontró Hunter. Las posiciones quedan a la misma distancia del punto de partida, o la distancia se registra.
- Interferencia proactiva: entre los errores, la proporción que va a la posición del ensayo anterior, frente a la esperada si los errores se repartieran al azar entre las posiciones equivocadas.
- Los nulos validan el instrumento; el hito se juzga frente a IdA de `main`, con vidas pareadas.

**Hito de decisión de la fase 2 (fijado el 14/12/2026).** IdA, sin asistir y con el mismo código, en la respuesta demorada de los dos mundos:
- (a) acierta con carga 1 y demora 0;
- (b) con carga de 2 o más posiciones de la misma clase, recuerda más posiciones que IdA de `main` con vidas pareadas, por encima de un umbral fijado en el paso 0b con sintéticos;
- (c) la capacidad limitada se ve: a partir de cierta carga, el acierto desciende. El límite lo fija el diseño, justificado por el coste y por la selección de lo relevante, no la prueba;
- (d) lo cumple el mecanismo general de la fase (almacenes de lo activo indexados por la pieza que los evocó, idea g), válido para cualquier pieza; no vale un parche de la memoria de lugares;
- (e) la firma desaparece con la ablación de la memoria de trabajo;
- (f) pasa la variante reservada.

**Modificación (17/12/2026, decisión del autor):** el hito se juzga en el laboratorio de MiniGrid; la cámara, como predicción secundaria (ver la fila 0b). La validación en dos mundos queda como deuda de la fase 3.

La curva de demora y la interferencia proactiva se informan; cuentan como firma si salen de la función (el desplazamiento), no si se fabrican. Si el hito no se cumple con libertad de diseño, se replantea el enfoque, y lo decide el autor.

**Dónde se demuestra y dónde se aprovecha.**
- Se demuestra en las pruebas animales de los dos mundos, con firma, ablación y variante reservada.
- Se aprovecha en Crafter: el mecanismo debe funcionar allí y mejorar la supervivencia o la Score. La puerta, como siempre, es el control sin herencia no inferior. Medida principal del aprovechamiento: la duración de la vida en pasos, con la Score como no inferioridad, con su potencia (y su análisis, si hay techo) fijados en el paso 0b antes de medir el mecanismo. La ablación también en Crafter: si la mejora no desaparece sin el mecanismo, no se debe a él.
- Diagnóstico en Crafter, para ver el mecanismo funcionando y no solo su efecto: el recorrido para beber o comer con sed o hambre; el tiempo con sed o hambre altas; las veces que va directo a un recurso recordado frente a buscar; y las veces que vuelve a una mesa o un horno ya construido en vez de construir otro.
- Con herencia, como información (F1-11).
- MiniGrid y el ajedrez comprueban que no se empeora.
- Es un mecanismo general y bioinspirado, no diseñado para Crafter: que funcione en Crafter es una consecuencia, no el criterio de diseño. Los hechos del motor de Crafter (cómo reaparecen las criaturas, el radio en que se actualiza el mundo) sirven para interpretar lo que se mida, nunca como conocimiento previo de IdA.

**Método (lecciones de la fase 1):**
- Instrumento antes que mecanismo, con nulos que imiten a IdA sin el mecanismo.
- Cada prueba explica por qué no confunde con memoria la novedad, la latencia del primer contacto, el horario de presentación y el hambre como reloj de MiniGrid.
- Elección con contrabalanceo por vida, no comparación con el azar.
- Criterios con cifras, y margen y potencia comprobados antes con sintéticos.
- Montable en los dos mundos antes de fijar la prueba.
- Variantes reservadas desde el bloque 5090, escaneado antes.
- Toda puerta de la fase incluye la regresión de las pruebas de la fase 1 con umbral fijado.
- Dos iteraciones como máximo; después entra el revisor.
- Antes de fijar los parámetros de un aparato, un piloto con IdA de `main` en la parte que no exige memoria (minutos de máquina). La privación se calibra por la conducta: la mínima con la que IdA trabaja de forma fiable.
- Presupuesto de medición. Dentro de un paso: la potencia y los veredictos de un instrumento, con simulación a nivel de ensayo; la validación en el mundo, con 5 réplicas de los sintéticos clave (al menos 4 de 5); el mecanismo, en los dos mundos con las semillas 31 y 32 y las vidas que pida la potencia; la regresión, con equivalencia y hashes si no cambia la conducta, o solo con la extinción con elección en los dos mundos (60 vidas) si cambia; Crafter, con un control de humo. La medida completa, las variantes reservadas y la regresión de todas las pruebas, solo en el hito y en el cierre. La línea base de `main` se mide una vez y se reutiliza mientras `main` no cambie de conducta. Se para en el primer fallo; ningún paso sube las vidas después de ver un «sin potencia»; un paso no debería pasar de 1–2 horas de máquina. (Reglas operativas y organización vigente desde el 17/12/2026: ver la sección siguiente.)
- Un agente por carpeta, siempre: cada sesión trabaja en su propia copia (worktree), y se actualiza a la última versión de su rama antes de empezar.

**Semillas de la fase 2:** desarrollo 31–32 (Crafter 31–33); pareja de validación de MiniGrid: 63–64, gastada en el paso 0c, iteración 2 (solo N2', Dynamic-Obstacles-8x8); la siguiente libre, **65–66** (comprobado en las cabeceras de `datos/` y en las ramas remotas el 16/12/2026; sigue sin gastar tras el paso 0d, cuya P4 pasó por identidad); bloque de Crafter por paso 122–124; variantes reservadas desde 5090 (5090–5099, gastadas en el paso 2, opción B, el 18/12/2026; la siguiente libre, 5100); fin de fase, MiniGrid 89–92 y Crafter 125–131.

### Reglas de medición y organización (17/12/2026, aprobado por el autor)

**0. El principio.** El ahorro sale de **medir** menos y mejor, no de pensar menos. Se mantienen el diseño con parada, las revisiones y las puertas fijadas antes. Hasta el cierre de la fase, cada paso mide lo mínimo para validar su mecanismo; las mediciones extensas, en el hito y en el cierre. El paso 0d es el modelo: todas las puertas a la primera y unos 70 minutos de máquina. Objetivo: un paso típico, en 1–2 horas de máquina.

**1. Reglas de medición de los pasos (hasta el cierre de la fase):**
- **a) Identidad antes que medida.**
  - Si un cambio no toca el camino de una prueba, no se mide: se demuestra la identidad.
  - La identidad se demuestra **ejecutando** (hashes de las trayectorias, o el arnés de equivalencia e invariancia), no solo razonando sobre el código. Lección de F2-2 en el 0d: el inventario hecho razonando se dejó el mundo de archivos, y lo detectó la ejecución. El azar es compartido: una extracción de más cambia cosas lejanas.
  - Una puerta que el diseño declara de antemano que se cumple por identidad no es una desviación. Solo lo es si se decide después de fijar las puertas, y entonces la aprueba el autor (el P4 del 0d se aprobó en la segunda parada, antes de medir).
- **b) Regresión de la fase 1:** solo de lo afectado según el inventario del diseño. Las demás pruebas, por identidad (regla a).
- **c) Medición secuencial con parada fijada antes:** etapas de 30, 60 y 120 vidas.
  - Los límites salen de **una** tabla única: O'Brien-Fleming para parar por éxito y un límite de futilidad para parar por fracaso. Cubre los veredictos «aparece», «no aparece» (equivalencia) y de no inferioridad, y la versión por etapa de «mismos veredictos y ≥ 50 % de la magnitud».
  - La tabla se calcula una vez, se pone en `herramientas/laboratorio_estadistica.py` y se valida por simulación antes de su primer uso.
  - Nunca se amplía por haber visto un resultado que no gusta: solo según la regla.
  - Estado: **PENDIENTE DE CONSTRUIR**. La construye el primer paso que la necesite, como parte de su encargo; hasta entonces, tamaño fijo.
- **d) `main`, una vez por versión.** Los resultados de `main` se guardan y se reutilizan mientras no cambie la clave: el hash de `main`, el de la herramienta que mide, sus opciones y la especificación de la prueba.
- **e) Crafter, mínimo en los pasos:** en cada paso que cambie la conducta de Crafter, el control de humo estándar de [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) 8.4 (modificado el 17/12/2026). Las ~2 400 vidas, solo en el hito y en el cierre.
- **f) Control de humo:** no se puede relajar sin declararlo (en el 0d, P5 pedía «unas pocas vidas», menos que 8.4, y se corrigió antes de fusionar).
- **g) Sintéticos:** 100 réplicas solo al validar un instrumento nuevo; en los pasos, 5 réplicas para confirmar que no se ha roto nada.
- **h) Horario:** las mediciones largas, de noche y en lote; el día, para diseñar y revisar.

**2. Organización del resto de la fase:**
- **Pasos 1 y 2 unidos.** La pregunta de lo apagado (E1, E5 y E6) va como comprobación rápida dentro del diseño del paso 2: se enciende, se mide con el piloto y, si no basta, se escribe lo nuevo, con la conclusión escrita (regla 5.0). La puerta que decide si lo apagado basta se fija **antes** de mirar el piloto.
- **MiniGrid grande** (`KeyCorridor` S6R3, `ObstructedMaze`, `LockedRoom`, `MultiRoom`): descartado en esta fase.
- **Campo de forrajeo** (fuentes iguales que se agotan y se reponen, vista parcial, vidas largas): solo se decide en el paso 4, si hace falta para la consolidación. Nada nuevo hasta entonces. **Nota (19/12/2026):** sustituido por **La pradera** (ver la tabla de la fase 2).
- **Análisis de muertes en Crafter** sobre la línea base C2 (zombi durmiendo, de noche, sobre hierba; tiempo en la hierba de noche): lo puede hacer un agente en paralelo, en otra carpeta; es para interpretar, no para diseñar.
- **Revisiones:** se mantienen. Se pueden sumar arquitectos con ángulos distintos (método y estadística; biología y arquitectura). El director propone, los revisores opinan por separado y el autor aprueba.

**3. Camino hasta el hito:**
merge del 0d (tras la traza de F2-2 y el control de humo estándar de Crafter) → regenerar las referencias desde `main` → actualizar y fusionar el instrumento de la respuesta demorada sobre `main` → comprobar por ejecución que `main` da las mismas trayectorias del piloto que la combinación de ramas de P2c (unas pocas vidas por mundo, con hash). Si coinciden, el piloto de P2c vale («nivel 20» en los dos mundos) y no se repite; si no, se repite (son minutos) → B1 y B2 (la línea base de `main` y la potencia), con la pregunta abierta de los anulados de los ensayos de prueba de la cámara → el paso 2, con lo apagado dentro → el hito.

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

Fase 2 (memoria), fase 2b (contexto y generalización entre clases), fase 3 (anticipación), fase 4 (individuos y linajes) y los informantes, según [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md). Más allá: BabyAI (lenguaje), gemelo digital de una habitación y robot ([`VISION.md`](VISION.md)). Las ideas de VISION, sección 8, se consultan al diagnosticar y diseñar; no son pasos.

**Infraestructura sin fecha (documentación y observabilidad):** escribir el **vocabulario formal de IdA** (clases, relaciones, requisitos y confianzas como lenguaje documentado) y diseñar el **mecanismo de consulta asíncrona**, condición previa de cualquier informante ([`propuestas/razonamiento_generalidad_biblioteca.md`](propuestas/razonamiento_generalidad_biblioteca.md)).

**Deuda de la fase 3 (17/12/2026): recuperar la validación en dos mundos.** Dos validaciones de fases anteriores se hicieron en un solo mundo, cada una justificada por separado: R3 y R4 de la fase 1 (por F1-12, el falso positivo del instinto de la cámara) y el hito de la fase 2 (por el valor sin contexto). Juntas son una señal. La fase 3 debe recuperar las dos en la cámara: el valor dependiente del contexto debería hacer justa la respuesta demorada de la cámara, y el instinto de la cámara tiene su defecto identificado.

## Reglas de trabajo

- **Cada paso, una rama;** a `main` solo con su puerta cumplida y la autorización del autor.
- **Reparto:** Flash ejecuta y mide, y copia documentos aprobados; no redacta diseño ni interpreta resultados. Opus diseña dentro de lo fijado e implementa. El arquitecto director redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Validaciones de verdad:** semillas que no se han mirado, revisiones ciegas y la comprobación del autor. La coincidencia entre agentes de la misma familia da confianza en el razonamiento, pero no es una validación independiente.
- **Atribuir con datos:** cuando una diferencia admite dos explicaciones, se mide la que las separa antes de escribirla como causa.
- **Política de datos (6/12/2026):** episodios en .json.gz; resúmenes sin comprimir. Durante una medición, los datos van a la carpeta temporal y se copian al repositorio al final.
