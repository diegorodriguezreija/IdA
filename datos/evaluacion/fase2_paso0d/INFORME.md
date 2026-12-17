# Fase 2, paso 0d: las decisiones por encuentro, a una tasa por latido. Informe

- **Rama:** `conducta/tasa-por-latido`.
  - Implementación: `aa84e6d`. Herramientas de medida: `6a844ca` y el commit de este informe.
- **Diseño:** `DISENO.md` (iteración 2, aprobado el 16/12/2026 con cinco decisiones).
- **Fechas:** medido el 16/12 y el 17/12/2026.
- **Resultado:** todas las puertas se cumplen (P1, P2a, P2b, P2c, P3, P4 y P5). No se ha fusionado.

## 1. Qué cambia

`Alimentarse._sorteo` (`ida/s1/reaccionar/estrategias/alimentarse.py`). Con `Alimentarse.TASA_POR_LATIDO = True`, encendido por defecto:
- al empezar un encuentro, un sorteo, como en `main`;
- dentro de un encuentro continuo, un «no» caduca a los τ latidos y se vuelve a sortear con la x de ese latido;
- un «sí» se mantiene hasta consumar o hasta perder la cosa de vista;
  - si el Tribunal ejecuta otra estrategia, el compromiso se suelta y el «sí» se vuelve a sortear al cumplirse su plazo de τ latidos, no en el latido siguiente (decisión 2 del 16/12);
- un reencuentro tras un hueco sortea como en `main`, sin heredar el plazo;
- τ = `Perfil.latidos_por_episodio` = 6, un campo que ya existe.

Con el interruptor apagado, el sorteo es el de `main`. En los encuentros de τ latidos o menos, el resultado es idéntico a `main` (`DISENO.md`, 2.5).

**D18:**
- 0 Componentes, 0 estrategias, 0 piezas de mundo y 0 parámetros nuevos.
- 1 interruptor de clase (`TASA_POR_LATIDO`).
- 1 fichero de tests nuevo (`tests/test_tasa_por_latido.py`).

**Rasgo del arquetipo que lo modula:** ninguno.

**Auditoría de generalidad (D20):**
- `git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` solo toca `ida/s1/reaccionar/estrategias/alimentarse.py` (30 líneas añadidas, 5 quitadas).
- No hay conocimiento de ningún mundo. τ sale del `Perfil` de cada mundo.

## 2. Puertas

Las órdenes llevan plazo lógico 40 y se lanzaron con 3 procesos como máximo. **0 latidos cortados** en todo el lote y en P2c (`comprueba_lote.py` y `cuenta_p2c.py`). `main` se midió en la misma ejecución, en un worktree de `origin/main` (`d528a08`).

| Puerta | Qué | Rama | `main` (misma ejecución) | Veredicto |
|---|---|---|---|---|
| P1 | `equivalencia.py` con el interruptor apagado | `EQUIVALENCIA: OK` (31, 32, 31h y 31h legado idénticos; mínimo, archivos, Crafter, ajedrez y snake OK) | — | Se cumple |
| P2a | Vacío de la elección, laboratorio de MiniGrid, 60 vidas (31 y 32), condición «normal», fase A. Puerta: rama ≤ `main` + 5 pp | 34/175 = 19,4 % (31: 19/92; 32: 15/83) | 34/175 = 19,4 % | Se cumple |
| P2a | Cámara: por identidad | Elección de la cámara, 60 vidas, idéntica a `main` y a `rama2`; vacío 84/201 | 84/201 (la cifra del 0b) | Se cumple |
| P2b | Tests del mecanismo (los 7 del diseño y el modo `main`) | `test_tasa_por_latido.py` y `test_ley_del_efecto.py`: 33 pasan. Suite entera: 2318 pasan. `ruff` y `mypy ida` limpios | — | Se cumple |
| P2c | Previos de la cámara anulados «sin candidatos», alimentación 20, 60 vidas (31 y 32). Puerta: ≤ 5 % (≤ 24/480) | **0/480 = 0,0 %** | 74/480 = 15,4 % | Se cumple |
| P3 | Regresión de la fase 1: mismos veredictos y ≥ 50 % de cada magnitud, 60 vidas | Mismos veredictos en todo; magnitud mínima, 80 % | — | Se cumple |
| P4 | DoorKey-5x5 sin manual, semilla 31, 200 episodios: identidad | Idéntico episodio a episodio (102/200) | 102/200 | Se cumple. **65–66 quedan sin gastar** |
| P5 | Humo: MiniGrid semilla 31, 15 tareas con y sin manual, 50 episodios; Crafter, el control de humo estándar de PUERTAS_CONDUCTA 8.4 (semilla 31, 20 000 pasos; apartado 8) | MiniGrid idéntico a `main` en las 6 evaluaciones, así que ninguna es INFERIOR. Crafter: Score 20,27 frente a 19,86 de `main` (102 %); no desaparece ningún logro; 0 latidos cortados | 19,86 | Se cumple |

**Corrección de P5 (17/12/2026):** el encargo había rebajado por error el control de humo de Crafter a «unas pocas vidas» (1000 pasos). El error es del encargo y lo corrigió el director. El control de humo es el estándar de 8.4, en el apartado 8. La corrida de 1000 pasos (apartado 4) queda como información.

**Notas a la tabla** (añadidas a petición del director el 17/12/2026):

1. **P4.** «Se cumplió por identidad (200 episodios de desarrollo, semilla 31), no con la medición original (65–66, 1400 episodios por semilla). La sustitución la aprobó el director en la segunda parada, antes de medir (DISENO.md, P4, [APROBADO 16/12], commit f7ee760): con resultados idénticos episodio a episodio, la no inferioridad es trivial. La pareja 65–66 queda sin gastar.»
2. **P2a en el laboratorio.** «El vacío no baja (34/175, 19,4 %, en las dos versiones), aunque la simulación de D6 preveía que bajara en los encuentros continuos de 7 a 12 latidos. Hipótesis, sin verificar: tras renovar el «no» a los τ = 6 latidos, en ventanas de 8 a 16 latidos no queda tiempo para acercarse y comer antes de que se cierre la ventana. P2a solo exigía no empeorar, y se cumple. No se ha comprobado si las ventanas que cuentan son las mismas en los dos árboles.»

### P3 en detalle

`laboratorio.py resumen`, semillas 31 y 32, 30 vidas por semilla y condición, laboratorio de MiniGrid. Magnitud = la `media` de cada firma.

| Prueba | Agente | Firma | `main` | Rama | Rama / `main` |
|---|---|---|---|---|---|
| Elección | `ida` | adquisición | aparece, 0,9167 | aparece, 0,9167 | 1,00 |
| Elección | `ida` | extinción | aparece, 0,4000 | aparece, 0,3875 | 0,97 |
| Elección | `ida` | recuperación, pausa larga frente a corta | aparece, 0,1889 | aparece, 0,2278 | 1,21 |
| Elección | `ida` | recuperación, normal frente a sin efecto | aparece, 0,2222 | aparece, 0,2042 | 0,92 |
| Elección | `ida` | contraste secundario | aparece, 0,8708 | aparece, 0,8708 | 1,00 |
| Elección | `sin_r2` | adquisición | aparece, 0,9167 | aparece, 0,9167 | 1,00 |
| Elección | `sin_r2` | extinción | aparece, 0,9125 | aparece, 0,9167 | 1,00 |
| Elección | `sin_r2` | recuperación | no aparece | no aparece | — |
| Elección | `sin_r2` | contraste secundario | aparece, 0,8708 | aparece, 0,8708 | 1,00 |
| Extinción clásica | `ida` | adquisición | aparece, 0,9542 | aparece, 0,9542 | 1,00 |
| Extinción clásica | `ida` | extinción | aparece, 0,3792 | aparece, 0,3500 | 0,92 |
| Extinción clásica | `ida` | recuperación, pausa larga frente a corta | aparece, 0,2056 | aparece, 0,1889 | 0,92 |
| Extinción clásica | `ida` | recuperación, normal frente a sin efecto | aparece, 0,2292 | aparece, 0,1833 | 0,80 |
| Olvido (entero) | `ida` | olvido | aparece, 0,2333 | aparece, 0,2333 | 1,00 (idéntico) |
| Olvido (entero) | `ida` | ahorro | aparece, 0,75 | aparece, 0,75 | 1,00 (idéntico) |

- **Extinción clásica:** su firma de la adquisición se calcula frente al agente sintético `referencia_azar`.
  - Ese agente no estaba en las órdenes del diseño. Lo añadí en los dos árboles: 30 vidas por semilla, 19 s por orden. La salida es idéntica en los dos.
  - No son vidas de IdA.
- **«INSTRUMENTO: NO VALE»:** el resumen lo imprime en los dos árboles por igual, porque faltan los sintéticos de la validación del instrumento. Esa validación no forma parte de P3.
- **Olvido:** las 60 vidas son idénticas entre la rama y `main`.

### Comprobaciones de identidad

`compara_identico.py` del 0c, rama frente a `main`, en la misma ejecución:

| Prueba | Vidas | Resultado |
|---|---|---|
| Cámara, elección `ida` | 60 (30 por semilla) | Idéntica, y también frente a `rama2` en los dos árboles |
| Cámara, elección `sin_r11` y `sin_r2`, extinción, olvido, apetito específico, instinto | 10 (5 por semilla) | Idénticas |
| Laboratorio, elección `sin_r11`, instinto | 10 | Idénticas |
| Laboratorio, olvido | 60 | Idéntico |
| DoorKey-5x5 sin manual (P4) | 200 episodios | Idéntico |
| MiniGrid, niveles 1–3 con y sin manual (P5) | 50 episodios por tarea | Idénticos |
| Laboratorio, elección `ida` y `sin_r2`, extinción clásica | 60 | Distintas, como se esperaba (encuentros largos de hábito, 6.3). Se juzgan en P3 |
| Crafter, semilla 31 | 1000 pasos | Distinto, como se esperaba (encuentros largos de probar, 6.3) |

## 3. P2c en detalle

**Procedimiento:**
- Dos worktrees de medición en `F:\code\tmp\fase2_paso0d\p2c\`, sin commit ni push:
  - la rama + `origin/mundo/respuesta-demorada` (`382fd1c`);
  - `main` + el mismo aparato.
- La comprobación de la combinación, repetida tras implementar, dio los mismos tres conflictos del apartado 8 y ninguno nuevo.
- La resolución sigue la tabla aprobada, con `resuelve_p2c.py`:
  - `.gitignore`: la unión;
  - `docs/HOJA_DE_RUTA.md`: el lado de la base;
  - `herramientas/laboratorio_estadistica.py`: los dos bloques, uno tras otro.
- Parches: `resolucion_rama.patch` y `resolucion_main.patch`.
- `laboratorio_estadistica.py` resultante: 1098 líneas = 864 de la rama + 969 del aparato − 735 de la base común. No cambia ninguna línea.
- pytest del aparato (`tests/test_respuesta_demorada.py tests/test_ley_del_efecto.py`), sin mediciones en marcha: 55 pasan en cada worktree.
- `laboratorio_rd.py ejecutar --mundo camara --agente ida --semilla {31,32} --vidas 30 --plazo-logico 40 --piloto 20`, y la traza del 0b `traza_camara.py 20 {31,32} 30`.
- Las trazas reproducen el piloto en las 60 vidas de cada árbol (recogidas, anulado y duración de la muestra).

**Resultados:**

| | Rama | `main` |
|---|---|---|
| Previos | 480 | 480 |
| Anulados | 0 | 74 |
| Anulados «sin candidatos» (traza) | **0 (0,0 %)** | 74 (15,4 %) |
| Lo mismo, con las ganadoras del piloto | 0 | 74 |

La previsión, escrita antes de medir, era 0,4 % con v = 0,5. `main` da 74/480, la misma cifra que en el 0b.

**Solo información** (`laboratorio_rd.py piloto`):

| | Rama | `main` |
|---|---|---|
| Cámara, recogidos dentro de D_L | 476/480 (99,2 %) | 406/480 (84,6 %) |
| Cámara, p90 | 7 | infinito |
| Cámara, recogida más tardía | 37 | 1 |
| MiniGrid, recogidos dentro de D_L | 466/480 (97,1 %) | 466/480 (97,1 %) |
| MiniGrid, p90 | 26 | 27 |
| Veredicto de `piloto` | nivel 20 | «PARAR: p90 > D_L en camara» |

Ninguna de estas cifras se usa para fijar nada.

**Cierre:** `git merge --abort` en los dos worktrees de medición, y después `git worktree remove` sin `--force` de los dos y de `wt_main`. Se quitaron los tres.

## 4. Lo que cambia en Crafter (información)

- **P5,** semilla 31, 1000 pasos, sin herencia:

  | | Rama | `main` |
  |---|---|---|
  | Score | 16,09 [2,38; 22,89] | 15,58 [2,38; 22,16] |
  | Recompensa media | 6,48 | 6,28 |
  | Latidos | 962 | 961 |
  | Episodios | 5 | 5 |
  | `place_furnace` | 40 % | 20 % |

  - Es la única tasa de logro que cambia. Las causas de muerte son iguales.
  - Con 5 episodios, la diferencia está dentro del ruido. Referencia C2: Score 21,49.
- **`equivalencia.py` con el interruptor encendido:** `EQUIVALENCIA: FALLA`.
  - Crafter 31, 32 y 31h difieren en sus registros (causas, constantes y diagnósticos).
  - El mundo de archivos cambia una decisión: «semilla 2, latido 123: decisión 'COGER' -> 'COMER'».
  - Es lo esperado en un paso de conducta. Tras fusionar, hay que rebasar la equivalencia (regla 14).

## 5. Sorpresas

1. **El mundo de archivos no estaba en el inventario de 6.3.** Su `AlimentarseConPrudencia` usa el mismo `_sorteo`, y con el interruptor encendido cambia una decisión (semilla 2, latido 123). Se añade a PENDIENTES (F2-2).
2. **El vacío del laboratorio no baja (P2a):** 34/175 en los dos árboles.
   - La igualdad es de la suma, no ventana a ventana. Las decisiones del hábito difieren en 116 de 1200 ventanas (semilla 31) y en 119 de 1200 (semilla 32) de la condición «normal».
   - En 57 y 53 de ellas cambia si hubo algún «sí».
   - Las ventanas de la elección del laboratorio duran 8–16 latidos. El «no» caduca a los 6, así que cabe como mucho una renovación.
   - No he comprobado que las ventanas del universo de P2a sean las mismas en los dos árboles (no verificado).
3. **P2c sale mejor que la previsión:** 0 de 480, frente al 0,4 % previsto.
4. **Incidencia de método en P2c.**
   - La primera versión de `resuelve_p2c.py` abría el fichero para escribir antes de resolver. Al fallar la expresión regular (las líneas del conflicto llevan CRLF), dejó `.gitignore` vacío en los dos worktrees de medición.
   - Lo detectó la comprobación del parche, antes de medir. Recuperé el conflicto con `git checkout -m -- .gitignore`, corregí el script (resuelve antes de escribir y para si no hay marcas) y resolví de nuevo.
   - El `.gitignore` resultante coincide con el lado de la base, que es la unión: el aparato no añadía nada.
5. **El lote se interrumpió el 16/12 a petición del autor.**
   - Paré primero el lanzador y después sus 3 procesos.
   - Las 3 órdenes cortadas (`main`: olvido, elección `sin_r2` y extinción clásica, semilla 31) se repitieron enteras el 17/12. Ninguna había dejado resultado.

## 6. Tiempo real

| Bloque | Reloj | CPU |
|---|---|---|
| pytest entero (P2b) | 5 min 2 s | — |
| P1, interruptor apagado / encendido | 3 min 54 s / 3 min 53 s | — |
| P3 y P2a (laboratorio, 60 vidas, dos árboles, con la referencia) | El lote común se cuenta en la fila del total | 139 min |
| Elección de la cámara, 60 vidas, dos árboles | Ídem | 5 min |
| Identidades de 10 vidas | Ídem | 12 min |
| P4 (DoorKey-5x5, 200 episodios, dos árboles) | Ídem | 2 min |
| P5 (MiniGrid 50 episodios y Crafter, dos árboles) | Ídem | 10 min |
| Lote común (las cinco filas anteriores) | 31 min (16/12) + 32 min (17/12) + 37 s (referencia) | 168 min, sin contar las órdenes cortadas |
| P2c (piloto y trazas, dos árboles) | 1 min (09:07) | 2 min |
| F2-2 (dos trazas del mundo de archivos) | unos segundos por traza | — |
| Control de humo de Crafter, 20 000 pasos, dos árboles (17/12) | 7 min 47 s | 15 min 22 s |

Lo previsto (`DISENO.md`, 9): unas 1 h 45 min de reloj. Lo medido: unos 70 minutos.

## 8. Comprobaciones antes de fusionar (17/12/2026)

Pedidas por el director después del informe: la traza de F2-2 y el control de humo estándar de Crafter.

### F2-2: la decisión del mundo de archivos que cambia con el interruptor encendido

- **Orden:** `traza_f2_2.py {apagado,encendido} SALIDA.json 1 400`, de solo lectura.
  - Ejecuta `invariancia.vida("archivos", 2)` como `equivalencia.py`: reloj congelado, mecanismos apagados, 400 latidos y el bioma en un directorio temporal.
  - Envuelve `Alimentarse._sorteo`, `MundoArchivos._comer`, `Azar.probabilidad` y `Azar.eleccion`; cada envoltorio llama al original con los mismos argumentos.
- **Trazas:** `medicion/f2_2/traza_{apagado,encendido}.json`. Reproducen la diferencia de la equivalencia: en el latido 123, COGER con el interruptor apagado y COMER con él encendido.
- **Causa:** el sorteo de probar de AlimentarseConPrudencia, en un encuentro continuo de 12 latidos; un "sí" soltado por el Tribunal (latido 114) se vuelve a sortear al cumplir τ (latido 119) y sale "sí" otra vez; la extracción extra del azar compartido desplaza un desempate del Tribunal en el latido 123 (COGER → COMER sobre cristal_resonante.env, "no alimenta", sin efecto). Es la clase de cambio que predice el inventario (encuentros de más de τ latidos); el mundo de archivos no se había incluido en él.
- **Detalle:**

  | Latido | Apagado | Encendido |
  |---|---|---|
  | 113 | Primer sorteo de probar; sale «sí» (p = 0,997) | Igual |
  | 114 | — | El «sí» queda soltado: el Tribunal ejecuta COGER, de otra estrategia |
  | 119 | — | Se vuelve a sortear (`alimentarse.py:117`); sale «sí» (p = 0,963) |
  | 121 y 122 | El desempate del Tribunal (`ida/core/actuar/tribunal.py:60`) da COGER | Igual |
  | 123 | El desempate da COGER | El desempate da COMER |
  | 124 | COMER | — |

  - COMER muerde `Bosque/cristal_resonante.env`, un elemento ambiental que empieza por «MISTERIO VIBRACION ECO».
  - El mundo responde «no alimenta», sin efecto sobre el cuerpo, en los dos modos.
- **Veredicto del director:** explicado y aceptable; no se cambia el diseño. F2-2 queda «explicado» en PENDIENTES.

### Control de humo estándar de Crafter (PUERTAS_CONDUCTA 8.4)

- **Comando:** `evaluar_crafter.py --pasos 20000 --semilla 31 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40` (las mismas opciones que el control de humo de los pasos anteriores; `fase1_bloque1/lanzadores/lanzar_humo.sh`).
- **Cómo se lanzó:**
  - rama (`779a2a2`, código igual a `aa84e6d`) y `main` (`d528a08`) en la misma ejecución, cada una en su worktree;
  - 2 procesos; 0 latidos cortados en las dos;
  - fecha: 17/12/2026, de 09:28:23 a 09:36:10.
- **Datos:** `medicion/humo/{rama,main}/crafter_31.json.gz`. Lanzador: `medicion/humo/lanzar_humo.sh`.

| | `main` | Rama |
|---|---|---|
| Score | 19,86 [16,65; 22,78] | 20,27 [17,04; 23,18] |
| Rama / `main` | — | 102 % (límite: 80 %) |
| Episodios | 69 | 69 |
| Duración media de la vida | 289,9 pasos | 289,9 pasos |
| Recompensa media | 7,88 | 8,02 |
| Causas de muerte | zombi 51, hambre 7, sed 5, flecha 5, cortado por presupuesto 1 | zombi 51, hambre 6, sed 6, flecha 4, esqueleto 1, cortado por presupuesto 1 |

**Logros, en episodios** (de 69 en cada versión):

| Logro | `main` | Rama |
|---|---|---|
| collect_coal | 13 | 12 |
| collect_drink | 53 | 53 |
| collect_iron | 6 | 6 |
| collect_sapling | 45 | 46 |
| collect_stone | 39 | 40 |
| collect_wood | 62 | 62 |
| defeat_skeleton | 4 | 5 |
| defeat_zombie | 36 | 37 |
| eat_cow | 47 | 47 |
| make_stone_pickaxe | 21 | 21 |
| make_stone_sword | 19 | 19 |
| make_wood_pickaxe | 47 | 48 |
| make_wood_sword | 39 | 40 |
| place_furnace | 21 | 23 |
| place_plant | 45 | 46 |
| place_stone | 36 | 37 |
| place_table | 55 | 55 |
| wake_up | 17 | 18 |
| collect_diamond, eat_plant, make_iron_pickaxe, make_iron_sword | 0 | 0 |

**Veredicto:** se cumple.
- La Score de la rama es el 102 % de la de `main`.
- No desaparece ningún logro de los que `main` consigue en 3 episodios o más. El que más baja es `collect_coal`, de 13 a 12.
- No queda cerca del límite, así que no hace falta confirmar con la semilla 32. No se ajustó nada contra esta semilla.

## 7. Órdenes y ficheros

- **Lote:**
  - órdenes: `medicion/lote/ordenes.txt`, `ordenes_resto.txt` (reanudación) y `ordenes_ref.txt`;
  - lanzador: `medicion/lote/lanzar.sh`;
  - registro: `medicion/lote/lanzador.log`;
  - resultados: `medicion/lote/{rama,main}/`;
  - resúmenes de P3: `medicion/lote/res_{rama,main}/`.
- **P2a:** `traza_p2a.py RAIZ SALIDA -- <argumentos de laboratorio.py>` y `analiza_p2a.py TRAZAS...`. Trazas: `medicion/lote/{rama,main}/*_p2a.json.gz`.
- **Comprobaciones:** `comprueba_lote.py medicion/lote` (latidos cortados, rama frente a `main`, cámara frente a `rama2`).
- **P2c:**
  - órdenes y lanzador: `medicion/p2c/ordenes.txt` y `lanzar.sh`;
  - datos: `medicion/p2c/datos_{rama,main}/`;
  - recuento: `cuenta_p2c.py medicion/p2c/datos_<árbol>`;
  - resolución: `resuelve_p2c.py` y `resolucion_{rama,main}.patch`.
- **P1:** `medicion/p1/equivalencia_apagado.txt` y `equivalencia_encendido.txt`.

**Semillas:**
- desarrollo 31 y 32; Crafter 31; en la equivalencia, las suyas;
- no se usó ninguna semilla de validación, de fin de fase, de linaje ni de variantes;
- 65–66 quedan sin gastar.
