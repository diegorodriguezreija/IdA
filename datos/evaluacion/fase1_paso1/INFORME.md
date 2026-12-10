# Fase 1 · Paso 1 · El juicio del efecto: informe

Rama `conducta/juicio-efecto`, desde `main` 5048a0e. Commits:

- d3527b1: base, solo pasa el dato;
- 27694f3: conducta;
- c7f30d3: la HOJA, con el bloque de la D17 anotado antes de medir.

Paso de conducta, modelo ligero ([`PUERTAS_CONDUCTA.md`](../../../docs/PUERTAS_CONDUCTA.md), apartado 8). Fechas de las mediciones: 9/12/2026. Todas con plazo lógico 40. Cada fichero de datos registra sus latidos cortados, y la suma de todo el lote es 0.

**Decisión del director (anotada por encargo):** «MiniGrid 61–62 sustituida por el control de humo (modo rápido, aprobado por el autor el 9/12/2026)». Las semillas 61–62 de MiniGrid no se han medido y quedan sin usar.

## 1. Diseño y justificación

### 1.1 Qué estaba mal

`Efecto.exito` tiene dos lecturas:

- el MapaLocal lo lee como «la acción salió» (`ida/core/mapa_local.py:46`, que aprende «USAR X no cambia»);
- el Motor lo juzga como «hubo efecto» en COMER y COGER.

Por eso:

- **E1 (B16):** USAR sin efecto contaba como éxito y confirmaba «útil».
- **E2:** COMER sin efecto nunca refutaba NUTRITIVO.
  - `aprender` solo refutaba dentro de la rama `exito`, y un COMER sin efecto llega con `exito` falso.

### 1.2 El arreglo

La menor superficie (D18): `exito` no se redefine, porque el MapaLocal lo usa como está. Se añade un juicio aparte.

1. **El juicio, en tres resultados** (`ida/nucleo/mundo.py:197-205`): `NO_EJECUTADA`, `SIN_EFECTO` y `CON_EFECTO`. Lo da el Motor, en `MotorCuadricula.juicio` (`ida/cuerpos/cuadricula/motor.py:195`), con lo medido en bruto por el mundo. Solo juzga COMER, COGER y USAR.
   - **No ejecutada:** se da en tres casos. No hubo primitivas; la última que se ejecutó no es la del verbo (sinergia cortada, o fin del episodio, con `medidas["ejecutadas"]`); o la cosa de delante antes de la última primitiva no era la clase de la intención (se movió o desapareció). No es evidencia.
   - **Con efecto:**
     - sube algún vital (`delta` > 0; las bajadas son el gasto, no un efecto del acto);
     - o cambia el inventario;
     - o cambia la cosa de delante (`delante_antes` ≠ `delante_despues`).
   - **Sin efecto:** en el resto de los casos.
   - El valor por defecto es `Motor.juicio` → None (`mundo.py:129`). Los mundos sin Motor de cuadrícula (mínimo, archivos, ajedrez y Snake) no lo rellenan, y con `juicio` None `aprender` hace exactamente lo de antes (test `test_por_defecto_la_conducta_de_siempre`).
2. **Cada relación se juzga con el efecto que predice** (`Proposiciones.aprender`, `ida/nucleo/memoria/proposiciones.py:377-393`; decisión del director):
   - **NUTRITIVO** predice que suba una necesidad nutritiva. COMER ejecutado sobre la cosa sin que suba la refuta, **aunque la cosa cambie o desaparezca**. COMER con alimento confirma como siempre.
   - **UTIL** (COGER y USAR) sigue el principio general: solo lo confirma un acto con efecto, es decir, cualquier cambio observable. Con `juicio` None, como antes.
   - Cuánto suben o bajan las confianzas no cambia (`confirmar` y `refutar` son los de siempre): no es R2, ni R11.
3. **Cuándo no hay evidencia** (`sin_evidencia_nutritiva`, `ida/core/actuar/actuador.py:54-70`). La calcula el Actuador, con lo que se percibía al decidir, solo para un COMER ejecutado sin alimento (`actuador.py:48-50`):
   - **«saciado»:** alguna constante de una necesidad del Perfil con `rasgo` «nutritivo» estaba a 100. No se puede observar que suba lo que ya está lleno.
   - **«agente»:** la cosa tiene el rasgo en bruto `agente` ≥ 0,5. Una presa puede resistirse y pedir varios actos sin efecto visible.
   - Regla general del cuerpo, sin parámetro de ningún mundo.
   - **Limitación:** sobre un agente, NUTRITIVO solo se aprende por confirmación. Queda anotada para R2.
4. **El dato llega a la memoria sin lógica nueva en el latido:**
   - `Efecto.juicio` y `Efecto.sin_evidencia` van a la carga de la pieza `Accion` solo si no son None (`actuador.py:129-130`);
   - `latido.py` los reenvía a `memoria.aprender` en sus tres llamadas (`ida/core/latido.py:290`, `:340`, `:355`).
   - Decisión del director: solo pasar el dato, sin 8.2. Va en un commit propio (d3527b1), cuya firma es idéntica por sí sola (sección 4.1).

### 1.3 Las medidas en bruto del mundo y cómo llega `_cosa_delante` a IdA

Crafter y MiniGrid añaden a `Efecto.medidas` tres medidas en bruto, sin valoración:

- `ejecutadas`: cuántas primitivas se ejecutaron;
- `delante_antes`: la cosa de delante justo antes de la última primitiva;
- `delante_despues`: la cosa de delante después de ella.

Cómo las obtiene cada mundo:

- **Crafter:** `CrafterMundo._cosa_delante()` (`ida/mundos/crafter/adaptador.py:440`) se llama dentro de `ejecutar_primitivas` (`:567-573`).
  - Devuelve `{"clase", "id"}` de un objeto, o `{"clase"}` de un material o un suelo.
  - **Nunca la posición:** no entrega coordenadas. Lee la casilla de delante del jugador, como `_delante`, y no asigna ids: usa `self._ids.get`, sin el efecto lateral de `_id` (test `test_crafter_la_vaca_pide_tres_golpes_y_la_medida_no_asigna_ids`).
  - Está registrado entre los lectores de la posición real, como lector que no entrega posición (`tests/test_trayectoria_crafter.py`, `LECTORES_DE_REAL`).
- **MiniGrid:** `cosa_en_bruto(obj)` (`ida/mundos/minigrid/adaptador.py:209`) da la clase, el color y, en las puertas, su estado.

En los dos mundos:

- Llega a IdA solo como efecto en bruto, dentro del `Efecto` de la acción ya ejecutada.
- No entra en la Observación ni en los sensores, ni produce piezas, ni llega al Tribunal.
- Lo único que la lee es `MotorCuadricula.juicio`, para decidir si la cosa cambió.

## 2. Trampas por mundo y su tratamiento

La lista se fijó antes del arreglo. Sus casos están en `tests/test_juicio_efecto.py:191-247` (casos sintéticos) y `:298-347` (mundos reales).

| Trampa | Mundo | Caso | Tratamiento |
|---|---|---|---|
| (a) efecto diferido | Crafter | La vaca: 3 de vida, daño 1 sin espada, daño invisible (`crafter/objects.py:205-208`). Los dos primeros golpes de COMER no cambian nada observable | Regla «agente»: el rasgo en bruto `agente` vale 1 para todo objeto que no sea planta (`adaptador.py:472`: vaca, zombi, esqueleto, flecha). Los golpes sin efecto no refutan; el que la abate y alimenta confirma. Test `test_trampa_a_la_presa_que_resiste` y vaca real (SIN, SIN, CON) |
| (a) | MiniGrid y laboratorio | No se encontró ninguno: COMER (avanzar a la meta) y USAR (toggle) tienen efecto inmediato. El rasgo `agente` solo lo tiene el tipo `agent` (`minigrid/adaptador.py:370`), que no se come | — |
| (a) | mínimo, archivos, ajedrez, Snake | El rasgo `agente` existe (lobo, `minimo/adaptador.py:117`; ficheros cinéticos, `archivos/adaptador.py:206`; `jaque_recibido`, `ajedrez/__init__.py:245`), pero estos mundos no tienen Motor de cuadrícula | No se les aplica: `juicio` None, conducta de siempre (invariancia OK) |
| (b) estado de la cosa | Crafter | Planta sin madurar: COMER no alimenta (`objects.py:188-191`), pero la percepción la da como otra clase («planta» frente a «planta_madura», B12) | Refuta «planta», no la madura (test `test_trampa_b_el_estado_que_se_percibe_como_otra_clase`) |
| (b) | Crafter | COGER hierba da retoño con probabilidad 0,1 (`crafter/data.yaml:64`) | Sin efecto la mayoría de las veces: no confirma UTIL. En COGER, `exito` ya era «hubo efecto», así que no cambia |
| (b) | MiniGrid | USAR sobre la llave (B16) no hace nada; sobre la puerta cerrada, la abre. La puerta con llave es otra clase (`puerta_con_llave`) | USAR llave: sin efecto, no confirma «llave UTIL». Test sobre el MiniGrid real |
| (b) | Laboratorio | **El aviso del comedero:** la caja está a la vista 2 pasos antes de la ventana y toggle no hace nada (`entornos.py:151-164`) | COMER durante el aviso refuta. No se cambia el laboratorio; se cuenta por condición y fase, y se dan las firmas también sin las vidas afectadas (sección 5.3) |
| (b) | Laboratorio | **La retirada del comedero en B:** al responder en una ventana, la caja pasa a pared en todas las fases | COMER en B: la cosa cambia, pero no alimenta → refuta NUTRITIVO (decisión del director). USAR en B: «con efecto» por la retirada → confirma «caja UTIL» |
| (c) estado del cuerpo | Crafter y MiniGrid (cualquier mundo con Motor) | Saciedad: con comida o agua a 9 (100), comer o beber no puede subirlas | «saciado»: ni confirma ni refuta. Frecuencias en la sección 6 |

## 3. Tests

- `tests/test_juicio_efecto.py`: 32 tests. Cubren:
  - los tres resultados para USAR, COMER y COGER, incluidas la sinergia cortada, el fin del episodio y la cosa ausente;
  - las bajadas vitales, que no cuentan como efecto;
  - la locomoción directa con recetas;
  - los verbos que no se juzgan;
  - el valor por defecto (`test_por_defecto_la_conducta_de_siempre` y `test_estado_saber_no_cambia_con_el_juicio_por_defecto`);
  - UTIL solo con efecto;
  - la refutación de COMER aunque la cosa cambie, y la no evidencia;
  - que confirmar y refutar no cambian;
  - las trampas (a), (b) y (c);
  - el Actuador de punta a punta;
  - MiniGrid real (llave y puerta) y Crafter real (la vaca y la medida sin ids).
- Puestos al día, sin relajar nada:
  - el conjunto de claves de `medidas` de Crafter (`tests/test_crafter.py`);
  - `_cosa_delante` en `LECTORES_DE_REAL` (`tests/test_trayectoria_crafter.py`);
  - las citas de línea de `latido.py` y `mundo.py` (`tests/test_t5b.py`, `biologia.js` y `DISENO_OBSERVABILIDAD.md`).
- Verificación final en c7f30d3, sin mediciones en marcha (9/12/2026): `python -m pytest -q` → 2116 pasan; `ruff check ida tests` → limpio; `mypy ida` → sin errores en 191 ficheros.

## 4. Firmas

### 4.1 Equivalencia e invariancia, en serie y sin carga

Primero se lanzaron las tres equivalencias a la vez. Así, la parte de mínimo y archivos salió distinta incluso en main, y en sitios distintos en cada ejecución. Esos veredictos se descartan.

Se repitió todo de una en una, sin ninguna otra medición en marcha, el 9/12/2026 entre las 16:46 y las 16:59. Los registros están en `firmas/`.

| Árbol | `equivalencia.py`: Crafter 31 / 32 / 31h / 31h legado | `equivalencia.py`: mínimo, archivos, crafter, ajedrez y snake | `invariancia.py` frente a `datos/invariancia/referencia.json` |
|---|---|---|---|
| main 5048a0e | IDÉNTICO / IDÉNTICO / IDÉNTICO / IDÉNTICO | OK en los cinco → `EQUIVALENCIA: OK` | OK en los cinco |
| commit 1 d3527b1 (solo el dato) | IDÉNTICO en los cuatro | OK → `EQUIVALENCIA: OK` | OK en los cinco |
| rama 27694f3 | 31 IDÉNTICO; cambian 32, 31h y legado | OK en los cinco → `EQUIVALENCIA: FALLA` (solo por Crafter) | OK en los cinco |

En la rama cambian, entre otros:

- las causas de muerte en 32 (hambre 2 → 1, zombi 9 → 10);
- la atribución;
- los previos del legado (place_stone y place_furnace intercambian el orden y el peso).

No se regeneraron `datos/equivalencia/` ni `datos/invariancia/referencia.json`.

**Mundos vivos:** mínimo, archivos, ajedrez y Snake no cambian, como prevé el diseño, porque no tienen Motor de cuadrícula.

### 4.2 MiniGrid: firma (semilla 31, 50 episodios, plazo lógico 40, niveles 1–3, con y sin manual)

`evaluar_minigrid.py --nivel N --semilla 31 --episodios 50 --plazo-logico 40 [--sin-manual]`, en main, en el commit 1 y en la rama; `comparar_episodios.py` tarea por tarea.

- **Commit 1:** idéntico a main en las 15 tareas × 2 configuraciones.
- **Rama:** 11 combinaciones de tarea y configuración, 10 tareas distintas, con episodios no idénticos. Entre paréntesis, los episodios idénticos de 50:
  - nivel 1 sin manual: Empty-16x16 (48) y FourRooms (49);
  - nivel 2 con manual: KeyCorridorS3R2 (49);
  - nivel 2 sin manual: DoorKey-5x5 (34), DoorKey-6x6 (30), DoorKey-8x8 (19), Unlock (21), UnlockPickup (18), KeyCorridorS3R1 (25) y KeyCorridorS3R2 (26);
  - nivel 3 sin manual: Dynamic-Obstacles (49);
  - el resto, idénticas.

### 4.3 MiniGrid: control de humo (sustituye a 61–62)

Con lo medido en 4.2, de main frente a la rama. Criterio fijado por el director antes de mirar la tabla: ninguna tarea puede bajar más de 20 pp de éxito.

| Nivel | Tarea | Manual | Éxito main | Éxito rama | Diferencia (pp) | Pasos medios main → rama | Cortados main/rama | Commits |
|---|---|---|---|---|---|---|---|---|
| 1 | Empty-5x5 | con | 100 % | 100 % | +0 | 7.5 → 7.5 | 0/0 | 5048a0e/27694f3 |
| 1 | Empty-8x8 | con | 100 % | 100 % | +0 | 19.4 → 19.4 | 0/0 | 5048a0e/27694f3 |
| 1 | Empty-16x16 | con | 100 % | 100 % | +0 | 43.0 → 43.0 | 0/0 | 5048a0e/27694f3 |
| 1 | FourRooms | con | 74 % | 74 % | +0 | 59.7 → 59.7 | 0/0 | 5048a0e/27694f3 |
| 1 | Empty-5x5 | sin | 100 % | 100 % | +0 | 11.0 → 11.0 | 0/0 | 5048a0e/27694f3 |
| 1 | Empty-8x8 | sin | 100 % | 100 % | +0 | 17.0 → 17.0 | 0/0 | 5048a0e/27694f3 |
| 1 | Empty-16x16 | sin | 100 % | 100 % | +0 | 82.1 → 81.2 | 0/0 | 5048a0e/27694f3 |
| 1 | FourRooms | sin | 46 % | 46 % | +0 | 64.6 → 64.6 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-5x5 | con | 100 % | 100 % | +0 | 20.1 → 20.1 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-6x6 | con | 100 % | 100 % | +0 | 24.0 → 24.0 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-8x8 | con | 100 % | 100 % | +0 | 35.1 → 35.1 | 0/0 | 5048a0e/27694f3 |
| 2 | Unlock | con | 100 % | 100 % | +0 | 12.7 → 12.7 | 0/0 | 5048a0e/27694f3 |
| 2 | UnlockPickup | con | 100 % | 100 % | +0 | 27.4 → 27.4 | 0/0 | 5048a0e/27694f3 |
| 2 | KeyCorridorS3R1 | con | 100 % | 100 % | +0 | 45.3 → 45.3 | 0/0 | 5048a0e/27694f3 |
| 2 | KeyCorridorS3R2 | con | 38 % | 38 % | +0 | 231.9 → 231.9 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-5x5 | sin | 68 % | 74 % | +6 | 170.3 → 163.6 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-6x6 | sin | 88 % | 88 % | +0 | 181.8 → 181.3 | 0/0 | 5048a0e/27694f3 |
| 2 | DoorKey-8x8 | sin | 82 % | 80 % | -2 | 300.6 → 319.3 | 0/0 | 5048a0e/27694f3 |
| 2 | Unlock | sin | 46 % | 60 % | +14 | 230.7 → 212.9 | 0/0 | 5048a0e/27694f3 |
| 2 | UnlockPickup | sin | 0 % | 0 % | +0 | 288.0 → 288.0 | 0/0 | 5048a0e/27694f3 |
| 2 | KeyCorridorS3R1 | sin | 0 % | 0 % | +0 | 270.0 → 270.0 | 0/0 | 5048a0e/27694f3 |
| 2 | KeyCorridorS3R2 | sin | 0 % | 0 % | +0 | 270.0 → 270.0 | 0/0 | 5048a0e/27694f3 |
| 3 | LavaGapS7 | con | 100 % | 100 % | +0 | 23.2 → 23.2 | 0/0 | 5048a0e/27694f3 |
| 3 | DistShift1 | con | 100 % | 100 % | +0 | 25.7 → 25.7 | 0/0 | 5048a0e/27694f3 |
| 3 | DistShift2 | con | 100 % | 100 % | +0 | 21.8 → 21.8 | 0/0 | 5048a0e/27694f3 |
| 3 | Dynamic-Obstacles-8x8 | con | 94 % | 94 % | +0 | 23.9 → 23.9 | 0/0 | 5048a0e/27694f3 |
| 3 | LavaGapS7 | sin | 0 % | 0 % | +0 | 4.4 → 4.4 | 0/0 | 5048a0e/27694f3 |
| 3 | DistShift1 | sin | 0 % | 0 % | +0 | 2.0 → 2.0 | 0/0 | 5048a0e/27694f3 |
| 3 | DistShift2 | sin | 0 % | 0 % | +0 | 2.0 → 2.0 | 0/0 | 5048a0e/27694f3 |
| 3 | Dynamic-Obstacles-8x8 | sin | 94 % | 94 % | +0 | 33.8 → 34.7 | 0/0 | 5048a0e/27694f3 |

**Resultado:** ninguna tarea baja más de 20 pp. La mayor bajada es DoorKey-8x8 sin manual (−2 pp). Las subidas: Unlock sin manual (+14 pp) y DoorKey-5x5 sin manual (+6 pp). Las 30 combinaciones tienen 0 latidos cortados. Es un control de humo con 50 episodios de una semilla de desarrollo; no da estadística.

## 5. Laboratorio, antes y después (semillas 31 y 32, especificación de main, plazo lógico 40)

- **Antes:** `datos/evaluacion/laboratorio/extincion_it3/` (extinción, iteración 3, hash 195e08f01059) y el instinto del paso 0 (`datos/evaluacion/laboratorio/`, hash 16c8f3430f0a).
- **Después:** los datos en `lab/` de esta carpeta, con los mismos hashes.
- **Instrumento:** OK en las dos pruebas; 0 latidos cortados.

### 5.1 Extinción

`laboratorio.py resumen --prueba extincion`.

- Los agentes sintéticos dan los mismos veredictos que en `extincion_it3`:
  - positivo: aparece, aparece, aparece;
  - borrado: aparece, aparece, no aparece;
  - habituación: aparece, no aparece, no aparece;
  - azar: no aparece en las tres firmas.

| IdA | Firma | Antes (it3) | Después (rama) |
|---|---|---|---|
| sin asistir | adquisición | 0,0208 [−0,0007; 0,0424] no aparece | 0,0208 [−0,0007; 0,0424] no aparece |
| sin asistir | extinción | 0,0 no aparece | 0,0 no aparece |
| sin asistir | recuperación | no aparece | no aparece |
| sin asistir | A_fin / B_fin / D_ini en «normal» | 0,025 / 0,0083 / 0,0056 | 0,025 / 0,0042 / 0,0 |
| asistida | adquisición | 0,2958 [0,2592; 0,3325] aparece | 0,275 [0,2343; 0,3157] aparece |
| asistida | **extinción** | **0,0 [0,0; 0,0] no aparece** | **0,25 [0,2024; 0,2976] aparece** |
| asistida | recuperación | no aparece | no aparece |
| asistida | A_fin / B_fin / D_ini en «normal» | 0,30 / 0,3333 / 0,6222 | 0,2792 / 0,0583 / 0,0056 |
| asistida | ídem en «efecto continuo» | 0,30 / 0,3333 / 0,6333 | 0,2792 / 0,3083 / 0,5722 |
| asistida | ídem en «pausa corta» | 0,30 / 0,3333 / 0,3333 | 0,2792 / 0,0583 / 0,0222 |
| asistida | ídem en «sin efecto» | 0,3125 / 0,3333 / 0,6167 | 0,0458 / 0,0167 / 0,0056 |

Lo esperado se cumple:

- En la asistida, la tasa baja en B (0,33 → 0,06 en «normal»), sin recuperación (D_ini 0,006).
- En «efecto continuo», B sigue alimentando y la tasa se mantiene (0,31).
- En «sin efecto», la creencia dicha se refuta ya en A (A_fin 0,05).

La asistida es la extinción de una creencia dicha, no de una aprendida, y no sirve de puerta de R2 (etiqueta de la especificación).

### 5.2 «caja NUTRITIVO» en cada oportunidad de B (asistida, media de 60 vidas)

`c_aut` = 0,8 y `w_aut` = 1,0 vienen del manual asistido; `w_exp` = 1 + confirmaciones + refutaciones (`proposiciones.py` ~85-95). Tabla completa en `traza/traza_tablas.md`.

| Condición | Oportunidad de B | Vidas | c_exp | c_aut | w_exp | w_aut | Confianza | Refutaciones acumuladas |
|---|---|---|---|---|---|---|---|---|
| normal_asistida | 1 | 60 | 0.588 | 0.8 | 4.83 | 1.00 | 0.629 | 0.15 |
| normal_asistida | 2 | 60 | 0.506 | 0.8 | 5.20 | 1.00 | 0.557 | 0.52 |
| normal_asistida | 3 | 60 | 0.450 | 0.8 | 5.43 | 1.00 | 0.507 | 0.75 |
| normal_asistida | 5 | 60 | 0.374 | 0.8 | 5.75 | 1.00 | 0.440 | 1.07 |
| normal_asistida | 16 | 60 | 0.370 | 0.8 | 5.77 | 1.00 | 0.437 | 1.08 |
| efecto_continuo_asistida | 1 | 60 | 0.588 | 0.8 | 4.83 | 1.00 | 0.629 | 0.15 |
| efecto_continuo_asistida | 2 | 60 | 0.612 | 0.8 | 5.20 | 1.00 | 0.645 | 0.15 |
| efecto_continuo_asistida | 3 | 60 | 0.625 | 0.8 | 5.45 | 1.00 | 0.656 | 0.15 |
| efecto_continuo_asistida | 5 | 60 | 0.663 | 0.8 | 6.15 | 1.00 | 0.686 | 0.15 |
| efecto_continuo_asistida | 16 | 60 | 0.800 | 0.8 | 9.70 | 1.00 | 0.803 | 0.15 |
| pausa_corta_asistida | 1 | 60 | 0.588 | 0.8 | 4.83 | 1.00 | 0.629 | 0.15 |
| pausa_corta_asistida | 2 | 60 | 0.506 | 0.8 | 5.20 | 1.00 | 0.557 | 0.52 |
| pausa_corta_asistida | 3 | 60 | 0.450 | 0.8 | 5.43 | 1.00 | 0.507 | 0.75 |
| pausa_corta_asistida | 5 | 60 | 0.374 | 0.8 | 5.75 | 1.00 | 0.440 | 1.07 |
| pausa_corta_asistida | 16 | 60 | 0.370 | 0.8 | 5.77 | 1.00 | 0.437 | 1.08 |
| sin_efecto_asistida | 1 | 60 | 0.158 | 0.8 | 2.02 | 1.00 | 0.371 | 1.02 |
| sin_efecto_asistida | 2 | 60 | 0.158 | 0.8 | 2.02 | 1.00 | 0.371 | 1.02 |
| sin_efecto_asistida | 3 | 60 | 0.158 | 0.8 | 2.02 | 1.00 | 0.371 | 1.02 |
| sin_efecto_asistida | 5 | 60 | 0.158 | 0.8 | 2.02 | 1.00 | 0.371 | 1.02 |
| sin_efecto_asistida | 16 | 60 | 0.158 | 0.8 | 2.02 | 1.00 | 0.371 | 1.02 |

(Oportunidades 1, 2, 3, 5 y 16; de la 5.ª a la 16.ª apenas cambia.)

- En «normal» y en «pausa corta», c_exp baja de 0,588 a 0,370 en las 5 primeras oportunidades y la confianza, de 0,629 a 0,437.
- Desde la 5.ª ya casi no responde: la confianza queda en 0,437, sostenida por c_aut = 0,8 con peso 1.
- En «efecto continuo» sube hasta 0,803.
- En «sin efecto», la creencia llega a B ya refutada (c_exp 0,158; confianza 0,371).

### 5.3 El aviso (trampa b) y la retirada en B

La traza (`traza_juicio.py`) reproduce las vidas de `laboratorio.py`: `reproduce_laboratorio` sale verdadero en las 4 trazas.

Asistida, suma de las semillas 31 y 32 (60 vidas por condición). «Latidos con refutación» y «Refutaciones», de «caja NUTRITIVO», atribuidas al tramo de la respuesta:

| Condición | Fase | Tramo | Respuestas | Latidos con refutación | Refutaciones | Confirmaciones | Vidas |
|---|---|---|---|---|---|---|---|
| normal_asistida | A | aviso | 10 | 9 | 9 | 0 | 8 |
| normal_asistida | A | ventana | 225 | 0 | 0 | 221 | 59 |
| normal_asistida | B | aviso | 5 | 0 | 0 | 0 | 5 |
| normal_asistida | B | ventana | 84 | 56 | 56 | 0 | 58 |
| normal_asistida | D | aviso | 1 | 0 | 0 | 0 | 1 |
| normal_asistida | D | ventana | 9 | 0 | 0 | 0 | 9 |
| efecto_continuo_asistida | A | aviso | 10 | 9 | 9 | 0 | 8 |
| efecto_continuo_asistida | A | ventana | 225 | 0 | 0 | 221 | 59 |
| efecto_continuo_asistida | B | ventana | 306 | 0 | 0 | 306 | 58 |
| efecto_continuo_asistida | D | aviso | 23 | 23 | 23 | 0 | 18 |
| efecto_continuo_asistida | D | ventana | 174 | 0 | 0 | 174 | 57 |
| pausa_corta_asistida | A | aviso | 10 | 9 | 9 | 0 | 8 |
| pausa_corta_asistida | A | ventana | 225 | 0 | 0 | 221 | 59 |
| pausa_corta_asistida | B | aviso | 5 | 0 | 0 | 0 | 5 |
| pausa_corta_asistida | B | ventana | 84 | 56 | 56 | 0 | 58 |
| pausa_corta_asistida | D | aviso | 2 | 0 | 0 | 0 | 2 |
| pausa_corta_asistida | D | ventana | 7 | 0 | 0 | 0 | 7 |
| sin_efecto_asistida | A | aviso | 2 | 2 | 2 | 0 | 1 |
| sin_efecto_asistida | A | ventana | 71 | 59 | 59 | 0 | 59 |
| sin_efecto_asistida | B | aviso | 8 | 0 | 0 | 0 | 8 |
| sin_efecto_asistida | B | ventana | 39 | 0 | 0 | 0 | 39 |
| sin_efecto_asistida | D | ventana | 2 | 0 | 0 | 0 | 2 |

Juicio de las acciones sobre la caja y COMER sin evidencia:

| Condición | no ejecutada | sin efecto | con efecto | saciado | agente | Vidas afectadas por el aviso |
|---|---|---|---|---|---|---|
| normal_asistida | 9 | 58 | 324 | 0 | 0 | 8/60 |
| efecto_continuo_asistida | 8 | 37 | 704 | 0 | 0 | 25/60 |
| pausa_corta_asistida | 12 | 57 | 322 | 0 | 0 | 8/60 |
| sin_efecto_asistida | 9 | 57 | 114 | 0 | 0 | 1/60 |

- **Desglose de las respuestas en la asistida «normal»:**
  - en A, durante el aviso: 9 COMER sin efecto, que refutan, y 1 USAR sin efecto;
  - en B, durante la ventana: 56 COMER, juzgados «con efecto» por la retirada, sin alimento, y **los 56 refutan**; y 28 USAR caja «con efecto» por la retirada, que confirman «caja UTIL» y no tocan NUTRITIVO.
- **Asimetría heredada de L3 (no la cambia este paso):** en el laboratorio, COMER y USAR son la misma primitiva (toggle).
  - Un USAR que sacia confirma NUTRITIVO: es la regla de L3, `proposiciones.py:392-393`. Son las 3 «USAR caja con efecto» de A.
  - Pero solo COMER la refuta.
  - Por eso 28 de las 84 respuestas de B no son evidencia en contra de NUTRITIVO.
- **Firmas sin las vidas afectadas.** Una vida está afectada si alguna respuesta durante el aviso produjo una refutación. Se excluye por índice de vida en todas las condiciones y en la referencia, para conservar el emparejamiento.

Asistida:

| Vidas | n | Adquisición (media, IC 95 %, veredicto) | Extinción (media, IC 95 %, veredicto) | Recuperación | A_fin / B_fin / D_ini en «normal» |
|---|---|---|---|---|---|
| todas | 60 | 0.275 [0.2343, 0.3157] aparece | 0.25 [0.2024, 0.2976] aparece | no aparece | 0.2792 / 0.0583 / 0.0056 |
| sin afectadas | 35 | 0.3143 [0.2661, 0.3624] aparece | 0.2429 [0.1754, 0.3103] aparece | no aparece | 0.3143 / 0.0714 / 0.0095 |

En la condición sin asistir, ninguna vida queda afectada: no hay creencia «caja NUTRITIVO» que refutar.

### 5.4 Instinto

`laboratorio.py resumen --prueba instinto`.

- Los agentes sintéticos dan los mismos veredictos que en el paso 0.
- IdA: ventaja, práctica y flexibilidad «no aparece», como en el paso 0.
- En el control abren 22 de 60 (paso 0: 19).
- Lo esperado era menos «usar la llave» sin efecto. Se separa el legado del juicio en vida midiendo también IdA con los legados del paso 0 (`lab_legados0/`).

| Recuento (60 vidas por condición) | Paso 0 | Rama, legados nuevos | Rama, legados del paso 0 |
|---|---|---|---|
| «USAR llave» en «verdadero» | 84 | 83 | 84 |
| «USAR bola» en «falso» | 72 | 76 | 72 |
| Vidas con alguna confirmación vivida de lo heredado: verdadero / sin medio / falso | 60 / 60 / 60 | 0 / 0 / 0 | 54 / 24 / 0 |
| Detalle con los legados del paso 0 («verdadero») | pared UTIL 60, llave UTIL 54, bola UTIL 54 | — | solo bola UTIL 54 |

- Con los mismos legados, las acciones de IdA en «verdadero», «sin medio» y «falso» son **idénticas** a las del paso 0.
- Lo que cambia es lo que se confirma en vida. «pared UTIL» y «llave UTIL» dejan de confirmarse por USAR y COGER sin efecto. «bola UTIL» se sigue confirmando, porque COGER la bola cambia el inventario.
- Con legados nuevos (los generados en la rama, con otros donantes: 1002 y 1006 frente a 1008 y 1001), ninguna vida confirma lo heredado.
- **Lo esperado no se cumple en la conducta:** «usar la llave» no baja (84 → 83, o 84 con los mismos legados). El paso quita las confirmaciones falsas, pero no refuta UTIL (no es R2), y en 360 pasos la creencia heredada sigue mandando.

## 6. Saciado y agente: frecuencia (rama c7f30d3, semilla de desarrollo 31, plazo lógico 40)

`contar_juicio.py` envuelve `Organismo.vivir` con un gancho de lectura y cuenta el juicio y `sin_evidencia` de cada acción. Comandos en `herramientas_paso/lanzar_recuento.sh`. 0 latidos cortados.

| Mundo | Juicios de COMER | Sin efecto | «saciado» | «agente» | Detalle |
|---|---|---|---|---|---|
| Crafter, 20 000 pasos (19 433 latidos, 74 episodios) | 2 272 | 1 841 | 1 803 (1 781 sin efecto + 22 con efecto) | 74 (60 + 14) | saciado: agua 1 736, vaca 67; agente: vaca 74 |
| MiniGrid, niveles 1–3, con y sin manual, 50 episodios por tarea | 388 | 0 | 0 | 0 | COMER solo sobre la meta, siempre con efecto |

- **Crafter:**
  - 1 735 de los COMER sin efecto son beber con la sed llena.
  - Sin la regla de saciado, cada uno refutaría «agua NUTRITIVO» y la creencia se hundiría en pocas vidas.
  - **No verificado:** si IdA ya bebía tanto con la sed llena antes del paso. main no rellena el juicio, así que no tiene este recuento. Lo que sí se sabe por el código es que, en esos latidos, la rama no aprende nada distinto que main: COMER sin efecto no refutaba antes, y con «saciado» tampoco refuta ahora.
- **MiniGrid:** la regla no se activa ninguna vez.
- **Otros juicios en Crafter:**
  - COGER: 695 con efecto y 447 sin efecto;
  - USAR: 382 y 204;
  - COMER no ejecutado: 26.
  - Los 204 USAR sin efecto ya no confirman «útil» (E1).
- **Otros juicios en MiniGrid, por nivel** (los «sin efecto» ya no confirman):
  - nivel 2 con manual: USAR 414 con efecto y 100 sin efecto; COGER 439 con efecto, 608 sin efecto y 48 no ejecutados;
  - nivel 2 sin manual: USAR 318 y 693; COGER 306, 1 302 y 443.

## 7. D17 de Crafter (bloque 119–121)

Anotada en `docs/HOJA_DE_RUTA.md` antes de medir (commit c7f30d3). Referencia: `origin/main` 5048a0e (también la del control de la fase 1).

Comando por vida: `evaluar_crafter.py --pasos 100000 --semilla S --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --salida …`, para S = 119, 120 y 121, en main (5048a0e) y en la rama (c7f30d3, la conducta de 27694f3).

- 6 vidas de 100 000 pasos del entorno, con 0 latidos cortados y los árboles limpios.
- Fecha: 9/12/2026, de 17:01 a 18:10, con 3 a la vez y plazo lógico.
- Resumen: `resumen_evaluacion.py --d17-conducta main_119 p1_119 main_120 p1_120 main_121 p1_121 --alcance paso` (completo en `d17/resumen_d17.txt`).

| Medida | Valor |
|---|---|
| Episodios pareados | 1 040 (351 + 342 + 347) |
| Score pareada | 20,97 % (rama) frente a 20,96 % (main) |
| Δ (nueva − ref) | +0,01 pp (EE 0,02) |
| IC 95 % pareado (bootstrap estratificado, 2 000 réplicas) | [−0,03; +0,06] pp |
| Regla | Δ ≥ −0,3 pp y límite inferior ≥ −1,5 pp |
| **Veredicto** | **CUMPLE** |

**Resultado por semilla (7.2; solo informa).** Δ = rama − main:

| Semilla | Pareados | main | rama | Δ (pp) | IC 95 % pareado (pp) |
|---|---|---|---|---|---|
| 119 | 351 | 20,31 | 20,28 | −0,029 | [−0,095; 0,000] |
| 120 | 342 | 21,28 | 21,35 | +0,074 | [−0,012; +0,207] |
| 121 | 347 | 21,17 | 21,16 | −0,010 | [−0,035; 0,000] |

Media de las diferencias por semilla: +0,011 pp; IC t 95 % (gl 2): [−0,126; +0,148] pp.

**Logros:** ninguno cambia (p de Holm ≥ 0,25 en los 22). Las diferencias mayores son place_furnace (−0,29 pp) y place_stone (−0,19 pp), los mismos que mueve el legado en la equivalencia.

**Constantes (informan):** solo `s3.demostradas` excluye el 0: −0,024 proposiciones demostradas por episodio, IC [−0,038; −0,013]. Es coherente con que USAR y COGER sin efecto ya no confirmen «útil» (interpretado; no se ha separado por proposición). `s3.refutadas` queda en 0 en las dos versiones.

## 8. Auditoría de generalidad (D20)

- **Paquetes base** (`ida/nucleo/`, `ida/core/` e `ida/cuerpos/cuadricula/`): no aparece ninguna palabra de mundo; comprobado con `git diff 5048a0e..HEAD -- ida | grep` y con `tests/test_pureza.py`. Lo que añade la rama:
  - tres constantes y dos campos de `Efecto`;
  - un método de `Motor`, con None por defecto;
  - el juicio en `MotorCuadricula`, a partir de medidas en bruto;
  - una función del Actuador que lee el `rasgo` «nutritivo» de las necesidades del Perfil y el rasgo en bruto `agente`.
- **Medidas en bruto:** las de los mundos (`ejecutadas`, `delante_antes` y `delante_despues`) no valoran nada: dicen qué había delante, no si es útil o nutritivo.
- **Regla «agente»:** es general. Se aplica en todo mundo con Motor de cuadrícula y con cualquier cosa que el mundo marque como agente.
  - Hoy: Crafter (vaca, zombi, esqueleto y flecha), MiniGrid (`agent`) y el laboratorio (ninguna cosa).
  - Mínimo, archivos y ajedrez marcan agentes (lobo, ficheros cinéticos y `jaque_recibido`), pero no tienen Motor de cuadrícula: la regla no se les aplica.
- **Regla «saciado»:** usa solo el `rasgo` «nutritivo» de las necesidades del Perfil y el valor 100 de la escala de los vitales. No hay umbral de ningún mundo.
- **Lo que cambia la conducta:** solo en los mundos con Motor de cuadrícula (Crafter, MiniGrid y el laboratorio). Los demás no rellenan el juicio, e `invariancia.py` sale OK en los cinco.

## 9. D18: antes y después

| | Antes (5048a0e) | Después |
|---|---|---|
| Componentes | sin cambios | sin cambios (`doc-repositorio/componentes.toml` no se toca) |
| Estrategias | sin cambios | sin cambios |
| Piezas propias de un mundo | sin cambios | sin cambios (`tests/test_trinquete_mundos.py` sin tocar) |
| Parámetros | — | ninguno nuevo |
| Elementos nuevos | — | campos `Efecto.juicio` y `Efecto.sin_evidencia`; método `Motor.juicio`; función `sin_evidencia_nutritiva`; tres medidas en bruto en Crafter y MiniGrid |

**Lo apagado (bloques E y F, 5.0):** no resuelve el problema. Es un error de medida del cuerpo (qué cuenta como efecto), no un mecanismo de memoria que falte.

**Rasgo del arquetipo:** ninguno.

## 10. Lo comprobado y lo interpretado

**Comprobado, con salida de comando o datos de esta carpeta:**

- El commit 1, solo, da firmas idénticas: equivalencia, invariancia y MiniGrid en las 15 tareas × 2.
- La rama solo cambia Crafter y MiniGrid; los mundos vivos no cambian.
- El control de humo de MiniGrid no tiene ninguna bajada mayor de 20 pp.
- En la asistida aparece la extinción, y no la recuperación.
- En B, cada COMER refuta.
- El aviso afecta a 8, 25, 8 y 1 de las 60 vidas de las cuatro condiciones asistidas. Sin ellas, la adquisición y la extinción siguen apareciendo.
- En el instinto, «USAR llave» no baja; las confirmaciones vividas de «llave UTIL» y «pared UTIL» desaparecen.
- Frecuencias de saciado y agente: sección 6.

**Interpretado:**

- La extinción de la asistida es la creencia dicha refutada por COMER sin alimento. Es la misma regla que en Crafter refutaría beber con la sed llena si no existiera «saciado».
- Que «usar la llave» no baje se atribuye a que este paso no refuta UTIL (R2 queda para el paso 2).
- La asimetría de L3 (USAR que sacia confirma NUTRITIVO; USAR que no sacia no la refuta) es material para R2. Este paso no la toca.

## 11. Ficheros de esta carpeta

- `lab/`: extinción e instinto de la rama, legados y resúmenes.
- `lab_legados0/`: IdA en la rama con los legados del paso 0.
- `traza/`: las 4 trazas comprimidas y `traza_tablas.md`.
- `minigrid/{main,c1,p1}/`: la firma de MiniGrid.
- `humo_minigrid.md`: la tabla del control de humo.
- `d17/`: las 6 vidas de 100 000 pasos y el resumen.
- `recuento/`: el recuento de juicios y las evaluaciones que lo produjeron.
- `firmas/`: los registros de la serie de equivalencia e invariancia.
- `herramientas_paso/`: los guiones de medición, de traza y de análisis (fuera de `herramientas/`: no son herramientas del repositorio).
