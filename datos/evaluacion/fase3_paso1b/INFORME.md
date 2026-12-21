# Fase 3, paso 1b (F2-15): informe

> Encargo 47, 21/12/2026. Rama `conducta/buscar`, desde 26a106d2. Segunda y última iteración del paso 1. Las puertas no
> cambian (`datos/evaluacion/fase3_paso1/DISENO.md`, C.3, C.4, C.2 y C.2b). El diseño del paso 1b, escrito antes del código,
> está en ese DISENO, sección «Paso 1b». Plazo lógico 40 en todas las vidas de IdA; semillas de desarrollo solamente.

## Resumen

- **Decisión de fusión (encargo 52, al final del informe):** la regla del autor, fijada antes de medir, da **las dos caras**. La rama mantiene FourRooms (+14,5 y +32,0); con D17 y Holm, a 60 000 pasos por semilla, ningún logro de Crafter baja (`collect_iron`, de 29 a 15 episodios, p de Holm 0,31); Unlock queda en −3,9. **La prueba animal de la cara (ii) en la celda B dio el signo CONTRARIO al previsto (−2,2)**: se fusiona como mejora parcial por la decisión previa del autor. Las dos señales de abajo quedan resueltas por esa regla.
- **La puerta de la pradera NO se cumple** (C.3). Mediana de vida 269 sin manual y 359 con manual (se pide ≥ 600). Rama −
  `main`: +77,4 [42,5; 117,6] y +82,6 [12,7; 153,6] (se pide límite inferior > 100). 3600 vidas, semillas 31–33, 0 latidos
  cortados.
- **Diagnóstico (A):**
  - las vidas que nunca ven el agua no repiten más que el buscador: no vuelven en torno al nacimiento;
  - las que beben y mueren de hambre tienen el arbusto fuera de los 7 objetos atendidos, porque el río llena la atención.
- **Arreglos:**
  - B.1, la cara (i) no se acerca a lo nuevo con peligro: contadores del peligro a 0;
  - B.3, la celda B sin techo;
  - B.4, la atención toma uno de cada clase: efecto nulo en la vida (−9,8 [−52; 29]);
  - B.2 (búsqueda sistemática) no se implementó: la causa no es la repetición.
- **Pruebas animales:** la cara (i) da su firma (celda N, +68,3 [59,8; 76,7]). La cara (ii) no la da en la celda B: con
  necesidad alta se aleja algo menos que con moderada (−2,2 [−2,9; −1,5]), aunque más que sin la cara.
- **Regresión:**
  - FourRooms se mantiene (+15 con manual, +31 sin manual);
  - DoorKey-5x5 sin manual a 400 episodios, −0,6 [−3,1; +1,9];
  - Unlock sin manual, −3,9 [−7,75; 0,0];
  - el laboratorio, con los mismos veredictos;
  - la vida de Crafter, con razón 1,022;
  - equivalencia OK con los interruptores apagados.
  - **Señal para el autor:** el humo de Crafter, en la semilla 32, pierde `collect_iron` (4 de 67 en `main`, 0 de 66 en la
    rama).
- **Decisión previa del autor (DISENO, 1b.D), aplicada:**
  - puerta de la pradera, NO cumplida;
  - **mejora parcial**, si el autor da por buena la regresión;
  - la cara (ii), con su validación animal pendiente;
  - la eficiencia de la búsqueda, a un paso nuevo antes del paso 4;
  - no hay cuarta iteración.


## A. Diagnóstico con los datos del encargo 44

Detalle y tablas: DISENO, 1b.A. Comandos (desde la raíz):

```
python datos/evaluacion/fase3_paso1b/diag_pradera.py ida <sin|con> ninguna <31|32|33> <salida.jsonl>   # 6 órdenes
python datos/evaluacion/fase3_paso1b/diag_pradera.py buscador <31|32|33> <salida.jsonl>
python datos/evaluacion/fase3_paso1b/diag_pradera.py a2 <sin|con> ninguna <reproducción .jsonl> <salida.jsonl>
python datos/evaluacion/fase3_paso1b/analiza_a.py datos/evaluacion/fase3_paso1b/a datos/evaluacion/fase3_paso1b/a/a1_a2.json
python datos/evaluacion/fase3_paso1b/analiza_a.py a2 datos/evaluacion/fase3_paso1b/a datos/evaluacion/fase3_paso1b/a/a2_detalle.json
python datos/evaluacion/fase3_paso1b/a3/minigrid_pares.py
python datos/evaluacion/fase3_paso1b/a4/crafter_muertes.py datos/evaluacion/fase3_paso1b/a4/crafter_muertes.json
```

- **Reproducción.** Las vidas guardadas de D.4 no tienen trayectorias. Reproduje las mismas 600 vidas de la rama (mismas
  semillas, mismo código) con una sonda más rica: **600 de 600 coinciden** con las guardadas en pasos, causa, caras,
  verbos, bayas y tragos, con 0 latidos cortados. No son vidas nuevas.
- **A.1, las vidas que nunca ven el agua (89 sin manual, 85 con manual): la causa no es la repetición.**
  - IdA repite menos que el buscador guionizado en las mismas semillas: el 20–24 % de sus movimientos pisan una casilla ya
    pisada, frente al 45–50 % del buscador.
  - Y se aleja más: desplazamiento neto máximo 68–71, frente a 44–45.
  - Pero no se acerca nunca al agua: distancia mínima alcanzada 11–13, frente a 1 del buscador. Nace a 15 (mediana).
  - La búsqueda hacia la frontera de una ventana que se mueve con el cuerpo mantiene el rumbo y deja sin cubrir el
    entorno del nacimiento. El buscador hace una espiral alrededor de donde nace y encuentra el agua en 81 de 89 y 77 de
    85 de esas semillas.
- **A.2, las vidas que beben y mueren de hambre (48 y 75; mediana 394 pasos).**
  - **¿Ven bayas?** 38 de 48 y 58 de 75 las tienen en la ventana alguna vez; con hambre, 22 y 34.
  - **¿Por qué no comen?** En los latidos con bayas en la ventana y hambre, gana la búsqueda por hambre en 619 de 1205 (sin
    manual) y en 655 de 2369 (con manual).
  - **La causa:** el arbusto está en lo percibido pero no entre los 7 objetos atendidos; junto al río, las casillas de río
    llenan los 7 huecos. Pasa en 692 de 1060 latidos y en 901 de 2125, y en 567 de 619 y 648 de 655 de los que gana la
    búsqueda.
- **A.3, DoorKey-5x5 y Unlock sin manual (−7 puntos en D.5): compatible con el ruido.**
  - DoorKey-5x5: −7 [−14; 0], McNemar p = 0,092 (10 frente a 3 discordantes).
  - Unlock: −7 [−17; +3], p = 0,25 (17 frente a 10).
  - En los discordantes, la llave se coge en el mismo paso en las dos versiones; la diferencia llega después. Actuó la cara
    (i) en 4 de los 10 que pierde la rama en DoorKey y en 9 de 17 en Unlock: no se atribuye a una cara.
  - Con 400 episodios, en D.5 (abajo).
- **A.4, Crafter: sin defecto concreto.**
  - Sed 30/217 frente a 23/210 (Fisher p = 0,38); hambre 20/217 frente a 16/210 (p = 0,60). En la semilla 31, la sed va al
    revés.
  - Idas a agua recordada con consumo por episodio: 0,465 frente a 0,448. No hay señal de que la búsqueda saque a IdA de
    una fuente conocida.

## B. Decisiones y arreglos

Transcritas en DISENO, 1b.B; la lectura del implementador, en 1b.C.

| Decisión | Qué se hizo | Interruptor | Commit |
|---|---|---|---|
| B.1, la cara (i) respeta el peligro | En `Alimentarse._nuevas_a_la_vista`: con peligro ≥ 0,3, nada que acercarse | `Alimentarse.LO_NUEVO_RESPETA_PELIGRO` | feb398e1 |
| B.2, búsqueda sistemática | **No se implementa**: A.1 muestra que la causa no es la repetición (regla de la decisión 2) | — | — |
| B.3, la celda B sin techo | La celda B en una sala de 61 (techo 58) en lugar de 31 (techo 28); el resto igual | (aparato) | 64478dd6 |
| B.4, defecto de A.2 | La atención toma primero el más saliente de cada clase (con más de 7 cosas percibidas) | `Objeto.UNO_POR_CLASE` | 11017795 |

- **B.2, lo anotado para el director.** La búsqueda sistemática descrita (en la dirección más alejada de lo recorrido,
  manteniendo el rumbo) produce la trayectoria en línea que ya se mide. Lo que parece faltar es volver en torno al
  nacimiento con radio creciente (la espiral del buscador; la búsqueda central de los animales que pierden la pista).
  No se ha tocado.
- **B.4 y la amplitud del latido** (DISENO, «Añadido en la parte C»). Con B.4, en 3 de 133 latidos de la vida 31091 el
  arbusto sigue fuera: el latido agota su amplitud y la Onda conserva las piezas de más arousal. Es otro mecanismo y no se
  toca.
- **D18.**
  - Parámetros nuevos 0; Componentes y estrategias nuevas 0; piezas propias de mundo, sin cambio.
  - Interruptores nuevos 2.
  - Paquetes base tocados: `ida/s1/` (`alimentarse.py`, `objeto.py`), con el permiso del encargo.
- **Rasgo del arquetipo:** ninguno.

## C. Implementación, tests y comprobaciones rápidas

- **Tests.** 2 unitarios y 2 de integración en `tests/test_buscar_por_necesidad.py`:
  - la vida 32035 de la pradera: con la cara (i) del paso 1 propone acercarse con un lobo presente; con B.1, nunca;
  - la vida 31091: sin B.4, el arbusto percibido no se atiende; con B.4, siempre que no se agote la amplitud.
- **La batería:** `python -m pytest -q`: 2516 pasados, 1 omitido (2512 antes). `ruff check ida tests`: sin errores.
  `mypy ida`: sin errores (209 ficheros).
- **B.3, el aparato:**
  - **R0:** `ida/mundos/minigrid/laboratorio/` y `herramientas/laboratorio*.py` sin cambios.
  - **R1** (una vida de `main` por condición): 0 cortados, nivel fijo, posiciones contiguas, comedero nunca a la vista
    en B. Desplazamiento 29, 29 y 43 en moderada, alta y saciado (techo 58).
  - **R2:** los 4 sintéticos dan el veredicto esperado en 5 de 5 réplicas de 150 vidas. Ninguna vida a 2 casillas del
    techo; máximo 51.
- **Comprobación rápida en la pradera** (10 vidas de la rama sin y con manual, semilla 31): 0 latidos cortados, 0
  propuestas con peligro.

## D. Medición (21/12/2026)

Todas las vidas de IdA con plazo lógico 40: **0 latidos cortados** en las 3600 de la pradera, las 3150 del laboratorio y
las 59 órdenes de la regresión. Hasta 3 procesos en paralelo. `main` es `origin/main` (945a3572), el mismo de D.5 del
encargo 44, en un árbol aparte: las vidas de `main` de la pradera son idénticas a las de `sin_ambas` del 44 (600 de 600).

### D.1, sintéticos

El instrumento de la pradera no cambia. El de la celda B sí (sala de 61), y se validó antes de medir IdA (C, R2).

### D.4, la puerta de la pradera: NO se cumple

`python datos/evaluacion/fase3_paso1b/analiza_1b.py pradera datos/evaluacion/fase3_paso1b/d4/datos <salida>`; 6 ablaciones ×
sin y con manual × semillas 31–33 × 100 vidas = 3600 vidas (`d4/`). Bootstrap estratificado por semilla, 10 000 réplicas,
semilla 42.

| | Mediana rama | Mediana `main` | Rama − `main`, media [IC 95 %] | Mediana ≥ 600 | Límite inferior > 100 |
|---|---|---|---|---|---|
| Sin manual | 269 | 269 | +77,4 [42,5; 117,6] | no | no |
| Con manual | 359 | 269 | +82,6 [12,7; 153,6] | no | no |

Frente al 44 (+87,1 [43,0; 134,4] sin manual y +88,8 [30,8; 150,9] con manual, contra `sin_ambas`), la diferencia no mejora: las medianas son las mismas (269 y 359).

- **Atribución de B.4** (`ninguna` − `sin_atencion`): −9,8 [−52,2; 29,4] sin manual y −6,2 [−68,7; 54,7] con manual.
  Nula. La predicción (menos muertes de hambre) falla: sin manual comen 85 vidas frente a 76, pero las muertes de hambre
  son 45 frente a 48.
- **Atribución de B.1:** con manual, la cara (i) casi no actúa (89 propuestas en 300 vidas); sin manual, 1473 propuestas.
  No hay una ablación propia de B.1 en la pradera. Su efecto está dentro de `ninguna` − `sin_i`.
- **Vida por ablación** (sin manual, 300 vidas; mediana, media, bebió, comió, nunca ve el agua):
  - `ninguna`: 269, 363,6, 110, 85, 89;
  - `sin_atencion`: 269, 373,3, 110, 76, 89;
  - `sin_i`: 269, 299,5, 43, 29, 99;
  - `sin_ii`: 269, 344,8, 65, 54, 121;
  - `main`: 269, 286,2, 37, 25, 124.
- **Firmas (C.2):** los mismos veredictos que en el 44.
  - La cara (i) aparece sin manual (acercamiento, conversión y latencia) y no aparece con manual.
  - La cara (ii) aparece sin y con manual (no hacer nada, radio, nunca ver el agua).
- **Contadores del peligro:** 0 propuestas de ninguna cara con peligro ≥ 0,3 en las 3600 vidas (`con_peligro_<cara>`
  ausente en todas). En el 44 eran 17, todas de la cara (i), en 5 vidas (9 sin manual, 8 con manual).

### D.2 y D.3, las pruebas animales en el laboratorio de MiniGrid

`python datos/evaluacion/fase3_paso1b/analiza_1b.py lab datos/evaluacion/fase3_paso1b/d23/datos <salida>`; 150 vidas por
condición (semillas 31–32), 3150 vidas (`d23/`).

- **Celda N, la cara (i): la firma aparece.** Privado, `sin_i` − rama: +68,27 [59,82; 76,71] pasos. En la rama, privado 7,24
  pasos y medio 17,34; sin la cara (i), 75,51 y 23,59; `main`, 84,47 y 24,23. Saciado, igual en todas (35,92).
- **Celda B, la cara (ii): la firma NO aparece.** Rama, alta − moderada: −2,22 [−2,93; −1,51] desplazamiento. Es significativa,
  pero con el signo contrario al predicho.
  - Las ablaciones `sin_ii`, `sin_ambas` y `main` no aparecen (0,05 [−0,17; 0,26]; 0 y 0), como se pedía.
  - La cara (ii) sí actúa en B: la rama se aleja más que sin ella. Desplazamiento medio en moderada 35,2 frente a 22,8; en
    alta 33,0 frente a 22,9; saciado 31,25 en todas. Lo que no sale es la graduación con la necesidad. En el 44, con la sala de 31, la firma era +0,13 [−0,25; 0,51].
  - **El techo ya no la explica:** sala de 61 (techo 58), máximo 49 en la rama, 0 % de vidas cerca del techo y mediana ≤
    0,75 · techo en las 12 condiciones. El comedero no se ve en ninguna vida de B. Hay 0 propuestas con peligro y 0 con
    destino recordado.
  - **Hipótesis, no verificada:** la cara (ii)b propone más con necesidad alta (12 562 frente a 9502 propuestas). En
    MiniGrid un paso hacia la frontera cuesta giros, de modo que más propuestas no dan más desplazamiento neto. No la he
    comprobado.

### D.5, la regresión

Ordenes en `d5/ordenes_d5.txt`; rama en `d5/rama`, `main` en `../fase3_paso1/d5/main` (la misma revisión) salvo las
órdenes de 400 episodios, medidas ahora (`d5/main`). Comandos de análisis, como en el 44:
`fase3_paso1/d5/minigrid_d5.py`, `fase2_paso3/identidad.py`, `fase2_paso3/humo.py`, `laboratorio.py resumen`,
`laboratorio_rd.py resumen` y `fase3_paso1b/a3/minigrid_pares.py <rama> <main> mg400_<tarea> <salida>`.

**Laboratorio** (`d5/identidad.txt`, `d5/res/rama/`): la cámara, idéntica (1290 de 2760 vidas idénticas, todas de la cámara).
Los veredictos de MiniGrid, iguales a `main`:
- extinción con elección, 60 vidas: IdA, adquisición, extinción y recuperación «aparece»; sin R2, recuperación «no aparece»;
- fase 1 a 10 vidas, los mismos veredictos en las cuatro pruebas;
- hito (`rd`): c y π «aparece», la pendiente pasa (−0,035 [−0,046; −0,024]; `main` −0,031);
- `rds`: π «aparece» (0,057; `main` 0,063).

**MiniGrid** (`d5/minigrid.txt`; humo de los niveles 1–3, 100 episodios por tarea; panel, 200):

- **FourRooms se mantiene:** 91 frente a 76 con manual (+15) y 82 frente a 51 sin manual (+31). En el 44, +16 y +31.
- **Bajan más de 5 puntos en el humo:** DoorKey-5x5 sin manual, 47 frente a 54 (−7), la misma cifra que en el 44.
  Unlock sin manual queda en −4 (44 frente a 48).
- **Panel:** KeyCorridorS3R2 −2,5; KeyCorridorS3R3 −1,0; las demás iguales.
- **DoorKey-5x5 y Unlock sin manual a 400 episodios por semilla** (800 por versión, pareados por semilla de episodio;
  bootstrap estratificado, 10 000 réplicas; `d5/mg400_*.json`):

  | Tarea | Rama | `main` | Rama − `main` [IC 95 %] | McNemar | Discordantes (gana rama / gana `main`) |
  |---|---|---|---|---|---|
  | DoorKey-5x5 | 392/800 | 397/800 | −0,6 [−3,1; +1,9] | p = 0,70 | 51 / 56 |
  | Unlock | 401/800 | 432/800 | −3,9 [−7,75; 0,0] | p = 0,060 | 112 / 143 |

  - DoorKey-5x5: el −7 del humo era ruido; a 400 episodios no hay diferencia.
  - Unlock: la estimación (−3,9) queda dentro de los 5 puntos de C.4, pero el IC no excluye una bajada mayor de 5.
  - **En Unlock, la cara (i) se asocia con las pérdidas:** de los discordantes con la cara (i) activa, la rama pierde 85 y
    gana 38; sin ella, pierde 58 y gana 74. Es una asociación, no una ablación.

**Crafter** (humo de 20 000 pasos, semillas 31–33; `d5/humo_crafter.txt`, `d5/crafter_dos_signos.txt`):

- **Score, rama frente a `main`:**
  - semilla 31: 22,57 frente a 20,06 (razón 1,125);
  - semilla 32: 21,09 frente a 22,23 (0,949);
  - semilla 33: 19,91 frente a 19,07 (1,044).
- **Vida:** 207 frente a 210 episodios, mediana 238 frente a 236,5 pasos, razón de Hodges–Lehmann 1,022 (≥ 0,95, el
  criterio de C.4).
- **Logro perdido, semilla 32: `collect_iron`.** `main` lo consigue en 4 de 67 episodios y la rama en 0 de 66. Es la regla
  del humo (PUERTAS 8.4: «desaparece un logro que main consigue en 3 episodios o más»).
  - PUERTAS 8.4 la fija para la semilla 31, donde no se pierde nada (3 frente a 5).
  - El 44 la aplicó a las tres semillas, y así aplicada falla en la 32.
  - En las tres sumadas: 4 de 207 frente a 11 de 210 (Fisher p = 0,11).
  - Los eslabones anteriores no bajan:
    - `collect_stone`: 123 frente a 121;
    - `make_stone_pickaxe`: 68 frente a 57;
    - `place_furnace`: 78 frente a 71.
- **Muertes** (tres semillas):

  | Causa | Rama | `main` |
  |---|---|---|
  | Sed | 32 | 23 |
  | Hambre | 22 | 16 |
  | Zombi | 128 | 152 |
  | Flecha | 20 | 15 |

**Ajedrez y Snake:** idénticos en la equivalencia (D.6).

### D.6, la equivalencia

`.venv\Scripts\python.exe herramientas/equivalencia.py` (`d6/`):

- **Con los 5 interruptores apagados** (`ACERCARSE_A_LO_NUEVO`, `LO_NUEVO_RESPETA_PELIGRO`, los dos `BUSCAR_POR_NECESIDAD` y
  `UNO_POR_CLASE`): **EQUIVALENCIA: OK**, en 4 min. Los valores por defecto se restauraron con `git checkout` y no se
  commitearon apagados.
- **Encendidos:** FALLA, como se espera de un paso de conducta.
  - Difieren el laboratorio, mínimo, archivos y Crafter. En Crafter la primera diferencia es ahora la amplitud del latido
    (latidos 4, 8 y 50, por B.4).
  - Ajedrez y Snake, OK.
- **Al final, sin mediciones en marcha:**
  - `python -m pytest -q`: 2516 pasados, 1 omitido;
  - `ruff check ida tests`: sin errores;
  - `mypy ida`: sin errores (209 ficheros).

## Aplicación de la decisión previa del autor (DISENO, 1b.D)

1. **La puerta de la pradera se declara NO cumplida.** Mediana 269 y 359, frente a ≥ 600; los límites inferiores, 42,5 y
   12,7, frente a > 100.
2. **La mejora de FourRooms se mantiene:**
   - en el humo de D.5, +15 con manual y +31 sin manual;
   - en el encargo 46, +18 [12,6; 23,7] y +30 [23,3; 36,3], semillas 65–66.
3. **La regresión, con DoorKey y Unlock resueltos a 400 episodios:**
   - **Por los criterios de C.4, cumple:**
     - los mismos veredictos del laboratorio;
     - DoorKey-5x5 −0,6 y Unlock −3,9, dentro de los 5 puntos;
     - las demás tareas del humo y del panel, dentro de los 5 puntos;
     - la vida de Crafter, con razón 1,022.
   - **Dos señales para el autor, fuera del criterio de C.4:**
     - el IC de Unlock llega a −7,75;
     - el humo de Crafter, aplicado a las tres semillas como en el 44, pierde `collect_iron` en la semilla 32.

     No las resuelvo yo. Si el autor da por buena la regresión, se aplica el resto.
4. **Condición (1), las pruebas animales:**
   - la cara (i) da su firma (celda N);
   - la celda B no da la firma de la cara (ii), así que, según la decisión, la cara (ii) se fusiona igual, con su validación
     animal declarada **pendiente**.
5. **Condición (2):** los contadores del peligro dan 0 en la pradera (3600 vidas) y en el laboratorio (3150).
6. **Resultado:** el mecanismo queda como **MEJORA PARCIAL**, fusionable cuando el autor lo autorice. FourRooms entra en el
   panel de la fase 3 como mejora confirmada en un mundo ajeno.
7. **Lo que falta, la eficiencia de la búsqueda:** se abre como un paso nuevo, con su propio diseño y una prueba fuera de la
   pradera, antes del paso 4 de la fase 3. A.1 y B.2 dan el punto de partida (la búsqueda no vuelve en torno al
   nacimiento). No hay una cuarta iteración del paso 1.
8. **Parte E (semillas reservadas): no se hace.** La puerta falló. No se ha gastado ninguna semilla reservada (pradera
   6010–6019, celdas 5160–5179).

## Auditoría de generalidad (D20) y sobriedad (D18)

- **B.1:**
  - lee `peligro_presente(ctx)` y `CALMA_PELIGRO` (`ida/sistemas/motivacion.py`), que ya usa Alimentarse;
  - no nombra ningún mundo;
  - actúa en todos los mundos donde la cara (i) actúa.
- **B.4:**
  - ordena por la clase de la cosa percibida (la misma clave que ya usaba `Objeto`), sin listas de clases;
  - solo cambia algo cuando se perciben más de 7 cosas: cambia la pradera, Crafter (primera diferencia en el latido 4) y
    los mundos con muchas cosas a la vista.
- **Ningún umbral nuevo:** 7 es `MAX_OBJETOS`, que ya existía.
- **Antes y después** (`main` → rama):
  - Componentes: sin cambio;
  - estrategias: sin cambio;
  - piezas propias de los mundos: sin cambio;
  - parámetros: 0 nuevos;
  - interruptores de clase: 0 → 5, de ellos 3 en el paso 1 y 2 en el 1b.
- **Rasgo del arquetipo que lo modula:** ninguno.
- **Paquetes base tocados:**
  - `ida/s1/reaccionar/estrategias/alimentarse.py` y `ida/s1/interpretar/objeto.py` (1b);
  - los del paso 1;
  - todo con el permiso del encargo.

## Límites

- Todo se ha medido con semillas de desarrollo. Ninguna cifra de este informe está validada con semillas reservadas.
- **Crafter:** el humo de 20 000 pasos por semilla no da IC de la Score. La pérdida de `collect_iron` son 4 episodios frente
  a 0.
- **La cara (ii) en la celda B:** la hipótesis de los giros en MiniGrid no está comprobada. La celda B no se ha medido en la
  cámara, que deja esperar.
- **B.4:** por qué no cambia la vida no se ha diagnosticado más allá de las cifras de D.4. Una causa conocida es que el
  latido agota su amplitud (C).
- **R2 de la cola:** parado, porque no hay celdas ejecutables.


## Cola de reserva

- **R1, `place_stone` en el cierre de la fase 2** (`python datos/evaluacion/fase3_paso1b/r1/place_stone.py <salida>`, con los
  datos guardados; 5506 pares, el último episodio de cada ejecución fuera, por eso 7 menos que los 5513 de
  `logros_d17_conducta`).
  - **No es un fallo al colocar.** Habiendo recogido piedra, la colocan el 94,98 % (ablación) y el 94,68 % (rama).
  - **La bajada viene del eslabón anterior.** `collect_stone` 61,82 % frente a 61,15 %, y `collect_stone` habiendo hecho
    el pico de madera 82,84 % frente a 82,12 %.
  - **Pares discordantes:** en 103 coloca la ablación y no la rama. De esos, en 85 la rama no recogió piedra; vivió menos
    en 89 (mediana 223 frente a 434 pasos) y murió por zombi en 93.
  - **Simetría:** al revés (58 pares), el patrón es el mismo.
  - **Lectura:** la diferencia de `place_stone` es la de vidas concretas que mueren antes de llegar a la piedra. No hay un
    defecto propio del logro. La mediana de vida de todas las vidas es igual (238 y 238).
- **R2, pilotos de `main` de las pruebas del paso 2: parado.** En `origin/diseno/fase3-paso2` las tres celdas son modelos
  abstractos en Python (`sinteticos/pruebas_f1.py`) para los sintéticos, y la rama no cambia `ida/` ni `herramientas/`.
  No hay ninguna celda que IdA pueda vivir. Pilotar `main` exigiría construir los aparatos en la cámara y en el
  laboratorio de MiniGrid, que es diseño del paso 2. Según la regla, me paro y lo digo.

## Decisión de fusión (encargo 52, 21/12/2026)

La regla del autor, escrita en DISENO («Paso 1b, decisión de fusión», commit a8999ff8) antes de medir, resuelve las dos
señales de la regresión. Para este paso, el criterio (b) sustituye a la regla del humo sobre los logros (cambio de
control, regla f).

**Medición:**
- 32 órdenes con plazo lógico 40, **0 latidos cortados**, 3 procesos;
- `main` es 945a3572, en un árbol aparte;
- las versiones de la rama se lanzan con `fusion/con_ablacion.py`, comprobado antes: con `ninguna` da los mismos
  episodios que la herramienta directa.

**Versiones:** `rama` (las dos caras), `solo_i` (sin la (ii)) y `solo_ii` (sin la (i)). Las tres llevan B.4, y B.1 solo
actúa con la cara (i).

**Datos y comandos:**
- datos y órdenes en `fusion/datos/` y `fusion/ordenes.txt`;
- `python datos/evaluacion/fase3_paso1b/fusion/analiza_fusion.py datos/evaluacion/fase3_paso1b/fusion/datos <salida>`
  reproduce `fusion/analisis.json` (comprobado).

### La tabla por versión (frente a `main`)

| Versión | (a) FourRooms con manual | (a) Sin manual | (b) Crafter, logros que bajan (D17, Holm) | (c) Unlock sin manual | Cumple |
|---|---|---|---|---|---|
| `rama` | 180 frente a 151 de 200: **+14,5** [9,0; 20,0] | 171 frente a 107: **+32,0** [25,5; 38,5] | **ninguno** | **−3,88** [−7,75; 0,0] | **a, b, c: sí** |
| `solo_i` | 152 frente a 151: +0,5 [−3,0; 4,0] | 125 frente a 107: +9,0 [4,0; 14,0] | **`collect_iron`** (p de Holm 0,016) | −3,88 [−7,75; 0,0] | a: no; b: no; c: sí |
| `solo_ii` | 180 frente a 151: +14,5 [9,5; 20,0] | 150 frente a 107: +21,5 [15,5; 28,0] | ninguno | 0,00 [0,0; 0,0] | a, b, c: sí |

**Detalle de la medición:**
- **FourRooms:** 100 episodios por semilla (31 y 32), pareados por semilla de episodio. Con 50 por semilla, en D.5, la
  rama daba +15 y +31.
- **Crafter:**
  - 60 000 pasos por semilla (31–33);
  - `logros_d17_conducta`, pares (`main`, versión), 610–625 episodios pareados por versión;
  - bootstrap de 2000 réplicas, McNemar exacta y Holm entre los 22 logros.
- **Unlock:**
  - 400 episodios por semilla (31 y 32);
  - para `rama`, los datos de D.5;
  - **`solo_i` da los mismos 800 episodios que `rama`:** la cara (ii) no actúa en Unlock, y su −3,9 viene de la cara (i);
  - `solo_ii` da los mismos éxitos que `main` en los 800 episodios: 0 discordantes, aunque los episodios no son idénticos.

### Crafter, como información (las tres semillas, 60 000 pasos)

| | `main` | `rama` | `solo_i` | `solo_ii` |
|---|---|---|---|---|
| Score (31, 32, 33) | 20,66; 22,39; 19,08 | 20,93; 21,24; 20,26 | 20,13; 21,64; 20,14 | 20,85; 22,21; 20,42 |
| Episodios; mediana de vida | 631; 235 | 610; 237,5 | 615; 236 | 625; 238 |
| Razón de Hodges–Lehmann frente a `main` | — | 1,017 | 1,015 | 1,016 |
| `collect_stone` (episodios) | 371 | 371 | 373 | 384 |
| `make_stone_pickaxe` | 173 | 181 | 185 | 179 |
| `place_furnace` | 213 | 224 | 220 | 230 |
| **`collect_iron`** | **29** | **15** | **13** | **21** |
| Muertes: sed, hambre, zombi, flecha | 69, 68, 439, 48 | 86, 62, 404, 53 | 82, 62, 415, 51 | 75, 56, 427, 61 |

**`collect_iron` en la rama:**
- −2,1 puntos [−3,8; −0,5], McNemar p = 0,015 sin corregir y **p de Holm = 0,31**: no cuenta como bajada para (b).
- En `solo_i` la bajada es parecida (−2,4) y pasa Holm (p 0,016); en `solo_ii`, −1,1 y p de Holm 1,0.
- Los eslabones anteriores de la cadena no bajan en ninguna versión.
- La bajada del hierro se asocia sobre todo a la cara (i). Es una lectura de las cifras: la causa no está diagnosticada.

### La regla aplicada

- **`rama` cumple (a), (b) y (c): se fusionan las dos caras.**
- `solo_i` no cumple (a) ni (b).
- `solo_ii` cumple las tres. No hace falta para decidir, porque la rama cumple.

**Lo que va con la fusión** (cuando el autor la autorice; no hay merge en este encargo):
- las caras (i) y (ii);
- B.1;
- B.4, que no tiene interruptor de cara y va encendido en todas las versiones medidas.

**Advertencias:**
- **La prueba animal de la cara (ii) en la celda B, ya sin techo, dio el signo CONTRARIO al previsto:** −2,2 [−2,9; −1,5]
  (alta − moderada). No es solo «pendiente». La cara (ii) se fusiona como **mejora parcial** por la decisión previa del
  autor (DISENO, 1b.D).
- La puerta de la pradera sigue NO cumplida. La eficiencia de la búsqueda va al paso nuevo previsto en 1b.D.

### Cola de reserva: por qué la cara (ii) aleja más en la celda B pero no más con más necesidad

`python datos/evaluacion/fase3_paso1b/fusion/celda_b.py <salida>`, solo con los datos guardados de D.2/D.3 (`fusion/celda_b.json`);
150 vidas por condición, 150 pasos por vida.

| Celda B | Propuestas (ii)b por vida | MOVER | ESPERAR | Casillas distintas | Desplazamiento máx. | Desplazamiento por MOVER |
|---|---|---|---|---|---|---|
| Moderada, rama | 63,4 | 93,7 | 3,1 | 89,1 | 35,2 | 0,376 |
| Alta, rama | 83,8 | 97,4 | 0,6 | 90,8 | 33,0 | 0,339 |
| Moderada, `sin_ii` | 0 | 91,0 | 0,3 | 85,6 | 22,8 | 0,251 |
| Alta, `sin_ii` | 0 | 91,1 | 0,1 | 85,8 | 22,9 | 0,250 |

**Lo medido:**
- Con más necesidad, la cara (ii) propone más (+32 %, porque la probabilidad de ir a la frontera crece con la urgencia,
  `seguir_en_movimiento.py:76`). El individuo se mueve más y espera menos, y pisa más casillas distintas (90,8 frente a
  89,1).
- Pero cada movimiento lo aleja menos del punto de partida (0,339 frente a 0,376).
- Dentro de cada condición, el número de propuestas no se correlaciona con el desplazamiento (r entre −0,11 y 0,24).
- Sin la cara (ii), moderada y alta son iguales.

**Por qué** (el mecanismo sale del código; la geometría de cada vida no la he reconstruido):
- El destino de la cara (ii)b es la frontera más cercana: «la casilla conocida más cercana por el mapa local que linda
  con lo no visto» (`ida/cuerpos/cuadricula/mapa.py:68`).
- En una sala vacía, la frontera más cercana suele estar a un lado o detrás de lo ya visto. Ir siempre a ella rellena el
  entorno cercano: más casillas nuevas y menos distancia.
- Con necesidad moderada, la mezcla con el movimiento de siempre («el vecino más nuevo») deja más tramos rectos, y el
  desplazamiento máximo es mayor.
- La firma de la celda B mide el desplazamiento máximo, así que premia ir lejos y no cubrir. La cara (ii)b hace lo
  segundo.

**Relación con A.1:** en la pradera, la búsqueda de la cara (ii)a mantiene el rumbo y no cubre el entorno del nacimiento.
Aquí, la (ii)b cubre el entorno y no va lejos. Las dos caras no gradúan la distancia con la necesidad. Es un dato para el
paso de la eficiencia de la búsqueda. No se ha cambiado nada.
