# Hoja de ruta de IdA

> Vigente desde el 3/12/2026. **Este documento manda sobre el orden de trabajo.** Si otro documento (PENDIENTES, VISION, DISENO_MINIGRID, PLAN_COMPONENTES) da otro orden, manda este. El *qué* y el *cómo* de cada decisión siguen en `DISENO_COMPONENTES.md`; las tareas abiertas, con su detalle, en `PENDIENTES.md`.
>
> Acordada por el autor con dos revisiones de arquitectura (3/12/2026). Se actualiza al cerrar cada paso.

## Dónde estamos

- **Crafter:** cerrado y publicado. M7: 17,49 % ± 0,79 (10 semillas reservadas, 1000–1009), revisión independiente R1, etiqueta `crafter-publicacion-v1`, PR #39 a `danijar/crafter` (2/12/2026). Queda como banco de regresión.
- **Mejora posterior de Crafter (G3, presupuesto de amplitud por etapa):** +2,86 puntos en desarrollo (semilla 32, frente a `g2_32`) y +2,28 y +4,05 en validación (semillas 41 y 42, frente a `f1`). Score por semilla de la referencia actual: entre 19,43 % y 21,25 %. Solo desarrollo y validación: pendiente de una evaluación reservada nueva (paso 8).
- **MiniGrid (fase B):** G1, G2, G3, G3-c, G3-a y G3-b cerrados. Con manual y semilla 31: DoorKey, Unlock, UnlockPickup y KeyCorridorS3R1 al 100 %; KeyCorridorS3R2 al 2 %; sin manual, 0 % en el nivel 2. **Todo medido solo con la semilla de desarrollo** (ver paso 2).
- **Referencia de D17 en Crafter:** `g3b_31` (`e7a3df6`), `g3_32` (`01e6463`), `g3b_41` (`e7a3df6`) y `g3_42` (`01e6463`). Las de 32 y 42 son de un commit anterior a G3-b, que cambia Crafter en pocos episodios; se sustituyen por `g3b_32` y `g3b_42` cuando se midan (ver «En paralelo»).
- **Paso 1 (3/12/2026):** `main` cumple D17 en desarrollo y validación. La semilla 41 sale idéntica en 351 de 351 episodios; la 31, en 346 de 350 (Score +0,02 puntos). Las 4 diferencias de la 31 las introduce **G3-b**: medidos hasta el paso 32 000, `01e6463` (antes de G3-a) y `78a2ad6` (G3-a, sin G3-b) salen idénticos a la referencia antigua en 113 de 113 episodios, y difieren de `main` en el episodio 103. El ajuste `0b68606` no cambia Crafter. La equivalencia, que cubre 3000 latidos, no podía verlo: G3-b cambia Crafter en vidas largas, de forma poco frecuente y sin efecto en la Score.

## Pasos

| # | Paso | Quién | Puerta | Estado |
|---|---|---|---|---|
| 0 | **Higiene y documentación:** esta hoja de ruta; `AGENTS.md` al día; PENDIENTES solo con lo abierto; D19 (conocimiento de partida) y D20 (auditoría de generalidad) en `DISENO_COMPONENTES.md`; los JSON de evaluación en el repositorio | Redacta el arquitecto principal, revisa el segundo, aprueba el autor, copia Flash | Equivalencia OK | En curso |
| 1 | **Medir el `main` actual en Crafter** con D17 (desarrollo y validación) | Flash | Cumple D17 | **Hecho** (3/12/2026): cumple; las diferencias de la semilla 31 vienen de G3-b |
| 2 | **Protocolo de MiniGrid** ([`PROTOCOLO_MINIGRID.md`](PROTOCOLO_MINIGRID.md)): semillas de desarrollo, validación y reservadas; una tarea reservada por nivel; umbral de sobreajuste fijado antes de medir; clasificación del manual de MiniGrid según D19; **G1–G3 medidos con las semillas de validación** | Diseña el arquitecto principal, revisa el segundo, mide Flash; aprueba el autor | Protocolo aprobado; G1–G3 en validación sin caída por encima del umbral, o diagnosticada | Siguiente |
| 3 | **Un solo almacén de saber:** lo que aprenden G3-a y G3-b (requisitos, estorbos, efectos) visible como saber, y para O22 | Opus | Equivalencia OK (limpieza) | — |
| 4 | **Frustración con la dopamina** (B11 y B11b): el plus de continuidad de la conducta en marcha se apaga cuando su progreso queda por debajo de lo esperado. Progreso = necesidad que baja, novedad o saber comprobado, **frente a lo esperado y con habituación**, y **solo con señales que ya existen** (para no adelantar M6) | Opus | KeyCorridorS3R2 mejora en validación; D17 en Crafter | — |
| 5 | **Umbrales de necesidad relativos o aprendidos** (hoy el hambre es 0 el primer 30 % del episodio de MiniGrid y recordar la comida no es posible hasta el 54,5 %) | Opus | FourRooms mejora en validación; D17 en Crafter | — |
| 6 | **Motivación intrínseca (M6)** con valor epistémico por sorpresa y tasa de aprendizaje adaptada a la volatilidad (B11c) | Opus | En validación: éxito sin manual **por encima del azar, con los intervalos separados**, y saber ganado por unidad de tiempo mayor que un explorador aleatorio | — |
| 7 | **G4:** LavaGap, DistShift, Dynamic-Obstacles y Memory, con el protocolo del paso 2. El diseño de las tareas de peligro puede adelantarse mientras otro paso mide | Opus | Protocolo del paso 2 | — |
| 8 | **G5:** curva de ablación del manual (100 %, 50 %, 0 % y un hecho falso), medición con herencia y, a la vez, **la evaluación reservada de Crafter** (semillas 2000–2009) con todo lo acumulado | Flash mide; revisión ciega | Protocolo previo aprobado | — |
| 9 | **G6 y laboratorio animal (fase A)** | — | — | — |

## En paralelo (baratos, sin bloquear)

- **Referencia completa de D17:** medir `g3b_32` y `g3b_42` con `main` (unos 50 minutos) cuando la máquina esté libre.
- **Sensibilidad al arquetipo:** constante tipo O22, solo de observación: con la misma semilla, qué fracción de decisiones cambia entre arquetipos. Se vigila que no caiga hacia 0 de una versión a otra.
- **T0 · Chequeo de Snake:** ¿sigue funcionando tras B5–G3? Modo simulado con reloj lógico para meterlo en la equivalencia. Después, T1 (revisión en tiempo real) y T2 (MiniGrid en tiempo real), según PENDIENTES.
- **JSON de MiniGrid del otro PC:** subir desde `F:\code\IdA` los de G1, G2 y B14.

## Horizonte (sin fecha)

BabyAI (lenguaje), formas de pensar (arbitraje entre sistemas por fiabilidad de sus predicciones, idea f de VISION), fase L · Linaje, gemelo digital de una habitación y robot. Las ideas del diseño original (VISION, sección 8) se consultan al diagnosticar y diseñar; no son pasos.

## Reglas de trabajo

- **Cada paso, una rama;** a `main` solo con su puerta cumplida y la autorización del autor.
- **Reparto:** Flash ejecuta y mide, y copia documentos aprobados; no redacta diseño ni interpreta resultados. Opus diseña dentro de lo fijado e implementa. El arquitecto principal redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Validaciones de verdad:** semillas que no se han mirado, revisiones ciegas y la comprobación del autor. La coincidencia entre agentes de la misma familia da confianza en el razonamiento, pero no es una validación independiente.
- **Atribuir con datos:** cuando una diferencia admite dos explicaciones, se mide la que las separa antes de escribirla como causa.
