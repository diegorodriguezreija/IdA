# Encargo 86 · Informe: los fallos del núcleo v2 que encontró una auditoría externa

**Ningún mundo empeora por encima de los umbrales del encargo:** pradera 0 pasos (vidas idénticas), `minimo` −2,0 %, Crafter +1,3 %.

**Fecha:** 27/12/2026
**Construye y mide:** Claude Code (Opus 5.5), con permiso de Diego para construir y medir en esta rama. **No se adopta ni se fusiona hasta que A2 revise el código.** Comparte modelo con A1, A2 y Opus.
**Rama:** `nucleo/arreglos-86`, desde `origin/nucleo/sueno-ineludible` (`5b5897d6`).
**Predicciones:** `docs/encargos/86_PREDICCIONES.md` (`63c8a0c4`) y `docs/encargos/86_PUERTAS_PREDICCIONES.md` (`57a2bdf2`), subidas antes de medir.

## 1. Qué se arregla (un commit por arreglo, solo con `nucleo="v2"`)

| # | Commit | Fallo | Arreglo | Test nuevo (falla con el código anterior) |
| --- | --- | --- | --- | --- |
| 1 | `e671949d` | Donde el mundo no informa del sueño (`obs.dormido` None), si `Organismo._dormir` despertaba a la mente, S1, S2 y S3 no latían y el Tribunal sorteaba entre actos con valor 0 | Si despierta en `_dormir`, los sistemas valoran en ese mismo latido (`ida/core/latido.py`, paso 5) | `test_al_despertar_a_ciegas_los_sistemas_valoran_en_el_mismo_latido` |
| 2 | `a41b6505` | `ValorPresente.aprender` no atribuía el contacto con el cuerpo dormido y pisaba el registro de antes de dormirse | Dormida conserva lo que estaba en contacto antes (solo anota la vitalidad) y le atribuye el daño recibido al dormirse o dormida; sin daño, nada (`ida/s1/reaccionar/valor_presente.py`) | `test_el_daño_al_dormirse_o_dormida_se_atribuye_a_lo_que_estaba_en_contacto_antes` |
| 3 | `68833eaa` | El `Repertorio` de la cuadrícula creaba `llevo:` con todo el inventario, también con las constantes del cuerpo (en Crafter, salud, comida, bebida y energía) | El Motor anota las claves que el mundo mide como objetos (`Efecto.medidas["objetos"]`, la medida que ya usaba para juzgar COGER) y `llevo:` sale solo de ellas. Sin nombrar ningún mundo (`ida/cuerpos/cuadricula/motor.py`, `.../core/sentir/repertorio.py`) | `test_llevo_sale_solo_de_lo_que_el_mundo_mide_como_objetos` |
| 4 | `8232759a` | `_cerrar_sueño` cambiaba los pesos antes de que se juzgara si el acto elegido al despertar era el de mayor Q (trazas cortadas, W) | Se juzga antes de cerrar el sueño, con los pesos de cuando se eligió; también al volver a dormirse en ese latido y en `aprender_ultimo` (`ida/core/memoria/valor_actos.py`) | `test_al_cerrar_el_sueño_se_juzga_el_acto_de_despertar_con_los_pesos_de_cuando_se_eligió` |

Además:

- `59d197b8`: D23 en `docs/DISENO_COMPONENTES.md`, con los cuatro fallos, sus arreglos y que los encontró una auditoría externa.
- `c8babd34`: el test del arreglo 4 sin cierres dentro del bucle (ruff B023).
- `ab64c268`: el arreglo 1 movió dos líneas en `latido.py`; se actualizan las citas de líneas de `docs/DISENO_OBSERVABILIDAD.md`, `ida/telemetria/web/lab/biologia.js` y el mapa de citas de `tests/test_t5b.py`, que las comprueba. Las citas de `latido.py` en `docs/DISENO_COMPONENTES.md` (líneas 25-26) ya no coincidían antes del 86 y no se tocan.

**Avisos para A2:**

- **Test del 82 cambiado (arreglo 1).** `test_despierta_y_actua_en_el_mismo_latido_aprende_el_sueno_y_el_acto_una_sola_vez` dependía del fallo: con `dormir|sesgo = 2.0`, solo el sorteo sin valores hacía que al despertar saliera otro acto (la auditoría ya lo señalaba). Se cambia su montaje, no sus aserciones: tras el latido 1, otro acto vale 3,0, más que dormir.
- **Arreglo 3, primer latido.** El mundo mide sus objetos con el primer Efecto. Antes, en el primer latido de cada vida, no se puede saber qué claves son objetos y cuenta todo, como antes. Si un mundo no mide `objetos`, cuenta todo siempre. `RepertorioGeneral` (`minimo`, Snake) no cambia: no tiene Motor que mida objetos.
- **Arreglo 2, alcance.** El encargo pide atribuir el daño a lo que estaba en contacto antes de dormirse. El caso F2.2 de la auditoría, un lobo que se acerca mientras ella duerme (dormida, la pradera no entrega entidades), queda igual: antes no había nada en contacto y no se aprende nada. Ver la sección 3.

## 2. Pruebas, antes de medir

- **Identidad acto a acto y en el legado** (`tests/test_repertorio_general.py::test_cuadricula_sin_cambios`), después de cada arreglo: KeyCorridorS3R2, UnlockPickup y pradera (esta, con «ineludible» apagado, como en su referencia), en Windows; Room-Monster en el WSL (`~/ida-venv`, `PYTHONPATH` al worktree), porque en Windows no se puede crear. Las cuatro, idénticas. **La huella de la pradera no cambió con el arreglo 2 y no se ha actualizado.**
- **pytest completo** (`ab64c268`): 2737 bien, 22 saltados, 1 xfail, 0 fallos (8 min 42 s). La primera pasada (`c8babd34`) dio 1 fallo, `test_t5b.py::test_las_citas_de_la_tabla_de_analogos_...`, por las citas movidas; se arregló en `ab64c268`.
- **Trinquete y pureza en el WSL**, con MiniHack: 275 bien.
- `ruff check ida tests`, `mypy ida` (222 ficheros) y `herramientas/equivalencia.py` (`EQUIVALENCIA: OK`): en verde.

## 3. Medida

**Protocolo:** semilla 7060, mismos sorteos, condición `v2`, sin manual, plazo lógico 40. Cada estado del código en su worktree sin rama: base `5b5897d6`, con 1 `e671949d`, con 1 y 2 `a41b6505` y todo `c8babd34`. `minimo` y Crafter con `herramientas/mapa/medir.py` (versión de `medicion/sueno-ineludible`, que guarda la huella del mapa), tope de 1000 latidos; pradera con `datos/evaluacion/arreglos_86/medir_86_pradera.py`, tope de 3000 pasos. Hasta 3 procesos (pradera 2 + Crafter 1). **Latidos cortados: 0** en todas las vidas. **Mismos mapas** en todas las condiciones de cada mundo (huella vida a vida). Análisis: `datos/evaluacion/arreglos_86/analizar_86.py`; diferencias emparejadas por linaje, IC 95 % t.

### `minimo` (40 × 40, vidas 21-40)

| Estado | Latidos [IC 95 %] | Vida 1 | Muertes con el cuerpo dormido (de 800) |
| --- | ---: | ---: | ---: |
| base | 73,08 [68,09; 78,07] | 51,05 | 148 |
| con 1 | 71,48 [66,81; 76,15] | 56,20 | 123 |
| con 1 y 2 | 75,04 [69,84; 80,24] | 64,15 | 141 |
| todo | 71,65 [67,10; 76,20] | 64,38 | 150 |

| Comparación | Diferencia [IC 95 %] |
| --- | --- |
| con 1 − base | −1,60 [−8,50; +5,30] |
| con 1 y 2 − con 1 | +3,56 [−3,19; +10,32] |
| todo − con 1 y 2 | −3,39 [−10,16; +3,38] |
| **todo − base** | **−1,43 [−8,22; +5,37]** (−2,0 %) |

Causa de muerte: el lobo, en 798-800 de 800 vidas en todos los estados. **No se reproduce la mejora del arreglo de prueba de A1** (+12,4 [3,1; 21,1] con la semilla 7049). Los arreglos sí actúan: con el diagnóstico `datos/evaluacion/arreglos_86/diagnostico/diag86.py` (6 linajes × 20 vidas, semilla 7060), en la base la mente despierta en `_dormir` en 1504 de 6574 latidos (23 %), y hay 337 latidos dormida con daño y algo en contacto antes. Actuar no se traduce en vivir más.

### Pradera (40 × 50, vidas 31-50)

| Estado | Pasos [IC 95 %] | Vida 1 | Muertes por lobo con el cuerpo dormido | Causas (sed / lobo / vivas al tope / hambre) |
| --- | ---: | ---: | ---: | --- |
| base | 1090,78 [987,81; 1193,75] | 1139,83 | 74 | 278 / 272 / 196 / 54 |
| todo | 1090,78 [987,81; 1193,75] | 1139,83 | 74 | 278 / 272 / 196 / 54 |

**Idénticas vida a vida** (los ficheros salen de `5b5897d6` y `c8babd34`; solo difieren en el commit). Por qué:

- El arreglo 1 solo actúa donde el mundo no informa del sueño, y la pradera lo informa. No se midió aparte si el arreglo 4 llega a actuar en la pradera; si lo hace, no cambia ningún acto.
- El arreglo 3 no actúa: el inventario de la pradera está vacío.
- El arreglo 2 encuentra daño con el cuerpo dormido en 22 latidos, pero en ninguno había algo en contacto antes de dormirse (`cerca` vacío). Con la regla del encargo, no se atribuye nada.

El caso F2.2 de la auditoría (el lobo que se acerca mientras duerme y no se aprende a temer) sigue abierto.

### Crafter (16 × 40, vidas 21-40)

| Estado | Latidos [IC 95 %] | Vida 1 | Logros por vida | Muertes con el cuerpo dormido (de 320) |
| --- | ---: | ---: | ---: | ---: |
| base | 186,78 [182,20; 191,37] | 184,00 | 1,697 | 8 |
| todo | 189,12 [182,78; 195,47] | 154,31 | 1,997 | 12 |

- Todo − base: latidos **+2,34 [−3,66; +8,34]** (+1,3 %); logros por vida **+0,300 [+0,149; +0,451]**.
- En Crafter actúan los arreglos 2, 3 y 4 (el mundo informa del sueño, así que el 1 no). No se midió cuál da la subida de logros: el encargo solo pide base y todo en Crafter.
- Causas: zombi 285 → 290, flecha 27 → 21.

### Predicciones

| # | Predicción | Resultado | |
| --- | --- | --- | --- |
| P1 | `minimo` base, 65-85 | 73,08 | Acierta |
| P2 | `minimo` con 1 − base, +5 a +20, IC > 0 | −1,60 [−8,50; +5,30] | **Falla** |
| P3 | con 1 y 2 − con 1, −5 a +10, IC incluye 0 | +3,56 [−3,19; +10,32] | Acierta |
| P4 | todo − con 1 y 2, −3 a +3 | −3,39 | **Falla** (por poco) |
| P5 | `minimo` todo − base, +5 a +25 | −1,43 | **Falla** |
| P6 | Pradera base, 900-1200 | 1090,78 | Acierta |
| P7 | Pradera todo − base, −100 a +150, IC incluye 0 | 0 (idénticas) | Acierta |
| P8 | Pradera: bajan las muertes por lobo con el cuerpo dormido | 74 y 74 | **Falla** |
| P9 | Crafter base, 170-200 | 186,78 | Acierta |
| P10 | Crafter latidos, cambio < 5 %, IC incluye 0 | +1,3 % [−3,66; +8,34] | Acierta |
| P11 | Crafter logros, −0,3 a +0,3 | +0,300 exacto [+0,149; +0,451] | Acierta en el límite; el IC queda entero por encima de 0, lo que la predicción no esperaba |
| P12 | Ninguna alerta de la regla | Ninguna | Acierta |
| P13 | 0 latidos cortados | 0 | Acierta |

Fallan 4 de 13.

## 4. Si sobra noche: el quinto hallazgo (las puertas) en KeyCorridorS3R2

**Diagnóstico, sin cambiar código.** Guion `datos/evaluacion/arreglos_86/medir_puertas_86.py`, por el camino del arnés (`crear_mundo` con `contrato=2` y sin manual, `preparar_perfil`, la vida de `_ejecutar_vida_real`), con el código de `c8babd34` (en KeyCorridorS3R2 es idéntico acto a acto al de `nucleo/sueno-ineludible`). 20 linajes × 40 vidas, semilla 7061, plazo lógico 40, 0 latidos cortados. Un **cierre** es una puerta abierta antes del latido y cerrada después. Análisis: `analizar_puertas_86.py`.

| | Todas las vidas (800) | Vidas 21-40 (400) |
| --- | ---: | ---: |
| Éxito | 49,5 % | 64,8 % |
| Cierres por vida [IC 95 %] | 1,88 [1,80; 1,96] | 1,73 [1,61; 1,85] |
| Cierres en un latido con `usar:puerta` | 100 % (1505 de 1505) | 100 % |
| Vidas que cierran alguna puerta | 88,0 % | 83,2 % |
| Cierres por vida, éxito | 1,25 [1,15; 1,34] | 1,17 [1,06; 1,29] |
| Cierres por vida, fracaso | 2,51 [2,40; 2,61] | 2,75 [2,59; 2,92] |
| Fracaso − éxito (sobre las vidas) | **+1,26 [+1,12; +1,40]** | **+1,58 [+1,38; +1,78]** |
| Fracaso − éxito, dentro de cada linaje (20 linajes) | +1,26 [+1,11; +1,41] | +1,58 [+1,34; +1,82] |
| Cierres por 100 pasos, éxito / fracaso | 0,81 / 0,93 | 0,81 / 1,02 |

- Vuelve a cerrar una puerta que había abierto casi 2 veces por vida, siempre con `usar:puerta`. Confirma el hallazgo (la auditoría contó 2,2 por vida con la semilla 7050).
- **Pasa más en las vidas que fracasan:** 1,3-1,6 cierres más por vida. Todas fracasan por tiempo (270 pasos), y duran más que las que tienen éxito (154 pasos de media). Por paso, la diferencia es menor (0,93 frente a 0,81 por 100 pasos en todas las vidas; 1,02 frente a 0,81 en las 21-40). Este diagnóstico no separa si cerrar puertas hace fracasar o si las vidas que ya van mal tienen más tiempo y más ocasiones de cerrarlas.
- Predicciones: D1 (1-4 por vida), D2 (≥ 90 % con `usar:puerta`), D3 (más en los fracasos, IC > 0) y D4 (al menos la mitad de las vidas) aciertan. **D5 falla:** éxito en las vidas 21-40 del 64,8 %, frente al 75-98 % predicho.

## 5. Auditoría de sobriedad (D18) y generalidad (D20)

- **D18, antes → después:** Componentes montados, sin cambios; estrategias, sin cambios; piezas propias de los mundos, sin cambios; parámetros nuevos, 0; ablaciones nuevas, 0. Un atributo nuevo en el Motor de la cuadrícula (`objetos`, lo que el mundo mide; no es un parámetro).
- **D20:** toca la base en `ida/core/latido.py`, `ida/core/memoria/valor_actos.py`, `ida/s1/reaccionar/valor_presente.py` y el cuerpo de cuadrícula (`ida/cuerpos/cuadricula/motor.py`, `.../core/sentir/repertorio.py`). No nombra ningún mundo; el arreglo 3 usa la medida general `Efecto.medidas["objetos"]`, que ya dan Crafter, MiniGrid, MiniHack y la pradera. Con `nucleo="actual"`, `equivalencia.py` en verde. Rasgo del arquetipo que lo modula: ninguno.

## 6. Límites

- Una sola semilla de medida (7060) y una para las puertas (7061). Sin validación con otras semillas.
- En Crafter no se separa qué arreglo sube los logros.
- El diagnóstico de los arreglos 1 y 2 (sección 3) usa pocas vidas (6 × 20 en `minimo`, 3 × 10 en la pradera) y solo cuenta si actúan.
