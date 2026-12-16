# Fase 2, paso 0c: el empate de la navegación con el mapa cambiante (diseño)

> Encargo del 16/12/2026. Rama `conducta/navegacion-empate`, desde `origin/main` (`893589d`). Worktree propio `F:\code\tmp\fase2_paso0c\wt_rama`; `main` en `F:\code\tmp\fase2_paso0c\wt_main`. Este documento se sube en un commit antes de escribir el código del arreglo. Solo semillas de desarrollo (MiniGrid y laboratorio 31–32, Crafter 31–33).

## 0a. Por qué el modo cambiante solo gira

**Origen: G4a (6/12/2026), peligro móvil en `Dynamic-Obstacles-8x8`.**
- Diagnóstico de G4a: «el 100 % de los choques […] ocurrían al ejecutar sinergias de giro + avance (`['right', 'forward']`, …) en un solo latido: al girar, los obstáculos se movían y el organismo ejecutaba `forward` a ciegas sin observar antes» (`docs/historico/PASO_G4A.md:12`).
- El mecanismo 3 de G4a es el control de lazo cerrado: `MapaLocal` marca `MapaCuadricula.dinamico` si una casilla vista cambia de clase sin una acción propia sobre ella (contraste entre exaferencia y reaferencia, von Holst y Mittelstaedt), y con locomoción por giro `MotorCuadricula._por_giro` «en `MOVER` ejecuta solo los giros cuando `mapa.dinamico` es cierto, observando el entorno antes de avanzar» (`PASO_G4A.md:18`).
- Código: `ida/cuerpos/cuadricula/s1/interpretar/mapa_local.py:75-80` (la marca), `ida/cuerpos/cuadricula/motor.py:75-78` (`observar_al_girar`, deducido de la locomoción) y `motor.py:153-159` (solo los giros). Un giro puro cuenta como éxito (`motor.py:181-183`) y `ModeloDirecto` no aprende del cuerpo con él (`ida/cuerpos/cuadricula/core/actuar/modelo_directo.py:43-44`).
- Tests que la fijan: `tests/test_g4a_peligro.py:110-131` (con el mapa dinámico, `MOVER` solo da `["right"]`) y `tests/test_g4a_peligro.py:134-162` (la marca no salta con las acciones propias); `tests/test_minigrid.py:245-246`.
- Resultado que la sostiene: G4a pasó con `Dynamic-Obstacles-8x8` al 96,5 % con manual y 96,2 % sin manual en validación (53–54) (`docs/historico/HOJA_DE_RUTA_FASE_B_G5.md:85`). Un primer intento que también separaba el giro ante casillas `por_ver` dio INFERIOR en DoorKey-6x6 sin manual y se restringió al mapa dinámico (`PASO_G4A.md:47`).
- `DISENO_COMPONENTES.md` no tiene entrada del registro de cambios sobre `dinamico` ni sobre `observar_al_girar` (búsqueda de «dinamico», «lazo cerrado», «observa al girar» y «Dynamic-Obstacles»: sin resultados).

**Lo que hay que conservar:** con el mapa cambiante, el avance nunca va en la misma Actuación que un giro. El arreglo no toca `motor.py:153-159`.

## 0b. El arreglo: persistencia del paso elegido

**Dónde nace el vaivén** (`DIAGNOSTICO.md` de 0b, §2b): las estrategias eligen un lugar contiguo con `max` o `min` sobre `lugares(ctx)` (`_destino_comida`, `ida/s1/comun.py:139-141`; `_hacia`, `comun.py:121-130`; la curiosidad, `ida/s2/reaccionar/estrategias/explorar.py:35-50`), y en un empate gana el primero en el orden de la percepción, que es relativo al cuerpo (`ida/mundos/minigrid/adaptador.py:356`). Con el mapa cambiante, el motor solo gira; tras el giro, el orden cambia y gana el otro lugar.

**Regla:** si la casilla elegida en el latido anterior (el objetivo de la `Accion` MOVER previa) sigue siendo contigua y está entre los mejores pasos, se mantiene; si deja de ser un mejor paso, se elige otra como hoy.

**Dónde va, y por qué ahí:**
1. **El cuerpo dice qué casilla persiste.** Método nuevo de la interfaz `Cuerpo` (`ida/nucleo/mundo.py`), `paso_que_persiste(ctx) -> Optional[str]`, que por defecto devuelve None (ningún cuerpo cambia). `Cuadricula` lo implementa: devuelve el objetivo de la `Accion` MOVER del latido anterior (`ctx.onda.ei("Accion")`) solo si se cumplen las tres cosas:
   - locomoción por giro (`MotorCuadricula.observar_al_girar`);
   - el mapa marcado como cambiante (`MapaCuadricula.dinamico`);
   - la casilla sigue siendo contigua a la posición actual.
   Estas condiciones son exactamente las del modo en que el motor solo gira (`motor.py:153-159`). Fuera de él devuelve None, y nada cambia.
2. **El desempate la prefiere.** `lugares(ctx)` (`ida/sistemas/piezas.py:17-18`), de donde sacan sus candidatos todas las estrategias que eligen un lugar, pone esa casilla la primera. Como `max` y `min` se quedan con el primero en un empate (`piezas.py:30-32`), gana mientras empate con el mejor, y pierde en cuanto otro lugar la supera. No cambia ningún valor ni ningún umbral: solo el orden de desempate. Las estrategias que desempatan al azar (`seguir_en_movimiento`, con `ctx.azar.eleccion`) siguen al azar.
3. **Ablación:** parámetro de clase `Cuadricula.PERSISTIR_PASO = True`. Con `False`, `paso_que_persiste` devuelve None y la conducta es la de `main`.

**Por qué no en el motor:** el motor solo recibe la intención ganadora. Mantener la casilla anterior contra la intención del Tribunal sería saltarse el arbitraje (AGENTS.md, no negociable 4), y el motor no sabe si la casilla anterior sigue siendo un mejor paso para la estrategia que eligió.

**Qué no cambia:** no se avanza tras girar en la misma Actuación (`motor.py:153-159` intacto); tras el giro, la casilla elegida queda delante, y en el latido siguiente `MOVER` a ella da `[avanzar]` sin giros, como hoy.

**Base biológica y precedentes:** persistencia de la elección motora (compromiso con la acción en curso; la selección de acciones de los ganglios basales tiene histéresis y no conmuta entre opciones equivalentes; Redgrave, Prescott y Gurney, 1999). En IdA ya hay histéresis en la continuidad de las estrategias (`MARGEN_SUSTITUCION`, `ida/sistemas/estrategia.py:19`, `126`) y en el sitio de Crafter (`MARGEN_SITIO`, `ida/mundos/crafter/s1/interpretar/recinto.py:26`). La persistencia no necesita margen: solo actúa en los empates.

**Antes de escribir algo nuevo (HOJA_MEDIO_PLAZO, 5.0):** los bloques E y F de `ida/nucleo/memoria/mecanismos.py` no tienen nada de persistencia ni de desempate (búsqueda de «persist», «histéresis», «compromiso» y «empate»). El mecanismo no vive en el Core: está en el cuerpo y en una lectura común de las piezas. **Rasgo del arquetipo que lo modula:** ninguno.

**Si la persistencia no bastara:** el paso para y se explica antes de implementar otra cosa (encargo, 0b).

**D18 (antes → después):** Componentes 0 → 0; estrategias 0 → 0; piezas propias de mundo 0 → 0; parámetros nuevos: 1 (`Cuadricula.PERSISTIR_PASO`, booleano de ablación); interfaz: 1 método con valor por defecto en `Cuerpo`.

## 0c. ¿La marca decae?

**No: es permanente durante la vida.**
- `MapaCuadricula.dinamico` nace en falso con cada sección (`ida/cuerpos/cuadricula/memoria.py:27`) y solo se escribe en `mapa_local.py:79`, a verdadero. Ningún otro código la pone en falso (búsqueda de `dinamico` en `ida/`: `memoria.py:27`, `mapa_local.py:75`, `79`, `motor.py:154-159`).
- La sección es de la vida (no se hereda, `memoria.py:1-4`): cada vida nueva empieza en falso. En el laboratorio, una vida tiene muchos ensayos: la marca se queda encendida desde que salta (0b: desde el ensayo 1).
- Ya estaba anotado como límite en G4a: «un conmutador binario de vida entera (sin decaimiento temporal)» (`PASO_G4A.md:22`).
- **Posible defecto, no se arregla en este paso:** un mundo que cambia una sola vez deja al individuo en lazo cerrado toda la vida.

## 0d. Qué mundos y tareas entran en el modo cambiante

**Cómo se midió.** `sonda_cambiante.py` (en esta carpeta) ejecuta la herramienta oficial de `main` (`893589d`, worktree `wt_main`) tal cual y envuelve, sin cambiar nada, `Organismo.__init__` (cuenta las vidas), `MapaLocal.aprender` (anota si `dinamico` salta) y `MotorCuadricula._por_giro` (cuenta las Actuaciones MOVER que se quedan en solo girar). Comprobado que la sonda no cambia la vida: `Dynamic-Obstacles-8x8`, semilla 31, 50 episodios, con y sin sonda, **IDÉNTICO** por episodio (`compara_identico.py`). Plazo lógico 40, **0 latidos cortados** en todas las órdenes. 16/12/2026. Datos: `sonda_main/`.

| Mundo · tarea o prueba | Órdenes (semillas 31 y 32 salvo Crafter) | Vidas | Con la marca | Con solo giro | Actuaciones de solo giro |
|---|---|---|---|---|---|
| MiniGrid, 14 tareas de los niveles 1–3 (Empty ×3, FourRooms, DoorKey ×3, Unlock, UnlockPickup, KeyCorridorS3R1 y S3R2, LavaGapS7, DistShift1 y 2) | `evaluar_minigrid.py --nivel {1,2,3}`, 50 episodios, con y sin manual | 200 por tarea | **0** | 0 | 0 |
| MiniGrid, `Dynamic-Obstacles-8x8`, con manual | igual | 100 | **92** | 92 | 1254 |
| MiniGrid, `Dynamic-Obstacles-8x8`, sin manual | igual | 100 | **92** | 92 | 1450 |
| Laboratorio MiniGrid, extinción | `laboratorio.py ejecutar --prueba extincion --agente ida` | 240 | **240** | 240 | 100 187 |
| Laboratorio MiniGrid, extinción con elección, `ida` | `… --eleccion` | 240 | **240** | 240 | 120 475 |
| Laboratorio MiniGrid, extinción con elección, `sin_r11` | `… --eleccion --ablacion sin_r11` | 240 | **240** | 240 | 111 759 |
| Laboratorio MiniGrid, olvido | `… --prueba olvido` | 540 | **540** | 540 | 394 713 |
| Laboratorio MiniGrid, instinto (y sus legados) | `… --prueba instinto --legados …`; `laboratorio.py legados` | 240 (+8) | **0** | 0 | 0 |
| Cámara: extinción, elección (`ida` y `sin_r11`), apetito específico, olvido, instinto y legados | las mismas, `--mundo camara` | 1502 | **0** | 0 | 0 |
| Crafter, 3000 pasos del entorno | `evaluar_crafter.py --pasos 3000 --sin-herencia`, semillas 31, 32 y 33 | 39 | **6** | 0 | 0 |

**Lectura:**
- **Entran en el modo cambiante:** `Dynamic-Obstacles-8x8` (92 % de las vidas) y las pruebas de extinción, extinción con elección y olvido del laboratorio de MiniGrid (todas las vidas; la W aparece donde había pared, 0b §2b.4).
- **No entran nunca:** las otras 14 tareas de MiniGrid, el instinto del laboratorio de MiniGrid y todo el mundo de la cámara (su cuerpo no tiene espacio ni mapa: `ida/mundos/camara/cuerpo.py:79-80`).
- **Crafter:** la marca salta en 6 de 39 vidas, pero con locomoción directa el motor no tiene modo de solo girar (0 Actuaciones). El arreglo exige locomoción por giro (0b, punto 1), así que en Crafter no actúa.
- La respuesta demorada del paso 0b no está en `main` (rama `mundo/respuesta-demorada`): no se mide aquí.

## 0e. Puertas, fijadas antes de medir la rama

Se para en el primer fallo, en este orden.

**N1. Donde no se entra nunca (0d): idéntico a `main`.**
- `herramientas/equivalencia.py` en la rama: `EQUIVALENCIA: OK`.
- Las 14 tareas de MiniGrid que no entran nunca (0d), con los datos de N3 (con y sin manual, 31 y 32): **IDÉNTICO** por tarea con `compara_identico.py` (todos los campos, por episodio incluidos, salvo los tiempos y los metadatos de la ejecución).
- Las pruebas animales que no entran nunca (0d): en la cámara, extinción, extinción con elección (`ida` y `sin_r11`), apetito específico, olvido e instinto; en MiniGrid, el instinto. Las mismas órdenes de 0d en la rama (los legados del instinto, los de `main`), semillas 31 y 32: **IDÉNTICO** con `compara_identico.py` en todas.

**N2. `Dynamic-Obstacles-8x8`, semillas 31 y 32, 200 episodios por semilla, con manual, rama frente a `main`:**
- **Eficiencia:** la mediana de pasos de las aproximaciones a la meta fuera del eje baja a **≤ 12**. Se mide con el trazador del paso 0b (`traza_minigrid.py`, copiado sin más cambio que elegir el árbol), sobre los mismos 400 episodios en las dos versiones, y con la mediana de 0b (el elemento central, `xs[len(xs) // 2]`); se da también la mediana estadística. Referencia de 0b: 20 (18 aproximaciones, 30 episodios).
- **Éxito no inferior:** `herramientas/resumen_minigrid.py pareada` (Newcombe, margen −5 pp, PROTOCOLO_MINIGRID): NO INFERIOR. Si sale NO CONCLUYENTE o INFERIOR, falla.
- **Choques:** muertes por choque = episodios con `causa_fin` «otra» (el adaptador termina sin meta, `ida/mundos/minigrid/adaptador.py:495`). Diferencia pareada (rama − `main`) con IC 95 % de Newcombe para proporciones pareadas: el límite superior del IC debe ser **≤ +5 pp**.
- Sin manual (200 episodios por semilla): éxito y choques solo como información.

**N3. MiniGrid, control de humo:** las 15 tareas de los niveles 1 a 3 (`herramientas/evaluar_minigrid.py`, `NIVELES`), con y sin manual, semillas 31 y 32, 50 episodios por semilla (100 pares por tarea y condición), plazo lógico 40. `resumen_minigrid.py pareada`: **ninguna tarea INFERIOR** (margen del protocolo, −5 pp). Las tareas que entran en el modo cambiante se señalan.

**N4. Crafter:** el arreglo exige locomoción por giro, y Crafter usa locomoción directa (`ida/mundos/crafter/adaptador.py:499`, `Cuadricula()`), así que no puede actuar en Crafter aunque su marca salte. N1 (equivalencia, que es de Crafter) lo cubre. En 0d, la marca de Crafter salta en 6 de 39 vidas con 0 Actuaciones de solo giro: **Crafter no entra en el modo cambiante**, y N4 no se mide.

**N5. Regresión mínima de la fase 1:** extinción con elección (`laboratorio.py ejecutar --prueba extincion --eleccion`), MiniGrid y cámara, `ida` y `ida` con `--ablacion sin_r11`, semillas 31 y 32 (30 vidas por semilla, 60 vidas), plazo lógico 40, `laboratorio.py resumen --eleccion`. **Los mismos veredictos que `main`** (adquisición, extinción, recuperación y contraste) en los 4 casos. Si el laboratorio entra en el modo cambiante, se informa de cuánto cambia la adquisición.

**Información:** vaivenes por aproximación (giro solo deshecho en el latido siguiente en la misma casilla, definición de 0b) antes y después, en las tareas que entran en el modo cambiante.

**Todas las mediciones:** plazo lógico 40, 0 latidos cortados en todo el lote (si alguno corta, se para), como mucho 3 procesos, datos en `F:\code\tmp\fase2_paso0c\d` y copiados al repositorio al final.
