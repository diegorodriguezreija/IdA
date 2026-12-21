# Diagnóstico de la noche de Crafter (datos guardados y código de Crafter)

> Rama `diseno/fase3-paso2`. Fecha: 21/12/2026.
> Análisis puramente de solo lectura sobre datos ya guardados (`analiza_noche_crafter.py` → `resultados_noche_crafter.json`) e inspección directa de `crafter/env.py` y `ida/mundos/crafter/`. No se ha ejecutado ninguna vida de IdA.

---

## 1. ¿Herencia o mundo nuevo? (Primera pregunta decisiva)

Comprobado en las cabeceras de todos los ficheros analizados:
- **Cierre de la fase 2 (`datos/evaluacion/fase2_cierre/datos/crafter/rama/crafter_rama_125..131.json.gz`, 5 559 episodios, y `ablacion/`, 5 527 episodios):** **`sin_herencia: True`** en los 14 ficheros.
- **Encargo 46 (`datos/evaluacion/fase3_paso2/resultados/ida_crafter_31..33.json.gz`, 210 episodios):** **`sin_herencia: True`** en los 3 ficheros.

**Conclusión:** **el 100 % de esos episodios se midieron SIN herencia** (cada episodio es un mundo nuevo tras `env.reset()`, donde el agente nace de día en `step = 0`, `daylight = 0,797`).
- En `fase2_cierre/rama`, solo **6 de 3 858** muertes por zombi (`0,16 %`) ocurren en los pasos `0–60`, y **14** (`0,36 %`) en los pasos `61–149`.
- **La herencia NO explica el 87,5 % de muertes por zombi en el primer ciclo** (`3 375 / 3 858` en `fase2_cierre/rama`; `3 324 / 3 806 = 87,3 %` en `ablacion`; `130 / 152 = 85,5 %` en `encargo46`). El diagnóstico del paso 2 se mantiene intacto: el cuello de botella real está en la **primera noche en mundo nuevo**.

---

## 2. Muertes por zombi en la primera noche (`pasos 150–270`, mundo nuevo)

| Lote | Total ep. | Muertes zombi | En ciclo 1 (`≤ 300`) | En noche 1 (`150–270`) | Mediana paso / `daylight` | Sin piedra ni pico | Con pico sin piedra | Con piedra sin colocar | Con `place_stone` | Con `wake_up` |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Cierre F2 `rama` | 5 559 | 3 858 (69,4 %) | 3 375 (**87,5 %**) | **3 071** (79,6 %) | 213 / 0,052 | **36,7 %** | **19,6 %** | 4,5 % | 39,2 % | 0,2 % |
| Cierre F2 `ablacion` | 5 527 | 3 806 (68,9 %) | 3 324 (**87,3 %**) | **3 019** (79,3 %) | 213 / 0,052 | **36,7 %** | **19,1 %** | 4,1 % | 40,0 % | 0,2 % |
| Encargo 46 `main` | 210 | 152 (72,4 %) | 130 (**85,5 %**) | **115** (75,7 %) | 205 / 0,077 | **44,3 %** | **16,5 %** | 3,5 % | 35,7 % | 0,0 % |

**Qué pesa más (con los logros disponibles en los datos guardados):**
1. **Falta de preparación material antes del anochecer (56,3 % en cierre rama; 60,8 % en encargo 46):** el **36,7 %** muere sin pico ni piedra (aun habiendo talado madera el 88,1 % y puesto mesa el 74,5 %), y otro **19,6 %** fabricó pico de madera pero no llegó a picar piedra.
2. **Cierre tardío o incompleto (43,7 %):** el 4,5 % tenía piedra sin colocar y el 39,2 % llegó a colocar al menos una piedra (`place_stone`), pero solo el **0,2 %** completó el sueño (`wake_up`), muriendo alrededor de la medianoche (paso 213, `daylight = 0,052`).

---

## 3. Muertes por zombi de la mañana siguiente (`pasos 271–360`) y `SalirDelRecinto`

- **Volumen:** **415 muertes** en `fase2_cierre/rama` (**10,8 %** de todas las muertes por zombi; `410` en `ablacion`; `18` en `encargo46`).
- **Momento de la muerte:** mediana en el **paso 291** (`daylight = 0,711`; `285` / `0,646` en `encargo46`).
- **Indicadores de haber pasado la noche en recinto:** de las 415 muertes de la mañana siguiente, **282 (68,0 %)** tienen `place_stone` o `wake_up`, y **156 (37,6 %)** tienen `wake_up` (despertaron tras dormir la noche y murieron poco después de salir).
- **Por qué `SalirDelRecinto` sale demasiado pronto (`ida/mundos/crafter/s1/reaccionar/estrategias/salir_del_recinto.py:34-40`):**
  `SalirDelRecinto.elegible` abre el recinto en cuanto `deficit > max(cobijo, riesgo_exterior(ctx))`. Al amanecer (`pasos 270–295`), `cobijo = daylight * 100` cae rápido y si no hay un zombi justo en el campo visual (`riesgo_exterior = 0`) o el hambre/sed supera ese riesgo, el organismo abre y sale **antes de que los zombis diurnos hayan desaparecido**.

---

## 4. Cuándo desaparecen los zombis con la luz (código de `crafter/env.py`)

Comprobado directamente en `crafter/env.py` (`Env._update_time`, `Env._balance_chunk`, `Env._balance_object`):
- **Ciclo de luz:** `progress = (self._step / 300) % 1 + 0.3`; `daylight = 1 - abs(cos(pi * progress)) ** 3`.
  - `step = 0`: `daylight = 0,797`; `step = 60`: `1,0`; `step = 150`: `0,203`; `step = 210`: `0,0`; `step = 270`: `0,500`; `step = 300`: `0,797`; `step = 305`: `> 0,833`.
- **Regla de desaparición de zombis (`_balance_chunk`):**
  ```python
  self._balance_object(
      chunk, objs, objects.Zombie, 'grass', 6, 0, 0.3, 0.4,
      lambda pos: objects.Zombie(self._world, pos, self._player),
      lambda num, space: (0 if space < 50 else 3.5 - 3 * light, 3.5 - 3 * light))
  ```
  - **`despan_dist = 0`:** los zombis **NO** necesitan estar lejos del jugador para desaparecer; si `len(creatures) > int(target_max)` y `random.uniform() < 0.4`, desaparecen incluso adyacentes al jugador.
  - **Umbral crítico de luz:** `int(target_max) = int(3.5 - 3 * light)`:
    - `light ≤ 0,167`: hasta **3** zombis por chunk.
    - `0,167 < light ≤ 0,500`: hasta **2** zombis por chunk.
    - **`0,500 < light ≤ 0,833` (toda la primera mañana, `pasos ~270–305`):** **`int(target_max) == 1`** → **1 zombi por chunk sobrevive** y **no desaparece** hasta que `light > 5/6 ≈ 0,833`!
    - Solo cuando `light > 0,833` (`step ≥ 305`), `int(target_max)` cae a `0` y los zombis restantes se eliminan con probabilidad `0,4` por paso.

Esto explica directamente por qué la mediana de muertes matutinas cae exactamente en el paso **291** (`daylight = 0,711`): el organismo sale del recinto entre `daylight = 0,50` y `0,80` creyendo que ya es de día, cuando todavía hay 1 zombi activo por chunk.

---

## 5. Qué NO registran los datos guardados (qué faltaría registrar en una sonda)

Los ficheros JSON guardados solo registran resumen por episodio (pasos, causa de muerte, logros alcanzados, diagnósticos de memoria). **No registran** (y habría que añadir en una sonda de solo lectura para cuantificar con exactitud):
1. En cada muerte de la primera noche: si había un **plan de `Recinto` en marcha**, cuántos bloques de piedra tenía en el **inventario al atardecer (`step = 150`)**, si existía un **sitio válido de recinto a ≤ 15 pasos**, y si llegó a estar `dentro = True`.
2. En cada salida de recinto: el **paso exacto** de transición `dentro: True → False`, el valor de **`daylight` al salir**, cuántos pasos transcurren desde la salida hasta la muerte, y si **`SalirDelRecinto` abrió con zombis a la vista (`riesgo_exterior > 0`)**.
