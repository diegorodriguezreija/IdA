# Hoja de ruta de IdA

> **Este documento manda sobre el orden de trabajo.** Si otro documento da otro orden, manda este. El rumbo a medio plazo (fases, reglas del conocimiento y pruebas animales) está en [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), y cada paso de esta hoja dice a qué fase y a qué regla sirve. El *qué* y el *cómo* de cada decisión siguen en [`DISENO_COMPONENTES.md`](DISENO_COMPONENTES.md); las tareas abiertas, con su detalle, en [`PENDIENTES.md`](PENDIENTES.md); las puertas, en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md) (modelo ligero: apartados 8 y 9).
>
> Reescrita en la limpieza de la documentación (8/12/2026). La hoja anterior, con el detalle de la fase B, G4a, G5, el linaje y T, está en [`historico/HOJA_DE_RUTA_FASE_B_G5.md`](historico/HOJA_DE_RUTA_FASE_B_G5.md). Se actualiza al cerrar cada paso.

## Dónde estamos

- **Cifras vigentes:** [`RESULTADOS_VIGENTES.md`](RESULTADOS_VIGENTES.md). Crafter, evaluación reservada 20,80 %; MiniGrid, evaluación reservada de G5; linaje, evaluación reservada (aprende a evitar la lava, corrige el hecho falso y transfiere; la herencia empeora DoorKey y Unlock).
- **Hecho y en `main`:** fase B de MiniGrid (G1–G3, frustración, exploración y M6), G4a, G5, el linaje (L1, L2 y L3), T (lo demostrado manda sobre el manual) y la herencia de control.
- **Ahora:** fase 1, paso 0 (laboratorio animal), en la rama `mundo/laboratorio-animal`. La parada de diseño se cerró el 8/12/2026.

## Parada de diseño

| # | Qué | Estado |
|---|---|---|
| 1 | Hoja a medio plazo, mapa de la arquitectura, ideas g–l de VISION y modelo ligero de puertas | **Hecho** (8/12/2026, `b73e878`) |
| 2 | Limpieza de la documentación: tres capas (visión, guía viva y registro en `historico/`), una página de resultados vigentes y esta hoja reescrita | **Hecho** (8/12/2026, `33dff2b`) |
| 3 | Guía de entrada para personas y agentes; `AGENTS.md` más corto; `CITATION.cff` al día | **Hecho** (8/12/2026, `6aeb7ad`) |

Lo que no quepa en el plazo pasa a [`PENDIENTES.md`](PENDIENTES.md).

## Fase 1 · El modelo de conocimiento

Pasos del modelo ligero de puertas ([`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartado 8). Cada paso que toque la memoria empieza por la pregunta de lo apagado, y cada mecanismo del Core se mueve a un Componente antes de cambiarlo ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), 5.0).

| # | Paso | Regla | Prueba dirigida | Estado |
|---|---|---|---|---|
| 0 | **Laboratorio animal:** armazón común de mundos diminutos sobre MiniGrid (lanzador, resumen con firma, ablación y variante) y las pruebas de extinción e instinto | — | Tests; sin cambio de conducta (equivalencia idéntica) | En curso. Primera comprobación: IdA no adquiere la respuesta al comedero |
| 1 | **El juicio del efecto:** USAR sin efecto no cuenta como éxito (B16), y COMER sin efecto refuta NUTRITIVO cuando la primitiva se ejecutó con el objeto delante (hoy el Motor lo juzga fracaso y `aprender` no lo refuta). Errores de medida del cuerpo de cuadrícula, compartido con Crafter | — | Firmas; D17 si Crafter cambia (previsible) | En curso (rama `conducta/juicio-efecto`). Crafter cambia: D17 de conducta con el bloque **119–121**, frente a `origin/main` 5048a0e, con el resultado por semilla (7.2); anotada antes de medir |
| 1b | **La ley del efecto:** lo que produjo un efecto valioso tiende a repetirse. Parte del sesgo de la experiencia que ya aplica el Tribunal (`Memoria.sesgo`), que hoy no genera conducta. Antes, F1 (expectativas) y E1. Se diseña junto con R2 | R11 | Adquisición del comedero, sin asistir | Pendiente |
| 2 | **Extinción como aprendizaje nuevo:** un fallo cuenta como evidencia en contra, sin borrar lo aprendido. Antes, E5 | R2 | Extinción y recuperación espontánea en la condición sin asistir (la asistida es la extinción de una creencia dicha y no sirve de puerta) | Pendiente |
| 3 | **Herencia como previo que se desvanece**, desde la rama `conducta/linaje-l2c` (parte A) más la atenuación de lo heredado sin demostrar. Antes, explicar el cambio de `s3.estrategias_completadas` en 31h | R3, R4 | Instinto y superstición; linajes en DoorKey y Unlock | Pendiente |
| 4 | **El olvido:** decaimiento continuo y descanso por mundo. Antes, E1, E2 y E4 | R10 | Curva del olvido | Pendiente |
| 5 | **Cierre de la fase:** MiniGrid de fin de fase, control de Crafter, sensibilidad al arquetipo y evaluación reservada nueva del linaje | — | Apartado 8.3 de PUERTAS | Pendiente |

También se comprueba R7 (bloqueo) con su prueba; si falla, entra en esta fase.

**Referencia del control de la fase 1:** el último commit de `main` antes del paso 1 (el primero que cambia la conducta): **5048a0e** (fusión de `mundo/laboratorio-0b`).

**Semillas de la fase 1** (detalle en [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartados 5, 7.6 y 9):
- Crafter: desarrollo 31–33; puertas por paso, siguiente bloque sin usar **119–121**; control de fase **91–97**.
- MiniGrid: desarrollo 31–32; validación por paso, siguiente pareja sin usar **61–62** (antes de medirla, comprobar en `datos/evaluacion/` que no aparece en ninguna cabecera); fin de fase **85–88**; evaluación reservada del linaje **3110–3119** y una tarea no vista, fijadas antes de medir.
- Pruebas animales: variantes reservadas en bloques de 10 desde la **5000**.

## Ramas aparcadas (sin fusionar)

| Rama | Paso | Por qué no se fusionó | Se retoma en |
|---|---|---|---|
| `conducta/linaje-l2c` | L2c, parte A (lo heredado vuelve a probarse) | No pasó su puerta (DoorKey 152 frente a 169, Unlock 46 frente a 85); cambio de contabilidad en 31h sin explicar | Fase 1, paso 3 |
| `conducta/linaje-l2b` | L2b (primer intento de arreglar la herencia en DoorKey y Unlock) | Parado: la ablación mostró que la causa son los requisitos heredados con incertidumbre 0, que L2c trata | Material de la fase 1, paso 3 |
| `conducta/testimonio-meta` | M (la meta sin plan abre la búsqueda de los medios) | KeyCorridorS3R2 con manual INFERIOR (−5,8 pp) | Fase 3 (R8) |
| `conducta/meta-m2` | M2 (arreglo del coste de M) | La premisa de frustración era falsa; parado | Fase 3 (R8) |
| G4b | Resolutor de MemoryEnv | Es un resolutor de tarea, no un mecanismo general | No se fusiona; referencia para la fase 2 |
| `conducta/frontera-plan` | 5b (la frontera cede ante un plan) | Idéntica a `main` en S3R2; Crafter no cumple D17 | No se retoma |

## En paralelo (baratos, sin bloquear)

- **Sensibilidad al arquetipo:** se vigila que no caiga hacia 0 de una versión a otra; se mide en cada cierre de fase.
- **JSON de MiniGrid del otro PC:** subir desde `F:\code\IdA` los de G1, G2 y B14.
- **Snake:** T1 (revisión en tiempo real) y T2 (MiniGrid en tiempo real), según PENDIENTES.

## Horizonte (sin fecha)

Fase 2 (memoria), fase 3 (anticipación), fase 4 (individuos y linajes) y los informantes, según [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md). Más allá: BabyAI (lenguaje), gemelo digital de una habitación y robot ([`VISION.md`](VISION.md)). Las ideas de VISION, sección 8, se consultan al diagnosticar y diseñar; no son pasos.

## Reglas de trabajo

- **Cada paso, una rama;** a `main` solo con su puerta cumplida y la autorización del autor.
- **Reparto:** Flash ejecuta y mide, y copia documentos aprobados; no redacta diseño ni interpreta resultados. Opus diseña dentro de lo fijado e implementa. El arquitecto director redacta los documentos de diseño y los encargos y revisa los informes; un segundo arquitecto hace la revisión doble. El autor aprueba.
- **Validaciones de verdad:** semillas que no se han mirado, revisiones ciegas y la comprobación del autor. La coincidencia entre agentes de la misma familia da confianza en el razonamiento, pero no es una validación independiente.
- **Atribuir con datos:** cuando una diferencia admite dos explicaciones, se mide la que las separa antes de escribirla como causa.
- **Política de datos (6/12/2026):** episodios en .json.gz; resúmenes sin comprimir. Durante una medición, los datos van a la carpeta temporal y se copian al repositorio al final.
