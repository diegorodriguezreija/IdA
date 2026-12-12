# Fase 1 · Paso 4 · El olvido (R10), con lo letal aparte: informe

Rama `conducta/olvido`, sobre `origin/main` `ae21ac4` (con las referencias regeneradas tras el paso 3). Modo rápido,
PUERTAS 8.4. Mediciones del 11/12/2026 y el 12/12/2026, plazo lógico 40, 3 en paralelo (4 núcleos), 0 latidos cortados
en todos los lotes. Semillas de desarrollo: 31–32 en el laboratorio de MiniGrid y la cámara, 31–33 en Crafter, linajes
201–210. Variantes reservadas, una vez: cámara 5050–5059 y laboratorio 5060–5069. Datos en
`datos/evaluacion/fase1_paso4/`; lanzador `lanzar.py` (lotes por nombre, `--paralelos 3 --datos <sub>`); resúmenes con
`herramientas/laboratorio.py resumen --mundo <m> --prueba <p> --datos <dir> --salida <json>`.

## 0. Veredicto

- **Etapa 1 (F1-10):** causa encontrada con una traza. Con la regla, las muertes en lava con P02 invertido pasan de 14
  a 0 (`main` 14 tras el paso 3, 2 antes). El instinto (3a) y la superstición (3c) se mantienen.
- **R10, desarrollo (código final `c34631a`):** las dos firmas aparecen en los dos mundos y la firma (a) desaparece con
  la ablación `sin_r10` en los dos.
- **Variantes reservadas (una vez):** instrumento válido en las dos. En la cámara aparecen (a) y (b). En el
  laboratorio aparece (a) y **no aparece (b)** (−1,07 ensayos): el ahorro no se reproduce fuera de desarrollo en
  MiniGrid.
- **Humo:** Crafter sin herencia (la puerta que fijó el director) cumple en 31–33. MiniGrid niveles 1–3 idéntico a
  `main` en las 30 tareas. Crafter con herencia (información): 33 queda en 0,778.
- **Regresión:** extinción, apetito específico, instinto, F1-10 y 3c con los mismos veredictos que la referencia.
- **Iteraciones:** tres del director (la 3 fue la última). R10 tiene dos iteraciones de mecanismo. El instrumento de
  MiniGrid, cuatro iteraciones de diseño.
- La decisión de fusionar es del autor. Lo que no se cumple: (b) en la variante del laboratorio, y el humo de Crafter
  33 con herencia por debajo de 0,8 (que el director pasó a información).

## 1. Etapa 1 · F1-10: lo letal ni decae ni se vuelve a probar (`238ce33`, datos `7921604`)

### Comprobado

- **Traza** (`diag/traza_lava.py`, LavaGapS7 con P02 invertido, linajes 201–210, G = 20):
  - Las 14 muertes en lava de g2–20 siguen, una a una, a una generación cuyo balbuceo de curiosidad
    (`PerseguirMetas._jugar`, «probar a coger lava») hizo COGER sobre la lava sin efecto.
  - Tocarla sin confirmar atenúa el miedo heredado (`evidencia_linaje`, L2) de 1,5 a 0,75. Frente al manual falso, la
    hija lo cree en 0,373 y entra en la lava.
  - El freno del balbuceo mira el rasgo «peligro» de las cosas, que en MiniGrid solo se pone en los lugares.
- **Hipótesis del director, contrastadas:**
  - Apagar R3 o `SOLTAR_PARA_PROBAR` no cambia nada.
  - Apagar `PREVIO_SIN_ACUMULAR` devuelve las 2 muertes de `main` anterior, pero cambia la vida («meta NUTRITIVO»
    queda en 0,521 en vez de 0,45).
  - La causa no es R4 ni R3 como tales, sino la atenuación por contacto (L2) más el balbuceo que prueba lo peligroso.
- **Regla** (general, sin nombrar mundos; interruptor `Proposicion.MIEDO_PREPARADO`):
  - `Proposicion.preparada`: lo PELIGROSO no se atenúa en el legado por tocarlo sin confirmarlo. Lo refutado por la
    propia experiencia sí cuenta.
  - `requisito.temida`: la curiosidad (`a_la_vista`/`por_probar`, `_probar` y la prueba en curso) no prueba lo que la
    memoria cree peligroso (`Memoria.peligrosa`, el criterio del primer contacto de `Alimentarse`).
  - R10 tampoco hace decaer lo PELIGROSO (sección 3).
- **Datos** (`lanzar.py e1_linajes e1_instinto e1_superposicion`, 46 invocaciones, rc = 0):

  | LavaGapS7, P02 invertido, 201–210, G = 20 | muertes en lava g2–20 | E |
  |---|---|---|
  | rama (`238ce33`) | 0 (190/190 éxitos) | +182 |
  | `main` `ae21ac4` (tras el paso 3) | 14 | +168 |
  | `main` `39090d0` (antes del paso 3) | 2 | +180 |
  | control (sin herencia) | 182 | — |

  - 3a (laboratorio, 31–32, 30 vidas): idéntico al paso 3 (abren 17/56/25/41; ventaja, práctica y flexibilidad
    aparecen; `INSTRUMENTO: OK`).
  - 3c: (a) cumple, 0 violaciones en DoorKey y Crafter 31h; los mismos pesos que en el paso 3.
  - Con el código final (`c34631a`, `final_it3/linajes_rama_her_falso.json`): lava 0, E +182, los mismos.

### Interpretado

- Es el miedo preparado (aprendizaje en un ensayo; Seligman, 1971; R6): lo letal no se pone a prueba para ver si sigue
  siéndolo.

## 2. E1, E2 y E4 (lo existente primero, 5.0.1)

### Comprobado

- Lote `info_olvido` (`r10_it1/`): IdA con la ablación `sin_r10` y el perfil
  `{"mecanismos": {"buffer": true, "consolidacion": true, "reduccion": true}}` (E1 búfer por relevancia, E2
  consolidación, E4 reducción nocturna). Prueba del olvido, 31–32, 90 vidas por semilla.
- Resultado idéntico, cifra a cifra, a `sin_r10` sin esos mecanismos:
  - MiniGrid: (a) 0,285, (b) 2,06.
  - Cámara: (a) 0,00, (b) 1,42.

### Interpretado

- E1, E2 y E4 actúan en `Memoria.consolidar`, que solo se llama al dormir. MiniGrid y la cámara declaran
  `duerme=False` (`ida/mundos/minigrid/adaptador.py:231`, `ida/mundos/camara/adaptador.py:74`), así que dentro de una
  vida no hacen nada.
- Además, son poda (por antigüedad o relevancia), no un decaimiento continuo con ahorro. No resuelven R10 ni parte de
  él. Se dejan como están.

## 3. Diseño de R10 (`9ff5ec4`, iteración 2 `2ad3951`)

Framework base (`ida/nucleo/memoria/proposiciones.py`, `almacen.py`; `ida/s1/reaccionar/estrategias/alimentarse.py`),
con el permiso del encargo y en commits propios.

### Iteración 1: recuperación perezosa (Bjork y Bjork, 1992)

- Lo que la vida añadió a una creencia sobre lo que había antes (`c_base`: el previo, lo heredado o lo dicho) se
  recupera con el factor exp(−Δt / (`TAU_OLVIDO` × (1 + práctica))).
  - Δt: latidos desde la última confirmación.
  - Práctica: las confirmaciones de esta vida más las consolidaciones del descanso.
- **Olvidar no es borrar.** Lo guardado se conserva. Al confirmar, sube 0,15 × (1 − recuperado): el ahorro
  (Ebbinghaus, 1885).
- `confianza_en` y `estado` usan lo recuperado. El legado usa lo guardado (`estado(..., recuperada=False)`).
- `Registro` (el valor de la acción, también por necesidad): lo mismo, con los refuerzos como práctica.
- **Exento:** lo PELIGROSO (F1-10) no decae. Tampoco lo heredado ni lo dicho antes de la vida, porque no es de esta
  vida (`c_base`).
- `TAU_OLVIDO` = 150 latidos, el horizonte que la memoria ya usaba para olvidar una hipótesis
  (`_olvidar_hipotesis`). Fijado antes de medir, sin calibrar con datos (`proposiciones.py:371-379`).
- Interruptor `Proposicion.OLVIDO`; la ablación `sin_r10` lo apaga.

### Iteración 2: lo probado y olvidado vuelve a ser nuevo

Recuperación espontánea de lo habituado (Thompson y Spencer, 1966; Rankin y colaboradores, 2009).

- **Motivo, comprobado:** en la iteración 1, en la cámara, 17 de 180 vidas largas no volvían a responder en T.
  - El dispensador seguía contando como probado, y solo quedaba el hábito, con el valor recuperado (unos 0,2 por
    ensayo).
  - Una vez respondían, llegaban al criterio en el acto.
- **Regla:**
  - Lo probado cuyo recuerdo se ha perdido vuelve a ser nuevo para el primer contacto, con probabilidad
    1 − recordado. Es un sorteo por encuentro.
  - Código: `Registro.recordado_en`, `Memoria.recuerdo_probada` y `Alimentarse._nueva`, que sustituye a la
    comprobación de `probada`.
- Sin olvido, lo probado se recuerda entero y no se sortea: es la conducta de antes y no consume azar.
- Sin parámetros nuevos.

### El descanso por mundo (principio 3)

- **Comprobado:**
  - `Memoria.consolidar` (el sueño, que solo corre en los mundos que duermen) llama ahora a `_consolidar_descanso`
    antes de podar (`almacen.py:150`).
  - Cada proposición confirmada y cada valor reforzado desde el descanso anterior suma una consolidación, que alarga
    su τ. Lo peligroso queda fuera, porque no decae.
  - La poda no cambia.
- **Mundos sin sueño** (MiniGrid y la cámara): no se ha declarado un descanso. Razones:
  - En ellos R10 ya conserva lo practicado: cada confirmación alarga τ.
  - Ninguna prueba ni ningún humo de estos mundos pide una consolidación aparte: las dos firmas aparecen sin ella.
  - Un descanso por mundo sería una constante de escala nueva sin fenómeno que la mida (D18).
  - Es interpretación, no medición.
- **Relevancia** (el principio 3 de Stickgold, 2005): no se implementó. La traza de la sed (sección 6.3) mostró que el
  valor de beber no se olvida entre una sed y la siguiente. No había dato que la pidiera, y el director pidió
  implementarla solo en ese caso.
- **8.2:** no se movió el sueño a un Componente.
  - El disparo del sueño (`latido`) no se ha tocado.
  - `Memoria.consolidar` sí: una línea que llama al método nuevo y una clave más en su resultado.
  - Esto se aparta de la letra del principio 5 (mover primero si se toca su código). Se deja a juicio del director.
    Si lo exige, el movimiento es un paso de limpieza aparte, con su equivalencia.

### Rasgo del arquetipo

Ninguno.

- Los rasgos son `apertura`, `responsabilidad`, `neuroticismo`, `extraversion` y `umbral_miedo`
  (`ida/nucleo/linaje.py:24-28`).
- Ninguno tiene un referente medido aquí para la velocidad de olvido.
- Modularlo sería un parámetro más sin prueba que lo juzgue: ninguna prueba de este paso varía el arquetipo.

## 4. La prueba animal del olvido (`814993d`; MiniGrid `713b67a`, `9b39842`)

### Especificación

- **Fases:** A, adquisición, 12 ensayos (la fuente alimenta). Luego un intervalo de retención: corto 0, medio 750 o
  largo 3000 pasos. Durante él se mantiene el hambre por tramos de 250. Después T, prueba, 12 ensayos (alimenta).
- El hambre se iguala al empezar T.
- **Firmas** (Wilcoxon pareado por vida, Holm, alfa 0,01, márgenes de 0,15 y de 2 ensayos):
  - (a) olvido: T_ini(corto) − T_ini(largo).
  - (b) ahorro: L(A) − L(T) en «largo», con L los ensayos hasta 2 respuestas seguidas.
- **Sintéticos** (`laboratorio_sinteticos.py`): positivo, sin olvido, borrado y azar.
- **Criterio del instrumento:** el positivo muestra (a) y (b); sin olvido falla (a); borrado falla (b); el azar no
  muestra (a). «Sin potencia» no cumple.

### Iteraciones de diseño del instrumento (todas sin datos de IdA, salvo el diagnóstico de la 3)

| Iteración | Mundo | Cambio | Resultado |
|---|---|---|---|
| 1 | los dos | — | NO VALE: borrado y azar sin potencia en (b); sin olvido de la cámara sin potencia en (a) |
| 2 | los dos | 90 vidas por semilla; margen de 2 ensayos; borrado sin protección por la práctica | OK (MiniGrid `090e1ccc6fe3`, cámara `7ec009856fc4`) |
| 3 | MiniGrid | (a) solo sobre ensayos que se abren con el comedero a la vista y al alcance | NO VALE: el azar quedó sin potencia (88/69/74 de 180 vidas sin oportunidad) |
| 4 | MiniGrid | la oportunidad en toda la ventana, antes de responder (`acceso_en`) | OK (`8430d8ded5f2`) |

- **Por qué cambió MiniGrid** (punto 3 del director, diagnóstico antes del cambio; `diag/diag_acceso.py`, semilla 31,
  40 vidas, `sin_r10`):
  - La firma (a) aparecía sin R10 (0,29). Respuesta en los 3 primeros ensayos de T:
    - delante del comedero: 0,95 (corto) y 0,97 (largo);
    - a 2 o más casillas: 0 y 0,03.
  - Tras el intervalo largo hay más vidas lejos: 45 de 120 ensayos, frente a 25.
  - Era el acceso, no la memoria: un defecto del instrumento. Se cambió la especificación, no los datos.
- **«Al alcance»:** distancia ≤ 1, la regla de proximidad del propio organismo en ese mundo
  (`ida/mundos/minigrid/adaptador.py:377`).
  - El mundo anota `acceso_en` solo para el instrumento; IdA no lo lee.
  - T_ini son los 3 primeros ensayos de T que son oportunidades. Una vida sin oportunidades no entra en el par y se
    cuenta.
- La cámara no cambió (decisión del director): el dispensador siempre está al alcance.

**Instrumento final** (`instrumento/it4` y `instrumento/it2`; 31–32, 180 vidas por condición):

| Sintético | MiniGrid (a) | MiniGrid (b) | Cámara (a) | Cámara (b) |
|---|---|---|---|---|
| positivo | 0,38 aparece | 3,21 aparece | 0,41 aparece | 2,77 aparece |
| sin olvido | 0,00 no aparece | 3,50 aparece | 0,05 [−0,001; 0,101] no aparece | 3,12 aparece |
| borrado | 0,28 aparece | −0,06 no aparece | 0,37 aparece | 0,04 no aparece |
| azar | 0,018 [−0,059; 0,095] no aparece (129 pares) | −0,21 no aparece | 0,019 no aparece | −0,48 no aparece |

### IdA en desarrollo

31–32, 90 vidas por semilla, 180 pares por condición, 0 latidos cortados. Lotes `ida_olvido`.

| Código | Mundo | (a) olvido | (b) ahorro | (a) sin R10 |
|---|---|---|---|---|
| it1 `9ff5ec4` | MiniGrid (spec it2) | 0,50 aparece | 1,44 aparece | 0,29 aparece |
| it1 `9ff5ec4` | cámara | 0,65 aparece | 0,23 no aparece | 0,00 |
| it2 `2ad3951` | MiniGrid (spec it2) | 0,28 aparece | 1,92 aparece | 0,29 aparece |
| it2 `2ad3951` | cámara | 0,043 aparece | 1,52 aparece | 0,00 |
| **final `c34631a`** | **MiniGrid (spec it4)** | **0,252 [0,203; 0,301] aparece** | **1,92 [1,21; 2,62] aparece** | **−0,002 [−0,006; 0,002] no aparece** |
| **final `c34631a`** | **cámara** | **0,043 [0,021; 0,064] aparece** | **1,52 [1,22; 1,83] aparece** | **0,00 no aparece** |

- T_ini en la versión final:
  - MiniGrid: 0,96 / 0,89 / 0,71 (corto/medio/largo); sin R10, 0,97 / 0,97 / 0,97.
  - Cámara: 1,0 / 1,0 / 0,957.
- L(A) y L(T) en «largo»:
  - MiniGrid: 5,57 y 3,66.
  - Cámara: 2,52 y 1,00.
- Resúmenes: `final_it3/resumen_ida_olvido_{minigrid,camara}.json`.

### Variantes reservadas (una sola vez, sobre `c34631a`)

- Lotes `var_olvido_cam` y `var_olvido_lab`: IdA y los 4 sintéticos, 10 semillas × 90 vidas = 900 vidas por
  condición, 100 trabajos, rc = 0, 0 latidos cortados.
- Se lanzaron porque las firmas y la ablación salieron en desarrollo en los dos mundos.
- Datos en `variantes/`.

| Variante | Instrumento | IdA (a) | IdA (b) |
|---|---|---|---|
| cámara 5050–5059 | OK (los 4 sintéticos cumplen) | 0,053 [0,043; 0,063] aparece | 1,81 [1,67; 1,96] aparece |
| laboratorio 5060–5069 (sala «bola» de 6, otro comedero) | OK | 0,377 [0,348; 0,405] aparece | **−1,07 [−1,45; −0,68] no aparece** |

- En la variante del laboratorio, IdA no llega al criterio en 435 de 900 vidas en A, y en 572 en T.
  - L(A) = 7,82; L(T) = 8,88.
  - El positivo: 207 y 70.
- T_ini de IdA: 0,85 / 0,62 / 0,48.
- No se ha diagnosticado: el encargo permite las variantes una vez y no se repiten.

### Interpretado

- **(a) en la cámara es pequeña:** 0,043 en desarrollo y 0,053 en la variante.
  - Es significativa, pero del tamaño de la media del sintético «sin olvido» en la cámara (0,05, que no aparece porque
    su IC toca 0).
  - Encaja con R10: la cámara entrena mucho en A, y τ crece con la práctica. Pero el efecto es corto.
- **(b) en el laboratorio:** el ahorro de desarrollo no generaliza a otra sala y otro comedero.
  - Una lectura posible, sin verificar: allí el reaprendizaje compite con encontrar el comedero, y R10 resta el
    hábito justo cuando más falta hace.
  - Es un resultado negativo de validación (regla 16): la cifra de (b) en MiniGrid queda como cifra de desarrollo.
- **La ablación de MiniGrid** solo se separó al cambiar el instrumento (iteración 4). En la especificación anterior,
  (a) sin R10 era 0,29: el efecto del acceso.

## 5. Regresión (sobre `c34631a`, `final_it3/`)

Los mismos veredictos que con `2ad3951` y que la referencia de cada prueba. `INSTRUMENTO: OK` y 0 latidos cortados.

- **Extinción, laboratorio** (sin asistir, 31–32): adquisición aparece, extinción aparece, recuperación no aparece.
  Es como en los pasos 2 y 3.
- **Extinción, cámara:** las tres aparecen.
- **Apetito específico** (cámara): aparece. Los sintéticos nutritivo general y azar no aparecen; el positivo aparece.
- **Instinto 3a** (laboratorio):
  - IdA: ventaja, práctica y flexibilidad aparecen.
  - `sin_herencia`: solo la flexibilidad.
  - `sin_previo`: ninguna.
  - Igual que en la etapa 1 y el paso 3.
- **F1-10:** lava 0, E +182.
- **3c:** (a) cumple, 0 violaciones en DoorKey y Crafter.

## 6. Control de humo frente a `main` `ae21ac4`

### 6.1 MiniGrid (niveles 1–3, semilla 31, 50 episodios, con y sin manual)

- La rama es idéntica a `main` en las 30 tareas, con `2ad3951` y con `c34631a` (`final/resumen_humo.json`,
  `final_it3/humo_mg_rama`). Peor diferencia: 0 pp.
- DoorKey-5x5 sin manual: 54 % en las dos.

### 6.2 Crafter (31–33, 20 000 pasos, vista oficial, manual estricto, Equilibrado)

**Sin herencia (`--sin-herencia`; la puerta, punto 1 del director)** — `it3/`, rama `bb931f6` (mecanismo de
`2ad3951`), 0 latidos cortados:

| Semilla | Score `main` → rama | Ratio | Episodios | Logros perdidos | Muertes `main` | Muertes rama |
|---|---|---|---|---|---|---|
| 31 | 20,41 → 19,86 | 0,973 | 65 / 69 | ninguno | zombi 48, hambre 6, flecha 6, sed 4 | zombi 51, hambre 7, flecha 5, sed 5 |
| 32 | 24,05 → 24,75 | 1,029 | 68 / 69 | ninguno | zombi 47, hambre 9, sed 7, flecha 4 | zombi 49, hambre 9, flecha 5, sed 5 |
| 33 | 19,42 → 19,92 | 1,026 | 71 / 70 | ninguno | zombi 47, sed 11, hambre 7, flecha 4, esqueleto 1 | zombi 48, sed 9, hambre 7, flecha 4, esqueleto 1 |

Cumple en las tres. Las tablas omiten el episodio cortado por presupuesto (1 en cada una).

**Con herencia (información)** — `final/`, rama `1b50e2c` (mecanismo de `2ad3951`), 0 latidos cortados:

| Semilla | Score `main` → rama | Ratio | Episodios | Logros perdidos | Muertes `main` | Muertes rama |
|---|---|---|---|---|---|---|
| 31 | 12,82 → 11,32 | 0,883 | 71 / 66 | ninguno | zombi 49, sed 10, hambre 7, flecha 4 | zombi 50, flecha 6, hambre 5, sed 4 |
| 32 | 11,48 → 11,50 | 1,002 | 70 / 72 | ninguno | zombi 51, sed 8, hambre 7, flecha 3 | zombi 57, hambre 7, flecha 4, sed 3 |
| 33 | 8,79 → 6,84 | **0,778** | 74 / 84 | ninguno | zombi 65, sed 3, hambre 2, lava 1, desgaste 1, flecha 1 | zombi 64, sed 13, hambre 4, flecha 2 |

- El código posterior a estos lotes (`713b67a`, `9b39842`) solo cambia el entorno del laboratorio de MiniGrid, las
  herramientas y los tests. Crafter no los usa. MiniGrid se volvió a medir sobre `c34631a`.

### 6.3 La sed en Crafter 33 con herencia (punto 2 del director; `diag/traza_sed.py`, `diag/traza_sed_33.json`)

- **Comprobado:** 84 vidas, 20 000 pasos, modo del humo, sobre `2ad3951`.
  - El valor de beber no se olvida entre una sed y la siguiente. En las 134 bebidas que tienen una anterior (mediana
    de 21 latidos entre ellas), se recuperaba del 93 % al 99,9 % de lo guardado (deciles 10–90).
  - De las 13 muertes por sed, 10 son de vidas que no bebieron nunca. Las otras 3 bebieron (1, 3 y 5 veces) y murieron
    unos 260 latidos después de la última.
  - 44 de las otras 71 vidas tampoco bebieron.
- **Interpretado:** la caída de 33 con herencia no es el olvido de beber entre sedes. Por eso no se implementó la
  consolidación de lo relevante. Por qué esas vidas no llegan a beber queda sin diagnosticar.

### 6.4 Equivalencia e invariancia (información; en serie, sin carga, sobre `5dcfb19`)

- `herramientas/equivalencia.py` contra `datos/equivalencia/` (`main` `e5180e2`): `EQUIVALENCIA: FALLA`, como se
  espera de un paso de conducta (`equivalencia/equiv_rama.txt`).
  - 65 campos distintos en las bases de Crafter. Por ejemplo: `s3.demostradas` media 1,64 → 1,43; muertes por zombi
    11 → 12 y 5 → 7; una base pasa de 10 a 12 episodios.
  - mínimo y archivos cambian de decisión: mínimo en la semilla 2 (latido 64) y la 3 (latido 386); archivos en la
    semilla 1 (latido 20) y la 2 (latido 144).
  - crafter, ajedrez y snake: OK.
- `herramientas/invariancia.py` contra `datos/invariancia/referencia.json`: los mismos cambios en mínimo y archivos;
  crafter, ajedrez y snake OK (`equivalencia/invariancia_rama.txt`).
- No se han regenerado las referencias.

## 7. Los tests cambiados

Ninguno se ha borrado. Ninguna aserción ajena al olvido se ha relajado.

**Los 4 tests que codificaban que lo vivido no decae** (`1ac53f4`; punto 4 del director):

1. **`tests/test_core.py::test_herencia_entra_como_hipotesis_y_necesita_experiencia_propia`**
   - Antes: `assert hijo.demostrada("baya", Relacion.NUTRITIVO, 140)`. Es 38 latidos después de la última
     confirmación (102).
   - Ahora:
     - `demostrada(..., 102)`, tras la experiencia propia;
     - `p.confianza_en(140) < p.confianza_en(102)`;
     - `p.estado(140, recuperada=False) == EstadoSaber.DEMOSTRADA`.
   - Por qué: con R10, la confianza recuperada en 140 baja de 0,703 a 0,693, bajo el umbral. El test comprobaba que la
     herencia necesita experiencia propia (sigue comprobado en 102). Lo que pasa en 140 es exactamente lo que R10
     cambia a propósito: lo recuperado baja y lo guardado sigue demostrado.
2. **`tests/test_ley_del_efecto.py::test_el_valor_sube_con_el_error_de_prediccion_y_lo_esperado_cuenta_poco`**
   - Antes: cifras exactas de R11 (0,75/0,875) leídas sin decaer.
   - Ahora: las mismas aserciones, sin cambiar ninguna, con `Proposicion.OLVIDO = False` (`_sin_olvido()`), como las
     demás ablaciones del fichero.
   - Por qué: R10 lee el valor con lo recuperado. Las cifras de R11 se prueban aisladas, y R10 tiene sus tests
     (`tests/test_olvido_r10.py`).
3. **`tests/test_ley_del_efecto.py::test_un_fallo_no_borra_lo_excitatorio_y_lo_inhibitorio_se_debilita_con_los_latidos`**
   - Antes: tras 400 latidos, valor > 0,9 del valor y la fórmula exacta de R2.
   - Ahora: las mismas aserciones con el olvido apagado. Con el olvido encendido se añaden dos:
     - el valor queda por debajo del de R2 solo;
     - `r.valor` guardado no cambia.
   - Por qué: en 400 latidos R10 también olvida parte de lo excitatorio. El test conserva lo de R2 y fija lo de R10.
4. **`tests/test_ley_del_efecto.py::test_sin_r2_vuelve_el_borrado`**
   - Antes: el borrado sin R2, medido sobre el valor leído.
   - Ahora: la misma aserción con el olvido apagado.
   - Por qué: aislar R2 del olvido, como en los anteriores.

**Inventario de bloques reservados** (`814993d`): se amplía al añadir la prueba nueva, sin quitar nada.

- `tests/test_laboratorio_animal.py::test_variante_reservada_definida_y_distinta`:
  - antes: `{"extincion": range(5000, 5010), "instinto": range(5010, 5020)}`;
  - ahora: se añade `"olvido": range(5060, 5070)`.
- `tests/test_camara.py::test_variante_reservada_de_la_camara`: se añade `"olvido": range(5050, 5060)`.

**Tests nuevos:**

- `tests/test_miedo_preparado.py` (F1-10).
- `tests/test_olvido_r10.py`: 9 tests, entre ellos `test_lo_probado_y_olvidado_vuelve_a_ser_nuevo`.
- `tests/test_olvido_instrumento.py`: 10 tests, entre ellos los del filtro de oportunidades y de `acceso_en`.
- Los que usan minigrid o scipy llevan `pytest.importorskip`.

## 8. D18 y D20

### D18 (antes → después)

- **Componentes, estrategias y piezas propias de mundo:** igual (`test_trinquete_mundos` pasa).
- **Parámetros nuevos:**
  - `TAU_OLVIDO` = 150, del horizonte existente de `_olvidar_hipotesis`.
  - Interruptores `Proposicion.OLVIDO` y `Proposicion.MIEDO_PREPARADO`.
  - El 0,15 del ahorro no es nuevo: es la regla de `confirmar` de `main` (+0,15 × (1 − c_exp)), ahora con lo
    recuperado en lugar de lo guardado.
  - La iteración 2 no añade parámetros.
- **Campos nuevos:**
  - `Proposicion`: `c_base`, `t_confirmacion`, `consolidadas`.
  - `Registro`: `t_valor`, `refuerzos`, `consolidadas`, `refuerzos_necesidad`.
  - `Memoria`: `ultimo_descanso`.
- **Métodos nuevos:**
  - `recuperacion`, `Registro.recordado_en`, `Memoria.recuerdo_probada`, `_consolidar_descanso`;
  - `Proposicion.preparada`, `requisito.temida`, `Alimentarse._nueva`.
- **Fuera de los paquetes base:** especificaciones `olvido.json` (dos mundos), el sintético `olvido`, `firmas_olvido`
  en la estadística y `acceso_en` en el entorno del laboratorio (solo para el instrumento).
- **Las tres preguntas:** no se reclama ninguna mejora de Score. En el humo sin herencia, la rama queda entre 0,973 y
  1,029 de `main`.

### D20, auditoría de generalidad

- Ningún nombre de tarea, objeto ni mundo en los paquetes base (`tests/test_pureza.py` pasa).
- R10 actúa sobre proposiciones y registros de cualquier mundo, con el reloj del organismo (latidos). La constante sale
  de la propia memoria, no de un mundo.
- La consolidación depende de `duerme`, que declara cada mundo: hoy solo Crafter duerme.
- F1-10 se apoya en la relación PELIGROSO y en el criterio de primer contacto, que existen en todos los mundos.
- La «distancia ≤ 1» del instrumento de MiniGrid vive en la especificación de ese mundo. Repite la regla de
  proximidad del propio organismo en él.
- Efecto entre mundos:
  - MiniGrid (niveles 1–3) no cambia.
  - Crafter sin herencia: ±3 %.
  - Crafter con herencia: entre 0,778 y 1,002.

## 9. Comprobado frente a interpretado

- **Comprobado:** las cifras de las secciones 1, 2, 4, 5 y 6, con su lote, sus semillas, sus vidas y su commit. Las
  trazas de lava y de sed. El diagnóstico del acceso.
- **Interpretado:**
  - el miedo preparado como lectura de F1-10;
  - que E1/E2/E4 no resuelven R10 porque no corren sin sueño;
  - que no hace falta un descanso en MiniGrid y la cámara;
  - por qué (a) es pequeña en la cámara;
  - la lectura posible del fallo de (b) en la variante del laboratorio;
  - que la caída de Crafter 33 con herencia no es el olvido entre sedes (comprobado para quien bebe; no explica por
    qué otras vidas no beben).

## 10. Propuestas (no se han editado HOJA, PUERTAS ni PENDIENTES)

- **PUERTAS 8.4:**
  - Que el control de humo de Crafter se mida **sin herencia** (`--sin-herencia`, 31–33, 20 000 pasos, ≥ 80 % de
    `main` en cada semilla, ningún logro perdido, con la tabla de muertes por causa) como **puerta**.
  - Con herencia, como **información**, salvo en los pasos de herencia, donde sigue siendo puerta.
  - Razón: con herencia, el Score depende de lo que transmite cada generación. Un cambio de memoria lo mueve en las
    dos direcciones (aquí, de 0,778 a 1,002) sin que la conducta dentro de la vida empeore (sin herencia, de 0,973 a
    1,029).
- **LABORATORIO_ANIMAL:** en MiniGrid, la firma que mide la respuesta al empezar una fase debe contar solo las
  oportunidades (a la vista y al alcance durante la ventana). Si no, mide el acceso. Vale para pruebas futuras.
- **PENDIENTES:**
  - el ahorro de R10 no se reproduce en la variante reservada del laboratorio (sin diagnosticar);
  - por qué tantas vidas de Crafter 33 con herencia no llegan a beber;
  - si el director lo exige, mover el sueño a un Componente (8.2) en un paso de limpieza.
- **Rebase:** si se fusiona, la equivalencia y la invariancia se rebasan al nuevo `main` en un paso aparte (regla 14).

## 11. Commits de la rama

| Commit | Contenido |
|---|---|
| `238ce33` | conducta: F1-10, lo peligroso ni decae ni se vuelve a probar |
| `7921604` | datos: etapa 1 (linajes, 3a, 3c) |
| `814993d` | laboratorio: prueba del olvido, especificaciones e instrumento (iteraciones 1 y 2) |
| `9ff5ec4` | conducta: R10, iteración 1 |
| `2ad3951` | conducta: R10, iteración 2 |
| `1b50e2c` | datos: lotes de regresión y humo |
| `6dba1f6` | datos: R10 it1 e it2, regresión y humo (33 con herencia no cumple) |
| `713b67a` | laboratorio: instrumento de MiniGrid, iteración 3 |
| `1ac53f4` | tests: los cuatro tests de lo vivido que no decae |
| `a72fc96` | datos: instrumento iteración 3, NO VALE |
| `bb931f6` | datos: traza de la sed |
| `f3a0c16` | datos: humo de Crafter sin herencia, cumple |
| `9b39842` | laboratorio: instrumento de MiniGrid, iteración 4 |
| `c34631a` | datos: instrumento iteración 4, OK |
| `0c20838` | datos: olvido con IdA, regresión y humo de MiniGrid sobre el código final |
| `5dcfb19` | datos: variantes reservadas |

**Tests** (sobre `7ff9ef5`, 12/12/2026, sin mediciones en marcha):
- pytest completo: 2236 passed, 1 skipped (260 s).
- `ruff check ida tests`: limpio.
- `mypy ida`: sin errores en 195 ficheros.
