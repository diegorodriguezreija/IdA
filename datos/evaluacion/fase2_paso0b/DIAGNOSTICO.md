# Fase 2, paso 0b: diagnóstico de por qué IdA de `main` no completa las muestras de la respuesta demorada

> **Nota del 17/12/2026 (encargo 23):** este documento se fusionó sobre `main` `bee7898` en la rama `mundo/respuesta-demorada-sobre-main`. Sus citas «fichero:línea» son del árbol en que se escribió (`382fd1c`). Desde entonces han cambiado `ida/nucleo/mundo.py`, `ida/s1/reaccionar/estrategias/alimentarse.py`, `ida/sistemas/piezas.py`: para leer esas citas, `git show 382fd1c:<fichero>`. El texto no se ha reescrito.

> Encargo del 16/12/2026. Solo trazas y lectura del código: no cambia IdA, ni el aparato, ni ninguna especificación. Rama `mundo/respuesta-demorada` (`9c0e1c6`), worktree propio `F:\code\tmp\fase2_paso0b\wt_diag`. Solo semillas de desarrollo (31 y 32 y sus derivaciones). Sin merge.

## 0. Resumen

| Hipótesis | Veredicto | En una frase |
|---|---|---|
| **H1, cámara** | **Confirmada y precisada** | Todos los anulados de los previos (67 con alimentación 50 y 74 con 20) son encuentros en los que el **sorteo del hábito** salió «no». Ese sorteo ocurre una vez por encuentro, con p = valor de COMER sobre la clase (0,5 tras la primera comida), y su resultado se mantiene toda la ventana. La creencia no llega al umbral hasta la 3.ª comida, y la W ya probada no se vuelve a probar. |
| **H1, «con más hambre, más anulados»** | **Refutada como efecto del hambre** | El hambre no entra en ese sorteo. 48 de las 60 vidas emparejadas dan los mismos previos con los dos niveles. La diferencia (67 frente a 74) sale de 12 vidas en las que el azar se desincroniza porque `perseguir_metas` solo actúa con la alimentación en 50. |
| **H2, laboratorio** | **Confirmada y localizada** | La W diagonal está a la vista al decidir en el 100 % de las recogidas. La aproximación entra en un vaivén izquierda/derecha en la misma casilla (mediana de 29 vaivenes; ruta mínima, 5 pasos) hasta que `alimentarse` se agota y `seguir_en_movimiento` rompe la simetría (mediana de 42–43 pasos). |
| **Parte 3: ¿general o del aparato?** | **Los dos defectos son de IdA; el aparato los dispara y los encarece** | H2: el mismo vaivén aparece en una tarea real, MiniGrid Dynamic-Obstacles-8x8 (17 de 18 aproximaciones a la meta fuera del eje, con una mediana de 20 pasos frente a 9). Una forma rara aparece en Crafter (1 de 31 tramos hacia el agua). No aparece en las 5 tareas estáticas de MiniGrid (0 vaivenes en 150 episodios). H1: el mismo vacío existe en la extinción con elección de la fase 1 (falla el 42 % de los encuentros tras la primera comida), pero allí cuesta una ventana de 4 pasos y no un ensayo. No existe en las tareas normales de MiniGrid y Crafter, porque el manual declara nutritivo lo que se come. |

## 1. Método

- **Trazadores de solo lectura**, en `diagnostico/`:
  - `traza_camara.py`, `traza_laboratorio.py`, `traza_eleccion_camara.py`, `traza_minigrid.py` y `traza_crafter.py`.
  - Leen la Onda, la memoria y el soma después de cada latido (`Organismo._ctx`, `ida/core/latido.py:117-131`). También leen el registro de sorteos por encuentro de `Alimentarse` (`_encuentros`, `ida/s1/reaccionar/estrategias/alimentarse.py:92-106`).
  - No llaman a nada que consuma el azar (`_sorteo`, `_habito`, `_por_probar`, `elegible`).
- **Comprobación de que la traza no cambia la vida:**

| Traza | Comparada con | Vidas idénticas |
|---|---|---|
| Cámara, piloto | `encaje/piloto` | **120 / 120** (recogidas, anulado y duración de la muestra) |
| Laboratorio, piloto | `encaje/piloto` | **120 / 120** |
| Extinción con elección de la cámara, condición «normal» | Datos de `main` de R0 (`F:\code\tmp\fase2_paso0b\r0\datos_main`) | **60 / 60** (objeto respondido por ensayo) |

- **Condiciones:**
  - Las del piloto del ajuste de encaje (INFORME_parte1, §8.2): solo los 8 previos, la alimentación fijada en 50 o en 20 y una ventana de 2 × D_L.
  - Semillas 31 y 32, 30 vidas por semilla y nivel, plazo lógico 40.
  - 0 latidos cortados en todas las órdenes de este diagnóstico.
  - Código de IdA: el de la rama. Los paquetes base, `ida/cuerpos`, Crafter y el adaptador de MiniGrid son idénticos a `origin/main` (`f0efbb2`): `git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3 ida/cuerpos ida/mundos/crafter ida/mundos/minigrid/adaptador.py` sale vacío.
- **Fecha:** 16/12/2026. Las órdenes están en la sección 7.

## 2. Parte 1: cámara (H1)

### 1a. Los ensayos anulados 2 a 5

`analiza_camara.py` y `auxiliares/encuentros_camara.py`. Primer latido con la W a la vista en cada previo (480 por nivel):

| Ensayo previo | Alimentación 50: anulados | Hábito «no» en los anulados | Alimentación 20: anulados | Hábito «no» en los anulados |
|---|---|---|---|---|
| 2 | 30 / 60 | 30 | 30 / 60 | 30 |
| 3 | 19 / 60 | 19 | 24 / 60 | 24 |
| 4 | 12 / 60 | 12 | 13 / 60 | 13 |
| 5 | 4 / 60 | 4 | 5 / 60 | 5 |
| 6–8 | 2 | 2 | 2 | 2 |
| **Total** | **67** | **67** | **74** | **74** |

**Ningún anulado tiene otra causa.** En el primer latido de los 137 anulados 2–5 (65 con 50 y 72 con 20), el estado es este:

| Variable | Valor en los anulados 2–5 |
|---|---|
| Estrategias que se evalúan para el impulso «hambre» | `alimentarse` es la única de S1 que sirve a «hambre» y tiene objeto. Con alimentación 50, `perseguir_metas` (S3) está activa en 37 de 65 y gana 71 de 3120 latidos (COGER o USAR sobre la W). Con 20, en ninguno. |
| Ganadora en los latidos de muestra | «sin candidatos» en 3049 de 3120 latidos (alimentación 50) y en 3456 de 3456 (20) |
| Confianza de NUTRITIVO de la W | media 0,42, máximo 0,497: **siempre < 0,5** |
| Rasgo `nutritivo` percibido de la W | 0,0 en todos |
| Valor de COMER sobre la W (R11) | media 0,53; con un refuerzo, de 0,35 a 0,50 según el tiempo desde la comida (R10) |
| W probada | sí, en todos |
| Hambre (`Soma.hambre`) / intensidad del impulso | 0,29 / 0,50 con 50; 0,72 / 0,80 con 20 |
| W a la vista | 1 (`cuenco_r`), al alcance y no rechazada |
| Sorteo del hábito de ese encuentro | **«no» en los 137**, el mismo en todos los latidos de la ventana (48 de 48) |
| Sorteo de «olvidado» (volver a probar) | «no» en todos los que lo sortean |

**La condición que falla, en orden** (ruta sin `Apetencia`; la cámara declara una sola necesidad):

1. `Alimentarse.elegible` (`alimentarse.py:317-322`) es falso porque fallan sus cuatro ramas:
   - **No hay comestible al alcance.** Lo comestible es `_nutritivo(o) or _habito(...)` (`alimentarse.py:117-118`, `320`).
     - `_nutritivo` pide el rasgo `nutritivo` ≥ 0,3 (`ida/s1/comun.py:98-99`). Ese rasgo vale `VALOR_NUTRITIVO` solo si la creencia tiene una confianza ≥ 0,5 (`ida/s1/sentir/valoracion.py:72-77`, `103`), y aquí está entre 0,35 y 0,497.
     - La creencia parte de 0,3 y cada comida suma 0,15 × (1 − c) (`ida/nucleo/memoria/proposiciones.py:239-251`, `259-263`): 0,405, 0,494 y 0,570. **Hace falta la 3.ª comida.**
     - `_habito` devuelve el sorteo del encuentro, con p = `valor_accion` (`alimentarse.py:108-115`). El valor sube 0,5 × (1 − neto) con cada comida (`proposiciones.py:473-490`): 0,5 tras la primera.
     - **`_sorteo` decide una vez por encuentro y mantiene la decisión mientras la clave reaparece latido a latido** (`alimentarse.py:92-106`). En la cámara, la clave es la clase (`("habito", "cuenco")`), que está a la vista los 48 latidos de la ventana. Un «no» al abrirse la muestra anula el ensayo entero.
   - **No hay destino por olor:** `_destino_comida` es None porque la cámara no tiene lugares (`ida/mundos/camara/adaptador.py:7-10`).
   - **No hay habituales a la vista:** `_habituales_a_la_vista` solo cuenta lo que está a la vista y fuera del alcance (`alimentarse.py:312-315`), y en la cámara todo está al alcance.
   - **No se prueba:** `_por_probar` exige que la cosa sea nueva (`alimentarse.py:216-220`). La W ya se probó (`Memoria.probada`, `proposiciones.py:576-594`), y `_nueva` solo la vuelve a dar por nueva con un sorteo por encuentro de p = 1 − recuerdo (`alimentarse.py:227-236`), de 0,17 a 0,30. Ese sorteo también salió «no» y se mantiene.
2. Sin estrategia activa, el Tribunal no tiene candidatos y decide ESPERAR, «sin candidatos» (`ida/core/actuar/tribunal.py:36-38`).

**La ley, medida** (alimentación 50 / 20; encuentros con sorteo del hábito):

| Valor de COMER al abrir la muestra | P(«no») observada | 1 − valor medio |
|---|---|---|
| < 0,40 | 0,77 / 0,68 | 0,67 |
| 0,40–0,45 | 0,47 / 0,57 | 0,59 |
| 0,45–0,50 | 0,52 / 0,50 | 0,51 |
| 0,50–0,70 | 0,41 / 0,33 | 0,36 |
| 0,70–0,80 | 0,24 / 0,31 | 0,24 |
| ≥ 0,80 | 0,17 / 0,13 | 0,17 |

- **Un anulado encarece el siguiente.** Con R10, el valor que se recupera decae con el tiempo desde el último refuerzo (`proposiciones.py:382-386`, `443-453`). Tras uno o dos anulados (48 pasos de ventana más el intervalo), el valor de 0,50 baja a 0,35–0,42, y la probabilidad de «no» en el encuentro siguiente sube.
- **Recogidos con el hábito en «no»:** 12 con 50 y 11 con 20. Todos los rescató el sorteo de «olvidado» en «sí», que lleva a **probar** (motivo `probar cuenco`).

### 1b. Comparación con la extinción con elección del paso 0d (cámara)

`traza_eleccion_camara.py` y `analiza_eleccion_camara.py`. Condición «normal», semillas 31 y 32, 30 vidas cada una. Fase A: 14 ventanas que alimentan.

| | Respuesta demorada, previos (piloto) | Extinción con elección, fase A |
|---|---|---|
| Sorteo del hábito tras la 1.ª comida y sin creencia | Falla en el 50 % de los ensayos 2 (60 de 120) | Falla en el **42 %** de las ventanas (84 de 201) |
| Ley P(«no») frente a 1 − valor | 0,50–0,52 frente a 0,51 (valor 0,45–0,50) | 0,47 frente a 0,52 (valor 0,45–0,55) |
| Qué pasa cuando falla | Ventana entera sin candidatos: **ensayo anulado** | 57 ventanas sin respuesta y 24 al inerte. Las ganadoras de su primer latido son «sin candidatos» en 38, `perseguir_metas` en 23 y `alimentarse` en 23. |
| Ventana | 48 pasos (2 × D_L en el piloto) | 4 pasos |
| Ración | 0,32 | 0,32 (`extincion_eleccion.json`, `racion`) |
| Hambre | fijada (0,29 o 0,72) | libre (media de 0,16 en esas ventanas) |
| W de la clase a la vista | 1 (carga 1 en los previos) | 1 activo y 1 inerte de otra clase |
| Ventana en la que ya se cree (confianza ≥ 0,5) | — | la 5.ª en 28 de 60 vidas; entre la 4.ª y la 7.ª en 54 de 60 |
| Qué mide la prueba | Las 8 muestras previas, todas (los ensayos 2–5 caen en el vacío) | Las 4 ventanas finales de A (11–14): 0,99 de respuestas al activo |

- **Lo que difiere no es el estado de IdA ni el mecanismo.** El vacío y su ley son los mismos en los dos aparatos.
- **Descartadas:**
  - La ración (es la misma).
  - El número de W de la clase a la vista: el sorteo es por clase, `("habito", clase)`.
  - El hambre fijada: el hambre no entra en el sorteo (1c).
- **Lo que difiere es cuánto cuesta un encuentro fallido y qué ensayos se cuentan:**
  - En la elección, un fallo pierde una ventana de 4 pasos entre 14. La adquisición se mide al final de A, cuando la creencia ya está formada y la W se come sin sorteo (rasgo `nutritivo` 0,6).
  - En el piloto, cada fallo anula un ensayo, y la medida incluye justo los ensayos del vacío.
- **El ritmo de las ventanas cuenta por otra vía:** un encuentro fallido de 48 pasos alarga el tiempo sin refuerzo y, con R10, baja el valor del encuentro siguiente.

### 1c. Por qué «con más hambre hay más anulados»

- **El hambre no entra en el sorteo del hábito.** `_habito` usa `valor_accion` sin el hambre (`alimentarse.py:108-115`). En la ruta sin `Apetencia`, el hambre solo entra:
  - en `PROBAR` (`hambre() > 0`, `alimentarse.py:322`);
  - en el arousal de las propuestas (`alimentarse.py:343-361`), que no actúa si no hay propuestas.
- **Emparejado** (mismas semillas, vidas y horario): **48 de 60 vidas** tienen exactamente los mismos previos (anulados y sorteos) con 50 y con 20 (`auxiliares/diferencias_50_20.py`).
- **Las 12 vidas que difieren:**
  - Suman 10 anulados con 50 y 17 con 20: 8 vidas con más anulados en 20, 3 con menos y 1 empate.
  - La primera diferencia de la vida es siempre posterior a un latido en que `perseguir_metas` (S3) gana con 50 y no con 20 (`auxiliares/divergencia_50_20.py`). Esa conducta consume el azar común y desplaza los sorteos posteriores.
- **Lectura:** 74 frente a 67 es variación por desincronización del azar, no un efecto del hambre. Con 12 vidas y un reparto de 8 a 3, el signo no es concluyente.

## 3. Parte 2: laboratorio (H2)

### 2a. Las recogidas de los previos, por posición

`traza_laboratorio.py` y `analiza_laboratorio.py`.
- La ruta mínima es una búsqueda en anchura sobre (casilla, rumbo) por el interior, desde el inicio mirando al norte, hasta tener la W delante, más el `toggle`.
- Un vaivén es un latido de solo giro que deshace el del latido anterior, en la misma casilla.

Alimentación 20 (con 50, los mismos valores ±1 en mediana; `analisis_laboratorio.json.gz`, `resumen`):

| Posición | Recogidas (anulados) | A la vista al decidir | Ya se cree al decidir | Latencia mediana | Ruta mínima (giros) | Giros / tramos / casillas, medianas | Vaivenes, mediana |
|---|---|---|---|---|---|---|---|
| 0 (oeste, recta) | 51 (0) | 51 | 34 | 5 | 5 (1) | 2 / 1 / 4 | 0 |
| 1 (diagonal) | 52 (4) | 52 | 38 | 42 | 5 (1) | 36 / 4 / 6 | 29 |
| 2 (diagonal) | 53 (3) | 53 | 32 | 42 | 5 (1) | 36 / 4 / 6 | 29 |
| 3 (diagonal) | 42 (9) | 42 | 26 | 44 | 5 (1) | 39 / 4 / 6 | 29 |
| 4 (norte, recta) | 52 (0) | 52 | 28 | 4 | 4 (0) | 1 / 1 / 4 | 0 |
| 5 (diagonal) | 48 (6) | 48 | 31 | 44 | 5 (1) | 38 / 4 / 6 | 29 |
| 6 (diagonal) | 50 (4) | 50 | 31 | 43 | 5 (1) | 37 / 4 / 6 | 29 |
| 7 (diagonal) | 50 (3) | 50 | 28 | 42 | 5 (1) | 37 / 4 / 6 | 29 |
| 8 (este, recta) | 53 (0) | 53 | 23 | 5 | 5 (1) | 3 / 1 / 4 | 0 |

**Por grupo:**

| Nivel | Grupo | Estrategia en los latidos hasta la recogida | Primitivas | Recogidas con ≥ 10 vaivenes |
|---|---|---|---|---|
| 20 | Rectas | `seguir_en_movimiento` 0,74 · `alimentarse` 0,27 | — | 2 de 156 |
| 20 | Diagonales | `alimentarse` 0,64 · `seguir_en_movimiento` 0,35 · `recordar_comida` 0,01 | right 0,45 · left 0,36 · forward 0,17 · toggle 0,02 | 227 de 295 |
| 50 | Rectas | `seguir_en_movimiento` 0,39 · `alimentarse` 0,36 · `explorar` 0,22 · `perseguir_metas` 0,04 | — | 6 de 146 |
| 50 | Diagonales | `alimentarse` 0,61 · `seguir_en_movimiento` 0,29 · `explorar` 0,08 · `perseguir_metas` 0,01 | — | 210 de 270 |

- En las diagonales, el motivo dominante de `alimentarse` es «acercarse a la comida» (0,35–0,59 de los latidos, según la posición). Le sigue «acercarse a caja» (hábito), con 0,05–0,22.
- **La W cebada está a la vista al decidir en todas las recogidas.** El destino que se propone es siempre un lugar contiguo (`celda_x_y`).
- **Las diagonales no son lentas por falta de motivación ni de visibilidad.** La ruta seguida tiene 36–39 giros para una ruta mínima de 1 giro.
- **Los anulados de los previos caen casi todos en diagonales.** Con 20, los 29 son diagonales. Con 50, 53 de 64 lo son; los 11 en recta son ensayos tempranos sin creencia (`auxiliares/anulados_laboratorio.py`).

### 2b. Dónde se produce el rodeo

Un recorrido típico (semilla 31, vida 1, ensayo 5, posición 6, al nordeste; `auxiliares/laboratorio_recorrido.py`):

```
paso 242  (5,5) al norte → ve caja_2_-2; lugares celda_1_0 (este) 0,487 y celda_0_-1 (norte) 0,487
          gana alimentarse «acercarse a la comida» → celda_1_0 → primitivas ['right']   (solo el giro)
paso 243  (5,5) al este  → mismos dos lugares, 0,487 y 0,487, en otro orden → celda_0_-1 → ['left']
paso 244  (5,5) al norte → celda_1_0 → ['right']
… (29 vaivenes hasta el paso 270) …
paso 271  alimentarse agotada; gana seguir_en_movimiento → ['forward'] → (6,5) → … → toggle en el paso 284
```

La cadena, con fichero y línea:

1. **El gradiente empata.**
   - `Valoracion._lugares` da a cada lugar contiguo que acerca a lo nutritivo el valor `v · (1 − d / alcance)`, con la condición `d < d_aqui` (`ida/s1/sentir/valoracion.py:141-145`).
   - Con la W en diagonal, los dos lugares que acercan (el de delante y el lateral) quedan a la misma distancia de Manhattan, así que tienen el mismo valor: 0,487 y 0,487.
2. **El desempate depende del rumbo.**
   - `_destino_comida` elige con `mejor`, un `max` que, en un empate, se queda con la primera pieza (`ida/s1/comun.py:139-141`; `ida/sistemas/piezas.py:30-32`). La ruta del hábito, «acercarse a caja», hace lo mismo con `_hacia` (`comun.py:121-130`, `min` por distancia).
   - El orden de las piezas es el de la percepción: el adaptador ordena lo visto por distancia y posición **relativa al cuerpo** (`ida/mundos/minigrid/adaptador.py:356`). Al girar, el empate se resuelve hacia el otro lugar.
3. **MOVER solo gira.**
   - Con locomoción por giro y el mapa marcado como dinámico, el Motor ejecuta solo los giros y observa antes de avanzar (`ida/cuerpos/cuadricula/motor.py:153-159`). Así, la elección se rehace después de cada giro y nunca se llega a avanzar.
   - Con el mapa estático, la misma elección haría `giros + [avanzar]` en una sola Actuación y se comprometería con un lugar.
4. **El mapa se marca dinámico por el aparato.**
   - `mapa.dinamico` pasa a verdadero cuando una casilla cambia de clase sin una acción propia sobre ella (`ida/cuerpos/cuadricula/s1/interpretar/mapa_local.py:75-79`).
   - En el laboratorio pasa al abrirse la primera muestra: una casilla recordada como `pared` se ve `caja`, porque la posición sin W es pared (`ida/mundos/minigrid/laboratorio/respuesta_demorada.py:7-9`).
   - Medido en 6 vidas: se enciende en el paso 6 (o en el 9) del ensayo 1, y sigue encendido en las muestras 2 a 8 (`auxiliares/dinamico_cuando.py`, `auxiliares/dinamico_que_cambia.py`).
5. **El vaivén acaba por agotamiento.**
   - Sin progreso, el agotamiento sube 0,05 por latido tras una gracia de 10 latidos (`ida/nucleo/estrategia.py:38`, `236-246`; `ida/nucleo/mundo.py:301-303`). Al llegar a 1, `alimentarse` se cierra (`ida/sistemas/estrategia.py:93-97`), unos 30 latidos después de empezar.
   - `seguir_en_movimiento`, el último recurso, avanza y rompe la simetría. Eso da la mediana de 29 vaivenes y la latencia de 42–44.

**Las rectas no empatan:** solo un lugar acerca (el de delante, o el lateral para las posiciones 0 y 8). Tras un giro, ese mismo lugar queda delante y se avanza.

## 4. Parte 3: ¿general o del aparato? (sin cambiar nada)

### 3a. Navegación hacia objetivos visibles

**MiniGrid** (`traza_minigrid.py` y `analiza_minigrid.py`):
- Manual, Equilibrado, plazo lógico 40, semillas 31 y 32, 15 episodios por semilla y tarea. 0 latidos cortados.
- Exceso = pasos hasta tener el objeto delante (o pisar la meta) menos la ruta mínima con la rejilla de ese instante.

| Tarea | Objetivo · eje | n (llegan) | Pasos / mínimo, medianas | Con vaivenes | Mapa dinámico |
|---|---|---|---|---|---|
| Empty-16x16 | meta · en el eje | 30 (30) | 6 / 6 | 0 | 0 de 30 episodios |
| FourRooms | meta · fuera | 23 (22) | 13 / 9 | 0 | 0 de 30 |
| DoorKey-8x8 | llave · fuera | 7 (7) | 5 / 5 | 0 | 0 de 30 |
| DoorKey-8x8 | puerta · fuera | 15 (15) | 9 / 6 | 0 | |
| DoorKey-8x8 | meta · fuera | 13 (13) | 19 / 7 | 0 | |
| Unlock | llave · fuera | 10 (10) | 5 / 5 | 0 | 0 de 30 |
| Unlock | puerta · fuera | 20 (20) | 9 / 6 | 0 | |
| KeyCorridorS3R1 | puerta · en el eje | 60 (60) | 16 / 2 | 0 | 0 de 30 |
| **Dynamic-Obstacles-8x8** | meta · en el eje | 11 (11) | **5 / 5** | 3 (máximo 1) | **29 de 30** |
| **Dynamic-Obstacles-8x8** | meta · fuera | 18 (18) | **20 / 9** | **17 (máximo 14)** | |

- En las 5 tareas estáticas (150 episodios) hay **0 vaivenes** y el mapa no se marca dinámico nunca. Las llaves fuera del eje se alcanzan en la ruta mínima.
- Los excesos de la puerta, de la meta de DoorKey y de KeyCorridor no son vaivenes. **No verificado** que sean aproximaciones con ese objeto como objetivo: por ejemplo, la puerta de KeyCorridor suele no serlo, porque la tarea es coger la bola.
- En Dynamic-Obstacles, tarea del nivel 3 (`herramientas/evaluar_minigrid.py:90`), el mapa es dinámico de verdad (bolas que se mueven), y aparece el mismo vaivén:
  - Fuera del eje, 17 de 18 aproximaciones tienen vaivenes. En el eje, la ruta es la mínima.
  - En esos tramos, el motivo más frecuente es `acercarse a la comida` (147 latidos), seguido de `curiosidad: explorar` (81).
  - Allí parte del exceso puede deberse legítimamente a los obstáculos móviles; los vaivenes en el sitio, no.

**Crafter** (`traza_crafter.py` y `analiza_crafter.py`):
- Individuos recién nacidos sin herencia, Equilibrado, manual estricto, plazo lógico 40. Semillas 31 y 32, 6 episodios por semilla de hasta 1000 pasos (duran de 176 a 346, porque mueren). 0 latidos cortados.
- La cota es la búsqueda en anchura por hierba, arena y camino hasta una casilla vecina del objetivo, más 1 para encararlo.

| Objetivo | Tramos (llegan) | Exceso: mediana · p75 | Llegan con un exceso ≤ 2 | Tramos con ≥ 5 vaivenes |
|---|---|---|---|---|
| Agua | 31 (19) | 0 · 10 | 13 | 3 |
| Árbol | 40 (21) | 1 · 7 | 13 | 5 |

- 6 de los 8 tramos con vaivenes son huidas (de un zombi o un sobresalto) o metas de S3 que alternan objetivos.
- **Uno es el defecto de la aproximación** (semilla 31, episodio 1, agua; `auxiliares/crafter_latidos_ep.py` y `auxiliares/crafter_agua_mapa.py`):
  - El agente va y viene entre (32,47) y (33,47) más de 16 pasos con `acercarse a agua`, con la cota fija en 3.
  - En (33,48) hay un árbol. Desde (32,47), los lugares (33,47) y (32,48) empatan a distancia 2 del agua (33,49). Desde (33,47), los lugares (32,47) y (34,47) empatan a distancia 3.
  - Gana el primero (`_hacia`, `comun.py:121-130`), y se forma un ciclo de 2 sin compromiso.
  - En Crafter la locomoción es directa (sin giros), así que el vaivén solo aparece con un obstáculo que deja un mínimo local con empate: 1 de 31 tramos de agua.

**Conclusión de 3a:**
- **El defecto es de IdA.** La aproximación a lo visible elige cada latido un lugar contiguo por distancia de Manhattan, sin compromiso con la elección anterior, y desempata por el orden de la percepción.
- Ese defecto produce ciclos de 2 latidos:
  - **sistemáticos** con locomoción por giro en un mapa dinámico y el objetivo en diagonal: el aparato, en todas las diagonales, y Dynamic-Obstacles;
  - **raros** con locomoción directa y obstáculos: Crafter.
- **El aparato no crea el defecto, pero lo dispara siempre:** su W aparece donde había pared (mapa dinámico desde el ensayo 1), y 6 de sus 9 posiciones son diagonales.

### 3b. El vacío de aprendizaje tras el primer contacto

- **Cámara, extinción con elección (fase 1):** el vacío existe, como se ve en 1b. Tras la primera comida y sin creencia, el 42 % de las ventanas tiene el sorteo del hábito en «no», con la misma ley. No es un defecto solo del aparato de la respuesta demorada.
- **Laboratorio, piloto:** también aparece. Los anulados en recta, solo con alimentación 50, son ensayos tempranos sin creencia, y entre los anulados con sorteo del hábito hay encuentros con «no». Ahí se mezcla con H2.
- **MiniGrid y Crafter, tareas normales con manual:** **no** hay vacío. El manual declara NUTRITIVO la meta (`ida/mundos/minigrid/minigrid_manual.json:11-12`) y el agua, la vaca y la planta madura (`ida/mundos/crafter/crafter_manual.json:9-36`). Lo que se come se cree comestible desde el primer latido, sin sorteo del hábito.
  - En Crafter, tras el primer trago o la primera comida, 1 de 20 casos tiene latidos «sin candidatos» con el objeto a la vista: 18 latidos, con la bebida en 7–8 de 9 (saciada). No es el vacío.
- **No medido:** Crafter o MiniGrid sin manual.
- **Conclusión:** el vacío es de IdA, y aparece en todo aprendizaje de una comida sin manual: en las pruebas animales de los dos mundos. El aparato lo encarece, porque cada fallo anula un ensayo y la medida empieza en el ensayo 2, justo dentro del vacío.

## 5. Dónde está cada defecto (sin proponer arreglos)

| Defecto | Dónde | General o del aparato |
|---|---|---|
| H1: un sorteo del hábito por encuentro, que se mantiene toda la ventana, con p = valor (0,5 tras una comida), mientras la creencia está por debajo de 0,5 y lo probado no se vuelve a probar | `alimentarse.py:92-106` (`_sorteo`), `108-115` (`_habito`), `227-236` (`_nueva`); `proposiciones.py:239-251` y `473-490` (tasas de la creencia y del valor); `valoracion.py:72-77` (umbral 0,5); R10, `proposiciones.py:382-386` y `443-453` | De IdA: aparece igual en la extinción con elección de la fase 1. El aparato lo encarece (anulado por fallo y medida en los ensayos 2–5). |
| H2: elección de un lugar contiguo por latido, sin compromiso, con desempate por el orden de la percepción; con MOVER de solo giro, ciclo de 2 | `valoracion.py:141-145` (gradiente que empata); `comun.py:139-141` y `121-130` (`_destino_comida`, `_hacia`); `piezas.py:30-32` (`mejor`, el primero en un empate); `adaptador.py:356` (orden relativo al cuerpo); `motor.py:153-159` (solo el giro con el mapa dinámico); `mapa_local.py:75-79` (se marca dinámico) | De IdA: aparece en Dynamic-Obstacles (real) y, raro, en Crafter. El aparato lo dispara en todas sus diagonales: su W aparece donde había pared. |
| «Más hambre, más anulados» | — (no hay mecanismo) | Variación del azar, no un defecto |

## 6. Límites y lo no verificado

- **Solo los previos del piloto** (alimentación 50 y 20). **No se han trazado los anulados de B1** (bloques, carga 1–6), que en la cámara siguen en el 36–50 % aun con la creencia formada.
  - Hipótesis **no verificada:** los errores de la respuesta (COMER sin ración) alimentan lo inhibitorio (`proposiciones.py:265-290`, `sin_efecto_valioso`, y `491-510`, `Registro.sin_refuerzo`), la confianza neta vuelve a bajar de 0,5 y el hábito vuelve a sortearse, ahora con el valor inhibido.
- Crafter: 12 episodios cortos y una sola forma del defecto observada. La tasa (1 de 31 tramos de agua) tiene poca precisión.
- MiniGrid: el exceso de las tareas estáticas no se ha atribuido tramo a tramo (no se sabe si el objeto era el objetivo de la conducta). Para la conclusión, la medida que cuenta es la de los vaivenes.
- El vaivén de Dynamic-Obstacles no se ha trazado latido a latido como en el laboratorio. La atribución se apoya en el motivo dominante (`acercarse a la comida`) y en la firma del vaivén (giro solo, deshecho en la misma casilla).
- Todas las cifras son con semillas de desarrollo (31 y 32). No se ha usado ninguna semilla de validación, reservada ni de fin de fase.

## 7. Órdenes y datos

Ejecución (desde `F:\code\tmp\fase2_paso0b\wt_diag`, con `F:\code\IdA\.venv\Scripts\python.exe`; temporal `F:\code\tmp\fase2_paso0b\diag`; como mucho 3 procesos):

```
traza_camara.py {50,20} {31,32} 30 <tmp>/cam_N_S.json.gz
traza_laboratorio.py {50,20} {31,32} 30 <tmp>/lab_N_S.json.gz
traza_eleccion_camara.py {31,32} 30 <tmp>/elec_S.json.gz
traza_minigrid.py <tarea> {31,32} 15 <tmp>/mg_<tarea>_S.json.gz    (Empty-16x16, FourRooms, DoorKey-8x8, Unlock, KeyCorridorS3R1, Dynamic-Obstacles-8x8)
traza_crafter.py {31,32} 6 1000 <tmp>/cr_S.json.gz
analiza_camara.py <tmp> <tmp>/analisis_camara.json
analiza_laboratorio.py <tmp> <tmp>/analisis_laboratorio.json
analiza_eleccion_camara.py <tmp> F:/code/tmp/fase2_paso0b/r0/datos_main <tmp>/analisis_eleccion.json
analiza_minigrid.py <tmp> <tmp>/analisis_minigrid.json
analiza_crafter.py <tmp> <tmp>/analisis_crafter.json
```

- **En el repositorio**, en `datos/evaluacion/fase2_paso0b/diagnostico/`:
  - los trazadores y los análisis;
  - `trazas/`, con todas las trazas comprimidas (2,0 MB);
  - los JSON de análisis (`analisis_laboratorio.json.gz`, comprimido);
  - `auxiliares/`, con los guiones de las cifras puntuales de este informe. Leen la carpeta temporal y se citan en cada apartado.
- **Tiempo de máquina:**
  - cámara, menos de 1 minuto por las 4 órdenes;
  - laboratorio, unos 4 minutos;
  - elección, unos 3 minutos;
  - MiniGrid, menos de 1 minuto;
  - Crafter, unos 2 minutos.

**Auditorías:**
- **D20:** `git diff --stat` de `ida/` frente a `9c0e1c6` sale vacío: este paso no toca código de IdA, del aparato ni de las especificaciones; solo añade `datos/`.
- **D18:** 0 Componentes, 0 estrategias, 0 piezas y 0 parámetros nuevos.
- No se ha cambiado la conducta, así que no hacen falta equivalencia ni invariancia.
