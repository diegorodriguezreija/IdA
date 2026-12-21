# Fase 3, paso 1: informe (encargo 44)

> Rama `conducta/buscar`. Mecanismo en `9dac0389` y siguientes; decisiones en DISENO.md, «Decisiones del 21/12/2026». Este informe se completa por partes; la parte F lo cierra.

## Resumen (parte F, 21/12/2026)

**Veredicto: las puertas no se cumplen. F2-15 sigue abierto. No se mide ninguna variante reservada y no hay parte E.** La rama no se fusiona; la decisión sobre ella es del director y del autor.

### Puertas: predicho frente a medido

| Puerta | Predicho (escrito antes de medir) | Medido (desarrollo) | |
|---|---|---|---|
| Celda N, cara (i): firma (sin_i − rama, privado) | «aparece» | +66,1 pasos [58,0; 74,2], 150 vidas | **Pasa** |
| Celda N: saciado − privado en la rama | > 0 | +28,7 [25,2; 32,2] (`main`: −48,5) | Pasa |
| Celda B, cara (ii): firma (alta − moderada, desplazamiento máximo) | «aparece» | +0,13 [−0,25; 0,51], «no aparece» | **No pasa** |
| Pradera, mediana de vida ≥ 600, sin manual | 400–700 (≥ 600: 40 %) | 269 (`main` 269) | **No pasa** |
| Pradera, mediana de vida ≥ 600, con manual | 450–800 (≥ 600: 55 %) | 359 (`main` 269) | **No pasa** |
| Pradera, rama − ablación, límite inferior > 100, sin manual | Pasa si la puerta 1 pasa | +87,1 [43,0; 134,4] | **No pasa** |
| Lo mismo, con manual | Ídem | +88,8 [30,8; 150,9] | **No pasa** |
| Firma de cada cara en la pradera, con la otra encendida | «aparece» | (ii): aparece sin y con manual; (i): aparece sin manual, 0 con manual (todo probado) | Pasa (la (i), solo sin manual) |

### Lo que hacen las dos caras

- **Cara (i), acercarse a lo nuevo cuando falta algo:**
  - En el laboratorio quita la neofobia que `main` tiene con hambre: con privación, el acceso pasa de 84,5 a 7,2 pasos.
  - En la pradera sin manual: más acercamiento (+0,17), más conversión y menos latencia (−59 pasos); beben 110 de 300 vidas, frente a 37.
  - Con manual no actúa.
- **Cara (ii), buscar cuando no hay nada con valor a la vista:**
  - En la pradera, la parte (a) baja «no hacer nada» de 0,53 a 0,23 (sin manual) y de 0,45 a 0,21 (con manual), y menos vidas no ven nunca el agua (124 → 89 y 114 → 85).
  - En el laboratorio de MiniGrid, la parte (b) actúa más con más hambre (64,6 y 87,8 veces por vida), pero no aleja más: el desplazamiento está cerca del techo de la sala en las dos condiciones.
- **Juntas:** +87 pasos de vida media sin manual y +89 con manual. La mediana sin manual sigue en 269: la mayoría muere aún de sed el primer día (180 de 300 vidas).

### Contadores

- **Cara (ii):** 0 propuestas con peligro presente y 0 con un destino recordado.
- **Cara (i):** 17 propuestas con peligro presente, en 5 vidas de la pradera. No mira la alarma de `Supervivencia`; está en D.4.

### Regresión

- **Cumple:**
  - el laboratorio (veredictos de la fase 1, del hito y del paso 3 iguales a `main`; la cámara, idéntica);
  - Crafter (humo: razones 0,978, 1,002 y 0,965; ningún logro perdido);
  - ajedrez y Snake (idénticos).
- **No cumple C.4 en MiniGrid:** DoorKey-5x5 sin manual −7,0 puntos (la excepción de F1-8) y Unlock sin manual −7,0, con 100 episodios cada una.
- **Predicciones que fallan:**
  - KeyCorridor: −2,5 y −3,0, frente a +2 a +8 predicho;
  - Crafter: no sale ninguno de los dos signos; suben las muertes por sed (23 → 30) y por hambre (16 → 20).
- **Sube FourRooms:** +16 con manual y +31 sin manual.

### Equivalencia

Con las dos caras apagadas, `EQUIVALENCIA: OK`: todo el cambio es del paso.

### D18 (sobriedad) y D20 (generalidad)

- **D18, antes → después:**
  - Componentes: sin cambios;
  - estrategias: sin cambios;
  - piezas propias de mundo: sin cambios (`tests/test_trinquete_mundos.py` pasa);
  - parámetros numéricos nuevos: 0 (el umbral 0,3 ya existía y queda nombrado una vez, como `UMBRAL_NECESIDAD`, en `ida/sistemas/motivacion.py`);
  - un método nuevo en `Definicion` (`agotable_para`, identidad por defecto);
  - tres interruptores de ablación.
  - Rasgo del arquetipo que lo modula: ninguno.
- **D20, auditoría de generalidad:**
  - Las dos caras leen solo piezas generales: el impulso con su `rasgo` de `Necesidad`, la `Apetencia`, la alarma de `Supervivencia`, `Verbo.ESPERAR` en los verbos y la frontera del cuerpo. No nombran ningún mundo (`tests/test_pureza.py` pasa).
  - En los mundos sin necesidades con rasgo no se activan: ajedrez y Snake son idénticos.
  - El registro nuevo de la pradera (A.4) está en `ida/mundos/pradera/` y ningún paquete de `ida` lo lee.

### Límites

- Todo lo medido es de desarrollo (pradera 31–33; laboratorio y MiniGrid 31–32). No se ha gastado ninguna semilla reservada.
- La celda B no distingue moderada de alta porque el desplazamiento se acerca al techo de la sala en 150 pasos. Cambiar la medida ahora sería reinterpretar; se deja como observación para el diseño siguiente.
- En los sintéticos de la pradera, la separación «solo (ii) − ninguna» en (i)a no llega a 4 de 5 réplicas (2 de 5; las demás, «sin potencia»).
- En MiniGrid, la regresión de 7 puntos con 100 episodios está en el orden del error de muestreo; la regla de C.4 era un umbral sin IC.
- El daño de zombis y la distancia al agua en Crafter no se miden: la herramienta no los da.

### Posibles siguientes pasos (para el director; no aplicados)

1. Que la cara (i) respete la alarma de `Supervivencia`, como la (ii).
2. Una celda B con más espacio o más pasos, o con otra medida escrita antes de medir.
3. Por qué la mayoría de las vidas sin manual aún muere de sed a los 269 pasos aunque busque: 89 de 300 no ven nunca el agua, y de las que la ven, no todas beben. Sin diagnosticar.

## Parte C: comprobaciones rápidas (21/12/2026, semilla 31, datos en `c/`)

1. **R1 con el mecanismo:** 0 latidos cortados, nivel fijo, posiciones contiguas en las 6 condiciones. N privado: acceso a los 8 pasos (`main`: 38), con la cara (i) 5 veces y la (ii)b 19; N saciado, igual que `main` (47; ninguna cara); N medio, 18 (`main`: 14).
2. **Celda B, 5 + 5 vidas:** desplazamiento máximo 19–23 con hambre moderada y 23–25 con alta (alta − moderada: +3, 0, +5, +2, 0); `main` daba la misma trayectoria en las dos (R1: 26 y 26). La cara (ii)b propone 58–71 veces (moderada) y 84–93 (alta) en 150 pasos.
3. **Pradera sin manual (31000–31004):** 31000 bebe por primera vez (17 tragos) y vive 394 pasos (`main`: 269, sed); las otras 4 siguen muriendo de sed a los 269 pasos; 2 de ellas (31002, 31003) no ven nunca el agua, como en `main`. «No hacer nada» sin nada a la vista: 0,16–0,27.
4. **Pradera con manual (31000–31004):** la misma duración que en `main` (269, 319, 269, 269, 394), con la cara (ii)a actuando de 56 a 173 veces por vida. Las muertes caen en tiempos fijos (269 sin beber, 394 sin comer), así que la duración igual no significa trayectoria igual.
5. **Contadores:** 0 propuestas con peligro presente (≥ 0,3) y 0 con destino recordado, en las 26 vidas.
6. **Un fallo de implementación, corregido antes de esta versión:** «algo con valor a la vista» miraba el rasgo `nutritivo`, que en la pradera comparten el agua y las bayas; con sed y bayas a la vista, la búsqueda quedaba bloqueada (31000 con manual: 3 propuestas). Ahora usa la satisfacción por necesidad, como `Alimentarse._comestible`; con test. Los datos de la primera vuelta no se conservan en el repositorio.
7. **La cara (i) en el laboratorio también actúa en la sala vacía de la celda B (5 veces por vida):** IdA se acerca a probar la pared, que no ha probado nunca (en `main` también la probaba al alcance: «COMER pared»).
8. **Sin problema de diseño a la vista:** las dos caras actúan, las condiciones se respetan y no se corta ningún latido. Sigo con la parte D.

## Parte D.1: sintéticos con réplicas de 150 vidas (21/12/2026, datos en `d1_150/`)

Decisión 3 del 21/12/2026: 5 réplicas de 150 vidas; margen de las firmas binarias ±0,10. Pradera: semillas 31–33, 50 vidas cada una, `sem_vida = s·1000 + 50r + v`. Laboratorio: semillas 31–32, 75 vidas cada una, réplica r con k = 75r + 1 … 75r + 75. Comando: `datos/evaluacion/fase3_paso1/d1_150/lanzar_d1.sh` y, después, `sinteticos_pradera.py veredictos` y `lab_paso1.py veredictos` sobre cada carpeta (`veredictos.json`).

**Laboratorio (celdas N y B):** los 8 sintéticos (positivo, como `main`, constante y azar en cada celda) dan el veredicto esperado en 5 de 5 réplicas. Criterio cumplido.

**Pradera:** 22 de las 23 casillas con predicción dan el veredicto esperado en 5 de 5 réplicas. La que falla es la separación «solo (ii) − ninguna» en (i)a (índice de acercamiento, sin manual): se esperaba «no aparece» y salen 2 de 5. Las otras 3 réplicas dan «sin potencia» (medias 0,087, 0,083 y 0,028; el IC de la réplica 0 es [0,013; 0,160], p = 0,018, n = 44). **No sale «aparece» en ninguna réplica**, así que no hay firma cruzada. Pero el criterio de 4 de 5 **no se cumple en esta casilla**. Es la casilla que DISENO (D.4, información de las 5 réplicas de 30 vidas) ya señalaba como la de más riesgo: la búsqueda lleva hacia el agua y sube algo el índice de acercamiento.

Consecuencia para la lectura de la parte D.4: la firma (i)a de la pradera se lee solo con la otra cara apagada («solo (i) − ninguna») y con ella encendida («las dos − solo (ii)»). Que (ii) sola también mueva (i)a algo menos de 0,1 queda como límite del aparato.

Información: vida mediana por réplica, sin manual: ninguna 269 (×5); solo (i) 269 (×5); solo (ii) 269, 269, 269, 337, 269; las dos 275,5–367,5. Con manual: solo (ii) y las dos 294,5–387,5. Buscador 479–664,5. σ de las diferencias de vida «las dos − ninguna»: 300,5 sin manual y 336,0 con manual (750 pares); n para detectar una media de 100 con α = 0,05 y potencia 0,8: 71 y 89 vidas.

## Partes D.2 y D.3: línea base y pruebas animales del laboratorio (21/12/2026, datos en `d23/`)

Comando: `bash d23/lote.sh d23/ordenes_d23.txt <logs>` (48 órdenes: celdas N y B, 3 condiciones cada una, 4 ablaciones, semillas 31 y 32, k = 1…75; 150 vidas por casilla). Análisis: `analiza_d.py lab <datos> d23/analisis.json`. 3600 vidas, **0 latidos cortados**.

**Línea base (D.2).** `main` se mide como la ablación `sin_ambas` (las dos caras apagadas). Comprobado con vidas de `main` (D.2b, datos en `d2b/`): el mismo lanzador (`lab_paso1.py` y `ablacion.py` copiados a un árbol de `origin/main`, 945a3572, donde los interruptores no existen y `aplicar` solo pone atributos que nadie lee), las 6 condiciones, semillas 31 y 32, k = 1…74: **888 de 888 vidas idénticas** a las de `sin_ambas` de la rama en todos los campos salvo los tiempos y los contadores de caras.

Medias por casilla (150 vidas; N: latencia de acceso al comedero, en pasos; B: desplazamiento máximo, en casillas). Entre llaves, cuántas veces por vida actúa cada cara:

| Ablación | N saciado | N privado | N medio | B moderada | B alta | B saciado |
|---|---|---|---|---|---|---|
| ninguna (rama) | 35,9 | 7,2 {i 5,0; ii_b 13,4} | 17,3 {i 11,8} | 23,1 {ii_b 64,6; i 5,0} | 23,2 {ii_b 87,8; i 5,0} | 23,4 |
| sin_i | 35,9 | 73,3 {ii_b 18,9} | 24,3 {ii_b 1,6} | 23,5 {ii_b 61,2} | 23,1 {ii_b 80,3} | 23,4 |
| sin_ii | 35,9 | 7,2 {i 5,0} | 17,3 {i 11,7} | 21,6 {i 4,7} | 21,8 {i 4,8} | 23,4 |
| sin_ambas (= `main`) | 35,9 | 84,5 | 24,2 | 20,6 | 20,6 | 23,4 |

**Celda N, cara (i): pasa.** La firma, como ablación pareada en privado (sin_i − rama), es +66,1 pasos, con IC 95 % [58,0; 74,2]. Veredicto: «aparece» (margen 10). En saciado la diferencia es exactamente 0. Saciado − privado: en `main` −48,5 [−57,9; −39,2] (con hambre llega más tarde: la neofobia gana); en la rama +28,7 [25,2; 32,2]. Predicho (C.2): saciado − privado > 0 en la rama. Medido: +28,7, «aparece». La corrección de C.2 para `main` («llega antes privada», de una sola vida de R1: 38 frente a 47) no se sostiene con 150 vidas: en `main`, privada llega más tarde. La cara (ii)b actúa en N privado (13,4 veces por vida) pero, sola, apenas acerca (73,3 frente a 84,5).

**Celda B, cara (ii): no pasa.** La firma (alta − moderada, desplazamiento máximo) en la rama es +0,13, con IC [−0,25; 0,51]: «no aparece» (margen ±2). Las ablaciones también dan «no aparece» (sin_ii +0,21; sin_i −0,37; sin_ambas 0). Predicho: la firma en la rama «aparece» y en las ablaciones no. **La puerta de la prueba animal de la cara (ii) falla.**

Por qué, en lo que muestran los datos:
- La cara actúa más con más hambre (ii_b: 64,6 veces por vida en moderada y 87,8 en alta), pero el desplazamiento no lo refleja.
- La medida está cerca de su techo en esta sala: saciado, sin ninguna cara, ya da 23,4 (p90 28), y la rama, 23,1–23,2 en las dos condiciones. La cara sube el desplazamiento frente a la ablación (moderada 23,1 frente a 21,6; alta 23,2 frente a 21,8), pero igual en las dos.
- En 150 pasos y con un interior de 29 × 29, `SeguirEnMovimiento` (que ya mueve a IdA sin necesidad) y la frontera llevan al mismo radio. La gradación por la urgencia (probabilidad u) solo cambia cuántos latidos van a la frontera, no cuán lejos se llega.
- Secundaria, como información: casillas distintas, 91,1 en moderada y 96,3 en alta (rama), frente a 84,5 y 84,5 (`main`).

Esto no se reinterpreta: la firma escrita antes de medir no aparece.

Por la cola de reserva, **no se mide la variante reservada de la celda B (5140–5149)**. Por DISENO C.3 («si una cara falla, no se fusiona»), la cara (ii) no puede fusionarse con esta prueba. La cara (i) solo podría fusionarse sola si la puerta de vida se cumple con ella sola (ablación sin_ii en D.4), y la decisión es del director.

## Parte D.4: puerta de la pradera en desarrollo (21/12/2026, datos en `d4/`)

Semillas 31–33, k = 0…99 (`sem_vida = s·1000 + k`; 300 vidas por condición, el tamaño de C.3), 3 lobos, reposición 60, 3000 pasos, plazo lógico 40. 2400 vidas, **0 latidos cortados**. Comando: `bash lote.sh d4/ordenes_d4.txt <logs>` (`ida_pradera.py`). Análisis: `analiza_d.py pradera <datos> d4/analisis.json`.

### La puerta: no se cumple

| | Predicho (C.5) | Rama: mediana de vida | Ablación (`sin_ambas`): mediana | Rama − ablación: media e IC 95 % (bootstrap estratificado, 10 000, semilla 42) | Puerta 1 (≥ 600) | Puerta 2 (límite > 100) |
|---|---|---|---|---|---|---|
| Sin manual | 400–700 (600 o más: 40 %) | **269** | 269 | +87,1 [43,0; 134,4] (σ_d 406) | no | no |
| Con manual | 450–800 (600 o más: 55 %) | **359** | 269 | +88,8 [30,8; 150,9] (σ_d 527) | no | no |

La rama vive más que `main` en media (+87 y +89 pasos; los dos IC excluyen el 0), pero no lo bastante: la mediana sin manual no se mueve de 269 (la muerte por sed del primer día). Por la cola de reserva, **no se mide la variante reservada de la pradera (6010–6019)**, y la parte E no se hace.

### Vida por ablación (300 vidas cada una)

| Ablación | Sin manual: mediana / media | Bebe | Nunca ve el agua | «No hacer nada» sin nada a la vista | Causas (sed / hambre / lobo / fin) |
|---|---|---|---|---|---|
| ninguna (rama) | 269 / 373,3 | 110 | 89 | 0,230 | 180 / 48 / 64 / 8 |
| sin_i | 269 / 284,0 | 44 | 99 | 0,233 | 215 / 20 / 62 / 3 |
| sin_ii | 269 / 302,1 | 64 | 121 | 0,514 | 200 / 30 / 67 / 3 |
| sin_ambas (`main`) | 269 / 286,2 | 37 | 124 | 0,528 | 217 / 17 / 62 / 4 |

| Ablación | Con manual: mediana / media | Bebe | Nunca ve el agua | «No hacer nada» | Causas (sed / hambre / lobo / fin) |
|---|---|---|---|---|---|
| ninguna (rama) | 359 / 605,0 | 195 | 85 | 0,210 | 174 / 75 / 32 / 19 |
| sin_i | 359 / 610,4 | 195 | 85 | 0,210 | 173 / 76 / 32 / 19 |
| sin_ii | 269 / 515,7 | 160 | 114 | 0,446 | 195 / 67 / 22 / 16 |
| sin_ambas (`main`) | 269 / 516,2 | 160 | 114 | 0,449 | 196 / 66 / 22 / 16 |

Lo que se ve frente a C.5 (sin manual): beber pasa de 37/300 a 110/300 (predicho: de 3/30 a ≥ 15/30, es decir ≥ 150/300; no se alcanza); nunca ver el agua, de 124 a 89 (predicho ≤ 50/300; no se alcanza); «no hacer nada», de 0,53 a 0,23 (predicho < 0,35; se cumple). Con manual: «no hacer nada» de 0,45 a 0,21 (predicho < 0,30; se cumple); nunca ver el agua, de 114 a 85 (predicho ≤ 40; no se alcanza). Con más vidas que beben, sube la muerte por hambre (sin manual 17 → 48; con manual 66 → 75): ahora el primer día se sobrevive más a la sed y se muere después de hambre, a los 394 pasos (DISENO, D.4: 394 = bebe pero no come).

### Firmas de cada cara (pareadas por vida; margen binario ±0,10)

- **Cara (ii), las dos maneras (sin manual y con manual; con la otra cara encendida y apagada):** aparecen (ii)a («no hacer nada» sin nada a la vista: −0,28 a −0,30 sin manual y −0,24 con manual), (ii)b (diferencia en ρ entre urgencia y radio: +0,51 a +0,58 sin manual y +0,40 con manual) y (ii)c (menos vidas que nunca ven el agua). Firma de la cara en la pradera: **aparece**.
- **Cara (i), sin manual:** aparecen (i)a (acercamiento +0,17 y +0,18), (i)b (conversión) e (i)c (latencia −58,6 y −41,4 pasos) con la otra cara encendida y apagada. **Con manual no hace nada** (diferencia exactamente 0 en todas las medidas): con el manual todo está probado, como preveía D.4 de DISENO. Firma de la cara en la pradera sin manual: **aparece**.
- **Separación:** (ii) no mueve (i)a («ninguna − sin_ii» y «sin_i − sin_ambas»: «no aparece» las dos, sin y con manual). (i) no mueve (ii)a («no aparece» en las cuatro). Cruzadas que sí aparecen: (i) baja algo «nunca ve el agua» con (ii) encendida (IC [0,013; 0,054]) y sube algo el radio con (ii) apagada (+0,058); (ii) sube la conversión (i)b. DISENO ya dejaba que (i)b y (i)c se movieran también con (ii).

### Contadores

- Propuestas por cara en las 300 vidas de la rama: sin manual, (ii)a 35 403 e (i) 1016; con manual, (ii)a 37 998 e (i) 148. La parte (b) de la cara (ii) no actúa en la pradera (deja esperar): 0.
- **Con destino recordado: 0.**
- **Con peligro presente (alarma ≥ 0,3): 17**, en 5 vidas (9 sin manual, 8 con manual). Las 17 son de la cara (i), no de la búsqueda: comprobado volviendo a vivir esas vidas (`d4/peligro_por_cara.py`; p. ej. 32035 sin manual: 4 propuestas de (i) con peligro 0,99 y sed). **La cara (ii) no propone nunca con peligro presente: 0.** La cara (i) filtra lo peligroso del objeto al que se acerca (`alimentarse.py:337-338`), pero no mira la alarma de `Supervivencia`. En el Tribunal compite con la huida; no he medido si alguna de esas 17 propuestas ganó. Una de las 5 vidas (32034, con manual) muere por un lobo a los 260 pasos. Es el riesgo 3 de C.6, y no se corrige en este paso: la puerta ya no se cumple.
- Tiempo hasta la siguiente comida (redefinido en A.4): mediana 30 pasos en la rama y en `main`, sin y con manual (n = 536 y 268 sin manual; 1358 y 1006 con manual).

## Parte D.6: equivalencia (21/12/2026, salidas en `d6/`)

`herramientas/equivalencia.py` contra la base vigente (sin regenerarla):

- **Con los interruptores encendidos (la rama, información):** `EQUIVALENCIA: FALLA`, como se esperaba de un paso de conducta (`d6/equivalencia_on.txt`). Cambian Crafter (las dos semillas de 3000 pasos: p. ej. causas de muerte, sed 2 → 1 y zombi 11 → 12 en una de ellas), la vida del laboratorio (1150 diferencias; en el primer ensayo la muestra se alcanza en 6 pasos en lugar de 34), y las invariancias del mínimo, archivos y Crafter (primer latido distinto: 138, 263 y 99–106). **Ajedrez y Snake: OK** (idénticos).
- **Con los tres interruptores apagados (`Alimentarse.ACERCARSE_A_LO_NUEVO`, `Explorar.BUSCAR_POR_NECESIDAD` y `SeguirEnMovimiento.BUSCAR_POR_NECESIDAD` = False, en el árbol de trabajo, sin commit, y restaurados después):** **`EQUIVALENCIA: OK`** (31h legado y laboratorio idénticos; mínimo, archivos, Crafter, ajedrez y Snake, OK; `d6/equivalencia_off.txt`). Todo el cambio de conducta pertenece a las dos caras del paso. El resto del paso (`Definicion.agotable_para`, el registro de la pradera y los contadores) no cambia la conducta.

## Cola de reserva

Las puertas de la cara (ii) en el laboratorio y de la pradera fallan (D.3 y D.4), así que se hace la cola de reserva.

### R2: visitas en vano recordadas, en los datos del cierre de la fase 2 (21/12/2026, `r2/`)

El registro guardado del cierre (`datos/evaluacion/fase2_cierre/datos/pradera/{rama,ablacion}/pradera_600x.json.gz`, una fila por latido con el paso, la posición y las primitivas) **sí lo permite**. La pradera es determinista dada la semilla de vida y las primitivas, así que se reproduce cada vida con el entorno actual, que ya parte las visitas en vano (A.3 de DISENO: recordado = visto antes en esta vida y fuera de la vista al empezar el recorrido).

Comprobación:
- las 600 vidas se reproducen con la misma posición en cada paso;
- en las 600 coinciden con lo guardado las visitas en vano, las bayas comidas y las vueltas a lo recordado;
- en 4 filas el número de primitivas no cuadraba con el avance del paso, y la posición siguió coincidiendo.

Comando:
```
.venv\Scripts\python.exe datos/evaluacion/fase3_paso1/r2/vano_recordado.py datos/evaluacion/fase2_cierre/datos/pradera r2/vidas.json
.venv\Scripts\python.exe datos/evaluacion/fase3_paso1/r2/vano_recordado.py resumen datos/evaluacion/fase2_cierre/datos/pradera r2/vidas.json r2/resumen.json
```

| | Visitas en vano | Recordadas | No recordadas | Proporción recordada |
|---|---|---|---|---|
| Rama del cierre (300 vidas, 6000–6009) | 31 | 0 | 31 | 0,0 |
| Ablación (300 vidas) | 20 | 0 | 20 | 0,0 |

Rama − ablación, por 100 pasos despierta, por bootstrap estratificado por semilla (10 000 réplicas, semilla 42):
- recordadas: 0, con IC [0; 0];
- no recordadas: +0,0080, con IC [+0,0020; +0,0145] y 22 pares distintos.

El aumento de visitas en vano del cierre (+0,0079 [+0,0021; +0,0144], INFORME_PANEL, §6.1) es entero de visitas a arbustos **no recordados**: arbustos a la vista al empezar el recorrido o nunca vistos antes. Ninguna es una vuelta a un arbusto recordado que estaba vacío. La diferencia con el IC del cierre en el tercer decimal viene del generador del bootstrap (no es el mismo código).

## Parte D.5: regresión (21/12/2026, datos en `d5/`)

110 órdenes, rama (`conducta/buscar`, árbol limpio) frente a `origin/main` (945a3572, en un árbol aparte), con las mismas herramientas y semillas (`d5/ordenes_d5.txt`). Todas con plazo lógico 40: **0 latidos cortados** en las 110.

### Laboratorio (fase 1, hito y paso 3)

**Identidad** (`identidad.py`, `d5/identidad.txt`): 1290 de 2760 vidas idénticas.
- **La cámara, toda idéntica:** extinción, extinción con elección (10 y 60 vidas), olvido, instinto y apetito, semillas 31 y 32.
- **MiniGrid, distinta:** la cara (i) y la parte (b) de la (ii) actúan en el laboratorio de MiniGrid.

Veredictos, con `laboratorio.py resumen` y `laboratorio_rd.py resumen` sobre cada carpeta (`d5/res/{rama,main}/*.txt`):

| Prueba | Criterio (C.4) | `main` | Rama | |
|---|---|---|---|---|
| Extinción con elección, MiniGrid, 60 vidas (31 y 32), IdA y sin R2 | Los mismos veredictos | ida: adquisición, extinción y recuperación «aparece»; sin R2: recuperación «no aparece» | Iguales | **Cumple** |
| Lo mismo en la cámara | Los mismos | Vidas idénticas | Vidas idénticas | **Cumple** |
| Fase 1 a 10 vidas en MiniGrid (extinción, elección, instinto, olvido) | Información | — | Mismos veredictos en las cuatro | Igual |
| Hito de la fase 2, paso 2 (`rd`, 60 vidas, 31 y 32) | Los mismos veredictos | c «aparece», π «aparece», pendiente pasa (−0,031) | c «aparece», π «aparece», pendiente pasa (−0,036) | **Cumple** |
| Fase 2, paso 3 (`rds`, 60 vidas, 31 y 32) | Los mismos | π «aparece» (0,063), b corta y larga sin veredicto | π «aparece» (0,056), b igual | **Cumple** |

La línea «INSTRUMENTO: NO VALE» de `resumen` sale igual en `main` y en la rama: esas carpetas no tienen los sintéticos que el resumen pide para validar el instrumento. No es un efecto del paso.

### MiniGrid (`d5/minigrid.txt`; éxitos de 100 episodios por tarea en el humo, semillas 31 y 32 con 50 cada una; 200 en el panel)

**Criterio de C.4: «ninguna tarea baja más de 5 puntos». No se cumple en dos tareas sin manual:**
- **DoorKey-5x5 sin manual: 47 de 100 (rama) frente a 54 de 100 (`main`), −7,0 puntos.** Es la excepción de F1-8, que C.4 vigila en particular: «si baja, F1-8 empeora y se para».
- **Unlock sin manual: 41 frente a 48, −7,0.**

Con 100 episodios, el error típico de una tasa cercana al 50 % es de unos 5 puntos. No hay IC, porque C.4 fijó un umbral y no una prueba. Por la regla escrita, las dos cuentan como **regresión**.

El resto:
- **Suben:** FourRooms, 92 frente a 76 con manual y 82 frente a 51 sin manual (+16 y +31). Es la búsqueda por necesidad en salas grandes.
- **Cambian menos de 5 puntos:** KeyCorridorS3R2 −3 (nivel 2, con manual); DoorKey-6x6 sin manual +3.
- **Episodios idénticos:** las demás tareas con manual.
- **Panel** (200 episodios por tarea):
  - KeyCorridorS3R2, 67 frente a 72 (−2,5);
  - KeyCorridorS3R3, 46 frente a 52 (−3,0);
  - BlockedUnlockPickup, 0 y 0;
  - UnlockPickup y ObstructedMaze-1Dl, 200 de 200 en los dos (episodios idénticos).
- **Predicción de C.5 para KeyCorridor:** +2 a +8 puntos. **Medido: −2,5 y −3,0. La predicción falla.**
- **Humo de PUERTAS 8.4** (más de 20 puntos de bajada): ninguna tarea; no para.

### Crafter (humo de PUERTAS 8.4 modificado: semillas 31–33, 20 000 pasos del entorno, `d5/humo_crafter.txt` y `d5/crafter_dos_signos.txt`)

- **Score, rama frente a `main`:**
  - semilla 31: 19,61 frente a 20,06 (razón 0,978);
  - semilla 32: 22,27 frente a 22,23 (1,002);
  - semilla 33: 18,41 frente a 19,07 (0,965).
  
  Ninguna baja del 80 %; ningún logro que `main` consigue en 3 o más episodios desaparece. **Cumple el humo.**
- **Vida:** 217 episodios frente a 210; mediana 240 frente a 236,5 pasos; razón de Hodges–Lehmann (todos los pares, sin IC) 1,005.

  C.4 pedía 230 000 pasos por semilla; el encargo fijó el humo modificado de 20 000. La razón se da como información, no como el juicio de C.4.
- **Predicción de dos signos (C.5)** (muertes sumadas en las 3 semillas):

  | Causa de muerte | Rama | `main` |
  |---|---|---|
  | Sed | 30 | 23 |
  | Hambre | 20 | 16 |
  | Zombi | 149 | 152 |
  | Flecha | 15 | 15 |
  | Esqueleto | 0 | 1 |

  - El signo «mejora» (menos muertes por sed y hambre) **no aparece**: suben las dos.
  - El signo «empeora por los zombis» tampoco aparece: las muertes por zombi bajan en 3.
  - Lo que se ve es un tercer patrón: más muertes por necesidad, con un número de búsquedas de sed parecido (441 frente a 463) y un porcentaje de pasos con sed alta parecido.
  - El daño de zombis por vida y los pasos a más de 8 casillas del agua **no están en la salida de `evaluar_crafter.py`** y no se han medido.
  - Con 20 000 pasos por semilla, ninguna de estas diferencias tiene IC.

### Ajedrez y Snake

Idénticos en la equivalencia (D.6: `ajedrez: OK`, `snake: OK`, con los interruptores encendidos).

### R1: los logros de Crafter del cierre de la fase 2 (21/12/2026, `r1/`)

- **Herramienta** (commit propio, `f960c96d`): `logros_d17_conducta` en `herramientas/resumen_evaluacion.py` compara los 22 logros con N ≥ 1 pares de semillas base distintas. Usa el mismo bootstrap estratificado, la misma McNemar exacta y la misma Holm, y no da veredicto de la Score.
- **`evaluar_d17_conducta` no cambia:** usa el mismo núcleo, y sus 9 tests pasan igual.
- **Test nuevo** (`tests/test_d17_conducta.py::test_logros_con_n_pares_como_evaluar_d17`): con 3 pares da los mismos logros que `evaluar_d17_conducta`, acepta 7 y 2 pares, y rechaza semillas repetidas, una lista vacía y los JSON con menos de 100 000 pasos.

**Cálculo con los datos guardados del cierre**: 7 pares, semillas 125–131, rama frente a ablación, 5513 episodios pareados, 2000 réplicas, semilla 42. Comando:
```
.venv\Scripts\python.exe datos/evaluacion/fase3_paso1/r1/logros_cierre.py datos/evaluacion/fase2_cierre/datos r1/logros_cierre.json
```
La tabla completa está en `r1/logros_cierre.md`.

- **Un logro cambia con p de Holm < 0,05: `place_stone` baja**, de 58,7 % a 57,9 % (−0,82 pp, IC [−1,31; −0,33]; b = 59, c = 104; p de Holm 0,0116). Por la regla de D17, un logro que baja lleva su diagnóstico. Ese diagnóstico pertenece al cierre de la fase 2 y **no lo he hecho**: queda pendiente.
- Los otros 21 no cambian según Holm. `collect_stone` (−0,67, p de Holm 0,082) y `make_iron_pickaxe` (−0,15, 0,43) tienen IC que no incluyen el 0, pero no pasan Holm.
- Esto completa el punto 5 de INFORME_PANEL, §6, que no se calculó porque la herramienta exigía 3 pares.
