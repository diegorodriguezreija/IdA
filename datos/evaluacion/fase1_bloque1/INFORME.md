# Fase 1, bloque 1 (modo rápido): la cámara operante, el arreglo 0c y la ley del efecto con la extinción (R11 y R2)

- Rama: `conducta/ley-efecto`, desde `main` d293ddb.
- Fecha: 10/12/2026.
- Semillas: 31 y 32 en el laboratorio y en la cámara, y 31 en el control de humo. No se usó ninguna semilla de validación ni reservada, y **no se ejecutó la variante reservada**.
- Todas las mediciones usan plazo lógico 40 y tuvieron **0 latidos cortados**.

**Resultado: PARADA, por dos razones independientes.**

1. **Principio 7** («si algo solo funciona en un mundo, PARA»): el hito no se cumple.
2. **Control de humo de MiniGrid:** cuatro tareas bajan más de 20 puntos, y la causa es el primer contacto (sección 7). Crafter pasa (94 % del Score de main).

- En la cámara, la extinción y la recuperación espontánea aparecen sin asistir, y cada ablación quita la suya.
- En el laboratorio de MiniGrid aparece la adquisición, pero no la extinción.
- La firma de adquisición de la cámara tampoco aparece: el aprendizaje es de un solo ensayo y no hay subida dentro de A.

Se paró tras la iteración 1 de las 3 permitidas, sin ajustar parámetros a las firmas.

## Índice

1. [El hito: firmas, estadística y ablaciones](#1-el-hito-firmas-estadística-y-ablaciones)
2. [Lo existente primero](#2-lo-existente-primero)
3. [El diseño de R11 y R2 (con el primer contacto)](#3-el-diseño-de-r11-y-r2-con-el-primer-contacto)
4. [La cámara operante (parte A)](#4-la-cámara-operante-parte-a)
5. [El arreglo 0c (parte B)](#5-el-arreglo-0c-parte-b)
6. [Los ajustes del director antes de la parte C](#6-los-ajustes-del-director-antes-de-la-parte-c)
7. [Control de humo y firmas de equivalencia](#7-control-de-humo-y-firmas-de-equivalencia)
8. [Recuperación espontánea](#8-recuperación-espontánea)
9. [El rasgo del arquetipo](#9-el-rasgo-del-arquetipo)
10. [Generalidad (D20) y sobriedad (D18)](#10-generalidad-d20-y-sobriedad-d18)
11. [Tests cambiados](#11-tests-cambiados)
12. [Desviaciones de procedimiento](#12-desviaciones-de-procedimiento)
13. [Propuestas para HOJA_DE_RUTA, PUERTAS_CONDUCTA y PENDIENTES](#13-propuestas-para-hoja_de_ruta-puertas_conducta-y-pendientes)
14. [Comprobado e interpretado](#14-comprobado-e-interpretado)
15. [Datos y cómo reproducirlos](#15-datos-y-cómo-reproducirlos)

## 1. El hito: firmas, estadística y ablaciones

**Cómo se midió:**

- Commit `fec89a4`, con el árbol limpio.
- Especificaciones de extinción:
  - laboratorio de MiniGrid, iteración 5, hash `1f010df351ca…`;
  - cámara, iteración 2, hash `a17c875df53e…`.
- 60 vidas por condición (30 por semilla), potencia 0,887 (Wilcoxon, dz 0,5), alfa 0,01, Holm en las firmas compuestas.
- Medido de 11:09 a 11:28, 4 trabajos en paralelo.
- `INSTRUMENTO: OK` en los dos mundos.
- La alimentación al empezar D es 49,84 en todas las condiciones y agentes (ajuste 2).

### 1.1 Sintéticos (validación del instrumento)

| mundo | agente | adquisición | extinción | recuperación: larga − corta · normal − sin efecto | veredictos |
|---|---|---|---|---|---|
| MiniGrid | positivo | 0,613 | 0,533 | 0,250 · 0,215 | sí · sí · sí |
| MiniGrid | borrado | 0,613 | 0,692 | 0,000 · −0,060 | sí · sí · no |
| MiniGrid | habituación | 0,304 | 0,000 | 0,433 · 0,000 | sí · no · no |
| MiniGrid | azar | 0,004 | 0,000 | 0,011 · 0,000 | no · no · no |
| cámara | positivo | disc. 0,442 · subida 0,338 | 0,575 | 0,128 · 0,221 | sí · sí · sí |
| cámara | borrado | disc. 0,442 · subida 0,338 | 0,708 | −0,028 · 0,043 | sí · sí · no |
| cámara | habituación | disc. −0,658 · subida −0,358 | 0,000 | 0,306 · 0,000 | no · no · no |
| cámara | azar | disc. −0,017 · subida 0,029 | 0,000 | −0,044 · 0,000 | no · no · no |

En la cámara, «disc.» es la respuesta al dispensador menos la respuesta a la palanca inerte, y «subida» es A_fin − A_ini (ajuste 1).

### 1.2 IdA y sus ablaciones (sin asistir salvo «asistida»)

Formato de cada celda: media [IC 95 %], p. En la recuperación, p con Holm.

| mundo | agente | adquisición | extinción | recuperación larga − corta | recuperación normal − sin efecto | veredictos (adq. · ext. · rec.) |
|---|---|---|---|---|---|---|
| MiniGrid | IdA | 0,146 [0,092; 0,199], p 1,2·10⁻⁵ | 0,000 [−0,039; 0,039], p 0,98 | 0,122 [0,070; 0,175], p 1,2·10⁻⁴ | 0,096 [0,047; 0,145], p 3,7·10⁻⁴ | sí · **no** · sí |
| MiniGrid | sin R11 | 0,008, p 0,32 | 0,000 | 0,017 | 0,000 | no · no · no |
| MiniGrid | sin R2 | 0,146, p 1,2·10⁻⁵ | 0,021, p 0,22 | 0,078 [0,038; 0,118], p 9·10⁻⁴ | 0,056, p 0,078 | sí · no · no |
| MiniGrid | sin primer contacto | 0,013, p 0,26 | 0,050, p 0,011 | 0,022 | 0,008 | no · no · no |
| MiniGrid | IdA asistida (información) | 0,246 | −0,008 | 0,178 | 0,197 | sí · no · sí |
| cámara | IdA | disc. 1,0 (p ≈ 0) · subida 0,0 (p 1) | 1,0 [1; 1] | 0,333 [0,333; 0,333] | 0,667 [0,667; 0,667] | **no** · sí · sí |
| cámara | sin R11 | disc. 0,0 · subida −0,25 | 0,0 | 0,0 | 0,0 | no · no · no |
| cámara | sin R2 | disc. 1,0 · subida 0,0 | 1,0 | 0,0 | 0,0 | no · sí · no |
| cámara | sin primer contacto | disc. 0,0 · subida 0,0 | 0,0 | 0,0 | 0,0 | no · no · no |
| cámara | IdA asistida (información) | igual que sin asistir | | | | no · sí · sí |

**Tasas de IdA sin asistir** (A_fin · B_fin · D_ini):

| condición | MiniGrid | cámara |
|---|---|---|
| normal | 0,150 · 0,067 · 0,161 | 1 · 0 · 0,667 |
| efecto continuo | 0,150 · 0,067 · 0,189 | 1 · 1 · 1 |
| pausa corta | 0,150 · 0,067 · 0,039 | 1 · 0 · 0,333 |
| sin efecto | 0,021 · 0,029 · 0,028 | 0 · 0 · 0 |

**Ablaciones frente a lo esperado en la especificación** (`ablacion_del_mecanismo`, commit `f552656`):

- **Sin R11** (`peso_experiencia` = 0 y la confirmación de antes): la adquisición desaparece en los dos mundos. Se cumple.
- **Sin la parte inhibitoria de R2** (el borrado de antes):
  - en la cámara, la extinción se queda (1,0) y la recuperación desaparece (0,0). Se cumple;
  - en MiniGrid, el veredicto de recuperación pasa a «no aparece», pero larga − corta sigue en 0,078 (p Holm 9·10⁻⁴). Esa diferencia no la produce la inhibición. Además, en MiniGrid la extinción no aparecía ni con R2.
- **Sin el primer contacto**: no hay COMER sobre la fuente y las tres firmas desaparecen en los dos mundos. Se cumple.
  - En la cámara, las 60 vidas tocan el dispensador solo con `agarrar` (el balbuceo).
  - En MiniGrid, 55 de 60 vidas lo tocan, 53 con `pickup`.

**Primer contacto por vida** (condición normal, 60 vidas; primer acto sobre la fuente):

| mundo | modo | vidas con contacto | paso medio | alimentación media | acto |
|---|---|---|---|---|---|
| cámara | sin asistir | 60 | 4,0 | 59,8 | `morder` 31, `agarrar` 29 |
| MiniGrid | sin asistir | 60 | 84,1 | 56,8 | `toggle` 49, `pickup` 11 |

Información (condición «fase A en calma»): no se midió como condición propia; ver la sección 14.

### 1.3 Por qué no se cumple en MiniGrid (diagnóstico de la iteración 1)

Comprobado con trazas de diagnóstico de la iteración 1 (semilla 31, condición normal; los guiones no se guardaron en el repositorio):

- **R11 funciona.** Tras la primera comida, «caja NUTRITIVO» sube a 0,82 y, cuando la caja está a la vista, Alimentarse la propone y IdA se acerca.
- **El acceso limita la respuesta.** Con la ventana de 4 pasos, IdA solo responde si la caja aparece a su alcance y de frente. Cuando no la ve, vaga (`seguir_en_movimiento`, curiosidad):
  - el hambre del Soma (0,18–0,3) no llega al umbral de 0,35 de `RecordarComida`;
  - el lugar recordado es la casilla de pared en la que aparece el comedero.
- **Por eso la extinción no se puede medir.** Con el efecto continuo, B_fin es 0,067, igual que en la extinción (normal). La tasa de B está en el suelo por el acceso, no por la creencia, y la firma (continuo − normal) da 0.
- **El suelo viene de antes de R11 y R2.** En la línea base asistida de la parte B (`lab_it5_limpio`), B_fin del efecto continuo ya era 0,067.

**Lo que no se hizo, y por qué:**

- No se bajó la ventana, no se subió el hambre ni se tocó el umbral de `RecordarComida` para que MiniGrid separe. Sería afinar el mundo o un umbral general a la firma, y el principio 7 manda parar.
- No se gastó la variante reservada: solo se ejecuta si la firma y la ablación salen en los dos mundos.

### 1.4 La adquisición en la cámara: aprendizaje de un ensayo

- El primer contacto con el dispensador ocurre en el paso 4, en la primera ventana, en las 60 vidas.
- Una confirmación con R11 lleva la creencia de 0,3 a 0,65, por encima del 0,5 de `Valoracion`. Desde ese momento IdA responde en todas las ventanas de A.
- A_ini = A_fin = 1, así que la parte (b) de la firma (subida dentro de A) es 0 con p 1, mientras que la discriminación (a) es 1,0.

La firma (b) supone una adquisición gradual, y la de IdA en la cámara no lo es. Hay dos salidas, y elegir entre ellas es decisión del director, no mía:

- hacer gradual la excitación (`TASA_EXCITACION` menor), sabiendo que eso se ajustaría a la firma;
- aceptar la discriminación como firma suficiente cuando la adquisición es de un ensayo.

**Las 60 vidas de la cámara son idénticas en cada condición** (los IC tienen anchura 0). La cámara no tiene locomoción, el horario es fijo y el arquetipo del linaje es el mismo. Los p ≈ 0 no indican robustez: hay, en la práctica, una trayectoria repetida 60 veces.

## 2. Lo existente primero

Se probó antes de escribir nada nuevo (HOJA_MEDIO_PLAZO 5.0):

- con `peso_experiencia` = 1,0 (`Memoria.sesgo` con más peso);
- con F1 (`expectativa`);
- con E1 (`buffer`);
- con los tres juntos.

Condición normal, 60 vidas, semillas 31 y 32 (`existente/`):

| mundo | respuestas por vida | COMER | línea base |
|---|---|---|---|
| cámara | 0 en todas las variantes | 0 | 0 |
| MiniGrid | entre 0,45 y 0,467 | 0 | 0,45 |

Las respuestas de MiniGrid vienen solo del balbuceo de USAR (`S3:perseguir_metas:saber`).

**Por qué lo existente no basta:**

- `Memoria.sesgo` solo inclina candidatos que ya existen. Sin asistir, nada propone COMER la fuente, porque Alimentarse solo es elegible si algo se cree nutritivo (hallazgo 4 de LABORATORIO_ANIMAL 7.6).
- F1 y E1 no crean candidatos.

De ahí el principio 0 (el primer contacto) y el punto 2a (R11 debe generar conducta).

## 3. El diseño de R11 y R2 (con el primer contacto)

Todo en el commit `fec89a4`.

- **Primer contacto** (principio 0) en [`alimentarse.py`](../../../ida/s1/reaccionar/estrategias/alimentarse.py): fase `PROBAR` (líneas 102-131) y el interruptor `PRIMER_CONTACTO` (línea 59).
  - **Cuándo se activa:** con una necesidad nutritiva activa y nada que se crea comestible al alcance ni a la vista (neofobia).
  - **Qué hace:** propone COMER sobre una cosa al alcance que cumpla todo esto:
    - no sea un agente (agente < 0,5) ni parezca peligrosa (peligro < 0,3);
    - la memoria no la crea peligrosa;
    - no esté ya probada en esta vida;
    - no se crea ya comida, aunque sea para otra necesidad;
    - no esté rechazada.
  - **Generalidad:** no nombra objetos ni mundos. Solo usa el verbo COMER, si el motor puede aplicarlo a una cosa (`actua_sobre_cosa`), y rasgos generales.
  - **Ablación:** sin él no hay COMER (test `test_sin_primer_contacto_no_hay_comer`).
- **R11** en [`proposiciones.py`](../../../ida/nucleo/memoria/proposiciones.py):
  - `efecto_valioso` (líneas 190-200): la excitación sube `TASA_EXCITACION` (0,5) × (1 − confianza), es decir, según la sorpresa o error de predicción (2b). Una comida desde 0,3 lleva a 0,65, por encima del 0,5 con que `Valoracion` marca nutritivo. Así genera conducta (2a): Alimentarse pasa a ser elegible.
  - Lo «conocido» para la curiosidad no impide repetir (2c): la repetición la propone Alimentarse, no la curiosidad.
  - El `Registro` guarda qué necesidades subieron (`necesidades`) y cuántas veces sació (`saciaron`), líneas 290-291 (2d). [`latido.py:366`](../../../ida/core/latido.py) (`_subieron`) se lo pasa.
- **R2 (Bouton)**, en el mismo fichero:
  - **Por separado:** la excitación (`c_exp` y las fuentes, propiedad `excitatoria`, línea 116) y la inhibición (`inhibicion`). La confianza es max(0, excitatoria − inhibición) (línea 107).
  - **Decaimiento:** la inhibición decae ×exp(−Δt / `TAU_INHIBICION`), con 150 latidos (`decaer_inhibicion`, línea 182). La excitación no decae.
  - **Error de predicción negativo** (`sin_efecto_valioso`, líneas 202-214): suma a la inhibición `TASA_INHIBICION` (0,35) × (1,5 − persistencia) × lo esperado, y no resta de la excitación (principio 4). Si no se esperaba nada, no inhibe.
  - **La evidencia depende del efecto, no del verbo (F1-5)** (líneas 502-504): un acto distinto de COMER sobre algo que ya sació, ejecutado sin que la necesidad suba, inhibe.
  - **F1-6 (sobre los agentes, NUTRITIVO solo se aprende por confirmación) queda como está.**
    - Las dos ramas que inhiben exigen `sin_evidencia is None`, como la refutación del paso 1 (líneas 495-505).
    - Que un agente que desaparece llegue con `sin_evidencia` es del paso 1; aquí no se volvió a comprobar.
    - La pregunta de PENDIENTES (¿un agente que desaparece sin alimentar debería refutar?) sigue abierta.
  - **Lo inhibido no se olvida:** la poda de hipótesis usa la excitatoria ([`mecanismos.py:245`](../../../ida/nucleo/memoria/mecanismos.py) y `_olvidar_hipotesis`).
- **`probada()`** (línea 345) cuenta solo la evidencia de esta vida. Lo que dice el manual o el linaje no cuenta como probado.
- **Mover al tocar (8.2): no se hizo.** Es una desviación; ver la sección 12.

## 4. La cámara operante (parte A)

Commit `b30e18d`, aprobado por el director.

- **El mundo** (`ida/mundos/camara/`): sin espacio ni locomoción, con un dispensador (solo en las ventanas), una palanca y una luz inertes en ranuras fijas.
- **Lo que IdA recibe:** rasgos en bruto, sin valorar; manual vacío; una necesidad (hambre); cuerpo y juicio de tres resultados propios.
- **Cuándo cuenta una respuesta:** solo si el dispensador estaba a la vista al empezar la Actuación.
- **La prueba:** la misma de extinción que el laboratorio de MiniGrid, con su variante reservada (no ejecutada).

**Primera medida** (iteración 1, hash `b27854912f29…`): `INSTRUMENTO: OK`. IdA sin asistir no responde nunca (tasas 0). IdA asistida:

| firma | valor | veredicto |
|---|---|---|
| adquisición | 0,6 | aparece |
| extinción | 1,0 | aparece |
| recuperación | 0 | no aparece |

## 5. El arreglo 0c (parte B)

Commit `6c27d11`.

- **Qué se quita:** el aviso del paso 0b (el comedero a la vista 2 pasos antes de la ventana). Era un estado que IdA no percibe.
- **Qué lo sustituye:** la regla de la Actuación. El comedero solo responde si estaba en la última observación de IdA al empezar la Actuación.
- **Iteración de la especificación:** 4, hash `84485bcba007…`.
- **Resultado:**
  - `INSTRUMENTO: OK`;
  - «pared NUTRITIVO» no reaparece;
  - IdA sin asistir: tasas de 0,008 a 0,022 y ninguna firma;
  - IdA asistida: adquisición 0,233; extinción 0,05 (p 0,011, «no aparece»); recuperación 0,122 · 0,106, que aparece.

## 6. Los ajustes del director antes de la parte C

Commits `1dee58f` y `5fe75e4`.

1. **Adquisición en la cámara por discriminación**: dispensador frente a palanca inerte en las mismas ventanas, más la subida de A_ini a A_fin, con Holm. El azar queda como información.
   - La especificación cambió antes de los datos: iteración 2, y el hash cambió.
   - Sintéticos revalidados: el positivo discrimina (0,442 y 0,338); la habituación (−0,658) y el azar (−0,017) no.
2. **Hambre igualada al empezar D.**
   - Con los datos asistidos que ya había, la alimentación al empezar D era:

     | mundo | pausa larga | pausa corta | normal frente a sin efecto |
     |---|---|---|---|
     | laboratorio | 35,8 | 51,8 | diferencia de 0,9 |
     | cámara | 38,7 | 54,7 | diferencia de 3,8 |

   - Superaba los 5 puntos entre las pausas, así que se fijó en 50 en todas las condiciones, declarado en las dos especificaciones (`horario.nivel_D`). Medido: 49,84.
   - Sintéticos revalidados; asistida vuelta a medir (`lab_it5_limpio`, `camara_it2_limpio`, commit `1dee58f`, árbol limpio).
   - **Resultado:** en el laboratorio, la recuperación de IdA asistida **sigue apareciendo** con el hambre igualada (larga − corta 0,089, p Holm 3·10⁻⁴; normal − sin efecto 0,083, p Holm 0,007). La hipótesis del hambre queda **descartada** como explicación completa en el laboratorio.
   - En la cámara asistida la recuperación era 0 antes y después.
3. **Base de equivalencia** regenerada desde d293ddb (ver la sección 12).
   - main contra la base nueva: `EQUIVALENCIA: OK`;
   - la rama, antes de la parte C, contra ella: `EQUIVALENCIA: OK`.

## 7. Control de humo y firmas de equivalencia

Medido de 11:45 a 11:53, sobre main d293ddb y la rama fec89a4, con los dos árboles limpios, plazo lógico 40 y 0 latidos cortados.

### 7.1 Crafter (semilla 31, 20 000 pasos, sin herencia, manual estricto, Equilibrado): **pasa**

| | main | rama |
|---|---|---|
| Score | 18,28 % [15,17; 20,80] | 17,19 % [14,32; 19,52] |
| Proporción | — | 94 % (umbral: 80 %) |
| Episodios | 74 | 76 |

- **Logros:** ninguno de los que main consigue en 3 o más episodios desaparece. La bajada mayor es `defeat_zombie`, de 37 de 74 episodios a 30 de 76.
- **Causas de muerte:** hambre de 2 a 6, sed de 6 a 9, zombi de 57 a 56 y flecha de 8 a 4.

### 7.2 MiniGrid (niveles 1-3, semilla 31, 50 episodios, con y sin manual): **PARADA**

Cuatro tareas bajan más de 20 puntos:

- Dynamic-Obstacles-8x8: con manual, de 94 % a 40 %; sin manual, de 94 % a 60 %;
- Unlock sin manual: de 60 % a 14 %;
- KeyCorridorS3R1 con manual: de 100 % a 72 %.

| Nivel | Tarea | Manual | Éxito main | Éxito rama | Diferencia (pp) | Pasos medios main → rama | Cortados main/rama |
|---|---|---|---|---|---|---|---|
| 1 | Empty-5x5 | con | 100 % | 100 % | +0 | 7.54 → 7.54 | 0/0 |
| 1 | Empty-8x8 | con | 100 % | 100 % | +0 | 19.4 → 20.36 | 0/0 |
| 1 | Empty-16x16 | con | 100 % | 100 % | +0 | 43.0 → 43.0 | 0/0 |
| 1 | FourRooms | con | 74 % | 76 % | +2 | 59.72 → 57.46 | 0/0 |
| 1 | Empty-5x5 | sin | 100 % | 100 % | +0 | 11.0 → 11.0 | 0/0 |
| 1 | Empty-8x8 | sin | 100 % | 100 % | +0 | 17.0 → 17.0 | 0/0 |
| 1 | Empty-16x16 | sin | 100 % | 100 % | +0 | 81.2 → 122.76 | 0/0 |
| 1 | FourRooms | sin | 46 % | 58 % | +12 | 64.6 → 61.5 | 0/0 |
| 2 | DoorKey-5x5 | con | 100 % | 100 % | +0 | 20.08 → 21.68 | 0/0 |
| 2 | DoorKey-6x6 | con | 100 % | 100 % | +0 | 23.96 → 27.62 | 0/0 |
| 2 | DoorKey-8x8 | con | 100 % | 100 % | +0 | 35.06 → 35.74 | 0/0 |
| 2 | Unlock | con | 100 % | 100 % | +0 | 12.66 → 12.58 | 0/0 |
| 2 | UnlockPickup | con | 100 % | 100 % | +0 | 27.36 → 27.48 | 0/0 |
| 2 | KeyCorridorS3R1 | con | 100 % | 72 % | -28 | 45.28 → 106.94 | 0/0 |
| 2 | KeyCorridorS3R2 | con | 38 % | 48 % | +10 | 231.88 → 224.72 | 0/0 |
| 2 | DoorKey-5x5 | sin | 74 % | 72 % | -2 | 163.64 → 159.9 | 0/0 |
| 2 | DoorKey-6x6 | sin | 88 % | 84 % | -4 | 181.34 → 197.62 | 0/0 |
| 2 | DoorKey-8x8 | sin | 80 % | 82 % | +2 | 319.28 → 323.92 | 0/0 |
| 2 | Unlock | sin | 60 % | 14 % | -46 | 212.94 → 272.58 | 0/0 |
| 2 | UnlockPickup | sin | 0 % | 0 % | +0 | 288.0 → 288.0 | 0/0 |
| 2 | KeyCorridorS3R1 | sin | 0 % | 0 % | +0 | 270.0 → 270.0 | 0/0 |
| 2 | KeyCorridorS3R2 | sin | 0 % | 0 % | +0 | 270.0 → 270.0 | 0/0 |
| 3 | LavaGapS7 | con | 100 % | 100 % | +0 | 23.24 → 21.94 | 0/0 |
| 3 | DistShift1 | con | 100 % | 100 % | +0 | 25.68 → 33.04 | 0/0 |
| 3 | DistShift2 | con | 100 % | 100 % | +0 | 21.82 → 28.0 | 0/0 |
| 3 | Dynamic-Obstacles-8x8 | con | 94 % | 40 % | -54 | 23.88 → 17.2 | 0/0 |
| 3 | LavaGapS7 | sin | 0 % | 0 % | +0 | 4.4 → 4.4 | 0/0 |
| 3 | DistShift1 | sin | 0 % | 0 % | +0 | 2.0 → 2.0 | 0/0 |
| 3 | DistShift2 | sin | 0 % | 0 % | +0 | 2.0 → 2.0 | 0/0 |
| 3 | Dynamic-Obstacles-8x8 | sin | 94 % | 60 % | -34 | 34.74 → 20.58 | 0/0 |

**Atribución** (`humo_atribucion/`, solo información): las mismas tareas con la rama y un interruptor apagado.

- **Sin el primer contacto:** las cuatro vuelven exactamente a main (94 %, 100 %, 60 % y 94 %, con los mismos pasos medios).
- **Sin R11 o sin R2:** la bajada no cambia (40 %, 72 %, 14 % y 60 %).

**La causa es el primer contacto.** En Dynamic-Obstacles con manual, 30 de 50 episodios acaban por «otra»; en main, 3.

**Interpretado, sin verificar:** IdA, con hambre y sin nada que crea comida, prueba con COMER lo nuevo que tiene al alcance:

- en Dynamic-Obstacles, los obstáculos móviles, que todavía no sabe peligrosos, y choca;
- en Unlock y KeyCorridor, pierde pasos probando objetos.

El principio 0 pide que el primer contacto «conviva con lo letal»: lo que se sabe peligroso no se prueba. Pero lo que no se sabe peligroso y lo es (los obstáculos que se mueven) sí se prueba. Hace falta una decisión de diseño, por ejemplo no probar lo que se mueve o lo que tiene agencia percibida en bruto. No se ha iterado: ya regía la parada del principio 7.

**Primer intento inválido:** el primer lote de humo llamó a las herramientas con `cd` dentro de `xargs` y corrió en los dos casos el código de F:\code\IdA (commit 6238971). Se detectó por el commit que registran los ficheros, se apartó (fuera del repositorio, en `F:\code\tmp\bloque1\humo_invalido_sin_cd`) y se repitió con rutas absolutas. Esas herramientas hicieron `git rev-parse` y `git status`, solo de lectura, en F:\code\IdA.

**Equivalencia:** la parte C cambia la conducta a propósito, así que la equivalencia no es su puerta.

- Antes de la parte C, la rama dio `EQUIVALENCIA: OK` contra la base nueva (`firmas/equivalencia_rama_base_nueva.txt`).
- En la parte A, `firmas/equivalencia_parteA.txt` e `invariancia_parteA.txt`.
- **No se ha corrido la equivalencia sobre `fec89a4`**: daría FALLA por diseño.

## 8. Recuperación espontánea

**Cámara, sin asistir**, con el hambre igualada:

| condición | D_ini |
|---|---|
| pausa larga (normal) | 0,667 |
| pausa corta | 0,333 |
| sin efecto | 0 |

- Larga − corta: 0,333; normal − sin efecto: 0,667.
- Sin la inhibición (el borrado de antes), D_ini es 0 en las dos pausas: la recuperación sale del decaimiento de la inhibición (τ = 150 latidos), no del hambre ni del tiempo por sí solo.
- Sin R11 tampoco hay nada que recuperar.

**MiniGrid:** la «recuperación» (0,122 · 0,096) no se puede interpretar como R2, por dos razones:

- no hubo extinción;
- sin R2 sigue habiendo 0,078 de larga − corta.

Lo que la produce no está verificado. Candidatos: el tiempo de vagar con la pausa larga, y el olvido del lugar en `RecordarComida`.

## 9. El rasgo del arquetipo

**Responsabilidad** (la propuesta del director) modula R2: la inhibición se multiplica por (1,5 − responsabilidad) ([`proposiciones.py:214`](../../../ida/nucleo/memoria/proposiciones.py)).

- Con más responsabilidad (más persistencia), la extinción es más lenta.
- Con la de EQUILIBRADO (0,5), el factor es 1.

[`latido.py:291`](../../../ida/core/latido.py) la pasa desde `self.arquetipo.responsabilidad`. Test: `test_la_persistencia_del_arquetipo_escala_lo_inhibitorio`.

**R11: ningún rasgo.** La sorpresa ya escala la excitación. Añadir un rasgo daría un segundo parámetro sin prueba que lo separe.

No se midió el efecto del rasgo entre arquetipos: todas las vidas del laboratorio usan el del linaje.

## 10. Generalidad (D20) y sobriedad (D18)

**D20 (auditoría de generalidad):**

- Los cambios en la base no nombran objetos, clases ni mundos.
- El primer contacto usa rasgos generales y umbrales que ya estaban en la base:
  - agente ≥ 0,5 en [`actuador.py:68`](../../../ida/core/actuar/actuador.py);
  - peligro < 0,3 en [`explorar.py:56`](../../../ida/s2/reaccionar/estrategias/explorar.py).
- `tests/test_pureza.py` y el resto de la batería pasan: 2171 tests, `ruff` y `mypy` limpios.
- **La generalidad de la conducta no se cumple:** el hito sale en un mundo (cámara, salvo la adquisición) y no en el otro (MiniGrid). Es la razón de la parada.

**D18, antes y después:**

| | antes (d293ddb) | después (fec89a4) |
|---|---|---|
| Componentes | sin cambio | sin cambio (ninguno nuevo) |
| Estrategias | sin cambio | sin cambio: PROBAR es una fase de Alimentarse |
| Piezas propias de mundo | sin cambio en los mundos existentes | cámara, 0 (trinquete) |
| Parámetros nuevos | — | `TASA_EXCITACION` 0,5, `TASA_INHIBICION` 0,35 y `TAU_INHIBICION` 150 |
| Interruptores de ablación | — | `LEY_DEL_EFECTO`, `INHIBICION` y `PRIMER_CONTACTO` (activos por defecto; solo los apaga `--ablacion`) |

## 11. Tests cambiados

Cambian por la conducta nueva. No se relajó ninguna aserción.

- **`test_linaje`:** la confianza tras una confirmación pasa de 0,405 a 0,65. Se deriva de `TASA_EXCITACION`.
- **`test_observador`:** la vida que muere pasa de la semilla 5 a la 2.
  - Con R11, la vida de la semilla 5 llega a 300 latidos; sin R11 muere a los 241, como en main.
  - Mismo procedimiento que en M6, cuando se pasó de la 6 a la 5.
- **`test_memoria_e`:** la vida con planes pasa de la semilla 1 a la 6.
  - Con el primer contacto, la vida de la semilla 1 no forma planes de `recordar_comida`.
  - De las 20 primeras semillas, dan cadenas consumidas paso a paso la 1, la 6 y la 8 en main, y la 5, la 6, la 7 y la 16 en la rama.
- **`test_paso0`** (sin cambios en el test): señaló que el primer contacto probaba, para la sed, lo que el manual da por comida para el hambre. Se corrigió el diseño: lo que ya se cree comida para otra necesidad no se prueba.
- **`test_t5b`, `biologia.js` y DISENO_OBSERVABILIDAD:** citas de línea de `latido.py` desplazadas. «377-368» era una errata y queda como 385-388.

## 12. Desviaciones de procedimiento

- **Mover al tocar (principio 5, PUERTAS 8.2): no se hizo.**
  - **Qué se cambió:** la regla de aprendizaje de las proposiciones. Vive en `Memoria` ([`proposiciones.py`](../../../ida/nucleo/memoria/proposiciones.py), `aprender`) y la llama la fase de aprender del latido ([`latido.py:291`](../../../ida/core/latido.py)). En el mapa de Componentes no es un Componente: el Componente `Proposicion` solo trae lo que se sabe.
  - **Qué pide 8.2:** moverla primero a un Componente sin cambiar la conducta, en un commit con la equivalencia como puerta, y cambiar la conducta después.
  - **Qué pasó:** leí mal «8.2» como un movimiento del cuerpo y R11 y R2 se escribieron en su sitio. El arquitecto debe decidirlo; si hay iteración 2, ese movimiento va antes.
  - **La fase PROBAR** está en Alimentarse, que ya es una estrategia del mapa: no necesita moverse.
- **Base de equivalencia sin el modo `--base`:**
  - `herramientas/equivalencia.py --base` crea un worktree temporal y lo borra con `git worktree remove --force`, y el encargo prohíbe `--force`.
  - Se llamaron sus funciones (`ejecutar_evaluacion`, con los mismos parámetros) sobre el worktree de main ya existente.
  - Los ficheros se guardaron con los nombres ya confirmados (`git add -u`, sin `-f`).
  - Commit `5fe75e4`, explicado. `datos/invariancia/referencia.json` no se ha tocado.
- **Una medición lanzada con un cambio sin confirmar** (opciones del lanzador): se confirmó el cambio y se repitió desde el árbol limpio, y dio lo mismo. Solo se usan los datos limpios.

## 13. Propuestas para HOJA_DE_RUTA, PUERTAS_CONDUCTA y PENDIENTES

No se editan esos documentos; son propuestas para el director.

1. **Primer contacto frente a lo letal no conocido** (sección 7.2): decidir qué no se prueba nunca, por ejemplo lo que se mueve o lo que tiene agencia percibida en bruto, antes de una iteración 2.
2. **PUERTAS:** que la firma de adquisición admita el aprendizaje de un ensayo, con la discriminación como firma y la subida dentro de A como información, o que el director decida si R11 debe ser gradual.
3. **PUERTAS o laboratorio:** declarar en la cámara que las vidas son deterministas por condición y medir la variabilidad con arquetipos distintos (que también daría la prueba del rasgo de la sección 9).
4. **PENDIENTES (MiniGrid):** el acceso a la fuente limita la tasa de B (efecto continuo 0,067 ya en la parte B), así que la extinción no se puede medir en este laboratorio. Hay dos opciones:
   - rediseñar la prueba (ventana o sitio fijo del comedero), como cambio del instrumento con revalidación;
   - estudiar la búsqueda del recuerdo con hambre moderada (umbral de `RecordarComida`), como paso de conducta propio.
5. **HOJA:** R11, R2 y el primer contacto quedan en la rama como iteración 1, sin fusionar, hasta que el hito salga en los dos mundos. Antes de la iteración 2, el paso de 8.2: mover a un Componente el aprendizaje de las proposiciones, con la equivalencia como puerta.

## 14. Comprobado e interpretado

**Comprobado** (con su dato en las secciones citadas):

- Las tablas de la sección 1.
- Las ablaciones de la cámara cumplen lo esperado.
- La de R11 lo cumple en los dos mundos.
- MiniGrid no muestra extinción, y su B_fin con efecto continuo es igual al de la extinción.
- El hambre al empezar D es 49,84.
- La recuperación asistida del laboratorio persiste con el hambre igualada.
- Lo existente no genera COMER.
- Control de humo: Crafter al 94 % de main; en MiniGrid, cuatro tareas bajan más de 20 puntos, y vuelven a main al apagar solo el primer contacto.
- El instinto, vuelto a medir como información, da los mismos veredictos que en el paso 1 (el control abre en 22 de 60 vidas; con los legados, 0 de 60).

**Interpretado o sin verificar:**

- Que la recuperación de la cámara refleje la recuperación espontánea de Bouton. El mecanismo es ese por construcción, pero con 60 vidas idénticas la medida equivale a una sola trayectoria.
- El origen de la diferencia larga − corta de MiniGrid sin R2.
- Que el límite de MiniGrid sea el acceso y no otra cosa; se apoya en trazas de pocas vidas de la semilla 31.
- La condición informativa «fase A en calma» no se midió: con la parada no se añadieron condiciones nuevas.

## 15. Datos y cómo reproducirlos

En `datos/evaluacion/fase1_bloque1/`:

| carpeta | qué contiene |
|---|---|
| `final/` | lote de la parte C sobre `fec89a4`: IdA, asistida, ablaciones, sintéticos, legados e instinto; resúmenes `resumen_mg.json`, `resumen_cam.json` y `resumen_instinto.json` |
| `it1/` | iteración 1 con el código sin confirmar, sustituida por `final/` |
| `ajustes/laboratorio_it5/` y `ajustes/camara_it2/` | ajustes del director, sobre `1dee58f` |
| `parteA_camara/` | parte A, sobre `b30e18d` |
| `parteB_0c/` | parte B, sobre `6c27d11` |
| `existente/` | lo existente, sobre `5fe75e4` |
| `humo/` | control de humo, con `humo_minigrid.md` |
| `humo_atribucion/` | tareas de MiniGrid que bajan, con cada interruptor apagado |
| `firmas/` | equivalencia e invariancia |
| `lanzadores/` | los guiones, incluidos `humo_ablacion.py`, `base_equivalencia.py` y `minimo_flags.py` |

Ejemplo:

```
python herramientas/laboratorio.py ejecutar --prueba extincion --mundo camara --agente ida --ablacion sin_r2 --semilla 31 --plazo-logico 40 --salida .../camara_extincion_ida_sin_r2_31.json
python herramientas/laboratorio.py resumen --mundo camara --prueba extincion --datos .../final
```
