# Fase 1 · Paso 3 · La herencia como previo que se desvanece (R3 y R4): informe

> 11/12/2026. Rama `conducta/herencia-previo`, desde `origin/main` `39090d0`. Modo rápido, puertas 8.4. Plazo lógico 40 en
> todas las mediciones; **0 latidos cortados** en todas (comprobado sobre todos los JSON de `etapa3/`). Semillas: desarrollo
> (Crafter 31–33; MiniGrid, laboratorio y cámara 31–32; linajes 201–210). No se ha usado ninguna semilla de validación ni
> reservada: la 3e no se ejecutó.

## 0. Veredicto

**El paso PARA, por dos condiciones del encargo:**

1. **3d, regla de parada:** en Unlock sin manual, la rama queda claramente por debajo de sin herencia (suma de E −34,
   mediana −3,5, Wilcoxon unilateral E < 0, p = 0,018). En DoorKey-8x8 no se dispara la regla (suma −7, mediana −1,5,
   p = 0,098).
2. **Control de humo de MiniGrid:** DoorKey-6x6 sin manual baja 22 puntos con la semilla 31 (86 → 64; el límite es 20).
   Con la semilla 32 (confirmación, sin cambiar nada) baja 12. DoorKey-5x5 sin manual, la excepción que no debía
   empeorar, baja 6 puntos con la 32 (igual con la 31).

Se usaron las tres iteraciones permitidas. No se ha escrito código después de medir. No se propone fusionar.

Lo que sí sale, comprobado:
- El defecto de partida (0/60 con legado) desaparece.
- En el laboratorio de MiniGrid aparecen la ventaja y la práctica del instinto.
- El peso de lo heredado deja de sumarse entre generaciones en DoorKey.
- DoorKey y Unlock en linaje mejoran mucho frente a `main` con herencia.
- Crafter con herencia mejora frente a `main` (Score de 1,63 a 2,08 veces) sin perder logros.
- La regresión de las pruebas animales anteriores se mantiene.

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
| (este) | datos de la etapa 3, este informe y la sección 10 de `docs/LABORATORIO_ANIMAL.md` |
