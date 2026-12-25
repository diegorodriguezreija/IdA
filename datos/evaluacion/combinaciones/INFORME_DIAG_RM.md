# Diagnóstico · Room-Monster-15x15 (`FWB` vs. `XB`, semilla 43, linajes 1–24)

- **Configuración:** `MiniHack-Room-Monster-15x15-v0` en WSL (`procesos=1`), semilla **43**, linajes **1–24**, 100 vidas, analizadas **81–100** (**480 vidas** por condición), plazo lógico 40, **0 latidos cortados**. Sin cambios en `ida/` ni en `herramientas/arnes/`.
- **Identidad verificada:** los 24 linajes de `FWB` y `XB` salen **idénticos** a [`resultados_s43.jsonl`](resultados_s43.jsonl) en `media_deciden`, todas las ventanas (`1–20`, `41–60`, `81–100`), `latidos` y `disparos_b`. **Comando:** `~/ida-venv/bin/python -u -m herramientas.diag_room_monster`. **Datos:** [`diagnostico_rm_s43_resumen.json`](diagnostico_rm_s43_resumen.json), [`HIPOTESIS_DIAG_RM.md`](HIPOTESIS_DIAG_RM.md).
- **Definición de encuentro:** empieza al haber ≥ 1 agente a distancia de Chebyshev ≤ 2 (`Repertorio.CERCA_AGENTE`) o al sufrir daño/atacar; termina al quedar 0 agentes a Chebyshev ≤ 2 o al finalizar la vida.

## 1. Cómo acaban las vidas (`81–100`, 480 vidas por condición)

| Cond. | Meta | Muerte | Tiempo | Pasos (todas: med. / mdn.) | Pasos en meta (med. / mdn.) | Pasos en muerte (med. / mdn.) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `FWB` | **411** (85,6 %) | **55** (11,5 %) | **14** (2,9 %) | 43,2 / 27,0 | 37,8 / 29,0 | 18,2 / 17,0 |
| `XB` | **333** (69,4 %) | **76** (15,8 %) | **71** (14,8 %) | 111,1 / 70,5 | 92,4 / 72,0 | 16,5 / 15,0 |

Los 14 tiempos agotados de `FWB` se concentran en **2 linajes** (`L1`: 7, `L6`: 7), todos a **100 % de vitalidad**, con `escalera` a la vista, y en sus 5 últimos actos predominan `ir:escalera_arriba` (32/70) y `recorrer` (28/70). En `XB`, los 71 tiempos también terminan a 100 % de vitalidad con `escalera` a la vista (repartidos en muchos linajes).

## 2. En las muertes (`FWB`: 55; `XB`: 76)

- **Vitalidad al empezar el último encuentro:** en `FWB`, media **95,5 %** (mediana **100 %**; `50/55` a 100 %, `51/55` ≥ 80 %, `1` en 50–79 %, `3` < 50 %). En `XB`, media **94,4 %** (mediana **100 %**; `67/76` a 100 %, `68/76` ≥ 80 %, `4` en 50–79 %, `4` < 50 %). El `80 %` de las muertes de `FWB` (`44/55`) y el `82 %` de `XB` (`62/76`) ocurren en el **primer encuentro** de la vida.
- **Agentes cerca (Chebyshev ≤ 2) al empezar el último encuentro:** en `FWB`, media **1,25** (distribución: `0`: 4, `1`: 35, `2`: 14, `3`: 2); en `XB`, media **1,32** (`0`: 8, `1`: 40, `2`: 24, `3`: 4). Contando los agentes que confluyen durante el combate (≥ 2 al inicio, ≥ 2 especies al morir o ≥ 1 baja previa en el mismo encuentro), **45/55 muertes de `FWB`** (61 bajas dentro de los 55 encuentros fatales; 35/55 con al menos una baja antes de morir) y **65/76 de `XB`** (60 bajas; 41/76 con baja previa) involucran múltiples agentes. En `43/55` muertes de `FWB` (12,9 % de los latidos fatales) y `51/76` de `XB` (14,0 %) hubo al menos un latido con agente adyacente solo en diagonal.
- **Cinco últimos actos (275 actos en `FWB`; 380 en `XB`):**
  - `FWB`: `tocar:monstruo` 68 (24,7 %; presente en 44/55 muertes, último acto en 23/55), `ir:escalera` 56 (20,4 %), `alejarse:monstruo` 38 (13,8 %), `recorrer` 37 (13,5 %), `ir:escalera_arriba` 31 (11,3 %), `ir:monstruo` 17 (6,2 %), `ir:cadaver` 9, otros 19.
  - `XB`: `recorrer` 65 (17,1 %), `alejarse:monstruo` 59 (15,5 %), `tocar:monstruo` 52 (13,7 %), `ir:escalera_arriba` 51 (13,4 %), `ir:escalera` 47 (12,4 %), `ir:monstruo` 32, `comer:monstruo` 27, `comer:escalera_arriba` 19, otros 28.
- **Salida a la vista y distancia (Manhattan):** visible en **55/55** muertes de `FWB` (distancia media **10,7** al inicio del último encuentro, mediana 10, rango 2–21; **10,6** al morir, `≤ 5` en 6/55) y **76/76** en `XB` (media **11,1** al inicio, mediana 11; **11,3** al morir, `≤ 5` en 10/76).
- **Clase del causante y `dano` en `Peligro`:** **0 muertes por clase nueva** en ambas condiciones. En `FWB`, `53/55` tienen `monstruo` a Chebyshev ≤ 2 con `dano["monstruo"] > 0` ya aprendido (`~0,018–0,026`), y las otras `2/55` (`L4v95` a 33 % HP y `L24v83` a 25 % HP) mueren por ataque a distancia (Chebyshev 3–5) tras combate con `goblin` (`monstruo`, también con `dano > 0`). En `XB`, `76/76` tienen `monstruo` a Chebyshev ≤ 2 con `dano > 0`. Especies más frecuentes al morir en `FWB`: *jackal* (25), *grid bug* (12), *sewer rat* (11), *newt* (10), *fox* (9), *goblin* (5).

## 3. Encuentros que acaban bien (`FWB`: 943; `XB`: 1284)

| Cond. | Total bien | Golpea (con baja / sin baja) | Huye | Llega a salida | Pérdida vit. global (med. / mdn.) | Pérdida vit.: golpea / huye / salida |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| `FWB` | **943** | **588** (62,4 %; 565 / 23) | **271** (28,7 %) | **84** (8,9 %) | **8,8 %** / 0,0 % | 12,4 % / 1,0 % / 8,9 % |
| `XB` | **1284** | **786** (61,2 %; 738 / 48) | **454** (35,4 %) | **44** (3,4 %) | **8,7 %** / 0,0 % | 13,1 % / 1,0 % / 8,7 % |

## 4. Dónde está la ventaja de `FWB` sobre `XB` (`+78` metas: 411 vs. 333)

| Métrica (`81–100`, 480 vidas) | `FWB` | `XB` | Diferencia `FWB − XB` |
| --- | ---: | ---: | ---: |
| Metas / Muertes / Tiempos | 411 / 55 / 14 | 333 / 76 / 71 | **+78** metas (**−57** tiempos, **−21** muertes) |
| Encuentros totales (por vida) | 998 (2,08) | 1360 (2,83) | **−362** encuentros (−26,6 %) |
| Vidas sin ningún encuentro | 44 | 20 | **+24** vidas |
| Supervivencia por encuentro | **94,49 %** (943/998) | **94,41 %** (1284/1360) | **+0,08 pp** (prácticamente idéntica) |
| Pasos medios hasta la meta | 37,8 (mediana 29) | 92,4 (mediana 72) | **−54,6** pasos (−59,1 %) |
| Golpes / bajas totales | 1743 / 1006 | 2056 / 1219 | −313 golpes / −213 bajas |

La ventaja de `FWB` sobre `XB` no está en resolver mejor cada encuentro (**94,49 % vs. 94,41 %** de supervivencia por encuentro, pérdida de vitalidad **8,8 % vs. 8,7 %**), sino en **llegar 2,4× antes a la salida**: evita **57 tiempos agotados** (73 % de las 78 metas extra) y reduce en **362** los encuentros sufridos, evitando **21 muertes** (27 % de las metas extra).

## 5. Vidas perdidas evitables (`FWB`: 69 perdidas; `XB`: 147 perdidas)

- **Salida más cerca que el agente más cercano (Manhattan):** al empezar el último encuentro (y durante todo él), **0/69** en `FWB` y **1/147** en `XB`. En algún momento previo de la vida perdida: **15/69** en `FWB` (11 muertes + 4 tiempos) y **33/147** en `XB` (15 muertes + 18 tiempos).
- **Vitalidad de sobra:**
  - Tiempos agotados con 100 % de vitalidad y salida a la vista: **14/69** en `FWB` (20,3 % de sus pérdidas) y **71/147** en `XB` (48,3 %).
  - Muertes empezando el último encuentro con vitalidad ≥ 80 %: **51/69** en `FWB` (`33` con 1 agente cerca al inicio: `22` mataron a un agente antes de morir y `11` murieron sin baja) y **68/147** en `XB` (`33` con 1 agente al inicio: `17` con baja, `16` sin baja).
- **Unión de criterios:** (a) salida más cerca al inicio del último encuentro ∪ tiempo con vit. ≥ 50 % ∪ muerte con vit. ≥ 80 % y 1 agente al inicio: **47/69 (68,1 %)** en `FWB` y **105/147 (71,4 %)** en `XB`; (b) con cualquier muerte a vit. ≥ 80 %: **65/69 (94,2 %)** en `FWB` y **139/147 (94,6 %)** en `XB`.
- **Contraste con [`HIPOTESIS_DIAG_RM.md`](HIPOTESIS_DIAG_RM.md):** se confirmaron el origen de la ventaja de `FWB` (llegar antes y menos encuentros, con supervivencia por encuentro idéntica), el 0 % de muertes por clase nueva y la presencia de golpes en diagonal y actos no ofensivos en los 5 últimos actos; falló la hipótesis de que las muertes venían principalmente por llegar con vitalidad ya baja (< 50 % solo en 3/55 de `FWB`), ya que `50/55` empiezan el encuentro fatal al 100 % de vitalidad y mueren en una melé temprana con varios agentes (45/55).
