# F2-19 (encargo 39): el giro entre dos lugares. Informe

> Rama `conducta/giro`. 20/12/2026. Para el director, el revisor y el autor. Diseño, puerta y predicciones: [`DISENO.md`](DISENO.md).
>
> **Resultado: cumple toda la puerta.** IdA deja de quedarse girando entre dos lugares: de 22 de 2861 respuestas a 0 en el hito del paso 2, y de 4 de 2785 a 0 en la prueba del paso 3. La memoria no empeora. Crafter, MiniGrid, la cámara y las pruebas de la fase 1 no cambian en nada. **Sin fusionar.**
>
> **Paso 4:** la potencia predicha cuenta como que **no llega al 80 %** (§7). El autor ha decidido aparcar la consolidación en la fase 2 sea cual sea esa cifra.

## 1. La causa y el arreglo

**Causa.** Una pieza recordada y contigua se valoraba con dos distancias según se viera o no. De espaldas competía como lugar, a distancia 0 (`Valoracion.orden_lugares`, `ida/s1/sentir/valoracion.py:216-219` en `6b837031`). De frente, como cosa, a distancia 1 (`Alimentarse._vale_mas_lejos`, `alimentarse.py:415`). Si otro destino quedaba entre los dos valores, IdA se giraba sin parar.

**Había una segunda vía.** De espaldas, la casilla de la pieza heredaba también el valor de otra pieza situada detrás. Al mirarla, ese valor desaparecía. La descubrió el test de integración, y el diseño se corrigió antes de medir.

**Arreglo,** solo en `Valoracion.orden_lugares`:

1. La casilla de la propia pieza vale lo que la pieza de frente.
2. Si la pieza no se ve, su casilla se recuerda ocupada: no vale lo que haya detrás.

**Test** (`tests/test_giro_entre_dos_lugares.py`): reproduce el caso del encargo 37 con sus valores (0,635, 0,595 y 0,631). En `main` fallan 4 de los 6 casos, los que describen el giro; en la rama pasan los 6.

## 2. La puerta

| | Puerta | Predicho | `main` | Rama | |
|---|---|---|---|---|---|
| G1 | Giro en la prueba del paso 3: ≤ 0,1 % y menor que `main` | 0 o 1 | 4 de 2785 (0,14 %) | **0 de 2787** | Pasa |
| G1b | Giro en el hito del paso 2: ≤ 0,1 % y menor que `main` | 0 a 2 | 22 de 2861 (0,77 %) | **0 de 2863** | Pasa |
| G2 | (b) del paso 3 no inferior, margen −0,10 | −0,02 a +0,03 | +1,745 | +1,765; diferencia +0,020 [0,000; 0,039] | Pasa |
| G3 | Hito, (b) > 1,25 | +2,68 a +2,75 | +2,69 | +2,78 | Pasa |
| G3 | Hito, (c): C_carga y C_demora | Aparecen | +0,23 y +0,35 | +0,22 y +0,32, aparecen | Pasa |
| G3 | Hito, pendiente < 0 | −0,045 a −0,030 | −0,033 | −0,031 [−0,041; −0,021] | Pasa |

120 vidas pareadas por prueba, semillas 31 y 32, plazo lógico 40, 3 procesos como máximo y **0 latidos cortados**. G1b la añadió el autor antes de medir la rama, con datos de `main` ya conocidos.

- **`main` da 22 giros en el hito, no 23.** Las 23 respuestas agotan la ventana, pero una no cumple la definición de giro. En la rama ninguna la agota.
- **Una predicción falló:** (b) del hito sube más de lo previsto, +2,78.
- **No es una mejora demostrada de la memoria.** La diferencia de G2 es pequeña (p = 0,11), y la puerta solo pide no empeorar.

## 3. El giro en cada mundo

| | Giros, `main` → rama | Vidas idénticas | Vidas que cambian sin la condición del giro |
|---|---|---|---|
| Prueba del paso 3 | 4 → 0 | 102 de 120 | 0 |
| Hito del paso 2 | 22 → 0 | 25 de 120 | 0 |
| **Cámara**, 120 vidas | **0 → 0** | 120 de 120 | 0 |
| **Crafter**, 5000 pasos, semillas 31–33 | **0 → 0** | 61 de 61 | 0 |
| Fase 1, 10 vidas por condición y semilla | — | 600 de 600 | 0 |

- **La condición del giro** es un latido en que la regla vieja y la nueva eligen distinto. En las 113 vidas que cambian, la primera decisión distinta cae en uno.
- **En el hito cambian 95 de 120 vidas,** muchas más que las 20 que agotaban la ventana. La mayoría de los giros eran cortos y se resolvían solos.
- **En la cámara** no hay lugares, y en Crafter los recuerdos no entran en el valor de los lugares. Por eso no podía girar por esta causa. Crafter tampoco tiene rachas por ninguna otra.
- **`main` sale idéntica** a los datos guardados del paso 3 (120 de 120 en cada una de las tres pruebas): contar no altera la conducta.

## 4. Regresión, humo y equivalencia

| | Resultado |
|---|---|
| Regresión de lo afectado | Nada que medir: la identidad de la fase 1 es total y ningún latido cumple la condición |
| Humo de Crafter, 31–33, 20 000 pasos | Score 20,06, 22,23 y 19,07, iguales a `main`; 210 de 210 vidas idénticas; ningún logro perdido |
| Humo de MiniGrid, 30 tareas | 1500 de 1500 episodios idénticos |
| Equivalencia | `EQUIVALENCIA: OK` en `main` y en la rama. No hace falta la prueba con el arreglo desactivado |
| Tests | Los de la rama con `main` al día: ver el final de §9 |

**La equivalencia prueba poco aquí.** En `main`, el arnés no tiene ninguna vida en que decida la memoria episódica (F2-16; su arreglo está en la rama aparcada). Lo que demuestra que el cambio es del arreglo es el §3.

## 5. F2-21: los contadores del paso 3

**El 0 de «cambia el umbral» se confirma: la opción B se sostiene.** Estaba entre los contadores que podían quedarse cortos. Se han recontado las mismas vidas en `main`, con la corrección:

| Latidos, antes → recontado | Prueba del paso 3 | Prueba del paso 2 | Cámara | Crafter |
|---|---|---|---|---|
| **Cambia el umbral** | **0 → 0** | **0 → 0** | **0 → 0** | **0 → 0** |
| Cambia el valor de los lugares | 423 → 427 | 828 → 891 | 0 → 0 | 0 → 0 |
| Cambia el lugar elegido | 84 → 84 | 78 → 79 | 0 → 0 | 0 → 0 |
| Cambia el valor de una cosa | 751 → 764 | 1197 → 1331 | 311 → 337 | 0 → 0 |
| Añade o cambia algo que no se ve | 269 → 269 | 812 → 869 | 0 → 0 | 393 → 540 |
| Un suceso no valioso compite | 274 → 274 | 273 → 273 | 162 → 162 | 0 → 0 |

Ninguna conclusión del paso 3 cambia.

## 6. D18 y D20

| | Antes | Después |
|---|---|---|
| Componentes, estrategias y piezas propias de un mundo | — | 0 nuevos |
| Parámetros e interruptores | — | 0 nuevos |

**Las tres preguntas de D18:**

1. **Fenómeno y referencia:** el valor de una fuente descuenta el coste de llegar (Stephens y Krebs, 1986, ya usado en `GANANCIA_NETA`). Ese coste no depende de si se mira.
2. **Sentido en otro mundo:** sí, en cualquiera con posiciones y con recuerdos que compitan.
3. **Aprende de la experiencia:** no añade aprendizaje; corrige cómo se lee lo recordado.

Se atribuye a S1. **D20:** la regla usa posiciones y distancias del cuerpo y no nombra ningún mundo ni clase (`tests/test_pureza.py`). Rasgo del arquetipo que lo modula: ninguno.

## 7. La potencia predicha para el paso 4

**Cuenta como que no llega al 80 %.** Las variantes quedan a ambos lados, y la regla de desempate del director y el revisor (20/12/2026) dice que entonces no llega. Esa regla se escribió después de ver las cifras.

**Lo medido directamente en la prueba del paso 4:** codificación, 100 % (70 210 de 70 210); calma, 35,4 % de los latidos; giro, 460 de 8454 respuestas, todas sin errores hasta ese momento. Nada se ajustó para reproducir +1,267.

| (b) en las largas, 15 000 vidas simuladas | |
|---|---|
| Simulado con el giro | +1,329 |
| Medido | +1,267 |
| Lo que no se explica | 0,062 |
| Simulado sin el giro | +1,375 |
| **Predicción conservadora** | **+1,314** |

**Todas las variantes calculadas,** con 360 vidas:

| Cómo se resta lo no explicado | Wilcoxon unilateral, α = 0,01 | Regla del instrumento (bilateral) | Prueba t unilateral |
|---|---|---|---|
| **La regla fijada en el DISENO:** la misma constante a cada vida | **84,1 %** | 77,7 % | — |
| La misma, recalculada en la comprobación | 84,9 % | 77,0 % | 64,6 % |
| Aciertos perdidos, antes de corregir los escalones de K_R | 36,6 % | 28,7 % | 63,1 % |
| Aciertos perdidos, después de corregirlos | 45,0 % | 35,5 % | 63,4 % |
| Ensayos enteros perdidos, antes de corregirlos | 50,9 % | 39,8 % | 64,5 % |
| Ensayos enteros perdidos, después | No se calculó: se retiró al corregir | — | — |
| Sin restar nada (+1,375) | 99,3 % | 98,4 % | — |

**Sensibilidad de la regla fijada a la media predicha:**

| Media | +1,294 | +1,304 | +1,314 | +1,324 | +1,334 | +1,344 | +1,354 |
|---|---|---|---|---|---|---|---|
| Unilateral | 11,0 % | 27,6 % | 84,1 % | 91,8 % | 91,3 % | 92,5 % | 92,5 % |
| Bilateral | 6,7 % | 19,4 % | 77,7 % | 85,4 % | 87,5 % | 88,1 % | 89,8 % |

**Por qué difieren tanto.** K_R toma pocos valores. Restar una constante mueve muchas vidas a la vez respecto al umbral, y Wilcoxon es sensible a eso. Las comprobaciones son posteriores a la regla fijada. Datos: `potencia/potencia.json`, `robustez.json` y `robustez_antes_de_corregir_escalones.json`.

## 8. Límites

1. **Quedan rachas cortas de giros por otras causas,** previstas en el DISENO (§3), y ninguna agota la ventana de una respuesta. En el hito, con recuerdos que compiten, las de `Alimentarse` bajan de 162 a 31 y la mayor pasa de 79 latidos a 24. Sin recuerdos que compitan apenas cambian (110 → 100).
2. **Con una pieza recordada que se puede pisar,** su casilla no cuenta como paso hacia otra hasta que se ve. No se ha visto en ninguna medida.
3. **Solo hay efecto en el laboratorio.** Ningún mundo del humo cambia.
4. **La pradera no se ha medido.** Entró en `main` durante este encargo. Declara dos necesidades con «nutritivo», como Crafter, así que se espera que no cambie.
5. **Solo semillas de desarrollo** (31 y 32; Crafter, 31–33).
6. **Con la consolidación encendida no se ha medido.** Es donde el giro era más frecuente (5,4 %).

## 9. Cómo repetirlo

Desde la raíz; `G` es `datos/evaluacion/fase2_giro`. Rutas absolutas.

| Medida | Orden |
|---|---|
| Los lotes, en los dos árboles | `bash G/lote.sh <main> <rama> <salida> paso3 hito camara crafter5k fase1_10 humo` |
| G1, G1b, G2 y el giro | `G/puerta.py <salida>/main <salida>/rama <json>` |
| G3 | `fase2_paso2/hito/analiza_hito.py` y `fase2_paso3/pendiente.py`, con la base `fase2_paso3/m/hito/sin_memoria` |
| Dónde empieza cada cambio | `G/identidad_giro.py <main> <rama>` |
| Humo | `fase2_paso3/humo.py <rama> <main>` |
| F2-21 | `fase2_paso3/contadores.py`, con `IDA_RAIZ` en `main` |
| Potencia | `G/potencia/potencia_giro.py` (`mide`, `simula` y `resume`) y `robustez.py`, con una copia de `conducta/consolidacion` (`8243a7b5`) |

**Árboles medidos:** `main`, `6b837031`; la rama, `fbbe7d27`. Después se trajo `main` (`5dd8b485`, con la pradera y documentos); no cambia los paquetes base, `herramientas/` ni el arreglo.

**Tests con `main` al día:** pytest, 2485 pasan y 1 se omite (7:44); ruff y mypy, sin errores.
