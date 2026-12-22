# Fase 3, subpaso 3.1 · Modos de exploración con rumbo persistente y sin repetir (`conducta/exploracion-modos`)

> Rama `conducta/exploracion-modos` (desde `origin/main` `eb967853`). Fecha: 22/12/2026 (encargo 59).
> Código: `ida/sistemas/exploracion.py`, `ida/s2/reaccionar/estrategias/explorar.py`, `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py`.
> Interruptor de ablación: `ida.sistemas.exploracion.MODOS_EXPLORACION = True`.

---

## 1. Contabilidad D18 y justificación de todos los parámetros y umbrales

- **Componentes nuevos:** 0.
- **Estrategias nuevas:** 0.
- **Piezas propias de mundo nuevas:** 0 (trinquete intacto en todos los mundos).
- **Interruptores de ablación:** 1 (`MODOS_EXPLORACION = True`).

### 1.1. Parámetros y umbrales reutilizados de IdA (0 nuevos)

| Parámetro / umbral | Valor | Fuente reutilizada en IdA | Razón |
|---|---|---|---|
| Peligro para M0 (no explorar) | `0,3` | `CALMA_PELIGRO` (`ida/sistemas/motivacion.py:10`) | Ya es el umbral de calma que detiene la exploración en `Explorar` y `SeguirEnMovimiento` antes de llegar a `Arquetipo.umbral_miedo` (`0,6`, rango `0,45–0,75`, que dispara la huida de S1). |
| Necesidad M1 → M3 | `0,30` | `UMBRAL_NECESIDAD` (`ida/sistemas/motivacion.py:14`) | Ya es el umbral de saciedad que abre el primer contacto y la búsqueda por necesidad. |
| Necesidad M3 → M4 | `0,60` | `CALMA_HAMBRE` (`ida/sistemas/motivacion.py:11`) | Ya es el umbral de hambre alta que apaga `calma(ctx)` (`u <= 0,60` → M3; `u > 0,60` → M4). Sustituye al `0,70` propuesto inicialmente en `diseno/exploracion` para no crear un umbral nuevo. |
| Inhibición de retorno (`VENTANA_RECIENTES`) | `50` | `int(Valoracion.OLVIDO_NOVEDAD)` (`ida/s1/sentir/valoracion.py:83`) | Ya es el tiempo que tarda un lugar visitado en volver a contar como nuevo (`50` primitivas). Sustituye al `60` propuesto inicialmente. |
| Radio de patrulla M1 | `8` (en mundos con `alcance_gradiente = 16`) | `round(Perfil.escala.alcance_gradiente / 2)` (`ida/nucleo/mundo.py:283`) | Mitad del alcance del gradiente del mundo (dos radios de vista en Crafter/Pradera). |
| Radio de búsqueda local M2 (ARS) | `3` | `Perfil.escala.margen_lugar` (`ida/nucleo/mundo.py:277`) | Vecindad inmediata del hallazgo (misma escala que el margen espacial del mundo). |

### 1.2. Parámetros nuevos (6 constantes numéricas en `ida/sistemas/exploracion.py`, fijadas antes de medir)

| Parámetro | Valor | Origen y honestidad D18 |
|---|---|---|
| `W_ARS` | `12` latidos | Duración de la búsqueda restringida tras un hallazgo (M2). No existe en IdA. Escala comparable a recorrer una vecindad de radio `3` (~9–16 casillas) y algo más de la mitad de la ventana de 20 pasos de la celda ARS. **Honestidad:** el valor exacto `12` (frente a `10` o `15`) no tiene más derivación que «parece razonable». |
| `L_BUCLE` | `25` pasos | Longitud máxima de un tramo recto en M3 antes de rotar 90° para describir bucles. Comparable a ~1,5 veces `alcance_gradiente` (`16`) o ~3–4 radios de vista. **Honestidad:** el valor exacto `25` (frente a `20` o `30`) no tiene más derivación que «parece razonable». |
| `P_GIRO_M1` | `0,35` | Probabilidad de giro en patrulla local (M1, recorrido medio libre ~2,9 pasos). No existe en IdA. **Honestidad:** elegido para producir giro frecuente dentro del radio de patrulla; sin más derivación exacta que «parece razonable». |
| `P_GIRO_M2` | `0,75` | Probabilidad de girar (evitar seguir recto) en M2/ARS. No existe en IdA. **Honestidad:** elegido para generar alta tasa de giro alrededor del punto de hallazgo; sin más derivación exacta que «parece razonable». |
| `P_GIRO_M3` | `0,15` | Probabilidad de cambio de rumbo en M3 (caminata aleatoria correlacionada, recorrido medio libre ~6,7 pasos). No existe en IdA. **Honestidad:** elegido como persistencia direccional intermedia entre M1 y M4; sin más derivación exacta que «parece razonable». |
| `P_GIRO_M4` | `0,05` | Probabilidad de cambio de rumbo en M4 (dispersión casi balística, recorrido medio libre ~20 pasos). No existe en IdA. **Honestidad:** elegido ~3 veces menor que `P_GIRO_M3` para separar claramente dispersión de excursión; sin más derivación exacta que «parece razonable». |

> Los seis parámetros del 3.1 (`W_ARS`, `L_BUCLE` y las cuatro probabilidades de giro) quedan fijados tal como están antes de medir. Si la puerta del 3.1 falla, no se retocan para volver a medir: cambiarlos cuenta como la segunda y última iteración del paso, con su diseño escrito antes.

### 1.3. Azar sembrado y repetibilidad

Comprobado en `ida/sistemas/exploracion.py`: el módulo **no importa `random`**; todas las probabilidades de giro y desempates usan exclusivamente `ctx.azar.probabilidad(...)` y `ctx.azar.eleccion(...)`, garantizando vidas 100 % repetibles por semilla (verificado en `tests/test_exploracion_modos.py::test_determinismo_azar_sembrado`).

---

## 2. Lista de identidad (D20)

- **Identidad 100 % esperada (mundos donde el cuerpo no entrega posiciones 2D en `ctx.espacio.posicion` o donde nunca se dispara exploración espacial):**
  - **Ajedrez** (sin exploración espacial ni posiciones 2D de lugares).
  - **Mundo mínimo** y **mundo de archivos** (cuerpos sin posiciones 2D: `elegir_paso_modo` devuelve `(None, None)`).
  - **Snake** (la comida está siempre a la vista con `nutritivo > 0`; M3/M4 no se activan).
  - **Cámara operante** (laboratorio sin cuadrícula 2D).
- **Donde SÍ puede cambiar la conducta (cuadrículas 2D con exploración espacial):**
  - **MiniGrid** (FourRooms, KeyCorridor S3R2, Dynamic-Obstacles, LavaGap, UnlockPickup; tareas reservadas G5 no se tocan).
  - **Laboratorio animal en MiniGrid** (fases 1–2: extinción y respuesta demorada; regresión exigida en puerta).
  - **Pradera 1 y 2** (con `Verbo.ESPERAR`, `Explorar` elimina el sorteo `probabilidad(u)` y usa M1–M4).
  - **Crafter** (en día con necesidad sin pista, `Explorar` usa M1–M4; se evalúa no inferioridad + Score).

---

## 3. Puerta fijada antes de medir (reglas del autor del 22/12/2026)

1. **Firmas de mecanismo en laboratorio sin techo (`diseno/exploracion:datos/evaluacion/fase3_exploracion/piloto_main.py`, semillas 31–33, 0 cortados):**
   - **Celda M:** `alta − moderada > 3,0` casillas y `moderada − saciado > 3,0` casillas en `desplazamiento_max` (IC 99 %); ambos contrastes desaparecen con `MODOS_EXPLORACION = False`.
   - **Celda ARS (aparato corregido `intervalo=0, ventana=2, MANUAL_ARS`):** 100 % de hallazgos en `con_hallazgo`; `desplazamiento_20(sin) − desplazamiento_20(con) > 2,0` y `tasa_giros(con) − tasa_giros(sin) > 0,10` (IC 99 %); desaparecen con `MODOS_EXPLORACION = False`.
2. **Medidas de resultado (en número absoluto o por tiempo vivido, nunca en proporciones):**
   - **FourRooms (con y sin manual, semillas 31–32, 30 ep/semilla):** éxitos en número absoluto no inferiores a `main` (que ya incluye `conducta/buscar`).
   - **KeyCorridor S3R2 (semillas 31–32, 30 ep/semilla):** mayor número de casillas nuevas visitadas / menos pasos repetidos tras abrir puerta y éxitos en número absoluto no inferiores a `main`.
   - **Pradera 2 (`hogar=True`, semillas 31–33, 10 vidas/semilla):** más vidas que comen de una segunda mancha (en número absoluto) y fuerte caída de pasos `noop` con necesidad (en número absoluto y por tiempo vivido).
3. **Regresión y no inferioridad (en número absoluto o por tiempo vivido, nunca en proporciones):**
   - **Crafter (semillas 31–33, 20 000 pasos/semilla, `--sin-herencia --plazo-logico 40`, 0 cortados):**
     - Vida: razón de Hodges–Lehmann **≥ 0,95** (`rama / main`).
     - Logros: ningún logro baja de forma significativa (D17 con Holm, $\alpha = 0,05$, en número absoluto / por tiempo vivido).
     - **Score de Crafter:** informada siempre con su IC 95 % para `main` y `rama`.
   - **Laboratorio fases 1–2 (MiniGrid y cámara), resto de MiniGrid (Dynamic-Obstacles, LavaGap, UnlockPickup) y Pradera 1:** sin regresión.
4. **Identidad y equivalencia:**
   - Identidad 100 % en ajedrez, Snake, cámara operante, mundo mínimo y mundo de archivos.
   - `EQUIVALENCIA: OK` con `MODOS_EXPLORACION = False`.

---

## 4. Diagnóstico del encargo 61 A y diseño mínimo v2 (encargo 62, parte D; segunda y última iteración)

> Redactado antes de modificar el código de `ida/` para v2. Datos: `medicion_3_1/datos/` (encargo 61 A, `a_on` frente a
> `main`, semillas 31–32 en MiniGrid y 31–33 en pradera 2).

### 4.1. Diagnóstico con cifras: se confirma la hipótesis

1. **FourRooms empeora porque los modos sustituyen la navegación hacia la frontera del paso 1:**
   - En `ida/s1/reaccionar/estrategias/seguir_en_movimiento.py:86–93`, el 3.1 v1 interceptaba `SeguirEnMovimiento.actuar`
     **antes** de `self._frontera_por_necesidad(ctx, impulso)` (cara `ii_b` del paso 1) y antes de `self._mejores(ctx)`.
   - Con ello apagó por completo la cara `ii_b` (`test_buscar_por_necesidad.py`, `ii_b = 0`) y sustituyó la ruta hacia la
     frontera no vista por un rumbo local: los éxitos cayeron de **55/60 a 33/60** con manual (pasos medianos `46,0 → 90,0`,
     casillas visitadas `29,0 → 47,0`) y de **50/60 a 23/60** sin manual (pasos medianos `63,0 → 100,0`, casillas
     `32,0 → 50,5`). IdA visita más casillas locales pero agota el episodio sin alcanzar la meta.
2. **Dynamic-Obstacles y LavaGap empeoran porque los modos interceptan `_mejores` sin filtrar peligro:**
   - El 100 % de la caída en ambas tareas son **muertes tempranas**: en `Dynamic-Obstacles-8x8`, los éxitos caen
     **57/60 → 36/60** (−21) y las muertes tempranas suben **3 → 24** (+21); en `LavaGapS7`, los éxitos caen
     **60/60 → 54/60** (−6) y las muertes tempranas suben **0 → 6** (+6).
   - `seguir_en_movimiento.py:91` pasaba `lugares(ctx)` a `elegir_paso_modo` **sin filtrar los lugares con
     `peligro >= 0,5`** y antes de `_mejores` (que penaliza `-1,5 · peligro`), haciendo que los modos pisaran lava y
     obstáculos dinámicos.
3. **La mejora de la pradera 2 (mediana `359,5 → 854,5` pasos) sale de llenar el hueco de quietud:**
   - En la pradera 2 (mundo con `Verbo.ESPERAR`), en `main` `Explorar` devuelve `[]` y deja a IdA quieta (`noop`) cuando
     `_nuevo(ctx)` es `None` o falla el sorteo `probabilidad(u)`: en 30 vidas, `main` suma **1 157** pasos `noop` con
     necesidad en 16 760 pasos despierta (**6,9 %** de la vida despierta) y solo **10** excursiones (`n_excursiones`).
   - Con los modos, `a_on` reduce la quietud con necesidad a **944** en 23 201 pasos despierta (**4,1 %**), multiplica
     las excursiones (**10 → 291**, mediana `0,0 → 7,0`) y evita morir quieta de sed: las muertes por sed caen de
     **12 a 3**, las `vueltas_al_agua` suben de **109 a 260** (mediana `1,5 → 5,5`), los `tragos` de **735 a 1 211**
     (mediana `11,0 → 29,0`), las `bayas` de **419 a 659** (mediana `3,5 → 15,5`) y las `vueltas_a_lo_recordado` de
     **55 a 206** (mediana `0,0 → 4,0`).

### 4.2. Diseño mínimo v2 (sin tocar los seis parámetros)

- **Principio único:** los modos de exploración (`MODOS_EXPLORACION`) **solo actúan cuando nadie propone moverse (el
  hueco de quietud)**, sin sustituir nunca el movimiento que ya existe.
- **Cambios exactos:**
  1. **`ida/s1/reaccionar/estrategias/seguir_en_movimiento.py`:** se retira la intercepción de `MODOS_EXPLORACION`
     (queda idéntico a `main`). En mundos sin `Verbo.ESPERAR`, `SeguirEnMovimiento` siempre propone moverse
     (`_frontera_por_necesidad` → `_mejores`); no hay hueco de quietud que llenar.
  2. **`ida/s2/reaccionar/estrategias/explorar.py`:**
     - Con necesidad (`impulso != EXPLORACION`): primero corre intacto el camino de `main` (`nuevo = self._nuevo(ctx)` y
       `ctx.azar.probabilidad(urgente[1])`). Solo cuando ese camino **no propone moverse** (`nuevo is None` o el sorteo
       sale `False`, el hueco de quietud con necesidad), se consulta `elegir_paso_modo(ctx, permitidos, urgente[1])` con
       `permitidos` excluyendo `cautela(ctx)[1]` y cualquier lugar con `peligro >= 0,5`.
     - Por curiosidad (`impulso == EXPLORACION`): primero corre `nuevo = self._nuevo(ctx)` (como `main`). Solo cuando
       `nuevo is None` (hueco de quietud saciada), se consulta `elegir_paso_modo(ctx, permitidos, 0.0)` con los mismos
       filtros de seguridad.
  3. **`ida/sistemas/exploracion.py` (pureza D20 y seguridad):**
     - Se sustituye `_manhattan` por la distancia del cuerpo (`ctx.espacio.distancia(a, b)`, regla C1), eliminando todo
       concepto de cuerpo concreto de `ida/sistemas/`.
     - `elegir_paso_modo` filtra siempre lugares con `peligro < 0,5`.
     - **Los seis parámetros (`W_ARS`, `L_BUCLE`, `P_GIRO_M1..M4`) no se tocan.**
- **Identidad y puerta actualizadas para v2:**
  - **Identidad 100 % con `main`:** además de ajedrez, Snake, cámara operante, mundo mínimo y archivos, en v2 todos los
    mundos sin `Verbo.ESPERAR` (**todo MiniGrid** —FourRooms, Dynamic-Obstacles, LavaGap, KeyCorridor, UnlockPickup— y
    **laboratorio fases 1–2 en MiniGrid**) pasan a ser **100 % idénticos a `main`** (0 regresiones por construcción).
  - **Nota transparente sobre las celdas M y ARS:** como `piloto_main.py` corre en el laboratorio de MiniGrid (sin
    `Verbo.ESPERAR`), en v2 las firmas de los modos no se disparan en MiniGrid; se miden en mundos con `Verbo.ESPERAR`
    (pradera 1 y 2 y Crafter).
  - **Medida de resultado de v2:** mejora en pradera 2 (vida y reducción de muertes por sed / quietud con necesidad en
    número absoluto y por tiempo vivido) + no inferioridad en Crafter (vida HL ≥ 0,95, ningún logro baja con Holm, Score
    con IC 95 %) + 0 regresiones en MiniGrid + `EQUIVALENCIA: OK` con `MODOS_EXPLORACION = False`.
