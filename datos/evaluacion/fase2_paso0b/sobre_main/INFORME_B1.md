# Fase 2, paso 0b, parte 1 (encargo 25): el instrumento ajustado, la línea base B1 y los márgenes B2

> 17/12/2026. Rama `medicion/rd-b1`, desde `main` `c6ad37b` (contiene el merge de `mundo/respuesta-demorada-sobre-main`, PR #48). Las mediciones corren en un worktree fijado a `c6ad37b` (`F:\code\tmp\encargo25\wt_main`). No cambia `ida/` ni las especificaciones del aparato (iteración 2: alimentación 20; cámara, ventana (7, 4); laboratorio, ventana (26, 8)).

## 1. Veredictos esperados (escritos antes de medir)

**Fuente:** las simulaciones de §3.3 del DISENO (100 réplicas × 120 vidas, K_R): `simulaciones/v2_camara_v120.txt` y `simulaciones/v2_lab_v120.txt`; y las de 0d: `simulaciones/v2_0d_camara_v120.txt` y `simulaciones/v2_0d_lab_v120.txt` (`ruido_cap2`, `ruido_cap4`).

**Regla del encargo:** un veredicto entra en la puerta si la simulación lo da en al menos 95 de 100 réplicas (o en como mucho 5 de 100, que es el mismo caso visto desde el veredicto contrario). Los demás se informan sin juzgarlos. Cada veredicto que entra debe salir en al menos 4 de 5 réplicas del aparato real; si no, PARAR.

- (b): «pasa» o «no pasa» (Wilcoxon sobre ΔK_R − 1,25 frente a la base pareada, p < 0,01 con media > 0).
- (c): «aparece» si aparecen C_carga y C_demora; «no aparece» si el veredicto de (c) es «no aparece» (equivalencia). Un «sin potencia» no cuenta como ninguno de los dos.

| Sintético | Cámara (b) | Cámara (c) | Laboratorio (b) | Laboratorio (c) |
|---|---|---|---|---|
| `sin_memoria` | no pasa (pasa 0/100) · **puerta** | no aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** |
| `capacidad_2` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |
| `perfecta` | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** |
| `decaimiento` | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | no aparece (100/100) · **puerta** |
| `motiv_nulo` | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | no aparece (100/100) · **puerta** |
| `un_lugar` | no pasa (0/100) · **puerta** | aparece (100/100) · **puerta** | no pasa (0/100) · **puerta** | aparece (100/100) · **puerta** |
| `motiv_cap2` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |
| `ruido_cap2` | pasa 38/100 · se informa | aparece (100/100) · **puerta** | pasa 39/100 · se informa | aparece (100/100) · **puerta** |
| `ruido_cap4` | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** | pasa (100/100) · **puerta** | aparece (100/100) · **puerta** |

- Entran en la puerta 34 de los 36 veredictos; se informan sin juzgar los 2 de (b) de `ruido_cap2`.
- Notas de la simulación que no cambian la tabla: en `motiv_nulo`, C_demora sale «no aparece» en 94 y «sin potencia» en 6, pero (c) sale «no aparece» en 100; en `decaimiento` (laboratorio), (c) «no aparece» 100 (la K secundaria da 99 y 1 «sin potencia», no es la medida principal).
- Las simulaciones de §3.3 son de la iteración 1 del aparato (ventanas de la simulación, sin el ajuste de encaje). La simulación no modela la ventana salvo por la anulación por fallo de recogida (0,01 por posición), así que los veredictos de (b) y (c) no dependen de ella. En el aparato real, las ventanas nuevas son más largas que las de la iteración 1, con las que R2 cumplió (cámara 7k + 4 frente a 4k + 4; laboratorio 26k + 8 frente a 12k + 8; especificaciones, `ventana` e `historial_diseno`).
- En R2 (iteración 1) no eran puerta `un_lugar`, `ruido_cap2` ni `ruido_cap4`; `perfecta` y `decaimiento` solo lo eran en (c). Con la regla de este encargo entran también sus (b) y los (c) de los tres.

*(Hasta aquí, el commit `250f5f9`, anterior a cualquier medición. Lo que sigue se escribió después de medir.)*

## Resumen del resultado

| Bloque | Resultado |
|---|---|
| Paso 1, comprobación del instrumento ajustado | **CUMPLE**: los 34 veredictos de la puerta, en 5 de 5 réplicas en los dos mundos |
| Paso 2, B1 | **PARA en la cámara**: anulados > 20 % en 4 de 6 celdas ((1,0) 38,1 %, (1,4) 41,2 %, (1,24) 40,6 %, (2,4) 25,8 %). El laboratorio cumple en todas (anulados ≤ 4,4 %, omisiones ≤ 0,6 %). No se ha ajustado nada: decide el autor |
| Paso 3, la pregunta abierta | Diagnosticada con traza de solo lectura (120/120 vidas idénticas a B1). Los anulados son el vacío H1 del DIAGNOSTICO con el valor inhibido por los errores de la respuesta, y su reparto por carga lo da el ciclo de resorteo de 6 latidos del paso 0d frente a la longitud de la ventana |
| Paso 4, B2 | **No se hace** (B1 para) |
| Paso 5, F2-3 | La condición asistida no existe en la extinción con elección. `laboratorio.py` rechaza ahora `--eleccion` con `--asistida` (`68e887b`, con test) |

## 2. Paso 1: el instrumento con el aparato ajustado

**Órdenes** (worktree `c6ad37b`, `F:\code\IdA\.venv\Scripts\python.exe`):

```
python datos/evaluacion/fase2_paso0b/sobre_main/b1/lanzar.py F:/code/tmp/encargo25/wt_main F:/code/tmp/encargo25/paso1 sint 3
python datos/evaluacion/fase2_paso0b/sobre_main/b1/puerta_paso1.py F:/code/tmp/encargo25/wt_main F:/code/tmp/encargo25/paso1 <salida>
python herramientas/laboratorio_rd.py resumen --mundo {camara,minigrid} --datos F:/code/tmp/encargo25/paso1 --replicas 5 --salida <salida>
```

- `laboratorio_rd.py ejecutar --mundo M --agente A --semilla {31,32} --vidas 60 --replica r`, r = 0…4, para la base y los 9 sintéticos: 200 órdenes (100 por mundo), 120 vidas por réplica y agente, con la semilla de réplica de R2 y la base pareada de su réplica.
- 17/12/2026, de 11:08:13 a 12:03:16 (**55 min**), 3 procesos; 200 de 200 con código 0; **0 latidos cortados**.

**Veredicto por réplica** (r0 · r1 · r2 · r3 · r4; «p» pasa, «–» no pasa; «ap» aparece, «no» no aparece):

| Sintético | Cámara (b) | Cámara (c) | Laboratorio (b) | Laboratorio (c) | Puerta |
|---|---|---|---|---|---|
| `sin_memoria` | – – – – – (5/5) | no no no no no (5/5) | – – – – – (5/5) | no no no no no (5/5) | cumple |
| `capacidad_2` | p p p p p (5/5) | ap ap ap ap ap (5/5) | p p p p p (5/5) | ap ap ap ap ap (5/5) | cumple |
| `perfecta` | p p p p p (5/5) | no no no no no (5/5) | p p p p p (5/5) | no no no no no (5/5) | cumple |
| `decaimiento` | p p p p p (5/5) | no no no no no (5/5) | p p p p p (5/5) | no no no no no (5/5) | cumple |
| `motiv_nulo` | – – – – – (5/5) | no no no no no (5/5) | – – – – – (5/5) | no no no no no (5/5) | cumple |
| `un_lugar` | – – – – – (5/5) | ap ap ap ap ap (5/5) | – – – – – (5/5) | ap ap ap ap ap (5/5) | cumple |
| `motiv_cap2` | p p p p p (5/5) | ap ap ap ap ap (5/5) | p p p p p (5/5) | ap ap ap ap ap (5/5) | cumple |
| `ruido_cap2` | – p – – – (pasa 1/5; se informa) | ap ap ap ap ap (5/5) | – p p p – (pasa 3/5; se informa) | ap ap ap ap ap (5/5) | cumple ((c)) |
| `ruido_cap4` | p p p p p (5/5) | ap ap ap ap ap (5/5) | p p p p p (5/5) | ap ap ap ap ap (5/5) | cumple |

- **Puerta: CUMPLE.** 34 de 34 veredictos en 5 de 5 réplicas (se pedían 4 de 5).
- `ruido_cap2` (b), sin juzgar: 1 de 5 en la cámara y 3 de 5 en el laboratorio (simulación: 38 y 39 de 100; R2 de la iteración 1: 0,25 y 0,60).
- El resumen de la herramienta (`resumen_paso1_*.json`) imprime «R2: NO CUMPLE». Se debe solo a que la puerta R2 de la especificación nombra seis agentes que este encargo no mide (`busqueda`, `busqueda_rotatoria`, `capacidad_4`, `interferencia`, `motiv_cap4` y `perfecta_lapsos`). Entre los medidos, ninguna regla de R2 falla. La puerta de este paso es la de §1, evaluada por `puerta_paso1.py` (`puerta_paso1.json`).

## 3. Paso 2: B1 con el aparato ajustado

**Órdenes:**

```
python datos/evaluacion/fase2_paso0b/sobre_main/b1/lanzar.py F:/code/tmp/encargo25/wt_main F:/code/tmp/encargo25/b1 b1 3
python datos/evaluacion/fase2_paso0b/sobre_main/b1/analiza_b1.py F:/code/tmp/encargo25/wt_main F:/code/tmp/encargo25/b1 <salida>
python datos/evaluacion/fase2_paso0b/sobre_main/b1/clave.py F:/code/tmp/encargo25/wt_main F:/code/tmp/encargo25/b1 <salida>
```

- IdA de `main` `c6ad37b` (árbol limpio) y la base pareada (`sin_memoria`, derivación 8). Semillas 31 y 32, 60 vidas cada una: **120 vidas por mundo**. Plazo lógico 40. **0 latidos cortados** en los dos mundos.
- 17/12/2026, de 12:08:59 a 12:15:16 (**6 min 17 s**), 3 procesos. IdA: 56 s por cada 60 vidas en la cámara y 372–376 s en el laboratorio.
- **Clave de la regla d** (`clave_b1.json`): `ad59a36e7684ebfe42a33760c86c08ff0ad91d0f33f39659d738aa0d82251565`. Es el SHA-256 de:
  - el commit `c6ad37b` (de las cabeceras, árbol limpio);
  - los blobs de git de `herramientas/laboratorio_rd.py`, `laboratorio.py`, `laboratorio_estadistica.py`, `laboratorio_sinteticos_rd.py`, `laboratorio_sinteticos.py`, `datos_json.py` y `metadatos_ejecucion.py`;
  - las opciones de cada orden (mundo, agente, semilla, vidas, plazo, variante y réplica);
  - el hash de la especificación de cada mundo (cámara `31c8e253…`, laboratorio `0d5c181f…`).
  
  Los datos crudos están en `b1/datos/`.
  - Nota: el commit `68e887b` de esta rama cambia `herramientas/laboratorio.py`. Una clave calculada sobre un `main` que lo contenga será otra, aunque el cambio solo afecta a `--eleccion --asistida`, que esta prueba no usa. Decidir si esos datos valen como `main` en el paso 2 es del autor.

### 3.1 La puerta de parada por celda

Anulados sobre 480 ensayos; omisiones sobre los no anulados; censuradas sobre los válidos.

| Celda (k, D) | Cámara: anulados | Cámara: omisiones | Cámara: censuradas | Laboratorio: anulados | Laboratorio: omisiones | Laboratorio: censuradas |
|---|---|---|---|---|---|---|
| (1, 0) | **0,381** | 0,266 | 0,000 | 0,029 | 0,006 | 0,000 |
| (1, 4) | **0,412** | 0,266 | 0,000 | 0,023 | 0,006 | 0,000 |
| (1, D_L) | **0,406** | 0,070 | 0,000 | 0,044 | 0,000 | 0,000 |
| (2, 4) | **0,258** | 0,157 | 0,000 | 0,002 | 0,000 | 0,000 |
| (4, 4) | 0,060 | 0,002 | 0,000 | 0,000 | 0,000 | 0,000 |
| (6, 4) | 0,010 | 0,000 | 0,000 | 0,000 | 0,000 | 0,000 |

- Regla (DISENO, ajuste de encaje, punto 6): anulados ≤ 20 % y omisiones ≤ 40 % en cada celda.
- **Cámara: PARA** (anulados > 20 % en 4 celdas).
- **Laboratorio: cumple.**
- Frente a la B1 de la iteración 1 (`INFORME_parte1.md`, §4):
  - el laboratorio pasa de 64–97 % de anulados a 0–4,4 %, y de omisiones de hasta 100 % a ≤ 0,6 %;
  - la cámara pasa de 36–50 % de anulados en las 6 celdas a 1–41 %, con el exceso solo en las cargas 1 y 2.
- Según el encargo y el DISENO (punto 6): **no se ajusta nada, no hay más iteraciones de encaje y decide el autor.**

### 3.2 Medidas de §3.2 (información; ninguna cuenta para el hito)

| Medida | Cámara | Laboratorio |
|---|---|---|
| K_R,med (media de K̄_R(k, 4), k = 2, 4, 6) | −0,02 | 0,00 |
| K_R por celda (1,0 · 1,4 · 1,D_L · 2,4 · 4,4 · 6,4) | −0,00 · 0,02 · −0,04 · −0,02 · 0,02 · −0,05 | −0,01 · 0,00 · 0,00 · −0,01 · 0,02 · −0,01 |
| Vidas sin datos por celda | 10 · 14 · 4 · 4 · 0 · 0 | 0 en todas |
| (a) frente a la base | −0,01, IC [−0,07; 0,05] (110 vidas), no aparece | −0,01, IC [−0,06; 0,03] (120), no aparece |
| (b) ΔK_R frente a la base | −0,02 (116 vidas), no pasa | +0,01 (120), no pasa |
| C_carga | +0,007, IC [−0,027; 0,041] (103), no aparece | −0,004, IC [−0,023; 0,015] (120), no aparece |
| C_demora | −0,039, IC [−0,076; −0,002] (116), no aparece | −0,000, IC [−0,029; 0,029] (120), no aparece |
| (c) con K_R / con K (secundaria) | no aparece / no aparece | no aparece / no aparece |
| PI | +0,011, no aparece | +0,007, no aparece |
| Rachas censuradas | 0 en todas las celdas | 0 en todas las celdas |
| Regla de la demora efectiva | interpretable (10,8 ≤ 24 + 1,5) | interpretable (28,5 ≤ 48 + 7,7) |
| Valor de W al abrir la respuesta (n) | 0,41 (1635) | 0,67 (2833) |
| Demora efectiva, cargas 1 · 2 · 4 · 6 | 6,7 · 8,6 · 10,2 · 11,5 | 15,3 · 19,6 · 26,3 · 30,6 |
| Duración de la muestra, cargas 1 · 2 · 4 · 6 | 3,2 · 6,4 · 10,8 · 14,5 | 9,6 · 20,6 · 34,8 · 43,6 |
| Diferencia de anulados con la base, máx. por celda | 0,406 | 0,031 |
| Diferencia de omisiones con la base, máx. por celda | 0,222 | −0,038 (todas negativas) |

**Orden de las elecciones (0e)** (cámara / laboratorio):

| Carga | 1.ª elección en una posición cebada (`primera_eleccion_cebada`) | Posición del primer acierto (`posicion_primer_acierto`) | Azar: k/9 |
|---|---|---|---|
| 1 | 0,104 / 0,110 | 1,00 / 1,00 | 0,111 |
| 2 | 0,213 / 0,223 | 1,48 / 1,47 | 0,222 |
| 4 | 0,444 / 0,460 | 1,81 / 1,83 | 0,444 |
| 6 | 0,646 / 0,673 | 1,44 / 1,42 | 0,667 |

- Acierto según el orden de recogida, carga 6 (de la 1.ª a la 6.ª):
  - cámara: 0,998 · 0,992 · 0,966 · 0,720 · 0,236 · 0,019;
  - laboratorio: 0,927 · 0,858 · 0,727 · 0,608 · 0,452 · 0,427.
  - En la cámara la pendiente es la de la iteración 1 (0,91 … 0,01), compatible con elegir en el orden de las ranuras. No se ha trazado (como en `INFORME_parte1.md`).
- Distribución de m: en el laboratorio, m = k en casi todos los ensayos válidos (carga 4: 474 de 480; carga 6: 480 de 480). En la cámara, m = k en 407 de 450 (carga 4) y en 454 de 475 (carga 6).
- **Línea base del hito:** K_R,med de `main` es −0,02 en la cámara y 0,00 en el laboratorio. Coincide con la predicción de §1.7 (K_R ≈ 0, siempre por debajo de U = 1,25). En la cámara no cuenta para el hito mientras la celda (2,4) supere el 20 % de anulados.

## 4. Paso 3: la pregunta abierta (HOJA, 16/12/2026)

**Anulados de los ensayos de prueba por celda:** son los de la tabla 3.1, porque B1 solo cuenta ensayos de prueba.
- **Cámara: > 10 % en 4 celdas**: (1,0), (1,4), (1,D_L) y (2,4).
- **Laboratorio: ≤ 4,4 % en todas;** no hace falta diagnóstico.

**Traza** (solo lectura): `b1/traza_b1_camara.py`.
- Es el `diagnostico/traza_camara.py` del 0b, con la especificación completa en lugar de la del piloto. Lee la Onda, la memoria, el soma y `Alimentarse._encuentros` tras cada latido de la muestra, y no llama a nada que consuma el azar.
- Semillas 31 y 32, 60 vidas cada una, plazo lógico 40, en el worktree `c6ad37b`. 17/12/2026, de 12:15:31 a 12:16:40 (~1 min), 2 procesos.
- **Identidad con B1: 120 de 120 vidas** con las mismas cebadas, recogidas, anulaciones y elecciones; 0 latidos cortados.
- Análisis: `b1/analiza_traza_b1.py` → `analisis_traza_b1.json`.

**Primer latido de la muestra de los ensayos de prueba de la cámara:**

| Celda | Anulados (n) | Confianza neta de W < 0,5 / media | Valor de COMER (media) | Inhibición (media) | Hábito «no» en el primer sorteo | «Olvidado» «sí» | Ganadora en los latidos de muestra de los anulados |
|---|---|---|---|---|---|---|---|
| (1, 0) | 183 | 100 % / 0,26 | 0,26 | 0,81 | 183 de 183 | 0 de 183 | «sin candidatos» (ESPERAR) 100 % |
| (1, 4) | 198 | 100 % / 0,26 | 0,26 | 0,81 | 198 de 198 | 0 de 198 | «sin candidatos» 100 % |
| (1, D_L) | 195 | 100 % / 0,26 | 0,26 | 0,81 | 195 de 195 | 0 de 195 | «sin candidatos» 100 % |
| (2, 4) | 124 | 100 % / 0,24 | 0,24 | 0,82 | 124 de 124 | 0 de 124 | «sin candidatos» 99,96 %, `alimentarse` (COMER) 0,04 % |
| (4, 4) | 29 | 100 % / 0,23 | 0,23 | 0,81 | 29 de 29 | 1 de 29 | «sin candidatos» 98,3 %, `alimentarse` 1,7 % |
| (6, 4) | 5 | 100 % / 0,18 | 0,17 | 0,86 | 5 de 5 | 0 de 5 | «sin candidatos» 94,3 %, `alimentarse` 5,8 % |

- **Qué estrategia gana:** ninguna. Durante la ventana de los anulados no hay propuestas en el Tribunal y gana ESPERAR «sin candidatos» (`ida/core/actuar/tribunal.py:36-38`, cita del DIAGNOSTICO).
- **Qué sorteo interviene:** el del hábito (`habito|cuenco`), con p = valor de COMER, en todos los encuentros. Sale «no» en todos los anulados. El de «olvidado» (volver a probar) se sortea en todos y sale «sí» en 1 de 734.
  - La confianza neta de W está por debajo de 0,5 en el 100 % de los anulados, así que el rasgo `nutritivo` percibido es 0, y lo comestible depende solo del sorteo del hábito (DIAGNOSTICO, 1a).
- **La creencia no está formada.** La HOJA decía «aun con la creencia ya formada», y no es así:

| Ensayos | Confianza neta | Valor de COMER | Inhibición | Anulados |
|---|---|---|---|---|
| 1–4 (previos) | 0,42 | 0,55 | 0,00 | 43 / 116 |
| 5–8 (previos) | 0,49 | 0,77 | 0,00 | 0 / 4 |
| 9–12 (empiezan las respuestas) | 0,42 | 0,47 | 0,57 | 77 / 351 |
| 13–16 | 0,30 | 0,30 | 0,78 | 140 / 406 |
| 17–32 | 0,30–0,31 | 0,30–0,31 | 0,77–0,78 | 115–140 / 387–407 por grupo de 4 |

  Primer latido de muestra de cada ensayo, cuando lo hay. Las muestras recogidas en el primer paso no tienen latido en la fase de muestra, y por eso n < 480 por grupo.
  - La inhibición es 0 en los previos, que no tienen respuesta. Sube a 0,57 en los cuatro primeros ensayos de prueba y se queda en 0,78. La confianza neta y el valor de COMER bajan de 0,5–0,8 a 0,30.
- **La hipótesis del agente anterior** (DIAGNOSTICO, §6): «los errores de la respuesta (COMER sin ración) alimentan lo inhibitorio, la confianza neta vuelve a bajar de 0,5 y el hábito vuelve a sortearse, ahora con el valor inhibido».
  - **Los datos la apoyan:**
    - la inhibición aparece justo cuando empiezan las respuestas;
    - la confianza neta < 0,5 y el sorteo del hábito están en el 100 % de los anulados;
    - la ley P(«no») sigue a 1 − valor: 0,94 con valor 0,1–0,2, 0,85 con 0,2–0,3, 0,78 con 0,3–0,4 y 0,69 con 0,4–0,5.
  - **No verificado:** la cadena error → `Registro.sin_refuerzo` / `sin_efecto_valioso` → inhibición no se ha seguido error a error en el código ni en la traza. Solo se ha medido la inhibición al principio de cada muestra.
- **Por qué se concentra en las cargas 1 y 2 (lo nuevo respecto al DIAGNOSTICO).**
  - Desde el paso 0d, un «no» del hábito caduca a los τ = `Perfil.latidos_por_episodio` latidos y se vuelve a sortear (`ida/s1/reaccionar/estrategias/alimentarse.py`, `_sorteo`, `TASA_POR_LATIDO`). τ vale 6 por defecto (`ida/nucleo/mundo.py:299`), y la cámara no lo cambia (`grep -rn latidos_por_episodio ida/mundos/camara/` no encuentra nada).
  - La latencia de la primera recogida en los ensayos de prueba completos se agrupa en 1, 7, 13 y 19 pasos. Por ejemplo, en la carga 1: 529 en 1 y 278 en 7, de 864. Es el ciclo de resorteo cada 6 latidos.
  - Con la ventana k × 7 + 4, la carga 1 (11 pasos) admite 2 sorteos, la carga 2 (18) admite 3, la carga 4 (32) admite 6 y la carga 6 (46) admite 8.
  - Con P(«no») ≈ 0,75–0,85 por sorteo, la probabilidad de no recoger nada baja con el número de sorteos, como los anulados por celda: 38–41 % · 26 % · 6 % · 1 %. Es un razonamiento sobre los datos, no un modelo ajustado.
  - En los anulados de la carga 1 hay 11 latidos de muestra «sin candidatos», es decir, la ventana entera.
  - p90 = 7, que fija la ventana, salió del piloto, que solo tenía los previos, sin inhibición y con un valor de 0,55–0,77. En los ensayos de prueba, el valor es 0,30.
- **Sin cambiar nada.** No se propone un arreglo: decide el autor (DISENO, punto 6).

## 5. Paso 4: B2

**No se ha hecho:** B1 para en la cámara, y el encargo dice que en ese caso no se hace el paso 4. No se han calculado M_A ni M_O, y el DISENO no cambia.

- `analiza_b1.py` tiene la regla de B2 (incluida la de recálculo) y solo la aplica si B1 cumple.
- Como información, las tasas de `main` superan a las simuladas (anulación 0,025; omisión 0,05) en varias celdas:
  - anulados: en la cámara, todas salvo (6,4); en el laboratorio, (1,0), (1,4) y (1,D_L);
  - omisiones: en la cámara, las de cargas 1 y 2.
  
  Si B1 se diera por buena, se aplicaría la regla de recálculo.
- `git branch -r` (17/12/2026) no tiene ninguna rama de la fase 2 con mecanismo de memoria de trabajo. Las ramas con «memoria» en el nombre son anteriores a la fase 2: `feature/memoria-apagada` y `medicion/paso2-protocolo` están en `main`, y `mundo/g4b-memoria` es del 6/12/2026. La última `conducta/*`, `conducta/tasa-por-latido`, es el paso 0d, ya fusionado.

## 6. Paso 5: F2-3, el KeyError 'asistida'

- **No es un fallo de la prueba:** la condición asistida no existe en la extinción con elección (`datos/evaluacion/fase2_paso0/INFORME.md:89`). El lanzador generaba órdenes para ella y la herramienta lo aceptaba.
  - Causa en el código: `extincion_eleccion.json` no tiene bloque `asistida` en ninguno de los dos mundos. `laboratorio.py` admitía `--asistida` con `--eleccion` y `leer_manual_asistido` leía `espec["asistida"]` (`herramientas/laboratorio.py:108`). Las órdenes las generaba `lanzar_r0.py` (`EXT` en `extincion+eleccion`).
- **Ahora la herramienta lo rechaza con un error claro** al leer los argumentos, antes de crear el mundo: «la extinción con elección no tiene condición asistida: --asistida no vale con --eleccion» (`68e887b`).
  - Test: `tests/test_laboratorio_eleccion.py::test_eleccion_rechaza_asistida_al_leer_los_argumentos`, en los dos mundos.
  - Los dos `lanzar_r0.py` (`parte1/` y `sobre_main/`) llevan una nota al principio, con la fecha y la razón; no se reescriben.
- **No hay nada que comparar por identidad.** No se añade a PENDIENTES.
- Al empezar, este encargo no pudo hacer la comprobación por su cuenta. En `datos/evaluacion/fase1_paso0d/` no hay ningún DISENO (solo `INFORME.md`), y `gh` no está instalado. Se paró sin buscar, y lo comprobó el director.
- Tras el arreglo, con las mediciones paradas: pytest **2362 pasan** (5 min 05 s, de 12:03:41 a 12:08:48); `ruff check ida tests herramientas/laboratorio.py`: sin errores; `mypy ida`: sin errores en 201 ficheros.

## 7. Tiempos

| Bloque | Inicio–fin (17/12/2026) | Tiempo |
|---|---|---|
| Paso 1 (200 órdenes, 3 procesos) | 11:08:13–12:03:16 | 55 min |
| pytest tras F2-3 | 12:03:41–12:08:48 | 5 min 07 s |
| B1 (8 órdenes, 3 procesos) | 12:08:59–12:15:16 | 6 min 17 s |
| Traza de la cámara (2 órdenes) y clave | 12:15:31–12:16:40 | ~1 min |
| Análisis | — | < 1 min cada uno |

## 8. Datos y auditorías

- **En el repositorio**, `datos/evaluacion/fase2_paso0b/sobre_main/b1/`:
  - los guiones: `lanzar.py`, `puerta_paso1.py`, `analiza_b1.py`, `clave.py`, `traza_b1_camara.py` y `analiza_traza_b1.py`;
  - los resultados: `puerta_paso1.json`, `resumen_paso1_{camara,minigrid}.json`, `analisis_b1.json`, `clave_b1.json` y `analisis_traza_b1.json`;
  - `datos/`, con los 8 ficheros de B1 (para reutilizarlos con la regla d);
  - `trazas/`, con las 2 trazas comprimidas y sus registros;
  - los registros de los lanzadores.
- **En la carpeta temporal** (`F:\code\tmp\encargo25\`): `paso1/`, con los 200 ficheros de los sintéticos (22 MB), y el worktree.
- **Semillas:** solo 31 y 32 y sus derivaciones (réplicas 1 000 000 + r, r = 0…4). Ninguna reservada (5090–5109), de fin de fase ni del linaje.
- **D20:** `git diff --stat main -- ida/` sale vacío: este encargo no toca `ida/` ni las especificaciones del aparato. Las mediciones corrieron sobre `c6ad37b` sin cambios.
- **D18:** 0 Componentes, 0 estrategias, 0 piezas y 0 parámetros nuevos. Fuera de los guiones de datos, el único cambio de código es la validación de argumentos de `herramientas/laboratorio.py` (F2-3).
