# Fase 1 · Bloque 1 · Iteración 3 (modo rápido, PUERTAS 8.4): informe de parada

- **Fecha:** 10/12/2026.
- **Rama:** `conducta/ley-efecto` frente a `main` (`d293ddb`).
- **Commits de esta iteración:**
  - `3e83c27` — Etapa A: R2 con tiempo del organismo (latidos vividos, `TAU_INHIBICION = 100` latidos) y decaimiento perezoso al leer inhibición, confianza y estado.
  - `07260d5` — Etapa B (B2-1): primer contacto solo con hambre/déficit real (`Soma.hambre() > 0` / intensidad `> 0,30`) y cediendo ante comida conocida o su olor.
  - `416818b` — Etapa B (B2-2, medido en Puerta B, semilla 32 y Etapa C1): arousal de `_probar()` escalado con la urgencia real (`0,15 + 0,35 × urgencia`, mismo suelo que `Explorar`).
- **Plazo lógico:** 40 en todas las mediciones, con **0 latidos cortados** en todo el lote.
- **Semillas usadas:** desarrollo 31 y 32 (MiniGrid y cámara), 31–33 (Crafter). **No se ejecutó ninguna variante reservada** (`5000–5009` ni `5020–5029`).

## Veredicto: PARADA en Puerta B (confirmación independiente, semilla 32)

1. **Etapa A (R2 con tiempo del organismo y decaimiento perezoso):** **PASA.** La corrección hace aparecer la **recuperación espontánea en la cámara operante sin asistir** (`L − C = 0,372`, `N − SE = 0,299`, `p Holm = 0,0`) y la ablación `sin_r2` la elimina por completo (`L − C = 0,0`). En MiniGrid sin asistir, la extinción se hace más profunda (`0,292 → 0,379`), y en asistida la recuperación espontánea aparece (`L − C = 0,156`, `N − SE = 0,147`).
2. **Etapa C1 (hito y ablaciones, sin asistir, semillas 31 y 32, 60 vidas por condición):** **EL HITO SE CUMPLE EN LOS DOS MUNDOS** (`INSTRUMENTO: OK`, 0 latidos cortados). Adquisición y extinción aparecen en MiniGrid y en la cámara con el mismo código, y desaparecen sin R11 o sin el primer contacto. El umbral de déficit `0,30` no impide el primer contacto (`60/60` vidas en ambos mundos).
3. **Etapa B (control de humo, Puerta B):** **FALLA en la confirmación independiente (semilla 32).**
   - **Crafter (semillas 31, 32 y 33, 20 000 pasos):** pasa en las tres semillas (**105,5 %**, **81,9 %** y **105,8 %** de `main`, 0 logros desaparecidos), señalando que la semilla 32 queda cerca del umbral (`81,9 %` en `416818b`; `81,4 %` en `07260d5`).
   - **MiniGrid (niveles 1–3, 50 episodios, con y sin manual):**
     - En la **semilla 31** (usada durante B2), todas las tareas quedan dentro de `−20 pp` (`KeyCorridorS3R1` con manual `100 %`, `Dynamic-Obstacles-8x8` `94 %` en ambos modos, `Unlock` sin manual `−14 pp`, `DoorKey-5x5` sin manual `−20,0 pp`, en el límite exacto).
     - En la **semilla 32** (confirmación independiente, sin cambios en el código), 29 de las 30 tareas pasan, pero **`MiniGrid-DoorKey-5x5-v0` sin manual baja de `76,0 %` a `54,0 %` (`−22,0 pp`)**, superando el límite de 20 puntos. Se trata de una regresión real en `DoorKey-5x5` sin manual, no de ruido de la semilla 31.
4. **C2 (variantes reservadas):** **no ejecutada**, conforme a la regla de parada al fallar Puerta B. No se fusiona en `main`.

---

## 1. Etapa A · R2 con el tiempo del organismo (commit `3e83c27`)

### Qué se cambió y por qué
- **A1 (reloj del organismo en latidos vividos):**
  - En `ida/core/latido.py`: se actualiza `self.memoria.reloj = self.ciclo` al inicio de `latir()` y se elimina `_reloj()` (antes contaba `Motor.ejecutadas`, primitivas ejecutadas, que no avanzan mientras el organismo ejecuta `ESPERAR` en la cámara). Se elimina el parámetro `reloj` en las llamadas a `self.memoria.aprender(...)`.
  - En `ida/nucleo/memoria/proposiciones.py`: `Proposicion.decaer_inhibicion`, `efecto_valioso`, `sin_efecto_valioso` y `Proposiciones.aprender` usan directamente `ahora` (latidos vividos).
- **A2 (decaimiento perezoso al leer inhibición, confianza y estado):**
  - En `ida/nucleo/memoria/proposiciones.py`: se añaden `Proposicion.inhibicion_en(ahora)` y `Proposicion.confianza_en(ahora)` (decaimiento exponencial sin mutar), y `Proposicion.estado(ahora)`, `Proposicion.texto(ahora)`, `Proposiciones.conocimiento(ahora)`, `Proposiciones.sesgo(..., ahora)`, `Proposiciones.peligrosa(clase, ahora)` y `Proposiciones.valor_accion(verbo, clase, ahora)` leen siempre el valor ya debilitado hasta `ahora`.
  - Se actualizan todos los lectores en `ida/s1/sentir/valoracion.py` (`Valoracion.cree`), `ida/s1/reaccionar/estrategias/alimentarse.py` (`_habito`, `_fuentes`, `_se_cree_comida`, `actuar`), `ida/s2/reaccionar/estrategias/recordar_comida.py` (`_plan`, `_candidatos_plan`), `ida/s3/interpretar/creencia.py` y `ida/s3/interpretar/proposicion.py`.
  - Un estado `REFUTADA` por inhibición ya no queda congelado cuando el rechazo impide un acto nuevo.
- **A3 (`TAU_INHIBICION = 100.0` latidos vividos):**
  - Fijada y declarada en `ida/mundos/minigrid/laboratorio/pruebas/extincion.json` (iteración 10) e `ida/mundos/camara/pruebas/extincion.json` (iteración 7) **antes de medir**.
  - **Justificación (independiente del sintético 150 y de datos de IdA):** igual a `REPASO_VENTANA = 100` latidos (`ida/nucleo/memoria/mecanismos.py:186`), la escala de lo que la memoria de IdA considera «reciente». Referente: la extinción es aprendizaje dependiente del contexto temporal (Bouton, 2004); la inhibición domina dentro del contexto reciente y se debilita al salir de él (recuperación espontánea, Pavlov, 1927).
- **A4 (tests y citas desplazadas):**
  - Nuevos tests en `tests/test_ley_del_efecto.py`: `test_la_inhibicion_decae_con_latidos_sin_accion` y `test_el_estado_refutada_se_lee_debilitado_sin_acto_nuevo`; actualizado `test_los_parametros_no_son_los_del_control_sintetico` (`TAU_INHIBICION == 100.0 != 150.0`).
  - Citas de línea desplazadas al retirar `_reloj()` de `latido.py`: actualizadas en `tests/test_t5b.py`, `ida/telemetria/web/lab/biologia.js` y `docs/DISENO_OBSERVABILIDAD.md`.

### Puerta A (comprobada)
- `pytest -q`: 2186 passed (`ruff check ida tests`: limpio; `mypy ida`: 0 errores en 195 ficheros).
- Equivalencia e invariancia (en serie, sin carga; salidas en `it3/etapaA/`):
  - `equivalencia.py`: `EQUIVALENCIA: FALLA` (esperado: paso de conducta frente a la base de `main`).
  - `invariancia.py`: `ajedrez: OK`, `snake: OK`; en `minimo`, `archivos` y `crafter`, diferencias esperadas por el primer contacto (`COMER`).

---

## 2. Etapa B · Diagnóstico y corrección del control de humo

### B1 · Diagnóstico (trazas cortas en semilla 31 sobre `3e83c27`)
1. **Pruebas sin hambre (causa raíz en `Unlock` sin manual, `KeyCorridorS3R1` con manual, `Dynamic-Obstacles-8x8` con y sin manual, y 11/20 pruebas en los primeros 6000 pasos de Crafter):**
   - En `alimentarse.py`, `PROBAR` se activaba con `ctx.soma.alimentacion < 95.0` (y con `intensidad > 0.0` en `_por_necesidad`), mientras que el hambre real del `Soma` (`ida/nucleo/soma.py:47`) es `acotar((70.0 - alimentacion) / 70.0)`, es decir, **0,0 por encima de 70**.
   - En todos los episodios fallidos trazados de `Unlock` sin manual, `KeyCorridorS3R1` con manual y `Dynamic-Obstacles-8x8` (con y sin manual), las pruebas que desviaban la trayectoria o provocaban el choque con la bola ocurrían entre los latidos 9 y 27 con **`soma.hambre() == 0.0`**.
   - En `Dynamic-Obstacles-8x8` con manual, `PROBAR` sobre `pared` (`arousal = 0,28, confianza = 0,5`) empataba en el Tribunal (diferencia `0,0075 <= EMPATE = 0,02` en calma) con `S3:perseguir_metas` (`metas (hambre): meta`, `arousal = 0,43, confianza = 0,5`) e interrumpía la persecución de la meta en la trayectoria de las bolas.
2. **Arousal basal de `_probar()` con hambre mínima:**
   - Al restringir `PROBAR` a `hambre() > 0.0` (`07260d5`), `KeyCorridorS3R1` y `Dynamic-Obstacles` volvieron exactamente a `main` y `Unlock` sin manual subió de `14 %` a `46 %`, pero `DoorKey-5x5` sin manual bajó de `74 %` a `52 %` (`−22 pp`) en semilla 31.
   - Trazas en `DoorKey-5x5` sin manual mostraron que al cruzar `alimentacion < 70` (paso ~77, `hambre = 0,01–0,05`), `_probar()` usaba `apetito(ctx) = 0,25 + 0,75 × hambre`, proponiendo con `arousal = 0,28` y robando turnos a `S3:perseguir_metas` (`COGER llave`, `arousal = 0,23`).

### B2 · Correcciones aplicadas (reglas generales, sin nombrar tareas, objetos ni mundos)
- **Separación metodológica (indicación del director):**
  - **Con datos de la semilla 31** se diseñaron los dos cambios en `ida/s1/reaccionar/estrategias/alimentarse.py`:
    1. **B2-1 (`07260d5`):** el primer contacto solo se activa con déficit homeostático real (`ctx.soma.hambre() > 0.0` sin `Apetencia`, equivalente a `alimentacion < 70`; `intensidad > 0.3` con `Apetencia`, el mismo umbral de saciedad) y cede ante comida conocida o su olor (`_destino_comida` / `_destino_olor`). Referente biológico: forrajeo exploratorio impulsado por hambre real (Barnett, 1958; Rozin, 1976).
    2. **B2-2 (`416818b`):** el arousal de `_probar()` escala con la urgencia real (`0,15 + 0,35 × urgencia`, el mismo suelo `0,15` que `Explorar`) en lugar del apetito basal. *Nota de método:* este segundo ajuste llevó `DoorKey-5x5` sin manual en semilla 31 de `−22 pp` a `−20,0 pp`, justo en el borde de la puerta.
  - **Confirmación independiente con la semilla 32 (sin tocar el código, `416818b`):** se midieron `main` (`d293ddb`) y `rama` (`416818b`) en los niveles 1–3 de MiniGrid (50 episodios, con y sin manual). En la semilla 32, `DoorKey-5x5` sin manual cayó `−22,0 pp` (`76,0 % → 54,0 %`), **confirmando una regresión real** y provocando la parada sin tocar más el código.

---

## 3. Control de humo: tablas completas (`416818b` frente a `main` `d293ddb`)

### 3.1 MiniGrid · Semilla 31 (puerta B) y Semilla 32 (confirmación independiente)

50 episodios por entorno, plazo lógico 40, **0 latidos cortados** en todas las filas.

| Nivel | Manual | Entorno | Sem 31 main | Sem 31 rama | Δ 31 (pp) | Sem 32 main | Sem 32 rama | Δ 32 (pp) |
|---|---|---|---|---|---|---|---|---|
| 1 | con | Empty-5x5 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | con | Empty-8x8 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | con | Empty-16x16 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | con | FourRooms | 74 % | 74 % | 0 | 80 % | 78 % | −2 |
| 1 | sin | Empty-5x5 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | sin | Empty-8x8 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | sin | Empty-16x16 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 1 | sin | FourRooms | 46 % | 54 % | +8 | 44 % | 48 % | +4 |
| 2 | con | DoorKey-5x5 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | DoorKey-6x6 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | DoorKey-8x8 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | Unlock | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | UnlockPickup | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | KeyCorridorS3R1 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 2 | con | KeyCorridorS3R2 | 38 % | 42 % | +4 | 30 % | 36 % | +6 |
| 2 | sin | **DoorKey-5x5** | 74 % | 54 % | **−20** | 76 % | 54 % | **−22 (FALLA)** |
| 2 | sin | DoorKey-6x6 | 88 % | 86 % | −2 | 78 % | 84 % | +6 |
| 2 | sin | DoorKey-8x8 | 80 % | 92 % | +12 | 86 % | 94 % | +8 |
| 2 | sin | Unlock | 60 % | 46 % | −14 | 56 % | 50 % | −6 |
| 2 | sin | UnlockPickup | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 2 | sin | KeyCorridorS3R1 | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 2 | sin | KeyCorridorS3R2 | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 3 | con | LavaGapS7 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 3 | con | DistShift1 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 3 | con | DistShift2 | 100 % | 100 % | 0 | 100 % | 100 % | 0 |
| 3 | con | Dynamic-Obstacles-8x8 | 94 % | 94 % | 0 | 90 % | 90 % | 0 |
| 3 | sin | LavaGapS7 | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 3 | sin | DistShift1 | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 3 | sin | DistShift2 | 0 % | 0 % | 0 | 0 % | 0 % | 0 |
| 3 | sin | Dynamic-Obstacles-8x8 | 94 % | 94 % | 0 | 90 % | 90 % | 0 |

### 3.2 Crafter · Semillas 31, 32 y 33 (20 000 pasos, manual estricto, sin herencia, Equilibrado, plazo lógico 40)

0 latidos cortados y **0 logros de `main` (≥ 3 episodios) desaparecidos** en las tres semillas.

| Semilla | Score main | Score rama (`416818b`) | Proporción | Episodios main / rama | Hambre main → rama | Sed main → rama | Zombi main → rama | Flecha main → rama |
|---|---|---|---|---|---|---|---|---|
| 31 | 18,28 % | 19,28 % | **105,5 %** | 74 / 75 | 2 → 9 | 6 → 8 | 57 → 51 | 8 → 6 |
| 32 | 23,81 % | 19,49 % | **81,9 %** *(cerca del umbral 80 %; 81,4 % en `07260d5`)* | 67 / 74 | 8 → 4 | 4 → 8 | 47 → 57 | 7 → 4 |
| 33 | 18,06 % | 19,10 % | **105,8 %** | 75 / 75 | 5 → 5 | 9 → 5 | 55 → 58 | 4 → 5 |
| **Total** | — | — | — | **216 / 224** | **15 → 18** | **19 → 21** | **159 → 166** | **19 → 15** |

*Nota sobre la semilla 32:* en `main`, la semilla 32 presenta un Score inusualmente alto (`23,81 %`, con 67 episodios más largos), mientras la rama obtiene `19,49 %` (coherente con `19,28 %` y `19,10 %` en 31 y 33), quedando al **81,9 %** de `main` (pasa el umbral del 80 % con escaso margen). En muertes por hambre, la rama sube en la semilla 31 (`2 → 9`), baja a la mitad en la 32 (`8 → 4`) e iguala en la 33 (`5 → 5`).

---

## 4. Etapa C1 · El hito, las ablaciones y la recuperación espontánea

Medido sobre `416818b` (árbol limpio), semillas 31 y 32, 60 vidas por condición, plazo lógico 40, **0 latidos cortados**. Especificaciones confirmadas antes de medir: MiniGrid iteración 10 (hash `382e308f98f9`), cámara iteración 7 (hash `dd96842ceb5d`). **`INSTRUMENTO: OK` en ambos mundos.**

### 4.1 MiniGrid (laboratorio)

| Agente | Modo | Adquisición (IC 95; p) | Extinción (IC 95; p) | Rec. L−C (IC 95; p Holm) | Rec. N−SE (IC 95; p Holm) | Veredictos (adq · ext · rec) |
|---|---|---|---|---|---|---|
| IdA | sin asistir | 0,625 [0,559; 0,691], p 0,0 | 0,379 [0,325; 0,433], p 0,0 | 0,067 [−0,004; 0,137], pH 0,095 | 0,083 [−0,003; 0,170], pH 0,670 | **sí · sí** · no |
| IdA `sin_r11` | sin asistir | 0,017 [−0,024; 0,058], p 0,414 | 0,000, p 1,0 | 0,006, pH 0,635 | 0,000, pH 1,0 | no · no · no |
| IdA `sin_r2` | sin asistir | 0,625 [0,559; 0,691], p 0,0 | 0,708 [0,672; 0,744], p 0,0 | −0,011 [−0,033; 0,011], pH 0,317 | −0,054 [−0,089; −0,020], pH 0,027 | sí · sí · no |
| IdA `sin_primer_contacto` | sin asistir | −0,021 [−0,055; 0,013], p 0,225 | 0,000, p 1,0 | 0,000, pH 1,0 | 0,000, pH 1,0 | no · no · no |
| IdA (información) | asistida | 0,692 [0,635; 0,748], p 0,0 | 0,375 [0,327; 0,423], p 0,0 | 0,156 [0,070; 0,242], pH 0,0013 | 0,147 [0,071; 0,223], pH 0,0043 | sí · sí · **sí** |

Tasas medias de IdA sin asistir en MiniGrid (`A_fin · B_fin · D_ini`): normal `0,671 · 0,400 · 0,483`; efecto continuo `0,671 · 0,779 · 0,544`; pausa corta `0,671 · 0,400 · 0,417`; sin efecto `0,092 · 0,000 · 0,000`.

### 4.2 Cámara operante

| Agente | Modo | Adquisición (disc · subida) | Extinción (IC 95; p) | Rec. L−C (IC 95; p Holm) | Rec. N−SE (IC 95; p Holm) | Veredictos (adq · ext · rec) |
|---|---|---|---|---|---|---|
| IdA | sin asistir | disc 1,0 (p 0,0) · sub 0,267 (p 0,0) | 0,654 [0,604; 0,705], p 0,0 | 0,372 [0,315; 0,430], pH 0,0 | 0,299 [0,241; 0,356], pH 0,0 | **sí · sí · sí** |
| IdA `sin_r11` | sin asistir | disc 0,0 · sub −0,25 | 0,000, p 1,0 | 0,000, pH 1,0 | 0,000, pH 1,0 | no · no · no |
| IdA `sin_r2` | sin asistir | disc 1,0 · sub 0,267 | 0,921 [0,891; 0,951], p 0,0 | 0,000, pH 1,0 | −0,051 [−0,094; −0,009], pH 0,447 | sí · sí · **no** |
| IdA `sin_primer_contacto` | sin asistir | disc 0,0 · sub 0,0 | 0,000, p 1,0 | 0,000, pH 1,0 | 0,000, pH 1,0 | no · no · no |
| IdA (información) | asistida | disc 1,0 · sub 0,0 (p 1,0) | 0,675 [0,624; 0,726], p 0,0 | 0,472 [0,421; 0,523], pH 0,0 | 0,414 [0,346; 0,482], pH 0,0 | no · sí · sí |

Tasas medias de IdA sin asistir en la cámara (`A_fin · B_fin · D_ini`): normal `1,000 · 0,346 · 0,644`; efecto continuo `1,000 · 1,000 · 1,000`; pausa corta `1,000 · 0,346 · 0,272`; sin efecto `0,000 · 0,000 · 0,000`.

### 4.3 Primer contacto en las pruebas del hito (condición normal, 60 vidas)

| Mundo | Vidas con contacto | Paso medio (latencia) | Alimentación media | Hambre (`Soma.hambre()`) media | Actos |
|---|---|---|---|---|---|
| MiniGrid (sin asistir) | 60 / 60 | 43,17 | 58,51 | 0,164 | `toggle`: 52, `pickup`: 8 |
| Cámara (sin asistir) | 60 / 60 | 4,12 | 59,02 | 0,157 | `morder`: 55, `agarrar`: 5 |

El umbral de déficit `0,30` (`alimentacion < 70`) no impide el primer contacto en ninguno de los dos mundos: ocurre en el 100 % de las vidas.

---

## 5. Rasgo del arquetipo, generalidad (D20) y sobriedad (D18)

- **Rasgo del arquetipo:** la persistencia (`responsabilidad`) modula el incremento de la inhibición de R2 (`× (1,5 − responsabilidad)`, igual a `1,0` en Equilibrado) en `Proposicion.sin_efecto_valioso` y `Registro.sin_refuerzo`. Ningún otro rasgo modula R11 ni el primer contacto.
- **Generalidad (D20):**
  - Todo el mecanismo (R11, R2 en latidos con decaimiento perezoso y el primer contacto con hambre real) vive en la base (`ida/nucleo/memoria/proposiciones.py`, `ida/s1/reaccionar/estrategias/alimentarse.py` y lectores de confianza) y no nombra ningún mundo, tarea ni objeto.
  - La corrección de la Etapa A elimina la dependencia del mundo que existía al contar primitivas del Motor: ahora la inhibición decae igual en un mundo donde el organismo espera (cámara) que en uno donde se mueve (MiniGrid).
  - `tests/test_pureza.py`, `tests/test_mapa_componentes.py` y `tests/test_trinquete_mundos.py`: **252 passed**.
- **Sobriedad (D18), frente a `main` (`d293ddb`):**
  - Componentes nuevos: **0**.
  - Estrategias nuevas: **0** (`PROBAR` es una fase de `Alimentarse`).
  - Piezas propias de mundo: **0 nuevas** (cámara: 0).
  - Parámetros nuevos frente a `main`: `TASA_ERROR = 0,5`, `TAU_INHIBICION_LATIDOS = 100,0` (igual a `REPASO_VENTANA`, sustituye a `TAU_INHIBICION_PRIMITIVAS = 50,0`), `PRUEBA_MIN = 0,1`, y los 3 interruptores de ablación (`LEY_DEL_EFECTO`, `INHIBICION`, `PRIMER_CONTACTO`). En Etapa B no se introdujeron parámetros nuevos (se reutilizó el umbral de saciedad del `Soma`, 70 / déficit 0,30, y el suelo `0,15` de `Explorar`).

---

## 6. Comprobado frente a interpretado

**Comprobado (con datos y referencias al código):**
- La inhibición decae con latidos sin acción y el estado `REFUTADA` se lee debilitado sin acto nuevo (tests unitarios en `tests/test_ley_del_efecto.py` y aparición de recuperación espontánea en la cámara sin asistir).
- En C1 (`416818b`), el hito (adquisición y extinción sin asistir, con sus ablaciones) se cumple en MiniGrid y en la cámara con el mismo código, y en la cámara aparece también la recuperación espontánea (`0,372` / `0,299`) y desaparece con `sin_r2` (`0,0`).
- El primer contacto ocurre en `60/60` vidas en los dos mundos con el umbral de déficit `0,30`.
- En el control de humo de MiniGrid, B2-1 y B2-2 resuelven por completo `KeyCorridorS3R1` con manual (`100 %` en sem 31 y 32), `Dynamic-Obstacles-8x8` (`94 %` en sem 31 y `90 %` en sem 32, idéntico a `main` en ambos modos) y dejan `Unlock` sin manual en `−14 pp` (sem 31) y `−6 pp` (sem 32).
- `DoorKey-5x5` sin manual baja `−20,0 pp` en sem 31 y `−22,0 pp` en la confirmación independiente de sem 32 (`76 % → 54 %`), haciendo fallar Puerta B.
- Crafter pasa Puerta B en 31, 32 y 33 (`105,5 %`, `81,9 %`, `105,8 %`, 0 logros perdidos), con muertes por hambre `15 → 18` en el conjunto de las tres semillas.

**Interpretado (sin verificar por separado):**
- En MiniGrid sin asistir, la recuperación espontánea queda limitada (`0,067` / `0,083`, `no aparece`) porque el techo de respuesta en la fase D (`efecto_continuo`: `0,544`, frente a `B_fin = 0,400`) deja un margen máximo de `~0,14` tras la pausa larga.
- En `DoorKey-5x5` sin manual, la regresión persistente (`−20` / `−22 pp`) ocurre cuando el episodio supera los ~75 pasos (`alimentacion < 70`) y `PROBAR` empieza a competir con la exploración y el balbuceo de `S3` en una sala pequeña donde cada desvío retrasa la secuencia llave → puerta. No se ha probado ninguna intervención adicional por indicación del director.

---

## 7. Datos en el repositorio

Todos los ficheros de esta iteración se encuentran en `datos/evaluacion/fase1_bloque1/it3/`:
- `etapaA/`: `equivalencia.txt`, `invariancia.txt`.
- `humo/rama/` y `humo/main/`: MiniGrid niveles 1–3 (sem 31) y Crafter semillas 31–33.
- `humo_sem32/main/` y `humo_sem32/rama/`: confirmación independiente de MiniGrid niveles 1–3 (sem 32).
- `c1/`: las 40 ejecuciones del hito y ablaciones (`.json.gz`) y los resúmenes `resumen_mg.json` y `resumen_cam.json`.
