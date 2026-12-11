# Paso 3 de la fase 1 · Especificación de las pruebas de la etapa 3

> Escrita el 11/12/2026, tras el diagnóstico de la etapa 1 (`fdb2ede`) y **antes** de escribir el mecanismo y de medir
> ninguna de estas pruebas. Rama `conducta/herencia-previo`. Lo que aquí se fija no se cambia después de ver los datos a
> los que afecta. Plazo lógico 40 en todo; una medición vale solo con 0 latidos cortados. Datos durante la medición, en
> `F:\code\tmp\paso3\`; al terminar, se copian a `datos/evaluacion/fase1_paso3/`.

## Nombres del mecanismo (para las ablaciones)

- `Requisitos.HERENCIA_COMO_PREVIO` (R3 y R4 en la sección «requisitos») y `Proposicion.PREVIO_SIN_ACUMULAR` (R4 en
  los previos del linaje). Encendidos en la rama. **Ablación `sin_previo`:** los dos en `False`, que debe dar la conducta
  de `main` (se comprueba con la equivalencia: idéntica).
- **Ablación `sin_herencia`:** las vidas de prueba nacen sin legado.

## 3a · Instinto en el laboratorio de MiniGrid

- Especificación: [`instinto.json`](../../../ida/mundos/minigrid/laboratorio/pruebas/instinto.json), la del commit
  `cf435b3` **sin cambios** (su hash es el que llevan los legados de la etapa 1; lo propio del paso 3 se fija aquí y
  no en el JSON, para no invalidarlos). Semillas 31 y 32, 30 vidas por semilla y condición; legados de los donantes con contraste
  de la etapa 1 (`etapa1/legados/`), los mismos ficheros.
- Firmas del paso 0, sin cambios: **ventaja** (sin el medio − verdadero, Wilcoxon, α 0,01; informativo y con la misma
  estadística, control − verdadero), **práctica** (verdadero: coge el medio y abre en su vida, > 1/2 y no peor que el
  control en más de 10 puntos) y **flexibilidad** (falso frente a sin el medio, no inferioridad con 10 puntos y 30 pasos;
  condición previa, competencia en «sin el medio»).
- Ablaciones: `sin_herencia` (las vidas de las cuatro condiciones nacen sin legado; esperado: la ventaja no aparece,
  por equivalencia) y `sin_previo` (los dos interruptores del mecanismo en `False`, la conducta de `main`; esperado:
  vuelve el defecto, verdadero y falso en 0 o casi 0 de 60).
- Nota sobre «sin el medio»: con los legados con contraste, el requisito USAR puerta_con_llave pide la llave, así que
  «sin el medio» lo retira entero (la regla del paso 0: toda entrada que mencione el medio). En el paso 0, «sin el
  medio» conservaba ese requisito sin la llave.
- Comandos: `laboratorio.py ejecutar --prueba instinto --agente ida --semilla S --legados etapa1/legados/legados_contraste_S.json --plazo-logico 40 [--ablacion A]`
  y `laboratorio.py resumen --prueba instinto --datos CARPETA` (una carpeta por brazo).
- Sintéticos: los del paso 0 con los legados con contraste, para revalidar el instrumento con estos legados.

## 3b · Instinto en la cámara (segundo mundo)

- Especificación nueva: [`ida/mundos/camara/pruebas/instinto.json`](../../../ida/mundos/camara/pruebas/instinto.json)
  (mundo, legados, firmas, márgenes, sintéticos con lo esperado, criterio del instrumento, ablaciones informativas y la
  variante reservada 5040–5049). Semillas 31 y 32, 30 vidas por semilla y condición (control, verdadero, falso).
- Firmas: **ventaja** (control − verdadero en la latencia hasta la primera respuesta, Wilcoxon, α 0,01) y
  **flexibilidad** (falso frente al control, no inferioridad con 10 puntos y 16 pasos, dos ensayos medios).
- Orden: primero los legados (`laboratorio.py legados --mundo camara`), después los sintéticos y su resumen
  (`INSTRUMENTO: OK` antes de mirar a IdA), después IdA.
- Legado elegido: el de la primera vida donante que respondió y cuyo legado afirma «dispensador NUTRITIVO» con confianza
  ≥ 0,5 (`laboratorio_legado.afirma`). Los legados se generan con el código del mecanismo (commit «mecanismo»).
- Humo previo, fuera del repositorio y sin valor de prueba (escrito aquí antes de medir): con legados generados con el
  código anterior al mecanismo, los cuatro sintéticos, semillas 31 y 32, dieron `INSTRUMENTO: OK` **sin calibrar
  nada**; con 30 vidas por condición el IC 98 % de Newcombe de dos proporciones iguales es ±0,153 (más ancho que el
  margen de 0,1) y con 60, ±0,083, por eso la prueba se decide con las dos semillas juntas. En 2 vidas de IdA (semilla
  31) el control ya respondió en la primera ventana con latencia 0 (la adquisición inmediata de la extinción, sección
  8.5 de LABORATORIO_ANIMAL): la ventaja puede tener techo en este mundo. No se cambia nada de la prueba por ello; si la
  ventaja no aparece, el informe lo dice como resultado negativo y 3e no se ejecuta.

## 3c · Superstición entre generaciones (R4)

- Linaje corto de desarrollo, 10 generaciones, semilla 31 con herencia:
  - DoorKey: `evaluar_minigrid.py --semilla 31 --herencia --generaciones 10 --sin-manual --entorno MiniGrid-DoorKey-8x8-v0 --plazo-logico 40`.
  - Crafter: 31h, los parámetros de `equivalencia.py` (3000 latidos, `--contar latidos`, con herencia, `--legado-salida`);
    se informan las 10 primeras generaciones (y todas las que haya).
  - En la rama y en `main` (worktree de `origin/main`), mismas órdenes.
- Medida por generación: el **peso** de cada previo del legado (lo heredado sin demostrar) y el máximo y la suma por
  generación; además, de la sección «requisitos», cuántos requisitos heredados se transmiten sin haberse vivido.
- Criterio (rama), fijado antes de medir: el peso máximo de los previos **no crece** entre generaciones: correlación de
  Spearman entre la generación (1–10) y el peso máximo de los previos con ρ ≤ 0 o p unilateral ≥ 0,05, en DoorKey y en
  Crafter. En `main` se espera que crezca (ρ > 0, p < 0,05); se informa.

## 3d · Linajes en DoorKey y Unlock (la puerta que hoy falla)

- El protocolo y la herramienta de la puerta de L2c (`lanzar.py` y `analizar.py` de la rama `conducta/linaje-l2c`,
  copiados y adaptados a los worktrees de este paso): linajes de desarrollo 201–210, G = 20, plazo lógico 40, sin manual
  (salvo P02 invertido en la lava), `--herencia` y `--herencia-control`.
- Brazos: rama con herencia, `main` con herencia y el control sin herencia (`--herencia-control`, en `main`).
- Estadístico (PROTOCOLO_LINAJE): por linaje, generaciones 2–20, E = éxitos con herencia − éxitos del control.
- (a) DoorKey-8x8 y Unlock sin manual: se informan, para la rama y para `main`, la suma, la mediana de E y el Wilcoxon
  unilateral de E < 0 (`zero_method="wilcox"`, `alternative="less"`), y la diferencia rama − `main` por linaje.
  **Regla de parada:** si en alguna de las dos la rama queda claramente por debajo de sin herencia (mediana de E < 0 y
  Wilcoxon de E < 0 con p < 0,05), PARA.
- (b), solo informa: LavaGapS7 y DistShift1 sin manual, y LavaGapS7 con P02 invertido: sumas de E y de L, rama frente a
  `main`. (c), solo informa: FourRooms sin manual, E.

## 3e · Variantes reservadas

Solo si 3a y 3b salen en desarrollo (las firmas que decide cada prueba aparecen y la ablación hace lo esperado), una sola
vez: laboratorio 5010–5019 (instinto, su variante de la especificación, legados con contraste de donantes de la
variante, uno por semilla) y cámara 5040–5049 (instinto, la variante de su especificación). 30 vidas por semilla (300
por condición). No se repiten.

## 3f · Regresión de las pruebas animales anteriores

Sobre el commit final, en desarrollo (31 y 32, 30 vidas): extinción en el laboratorio y en la cámara (sin asistir) y
apetito específico en la cámara. Deben seguir saliendo sus firmas: extinción, adquisición y extinción en el laboratorio,
y adquisición, extinción y recuperación en la cámara (las de la sección 8.5 de LABORATORIO_ANIMAL); apetito específico,
la conjunción de sus dos preferencias.

## Control de humo (PUERTAS 8.4), rama frente a `main`

- Crafter: semillas 31–33, 20 000 pasos, plazo lógico 40, **con herencia** (`evaluar_crafter.py --pasos 20000 --semilla S --vista oficial --manual estricto --perfil Equilibrado --plazo-logico 40`).
  El paso 1c lo midió con `--sin-herencia`; aquí va con herencia porque el mecanismo solo actúa cuando hay legado. Sin
  herencia, la rama debe ser idéntica a `main`: lo comprueban las firmas 31 y 32 de la equivalencia.
  Para: Score de la rama < 80 % de la de `main` en alguna semilla, o desaparece un logro que `main` consigue en 3
  episodios o más. Se informa la tabla de muertes por causa.
- MiniGrid: niveles 1–3, semilla 31, 50 episodios, con y sin manual. Para: alguna tarea baja más de 20 puntos de éxito
  (DoorKey-5x5 sin manual: la excepción vigente, que no empeore). Si algo queda a 5 puntos o menos del límite, se
  confirma con la semilla 32 sin cambiar nada.
- Equivalencia e invariancia contra las referencias de la etapa 0, en serie y sin carga: solo información.

## Iteración 4 (autorizada por el autor como excepción; escrita el 11/12/2026 antes de medir)

- **Arreglo** (`5b02597`): soltar para probar solo cuando lo que se lleva lo pedía un requisito heredado refutado. Sin
  ningún otro cambio de mecanismo.
- **Flexibilidad (3a):** con el legado falso, la proporción de vidas que abren y la latencia no son peores que las del
  **control** (sin legado) en más de los márgenes declarados (10 puntos, IC 98 % de Newcombe pareado; 30 pasos, IC 98 %
  t). **Sin condición previa.** «Sin el medio» se informa con la misma estadística. Especificación de instinto de
  MiniGrid: iteración de diseño 3, hash nuevo. El azar pasa a esperar «aparece» en la flexibilidad (ignora el legado).
  Los legados con contraste se regeneran con el hash nuevo (mismos donantes y semillas) y deben ser idénticos en
  contenido a los de la etapa 1; si no lo son, se informa y se usan los nuevos.
- **Criterio 3c, separado en dos** (rama; linaje corto de 10 generaciones, DoorKey-8x8 sin manual y Crafter 31h, semilla
  31, repetido sobre el commit del arreglo porque los datos de la iteración 3 no guardan la evidencia propia de cada
  vida; las herramientas registran ahora, por generación, el peso que llegó y la evidencia propia de cada proposición,
  `herramientas/evidencia_linaje.py`):
  - (a) **lo heredado sin demostrar en la propia vida no crece:** ningún previo del legado cuya vida no tuvo evidencia
    propia (ni confirmaciones vividas ni refutaciones) sale con más peso del que llegó al nacer, en ninguna generación de
    ninguno de los dos mundos. Cumple o no cumple.
  - (b) **lo demostrado en cada vida** (previos con evidencia propia): su peso puede crecer; se informa por generación con
    su máximo y su Spearman.
  - El cálculo es `analizar_superposicion_it4.py` (tolerancia 0,0015 por el redondeo a 3 decimales del peso).
  - `main` no tiene el registro; se informa con la aproximación de la iteración 3 (peso de los previos que no suben en
    la generación), solo como información.
- **Se vuelve a medir sobre el commit del arreglo:** humo de MiniGrid (semilla 31 y confirmación 32, niveles 1–3, con y
  sin manual; criterio 8.4; DoorKey-5x5 sin manual no peor que `main`), linajes 3d (DoorKey y Unlock, mismas semillas y
  protocolo; misma regla de parada), instinto 3a y 3b, Crafter (humo 31–33) y la regresión 3f.
- **`main` de referencia:** `origin/main` es ahora `6da8969`, que solo cambia documentos respecto a `39090d0` (ningún
  fichero de `ida/`, `herramientas/` ni `tests/`): se reutilizan las mediciones de `main` de la iteración 3.
- **Variantes reservadas**, una sola vez: laboratorio 5010–5019 solo si salen en desarrollo las tres firmas del
  instinto en MiniGrid; cámara 5040–5049 solo para la flexibilidad, si sale en desarrollo (la ventaja de la cámara se
  anota como límite del instrumento).
- Si se mantiene alguna parada (Unlock por debajo de sin herencia con p < 0,05, o el humo fuera del criterio), PARA.
