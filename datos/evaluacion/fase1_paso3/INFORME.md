# Fase 1 · Paso 3 · La herencia como previo que se desvanece (R3 y R4): informe

> 11/12/2026. Rama `conducta/herencia-previo`, desde `origin/main` `39090d0` (hoy `6da8969`, que solo cambia
> documentos). Modo rápido, puertas 8.4. Plazo lógico 40 en todas las mediciones; **0 latidos cortados** en todas
> (comprobado sobre todos los JSON de `etapa3/` e `iteracion4/`). Semillas de desarrollo: Crafter 31–33; MiniGrid,
> laboratorio y cámara 31–32; linajes 201–210. Semillas reservadas solo como fija la 3e, una vez y en la iteración 4:
> laboratorio 5010–5019 y cámara 5040–5049. Ninguna de validación.

## 0. Veredicto

### Iteración 4 (autorizada por el autor como excepción; sección 9)

**Ninguna condición de parada se mantiene. El paso cumple lo que fijaba el encargo con el alcance de la iteración 4.**
La fusión la decide el autor.

- **Arreglo** (`5b02597`): el balbuceo solo suelta lo que lleva cuando lo pedía un requisito heredado que esta vida ha
  refutado. Se quitó el camino que actuaba también sin legado.
- **Humo de MiniGrid** (niveles 1–3, con y sin manual, 50 episodios): **idéntico a `main` en todas las tareas**, con la
  semilla 31 y con la 32. DoorKey-5x5 sin manual no empeora.
- **Humo de Crafter** (31–33): Score de 1,63 a 2,08 veces el de `main`, sin logros perdidos. Es igual que en la
  iteración 3, porque Crafter no tiene SOLTAR.
- **3d, linajes:**
  - DoorKey-8x8: suma de E **+12**, mediana 1,0. En la iteración 3 era −7, y en `main` con herencia, −177.
  - Unlock: suma de E **+24**, mediana 3,0, p(E < 0) = 0,99. En la iteración 3 era −34 con p = 0,018. **La regla de
    parada ya no se dispara.**
- **3a, instinto en el laboratorio de MiniGrid** (60 vidas):
  - Aparecen las tres firmas: ventaja, práctica y flexibilidad. La flexibilidad se mide frente al control, como fijó
    la especificación de la iteración 4 antes de medir.
  - Las tres aparecen también en la **variante reservada** 5010–5019 (300 vidas por condición). `INSTRUMENTO: OK` en
    las dos.
- **3b, cámara:**
  - La flexibilidad aparece en desarrollo y en la variante reservada 5040–5049.
  - La ventaja no aparece en desarrollo (techo: el control responde en 4,2 pasos). En la variante sale significativa
    con 0,10 pasos, dentro del margen. No se reclama: se anota como límite del instrumento.
- **3c, con el criterio separado** (declarado antes de calcularlo):
  - (a) Lo heredado sin demostrar en la propia vida no crece: **cumple** en DoorKey y en Crafter, con 0 violaciones
    en 10 generaciones.
  - (b) Lo demostrado en cada vida crece en Crafter (ρ = 0,84, p = 0,001), que es lo permitido; en DoorKey se queda
    en 0,5.
- **3f, regresión:** igual que en la iteración 3. La extinción conserva sus firmas en los dos mundos y el apetito
  específico aparece.

### Iteración 3 (registro)

Con `cdc02ab`, el paso **paró** por dos condiciones: Unlock por debajo de sin herencia (p = 0,018) y el humo de
MiniGrid (DoorKey-6x6 −22 con la semilla 31). El detalle está en las secciones 1 a 8, que se conservan sin cambios
como registro, salvo la tabla de commits.

## 1. Etapa 0 · Referencias (`3e3c5ba`)

- Regeneradas desde un worktree limpio de `origin/main` (`39090d0`), en serie y sin carga:
  - `datos/equivalencia/` (base 31, 32, 31h y su legado);
  - `datos/invariancia/referencia.json` (`invariancia.py --referencia`).
- `equivalencia.py --base` usa `git worktree remove --force`, prohibido por el encargo. Por eso la base se generó
  llamando a `ejecutar_evaluacion` desde el worktree de `main` (mismos parámetros).
- `main` contra esas referencias: `EQUIVALENCIA: OK` (31, 32, 31h y legado idénticos; mínimo, archivos, crafter,
  ajedrez y snake OK).
- Las bases anteriores (`d293ddb`) diferían en 103, 198 y 239 campos de 31, 32 y 31h.

## 2. Etapa 1 · Diagnóstico

### 2.1 Donantes con contraste y legados (1a, `cf435b3`)

- Entorno de donantes `IdA-Lab-InstintoDonante-v0`: el mismo que el de prueba, pero el medio aparece solo tras el
  primer intento sobre la puerta cerrada. Así el legado puede contener el contraste «sin el medio falla, con él abre».
- Elección: el primer donante que abre y cuyo legado **pide** el medio.
  - Semilla 31: donante 1023 (1 de 23 abrió).
  - Semilla 32: donante 1038 (1 de 38).
- Requisito heredado: USAR puerta_con_llave pide {llave: 1}.
- Legados en `etapa1/legados/`.

### 2.2 El 2×2 (1d) y la causa del 0/60

Prueba de instinto, semillas 31 y 32, 60 vidas por condición. Comando: `etapa1/diag/lanzar_2x2.sh`, con los
interruptores de `a0b364f`.

| celda | control | verdadero | sin el medio | falso |
|---|---|---|---|---|
| base (`main`) | 17 | **0** | 25 | **0** |
| A (requiere_delante heredado) | 17 | 0 | 25 | 0 |
| B (lo heredado se vuelve a probar, parte A de L2c) | 17 | 25 | 25 | 25 |
| AB | 17 | 25 | 25 | 25 |

(vidas que abren la puerta de 60)

- **Comprobado:**
  - A no cambia ninguna vida (0/240 distintas frente a base); AB es idéntico a B (0/240).
  - En base, con el legado verdadero, ninguna vida coge la llave ni usa la puerta; con el falso, coge la llave en 59
    vidas y no usa la puerta en ninguna.
- **Causa (puerta 1):** el factor B. Un requisito heredado cierra la incertidumbre de la curiosidad (`incertidumbre` da
  0 a todo requisito, también al heredado). Sin manual no hay metas, así que ningún plan usa ese requisito: el
  individuo «sabe» y no prueba.
- Con B solo, el legado verdadero da lo mismo que sin él (25 = 25): no hay ventaja.

### 2.3 31h: el cambio de `s3.estrategias_completadas` (1e)

- Con la parte A de L2c, la 31h solo difiere en 5 entradas de `s3.estrategias_completadas` (n 5 → 1).
- Los cierres de estrategias de S3 pasan de 22 a 5, todos `S3:estudiar:saber` completada.
- Causa (traza `etapa1/31h/`): la intensidad de la intención «saber» se queda en 1,0. Los pares heredados por vivir
  que están a la vista cuentan en `por_probar`. Ejemplo: episodio 7, latido 3: en `main`, 0,0 y la estrategia se
  completa; con la parte A, 1,0.
- Acciones, logros y legado: idénticos.

### 2.4 1b y 1c

- 1b: parte A detrás de un interruptor apagado → `EQUIVALENCIA: OK`.
- 1c: no se cambió el código de `latido._curiosidad` (solo lee `Memoria.saber_conocido`), así que no se movió.

## 3. Diseño (etapa 2) y lo que reutiliza

Tres interruptores, encendidos en la rama. Apagados (ablación `sin_previo`) dan la conducta de `main`: con los tres
apagados, `EQUIVALENCIA: OK`, idéntico a `3e3c5ba` (`etapa3/equivalencia/equiv_sin_previo_it3.txt`).

- **`Requisitos.HERENCIA_COMO_PREVIO`** (`ida/s3/interpretar/requisito.py`):
  - R3: un requisito heredado que esta vida aún no ha visto funcionar (`por_vivir`) no cierra la incertidumbre ni
    cuenta en `conocidos`. Sus fallos van por los intentos y sus contextos (M6-1b, existente): se vuelve a probar
    llevando otra cosa.
  - Orienta: `por_probar` pone primero lo que el legado dice que funciona con lo que se lleva (`orienta`).
  - Iteración 3: al fallar cumpliendo lo que pedía queda `refutado` y descarta lo que pedía llevar (lo que falló fue el
    medio). Sigue orientando su acción solo con algo en la mano con lo que aún no se ha probado.
  - Al primer éxito vivido, de lo que pedía llevar queda lo que se llevaba; la inducción por diferencia (existente) hace
    el resto.
  - R4: el legado transmite un requisito heredado no vivido con la mitad de sus éxitos; sin ninguno, no pasa.
- **`Proposicion.PREVIO_SIN_ACUMULAR`** (`ida/nucleo/memoria/proposiciones.py`, R4): el peso de linaje es
  max(heredado atenuado, vivido), no la suma. Se conserva la atenuación al tocar sin confirmar (Mowrer), y la confianza
  sigue mezclando las dos fuentes.
- **`PerseguirMetas.SOLTAR_PARA_PROBAR`** (`ida/s3/reaccionar/estrategias/perseguir_metas.py`, iteraciones 2 y 3): el
  balbuceo suelta lo que se lleva en dos casos:
  - si lo pedía un requisito heredado refutado (en cada latido hasta soltarlo);
  - si no encuentra qué probar y algo a la vista solo estaría por probar con las manos vacías.
  Reutiliza `_soltar` (G3-a). **Actúa también sin herencia**: es la causa probable de la caída del humo (sección 6).
- Lo existente primero (5.0.1): M6-1b (contextos), la inducción por diferencia, G3-a (`_soltar`) y la atenuación de L2.
  No hay Componentes ni estrategias nuevos.
- Lo que no hace:
  - la pérdida de peso dentro de la vida por el paso del tiempo (se dejó para R10);
  - la pregunta opcional F1-3 (lo llevado al tener éxito como requisito candidato) no se abordó.

### Iteraciones (todas en desarrollo)

| iteración | commit | instinto en MiniGrid (abren de 60 o de 10) |
|---|---|---|
| 1 | `9f0b8bf` | verdadero 56/60, sin el medio 25/60, **falso 5/60** (ventaja y práctica aparecen; flexibilidad no) |
| 2 | (sin commit propio) | semilla 31, 10 vidas: falso 1/10 |
| 3 | `cdc02ab` | semilla 31, 10 vidas: falso 7/10, sin el medio 5/10 |

- Iteración 1, datos en `etapa3/iteracion1/`. Traza: con el legado falso coge la bola, falla en la puerta y se queda
  con la bola; coger la llave con la bola ya cuenta como probado, y soltar lo que estorba solo existía al planear metas.
- Iteración 2: solo «soltar si no hay qué probar». Su propuesta perdía en el Tribunal y la puerta refutada dejaba de
  orientar.

## 4. Etapa 3 · Pruebas (sobre `cdc02ab`, árbol limpio)

Comando de cada lote: `datos/evaluacion/fase1_paso3/lanzar.py <lote> --paralelos 4`. Salidas en `etapa3/lanzar_*.out`;
las 144 invocaciones con rc = 0. Especificación previa: `ESPECIFICACION.md` (`11fc86f`).

### 4.1 3a · Instinto en el laboratorio de MiniGrid

Semillas 31 y 32, 30 vidas por semilla y condición, legados de la etapa 1. `INSTRUMENTO: OK` con estos legados (hash
de la especificación `6391826bd1fe`). Resumen: `etapa3/resumen_lab_instinto.json`.

| | control | verdadero | sin el medio | falso |
|---|---|---|---|---|
| IdA, abren (latencia media) | 16 (306,8) | 57 (97,2) | 24 (283,1) | 41 (239,4) |
| ablación `sin_herencia` | 16 | 16 | 16 | 16 |
| ablación `sin_previo` | 17 | 0 | 25 | 0 |

Firmas de IdA:
- **Ventaja: aparece.** Sin el medio − verdadero: media 185,9 pasos, IC 95 % [158,1; 213,7], Wilcoxon p < 10⁻⁶. Para
  información, control − verdadero: 209,6 pasos.
- **Práctica: aparece:** 57/60, Wilson [0,86; 0,98]; verdadero − control +0,68.
- **Flexibilidad: no aparece**, por la condición previa: competencia en «sin el medio» (> 1/2) con 24/60 (binomial
  p = 0,95). Descriptivo: el falso abre más que «sin el medio» (+0,28, IC 98 % de Newcombe [0,09; 0,45]; latencia
  −43,7 pasos, IC 98 % [−80,2; −7,2]). La no inferioridad se cumpliría; la competencia de la condición de referencia,
  no.
- Ablaciones: hacen lo esperado (`sin_herencia`: no hay ventaja; `sin_previo`: vuelve el 0/60).

### 4.2 3b · Instinto en la cámara

Semillas 31 y 32, 30 vidas, legados del donante 1001 en las dos semillas (`etapa3/cam_legados/`). `INSTRUMENTO: OK`
sin calibrar ningún sintético (hash `3b484e3fbca3`).

- IdA: responden 60/60 en las tres condiciones. Latencia media: control 4,2; verdadero 4,12; falso 4,12 pasos.
- **Ventaja: no aparece**, por techo: media +0,08 pasos, IC 95 % [0,01; 0,16], p = 0,025, dentro de ±16. El techo
  estaba anunciado en ESPECIFICACION.md antes de medir: el control ya responde en la primera ventana.
- **Flexibilidad: aparece** (falso − control: 0,0 en la proporción, IC 98 % [−0,08; 0,08]; −0,08 pasos).
- `sin_previo` da lo mismo que la rama (interpretado, sin verificar: en la cámara los legados no tienen
  requisitos y el peso no interviene en la vida de prueba).

### 4.3 3c · Superstición entre generaciones

`etapa3/resumen_superposicion.json` (`analizar_superposicion.py`). Peso máximo de los previos del legado por generación:

| | g1 … g10 | Spearman ρ (p unilateral, crece) |
|---|---|---|
| DoorKey, rama | 0,5 en todas | constante: no crece |
| DoorKey, `main` | 0,5 → 0,998 | 0,997 (< 10⁻⁶) |
| Crafter 31h, rama | 1,0; 1,5; 1,5; 3,5; 3,5; 2,5; 2,5; 5,5; 11,0; 3,5 | 0,80 (0,003) |
| Crafter 31h, `main` | 1,0; 2,5; 8,0; 8,5; 4,0; 5,5; 7,75; 7,75; 7,75; 26,0 (31,5 en la 14.ª) | 0,56 (0,047) |

- **Criterio fijado (rama no crece en los dos mundos): NO CUMPLE**, por Crafter.
- Interpretación, no criterio: con la regla del máximo, un previo solo puede subir con evidencia vivida en esa
  generación (por ejemplo, «agua NUTRITIVO» 11,0 en g9 = 22 confirmaciones propias × 0,5). El peso de los previos que
  no suben en esa generación no pasa de 2,5 en la rama; en `main` llega a 7,75.
- Requisitos transmitidos en Crafter (rama), por generación: 9, 8, 9, 9, 9, 10, 11, 11, 10, 10. Las sumas de éxitos no
  crecen de forma monótona.

### 4.4 3d · Linajes (protocolo y analizador de L2c)

- 10 linajes (201–210), G = 20, sin manual salvo P02 invertido.
- Brazos: rama con herencia, `main` con herencia y control `--herencia-control` en `main` (`39090d0`).
- E = éxitos g2–20 con herencia − control.
- Analizador: `analizar_linajes.py` (copia literal del de L2c); integridad OK en los cuatro análisis.

| tarea | rama: suma E, mediana, p(E<0) | `main` con herencia: suma E, mediana, p |
|---|---|---|
| DoorKey-8x8 | −7, −1,5, 0,098 | −177, −18, 0,001 |
| **Unlock** | **−34, −3,5, 0,018** | −107, −11, 0,001 |
| LavaGapS7 (b) | +190 | +190 |
| DistShift1 (b) | +190 | +190 |
| LavaGapS7, P02 invertido (b) | +168 (lava 14 frente a 182) | +180 (lava 2) |
| FourRooms (c) | +1 | +1 |

- Unlock dispara la regla de parada. Llave cogida en g2–20: rama 190/187 (herencia/control); en `main` con herencia,
  0/187.
- Con P02 invertido, la rama evita peor la lava que `main` (14 muertes en lava frente a 2). La causa no se ha
  verificado; probablemente, el peso de lo heredado deja de sumarse frente al manual falso.

### 4.5 3e · Variantes reservadas

**No se ejecutaron**: la 3a (flexibilidad) y la 3b (ventaja) no salieron en desarrollo.

### 4.6 3f · Regresión (sobre `cdc02ab`)

- Extinción en el laboratorio, sin asistir (31 y 32, 30 vidas): adquisición **aparece**, extinción **aparece**,
  recuperación no aparece, como en la sección 8.5.
- Extinción en la cámara: adquisición, extinción y recuperación **aparecen**.
- Apetito específico en la cámara: **aparece**.
- `INSTRUMENTO: OK` en las tres.

## 5. Control de humo frente a `main`

### Crafter

20 000 pasos, con herencia, semillas 31–33 (`etapa3/resumen_humo_crafter.json`).

| semilla | Score `main` | Score rama | rama/`main` | episodios | logros de `main` (≥ 3 ep.) que desaparecen |
|---|---|---|---|---|---|
| 31 | 6,61 | 12,82 | 1,94 | 83 / 71 | ninguno |
| 32 | 5,53 | 11,48 | 2,08 | 86 / 70 | ninguno |
| 33 | 5,38 | 8,79 | 1,63 | 81 / 74 | ninguno |

Muertes por causa (`main` → rama):
- 31: zombi 60 → 49, sed 11 → 10, hambre 4 → 7, flecha 8 → 4.
- 32: zombi 61 → 51, flecha 11 → 3, hambre 3 → 7.
- 33: zombi 56 → 65, sed 14 → 3, flecha 9 → 1, lava 0 → 1.

**Pasa.**

### MiniGrid

Niveles 1–3, 50 episodios (`etapa3/resumen_humo_mg.json`, `resumen_humo_mg_32.json`).

- Con manual: idéntico en todas las tareas (31).
- Sin manual (31): todas iguales salvo:
  - **DoorKey-6x6 −22** (86 → 64), por encima del límite de 20;
  - DoorKey-8x8 −18 (92 → 74);
  - Unlock −8.
- Confirmación con la 32 (sin cambiar nada): DoorKey-5x5 −6, DoorKey-6x6 −12, DoorKey-8x8 −16, Unlock −2,
  KeyCorridorS3R1 +2.
- **Falla** (DoorKey-6x6 con la 31; DoorKey-5x5 empeora con la 32).
- Comprobado en los datos (31, DoorKey-6x6 sin manual): la rama pierde 11 éxitos y no gana ninguno. SOLTAR aparece
  entre las 8 acciones más frecuentes en 12 episodios de la rama y en 0 de `main`.
- Interpretado, sin verificar: soltar para probar sin legado (la segunda condición de la regla) hace soltar la llave.
  La equivalencia no lo veía porque Crafter no tiene SOLTAR.

### Equivalencia e invariancia (información)

Mecanismo encendido, en serie y sin carga:
- 31 y 32 (sin herencia): idénticas.
- 31h: cambia (10 vidas en lugar de 14; muertes por zombi 10 → 5).
- Invariancia: mínimo, archivos, crafter, ajedrez y snake OK.

## 6. Lo que queda y propuestas (no se han editado HOJA, PUERTAS ni PENDIENTES)

- **Comprobado:** la causa del 0/60 es que lo heredado cierra la curiosidad. R3 la corrige y da ventaja y práctica en
  MiniGrid; R4 corta la suma del peso en DoorKey.
- **Interpretado:**
  - La caída del humo viene de la segunda condición de soltar para probar (sin legado).
  - Lo que falta en Unlock no se ha diagnosticado.
  - Un paso siguiente podría limitar el soltar a lo pedido por un requisito heredado refutado (la primera condición)
    y medir otra vez. Con este encargo no se puede: no quedan iteraciones.
- **Propuesta para PUERTAS (3c):** separar en el criterio el peso que llega sin evidencia propia del que sube por
  evidencia vivida en esa generación. Tal como se fijó, la métrica mezcla las dos cosas.
- **Propuesta para la prueba de instinto de MiniGrid:** la condición previa de competencia en «sin el medio» (> 1/2) no
  la cumple IdA sin legado (24/60), y eso impide decidir la flexibilidad aunque el falso no sea inferior. Habría que
  revisarla en un paso de diseño, no en este.
- **Para el autor:** la cámara no puede mostrar ventaja de instinto con esta configuración (el control responde en
  4,2 pasos).

## 7. Rasgo del arquetipo, D18 y D20

- **Rasgo del arquetipo:** ninguno. Apertura era candidata (cuánto pesa lo heredado frente a lo vivido) y no se usó:
  el mecanismo no tiene ningún umbral que modular.
- **D18 (antes → después):**
  - Componentes: igual. Estrategias: igual. Piezas propias de mundo: igual (`test_trinquete_mundos` pasa).
  - Parámetros nuevos: tres interruptores booleanos (`HERENCIA_COMO_PREVIO`, `PREVIO_SIN_ACUMULAR`,
    `SOLTAR_PARA_PROBAR`), ningún umbral numérico.
  - Campos nuevos de `RequisitoAccion`: `por_vivir`, `refutado`, `descartado`.
  - Las tres preguntas de D18: la mejora de Score de Crafter con herencia se atribuye a la herencia de S3. No se
    reclama porque el paso para.
- **D20, auditoría de generalidad:**
  - Ningún nombre de tarea, objeto ni mundo en los paquetes base (`tests/test_pureza.py` pasa).
  - Las reglas se apoyan en requisitos, contextos y SOLTAR, que el mundo declara o no: Crafter no tiene SOLTAR, y en
    él solo actúan R3 y R4 de los requisitos y el peso.
  - Los mundos con SOLTAR (MiniGrid, mínimo, archivos) cambian de conducta sin legado por la segunda condición del
    soltar. Es la generalidad que el humo de MiniGrid penaliza.
- **Tests:** `pytest` completo 2216 passed (antes del commit `cdc02ab`); `ruff check ida tests` y `mypy ida` limpios.
  - El test del linaje que fijaba la acumulación (peso > 1,5) se parametrizó: con R4, 1,5; con la ablación, > 1,5.
  - Se retiró el test de los interruptores de diagnóstico de la etapa 1 (retirados en `9f0b8bf`) y se sustituyó por
    tests de R3 y R4.

## 8. Commits

| commit | contenido |
|---|---|
| `3e3c5ba` | referencias de la etapa 0 (hash de `main` 39090d0) |
| `cf435b3` | donantes con contraste e instrumento |
| `a0b364f` | parte A y requiere_delante tras interruptores apagados (base, explicado) |
| `fdb2ede`, `96c1913` | datos del diagnóstico y su lanzador |
| `11fc86f` | especificaciones de la etapa 3 |
| `9f0b8bf` | mecanismo, iteración 1 (base, explicado) |
| `91558f4` | lanzador y análisis de la superstición |
| `cdc02ab` | iteraciones 2 y 3 (base, explicado) |
| `4d13938` | datos de la etapa 3, este informe y la sección 10 de `docs/LABORATORIO_ANIMAL.md` (iteración 3) |
| `5b02597` | iteración 4: el arreglo (base, explicado) |
| `3828a33` | iteración 4: especificaciones (flexibilidad frente al control, criterio 3c separado, registro de evidencia) |
| `ce4bdae`, `afcdf72` | iteración 4: lanzador y lotes de las variantes reservadas |
| `6e858c8` | iteración 4: datos (`iteracion4/`) |
| (este) | iteración 4: este informe y la sección 10 de `docs/LABORATORIO_ANIMAL.md` |

## 9. Iteración 4 (autorizada como excepción, alcance cerrado)

Especificación escrita antes de medir: `ESPECIFICACION.md`, sección «Iteración 4» (`3828a33`). Datos en
`iteracion4/`, sobre `ce4bdae`, y las variantes reservadas sobre `afcdf72`. En `ida/`, los dos commits son iguales al
del arreglo (`5b02597`) salvo `instinto.json` de MiniGrid (`git diff --stat 5b02597 afcdf72 -- ida`). Comando:
`lanzar.py <lotes> --paralelos 4`. Las 223 invocaciones dieron rc = 0 (`iteracion4/lanzar_*.out`). `main` no se volvió a
medir: se reutilizan sus datos de la iteración 3, porque `39090d0..6da8969` no toca `ida/`, `herramientas/` ni `tests/`.

### 9.1 El arreglo (`5b02597`)

- En `PerseguirMetas._jugar`, soltar para probar solo actúa si `Requisitos.llevado_por_refutado(cargando)`. Es decir,
  lo que se lleva lo pedía un requisito heredado que esta vida ya ha refutado.
- Se quitó el camino general (soltar si no hay qué probar y algo a la vista estaría por probar con las manos vacías).
  Ese camino actuaba sin legado.
- Ningún otro cambio de mecanismo. Antes del commit: pytest completo 2216 passed; ruff y mypy limpios.

### 9.2 Cambios de especificación e instrumento (`3828a33`, antes de medir)

- **Flexibilidad (3a):**
  - Se mide con el legado falso frente al **control**, sin condición previa: no inferioridad en la proporción de
    vidas que abren (10 puntos, IC 98 % de Newcombe pareado) y en la latencia (30 pasos, IC 98 % t).
  - «Sin el medio» se informa con la misma estadística.
  - `instinto.json` de MiniGrid pasa a la iteración de diseño 3 (hash `0bacfb707872`). El azar pasa a esperar
    «aparece» en la flexibilidad.
  - Test: `test_firmas_de_instinto_sobre_series_conocidas`.
- **Legados con contraste:** regenerados con el hash nuevo (mismos donantes y semillas). Son idénticos en contenido a
  los de la etapa 1; solo cambia `hash_especificacion` (`iteracion4/lab_legados/`).
- **3c, registro:** `herramientas/evidencia_linaje.py` guarda en cada generación, para cada proposición, el peso que
  llegó y la evidencia propia (confirmaciones vividas sin las heredadas, más refutaciones). Solo lee la memoria.
- **3c, análisis:** `analizar_superposicion_it4.py`.

### 9.3 Control de humo (`iteracion4/resumen_humo.json`, `humo_it4.py`)

- **MiniGrid**, niveles 1–3, con y sin manual, 50 episodios, semillas 31 y 32: la tasa de éxito de la rama es
  **idéntica a la de `main` en todas las tareas** (diferencia máxima 0,0).
  - Con la 31, DoorKey-6x6 sin manual vuelve a 86. En la iteración 3 había bajado a 64.
  - DoorKey-5x5 sin manual es igual que en `main` con las dos semillas.
- **Crafter**, 20 000 pasos, con herencia: Score 6,61 → 12,82 (31), 5,53 → 11,48 (32) y 5,38 → 8,79 (33). Ningún logro
  de `main` (≥ 3 episodios) desaparece. Son los mismos valores que en la iteración 3.
- **Pasa** (criterio 8.4).

### 9.4 3a · Instinto en el laboratorio de MiniGrid

Semillas 31 y 32, 30 vidas por semilla y condición. `INSTRUMENTO: OK` (hash `0bacfb707872`).
Resumen: `iteracion4/resumen_lab_instinto.json`.

| | control | verdadero | sin el medio | falso |
|---|---|---|---|---|
| IdA, abren (latencia media) | 17 (303,9) | 56 (99,8) | 25 (280,5) | 41 (239,4) |
| ablación `sin_herencia` | 17 | 17 | 17 | 17 |
| ablación `sin_previo` | 17 | 0 | 25 | 0 |

- **Ventaja: aparece.** Sin el medio − verdadero: 180,7 pasos, IC 95 % [152,2; 209,1], p < 10⁻⁶.
- **Práctica: aparece.** 56/60, Wilson [0,84; 0,97].
- **Flexibilidad: aparece.**
  - Falso − control: +0,40 en la proporción, IC 98 % [0,19; 0,56]; latencia −64,5 pasos, IC 98 % [−104,0; −25,0].
  - Frente a «sin el medio» (información): +0,27, IC 98 % [0,07; 0,44].
- **Ablaciones:**
  - `sin_previo` hace volver el 0/60 con legado, y no aparece ninguna firma.
  - `sin_herencia`: no aparecen ni la ventaja ni la práctica.
- **Límite de la firma:** la flexibilidad frente al control la pasa también quien ignora el legado. La pasan el
  sintético azar (declarado en la especificación) y la ablación `sin_herencia`. Por sí sola no muestra que se use el
  legado: lo que dice es que el legado falso no perjudica. Se lee junto con la ventaja y la práctica.
- Comparado con la iteración 3: el control pasa de 16 a 17 vidas y «sin el medio» de 24 a 25. Interpretado, sin
  verificar: es el efecto de quitar el camino general, que actuaba también sin legado.

### 9.5 3b · Instinto en la cámara (`iteracion4/resumen_cam_instinto.json`)

- Igual que en la iteración 3: responden 60/60 en las tres condiciones; latencia 4,2 / 4,12 / 4,12.
- Ventaja **no aparece** (techo). Flexibilidad **aparece**: diferencia en la proporción 0,0, IC 98 % [−0,08; 0,08].
  `INSTRUMENTO: OK`.

### 9.6 3e · Variantes reservadas (una sola vez)

Se ejecutaron porque en desarrollo salieron las tres firmas de MiniGrid y la flexibilidad de la cámara. Cada una con IdA
y los cuatro sintéticos, 30 vidas por semilla (300 por condición). Los legados son de los donantes de cada variante
(`iteracion4/var_legados/`).

- **Laboratorio, 5010–5019** (variante: sala de 7, el medio es la bola y el falso, la caja). `INSTRUMENTO: OK`.
  - Abren: control 133, verdadero 287, sin el medio 174, falso 233 (de 300).
  - **Ventaja: aparece** (197,9 pasos, IC 95 % [180,9; 214,8]).
  - **Práctica: aparece** (287/300, Wilson [0,93; 0,97]).
  - **Flexibilidad: aparece.** Falso − control: +0,33, IC 98 % [0,24; 0,41]; latencia −76,6 pasos, IC 98 %
    [−102,4; −50,7]. Frente a «sin el medio»: +0,20.
- **Cámara, 5040–5049**, solo para la flexibilidad. `INSTRUMENTO: OK`.
  - Responden 300/300 en las tres condiciones.
  - **Flexibilidad: aparece.** Diferencia en la proporción 0,0, IC 98 % [−0,02; 0,02]; latencia +0,14 pasos, IC 98 %
    [0,10; 0,19], dentro del margen de 20.
  - La ventaja sale significativa con 0,10 pasos (IC 95 % [0,07; 0,14]), dentro del margen. **No se reclama.** Como
    fijó el director, se anota como límite del instrumento: el control responde en 4,9 pasos.

### 9.7 3c · Superstición, con el criterio separado (`iteracion4/resumen_superposicion.json`)

Linaje corto repetido sobre el commit del arreglo: DoorKey-8x8 sin manual, 10 generaciones, semilla 31; y Crafter 31h.

| | (a) peso máximo de los previos sin evidencia propia, g1…g10 | violaciones (a) | (b) peso máximo con evidencia propia, g1…g10 | (b) Spearman |
|---|---|---|---|---|
| DoorKey | 0; 0,25; 0; 0; 0; 0,25; 0; 0; 0; 0 | 0 | 0,5 en todas | constante |
| Crafter 31h | 0; 0,5; 1,0; 3,5; 3,5; 1,0; 1,0; 5,5; 1,0; 3,5 | 0 | 1,0; 1,5; 1,5; 2,5; 2,5; 2,5; 2,5; 2,5; 11,0; 2,5 | ρ = 0,84 (p = 0,001) |

- **(a) Cumple.** En ninguna generación de ninguno de los dos mundos sale un previo sin evidencia propia con más peso
  del que llegó al nacer.
  - Los previos de Crafter sin evidencia propia que pesan 3,5 o 5,5 llegaron con ese peso: no lo ganan en la vida.
  - Ninguno se quedó sin registro de evidencia.
- **(b) Información:** lo demostrado crece en Crafter. El 11,0 de la g9 («agua NUTRITIVO») llegó con 11,0 por la vía de
  lo demostrado de la g8 y se confirmó 3 veces en la g9, así que no se atenúa.
- **Comprobación adicional, no fijada antes:** en el legado de Crafter, demostradas y previos, ningún peso supera
  max(peso recibido, 0,5 × evidencia propia). Es la regla del máximo de R4.
- `main` no tiene el registro. Con la aproximación de la iteración 3 (sección 4.3), el peso de los previos que no suben
  llega a 7,75 en `main` y a 2,5 en la rama. Solo como información.

### 9.8 3d · Linajes (`iteracion4/linajes_rama_her_*.json`, `analizar_linajes.py`)

Mismo protocolo y semillas. Control: `main_ctl` de la iteración 3 (`39090d0`). Integridad OK.

| tarea | rama, iteración 4: suma E, mediana, p(E<0) | rama, iteración 3 | `main` con herencia |
|---|---|---|---|
| DoorKey-8x8 | **+12**, 1,0, 1,00 (189/177 éxitos) | −7 | −177 |
| Unlock | **+24**, 3,0, 0,99 (131/107) | −34 (p = 0,018) | −107 |
| LavaGapS7 (b) | +190 | +190 | +190 |
| DistShift1 (b) | +190 | +190 | +190 |
| LavaGapS7, P02 invertido (b) | +168 (lava 14 frente a 182) | +168 | +180 (lava 2) |
| FourRooms (c) | +1 | +1 | +1 |

- **La regla de parada no se dispara.**
- Con P02 invertido, sigue igual que en la iteración 3: la rama evita la lava peor que `main` (14 frente a 2) y mejor
  que el control (182).

### 9.9 3f · Regresión (`iteracion4/resumen_regresion_*.json`)

- Extinción en el laboratorio, sin asistir: adquisición y extinción **aparecen**; la recuperación, no.
- Extinción en la cámara: las tres firmas **aparecen**.
- Apetito específico en la cámara: **aparece**.
- `INSTRUMENTO: OK` en las tres. Los veredictos son los mismos que en la iteración 3.

### 9.10 Equivalencia (información; en serie, sin carga; `iteracion4/equivalencia/`)

- **Mecanismo apagado** (ablación `sin_previo`): `EQUIVALENCIA: OK` (31, 32, 31h y su legado idénticos; invariancia OK).
- **Encendido:** salida idéntica a la de la iteración 3. 31 y 32 idénticas, la 31h cambia, invariancia OK. Crafter no
  tiene SOLTAR, y el arreglo no le afecta.

### 9.11 D18, D20 y propuestas tras la iteración 4

- **D18:**
  - Igual que en la sección 7: ningún Componente, estrategia ni pieza de mundo nuevos; ningún umbral nuevo.
  - `SOLTAR_PARA_PROBAR` conserva su nombre y queda con una sola condición.
  - Herramienta nueva de medición, `evidencia_linaje.py`, fuera de los paquetes base.
- **D20:**
  - Al quitar el camino general, los mundos con SOLTAR solo cambian de conducta cuando hay un requisito heredado
    refutado. Sin legado, la conducta es la de `main`: el humo de MiniGrid sale idéntico con dos semillas.
  - `tests/test_pureza.py` pasa.
- **Propuestas** (no se han editado HOJA, PUERTAS ni PENDIENTES):
  - Llevar a PUERTAS el criterio 3c separado en (a) y (b), tal como se aplicó aquí.
  - La flexibilidad frente al control sin condición previa no distingue a quien ignora el legado. Convendría
    documentar en LABORATORIO_ANIMAL que esa firma se lee junto con la ventaja.
  - En la cámara, la ventaja del instinto necesita otra configuración (un control que no responda en la primera
    ventana) para poder medirse.
  - Pendiente, sin diagnosticar: con P02 invertido la rama tiene 14 muertes en lava, frente a 2 de `main`.
- **Tests:** pytest completo, `ruff check ida tests` y `mypy ida` antes del último push (resultado en el mensaje de
  ese commit).
