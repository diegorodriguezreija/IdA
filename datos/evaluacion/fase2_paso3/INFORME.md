# Fase 2, paso 3 (encargo 30): la memoria episódica. Informe

> Rama `conducta/memoria-episodica`. 19/12/2026. Diseño y predicciones: [`DISENO.md`](DISENO.md).
> **Resultado: cumple todas las puertas.** En la prueba del paso 3, ΔK_R = +1,74 [1,66; 1,83] sobre `main`, con umbral en 1,25; en la variante reservada, +1,72 [1,64; 1,80]. La fase 1 no cambia, y el hito del paso 2 se conserva con las dos memorias encendidas. **Sin fusionar: la fusión es decisión del autor.**

## 1. Qué demuestra

**Una memoria de un solo ensayo, con qué y dónde, y con capacidad por encima de la memoria de trabajo.** Tras comer 2 o 4 cajas y después 5 bolas en otros sitios, IdA vuelve a las cajas correctas. `main` no: las bolas desplazan las cajas de su memoria de trabajo, que guarda 4 entradas.

**No demuestra la recencia.** En la simulación también pasan un almacén sin recencia y una memoria de trabajo de 12 entradas. La recencia se juzga en el paso 4.

## 2. Las puertas, en el orden del encargo

| Punto | Qué | Resultado |
|---|---|---|
| 1 | R0: la especificación del paso 0b no cambia | 160 de 160 vidas idénticas a `main`; `EQUIVALENCIA: OK` |
| 1 | R1: una vida de IdA | Todo a la vista al abrir; 0 aristas no contiguas; 0 correcciones; 0 de 154 fijaciones en el paso de un COMER |
| 1 | R2: 9 sintéticos, 5 réplicas de 120 vidas | Los 18 veredictos esperados, 5 de 5 |
| 2 | Piloto de `main`, 30 vidas | Falla por capacidad: K_R entre −0,03 y 0,10 con sucesos; 1,18 en (2, larga, sin); anulados ≤ 5,8 % |
| 3 | Código y tests | 2444 tests pasan y 1 se omite; ruff y mypy, sin errores |
| 4 | P1, interruptor apagado | `EQUIVALENCIA: OK` |
| 5 | Contadores | La regla actúa donde debe y nunca cambia el umbral (§4) |
| 6 | Identidad de la fase 1, 10 vidas por prueba y semilla | 600 de 600 idénticas a `main`. Solo cambia la prueba del paso 2 |
| 7 | **La prueba del paso 3**, 120 vidas pareadas | **Pasa** (§3) |
| 7 | Ablación, 120 vidas | 120 de 120 idénticas a `main` |
| 8 | Regresión de la fase 1, 30 vidas por condición y semilla | 2160 de 2160 idénticas a las del paso 2 (el código que hoy está en `main`) |
| 8 | **El hito del paso 2, con todo encendido**, 120 vidas | **Pasa (b), (c) y la pendiente** (§5) |
| 9 | Humo | **Cumple** (§6) |
| 10 | Variante reservada 5110–5119, una sola vez | **Pasa** (§7) |

Todas las medidas con IdA llevan plazo lógico 40 y **0 latidos cortados**, con 3 procesos como máximo y sin pytest a la vez. Semillas 31 y 32 salvo que se diga.

**La parada del punto 1.** Con los 4 sucesos vacíos del primer diseño, entre el 26 y el 31 % de las recogidas caducaba antes de la respuesta. El director fijó 0 vacíos en este paso, con un piloto de `main` y antes de escribir el mecanismo. Con 0 vacíos, ninguna de las 2792 recogidas de las celdas cortas en la prueba pasa de 150 latidos (máximo, 110).

## 3. La prueba del paso 3

| K_R | (2, corta, sin) | (2, larga, sin) | **(2, corta, con)** | (2, larga, con) | **(4, corta, con)** | (4, larga, con) | Interferencia proactiva |
|---|---|---|---|---|---|---|---|
| `main` | 1,60 | 1,10 | 0,01 | 0,03 | −0,01 | −0,09 | +0,01 |
| **Rama** | 1,60 | 1,08 | **1,37** | 0,00 | **2,11** | −0,10 | +0,06 |
| Rama, predicho | 1,19 | 1,04 | 1,35 | −0,01 | 2,03 | 0,01 | +0,06 |

- **(b): ΔK_R = +1,74, IC 95 % [1,66; 1,83],** por encima de 1,25 (Wilcoxon, p < 0,01; 118 vidas con las dos celdas válidas). Predicho: +1,68.
- **Validez:** `main` por debajo de 0,25 con sucesos y 1,10 en (2, larga, sin). Anulados, 5,8 % como máximo.
- **En las demoras largas, la rama no recuerda,** como se predijo: lo no consolidado caduca a los 150 latidos. Es lo que debe cambiar el paso 4.
- **Donde falla la predicción:** (2, corta, sin) da 1,60 y se predijo 1,19. `main` da lo mismo, así que es el simulador, que subestima la creencia en las celdas sin sucesos (DISENO, B.6). No afecta a las celdas que deciden.

## 4. El código

- **`Episodios`** (`ida/nucleo/memoria/episodios.py`): cada suceso, con pieza, clase, verbo, posición, latido y resultado (valioso, nulo o dañino). Caduca a los 150 latidos; 256 como máximo.
- **`MemoriaEpisodica`** (`ida/core/memoria/memoria_episodica.py`): su dueño. Lee el juicio que ya hace el Core, sin copiar nada de la memoria de trabajo, y sobrevive al sueño.
- **`Valoracion`:** la activación de una pieza es el máximo de la de trabajo y la episódica. Ninguna estrategia se ha tocado.
- **Dos tests existentes cambian:** comprobaban la conducta «con la memoria apagada» apagando solo la de trabajo. Ahora apagan las dos. Las aserciones son las mismas.

| Contadores (latidos) | Prueba del paso 3 (3 vidas) | Prueba del paso 2 (3 vidas) | Cámara (3 vidas) | Crafter (5000 pasos) |
|---|---|---|---|---|
| Latidos | 16 636 | 4223 | 1410 | 4849 |
| Cambia el valor de una cosa | 751 | 1197 | 311 | 0 |
| Cambia el valor de los lugares | 423 | 828 | 0 | 0 |
| Cambia el lugar elegido | 84 | 78 | 0 | 0 |
| Añade o cambia algo que no se ve | 269 | 812 | 0 | 393 |
| Un suceso no valioso compite | 274 | 273 | 162 | 0 |
| **Cambia el umbral (debe ser 0)** | **0** | **0** | **0** | **0** |
| Sucesos valiosos, nulos y dañinos | 582, 82, 0 | 353, 25, 0 | 365, 12, 0 | 62, 7, 12 |
| Máximo de sucesos guardados | 21 | 22 | 54 | 10 |

El coste no se nota: 18,9 ms por latido en Crafter, frente a 19,4 de `main`.

## 5. El hito del paso 2, con las dos memorias encendidas

Base: IdA con las dos memorias apagadas, en el mismo commit y pareada por vida.

| | `main` (paso 2) | Predicho | **Rama** |
|---|---|---|---|
| (b) ΔK_R | +2,47 | +2,71 | **+2,69, pasa** |
| (c) C_carga | +0,28 | +0,18 | **+0,23** [0,21; 0,26], aparece |
| (c) C_demora | +0,39 | +0,34 | **+0,35** [0,32; 0,37], aparece |
| **Pendiente de (c)**, por unidad de carga | −0,084 [−0,093; −0,074] | −0,030 | **−0,033** [−0,044; −0,022], pasa |
| K_R (1,0) · (1,4) · (1,48) | 0,99 · 0,97 · 1,00 | 0,91 · 0,92 · 1,00 | 0,99 · 0,99 · 1,00 |
| K_R (2,4) · (4,4) · (6,4) | 1,61 · 2,97 · 2,83 | 1,54 · 2,66 · 3,94 | 1,56 · 2,63 · 3,88 |
| Interferencia proactiva | +0,04 | +0,18 | +0,19 |

- **La capacidad limitada se conserva, más suave:** la pendiente es menos de la mitad que en `main`.
- **La bajada está entre las cargas 1 y 4.** Por posición disponible (K_R/k) da 0,99, 0,78, 0,66 y 0,65 con cargas 1, 2, 4 y 6: de la 4 a la 6 casi no baja. La pendiente no lo muestra, porque solo depende de las cargas 2 y 6.
- **La carga 4 empeora** (de 2,97 a 2,63) y la 6 mejora (de 2,83 a 3,88), como se predijo.
- **La interferencia proactiva sube** de +0,04 a +0,19: los recuerdos de ensayos anteriores estorban más.

## 6. El humo (PUERTAS 8.4, modificado)

| Crafter, sin herencia, 20 000 pasos | Score rama | Score `main` | Razón | Logros perdidos |
|---|---|---|---|---|
| 31 | 20,06 | 19,86 | 1,010 | Ninguno |
| 32 | 22,23 | 23,93 | 0,929 | Ninguno |
| 33 | 19,07 | 19,07 | 1,000 | Ninguno |

**MiniGrid** (niveles 1 a 3, semilla 31, 50 episodios, con y sin manual, 30 tareas): los 1500 episodios son idénticos a los de `main`. Este paso no aporta nada a esas tareas.

El humo es un filtro, no una medida de mejora. **No hay ninguna evidencia de que la memoria episódica mejore Crafter.**

## 7. La variante reservada

Semillas 5110–5119, 12 vidas por semilla, rama y `main`, una sola vez. Cambian las clases (la muestra es «bola» y los sucesos, «caja»), la orientación y la demora larga (380 pasos). La regla se escribió antes de medir (`m/variante/REGLA.md`).

| K_R | (2, corta, sin) | (2, larga, sin) | **(2, corta, con)** | (2, larga, con) | **(4, corta, con)** | (4, larga, con) |
|---|---|---|---|---|---|---|
| `main` | 1,54 | 1,11 | −0,00 | −0,01 | 0,04 | −0,07 |
| **Rama** | 1,56 | 1,08 | **1,42** | −0,01 | **2,06** | −0,07 |

- **(b): ΔK_R = +1,72, IC 95 % [1,64; 1,80]: pasa** (p < 0,01; 114 vidas). Casi lo mismo que en desarrollo (+1,74).
- **Validez:** cumple. Anulados, 8,5 % como máximo; 0 latidos cortados.
- **6 de las 120 vidas no cuentan:** IdA nunca probó una de las dos clases en los ensayos previos (4 vidas, la de la muestra; 2, la de los sucesos). Son las mismas vidas en la rama y en `main`, así que no lo causa este paso. En la prueba de desarrollo pasó en 2 de 120.

Las semillas 5110–5119 quedan gastadas.

## 8. La cámara (información)

La cámara no tiene celdas con sucesos: es la prueba del paso 0b, con 120 vidas.

| | `main` | Rama |
|---|---|---|
| K_R con carga 1 (demora 4), 2, 4 y 6 | 0,75 · 1,72 · 4,00 · 4,08 | 0,75 · 1,72 · 4,00 · **6,00** |
| C_carga | −0,04, no aparece | −0,19, no aparece |
| Interferencia proactiva | +0,25 | **+0,62** |
| Anulados | 8,9 % | 1,6 % |

- **La rama acierta siempre con 6:** en la cámara no se ve capacidad limitada. Tampoco se veía en `main`.
- **Explicación probable, sin comprobar:** allí todo está al alcance. En la regla, un recuerdo débil solo pierde frente a la distancia; sin distancia, cualquier activación mayor que 0 basta para ordenar bien.
- **Consecuencia:** la capacidad limitada de la episódica depende de que ir a un sitio cueste. Es un límite de la regla aprobada.

## 9. D18 y D20

| | Antes | Después |
|---|---|---|
| Componentes generales | 78 elementos en el mapa | 79 (+ `MemoriaEpisodica`) |
| Estrategias y piezas propias de un mundo | — | 0 nuevas |
| Parámetros libres | — | 0 nuevos (usa 150 latidos y 256 sucesos, que ya existían) |

**Las tres preguntas de D18:**

1. **Fenómeno y referencia:** la memoria de qué y dónde de un solo ensayo (Clayton y Dickinson, 1998).
2. **Sentido en otro mundo:** sí. La regla usa ids, clases, posiciones y latidos que da cualquier mundo.
3. **Aprende de la experiencia:** sí. Guarda lo vivido y no trae nada programado.

Se atribuye al Core (Memoria).

**Auditoría de generalidad (D20):** los dos ficheros nuevos y el cambio de `Valoracion` no nombran ningún mundo ni ninguna clase (búsqueda en el código y `tests/test_pureza.py`). **Rasgo del arquetipo que lo modula: ninguno.**

## 10. Límites

1. **«Cuándo» es solo recencia.** Ninguna medida de este paso la exige.
2. **Todo se ha medido en un laboratorio propio.** Según la regla del panel (HOJA_MEDIO_PLAZO, 5.0), un mecanismo que no mejora ningún mundo fuera de él es una alarma. Aquí no salta todavía: el panel se mide al cerrar la fase.
3. **La regla de competición se eligió viendo fallar otra en la simulación** (DISENO, B.7). La garantía son la medición y la variante reservada.
4. **Los recuerdos solo actúan sobre lo nutritivo,** como los de la memoria de trabajo. Los sucesos dañinos se guardan y solo cuentan como no valiosos.

## 11. Cómo repetirlo

Desde la raíz. `<árbol>` es la carpeta del código que se mide y `<salida>`, una carpeta temporal.

| Medida | Orden |
|---|---|
| Cualquier lote | `bash datos/evaluacion/fase2_paso3/lanzar.sh <ordenes> <árbol> <salida>`, con las listas de `r/` y `m/` |
| La prueba | `laboratorio_rd.py resumen --prueba respuesta_demorada_sucesos --mundo minigrid --datos <rama> --base <main>` |
| El hito y la pendiente | `fase2_paso2/hito/analiza_hito.py` y `fase2_paso3/pendiente.py` |
| Identidades | `fase2_paso3/identidad.py <a> <b>` |
| Humo | `fase2_paso3/humo.py <rama> <main>` |
| Contadores | `fase2_paso3/contadores.py <salida.json> herramientas/<herramienta>.py …` |

**Árboles:** la rama, `0ed4f2c3`; `main` en la prueba del paso 3, `90caa91b` (el organismo de `main` con el aparato nuevo); `main` en el resto, `eca9ecd7`. La ablación y P1, `0ed4f2c3` con `MemoriaEpisodica.ACTIVA = False`; la base del hito, además con `MemoriaTrabajo.ACTIVA = False`. Estos dos interruptores se cambiaron en un árbol temporal, sin commit. Los datos crudos de R2, la regresión y el humo no se guardan; sus resúmenes, sí.

## 12. Añadidos tras la fusión (19/12/2026)

Fusionado en `main` en `6b837031` (PR 56).

**La cota del almacén no actúa.** El máximo de sucesos guardados en los contadores es 54 de 256, en la cámara; 22 en la prueba del paso 2, 21 en la de los sucesos y 10 en Crafter (§4). Por construcción no pasa de 151: entra como mucho un suceso por latido (`ida/core/memoria/memoria_episodica.py:84`) y salen los de más de 150 latidos (`ida/nucleo/memoria/episodios.py:77`, llamado antes de registrar en `memoria_episodica.py:55`), así que quedan los de edad 0 a 150. Los 256 son una cota de cálculo, no un parámetro efectivo: D18 se cumple.

**Qué está pareado y qué no (F2-14).** Las vidas que no cuentan se excluyen por pares en la puerta (b): una diferencia entra solo si la celda existe en la rama y en la base (`herramientas/laboratorio_estadistica.py:1001`). Las medias por celda (`:987`), la disociación y la interferencia proactiva (`:1007-1009`) se calculan por agente, sin parear, y en este paso son informativas.

**La equivalencia tras la fusión.** `equivalencia.py` da `EQUIVALENCIA: OK` en `6b837031` sin regenerar nada: las referencias de `0dadbe0f` siguen valiendo. En Crafter la memoria episódica guarda sucesos, pero en los 5000 pasos de los contadores (semilla 31) no cambia ninguna elección: 0 latidos en «cambia el lugar elegido» y 0 en «cambia el valor de una cosa». En vidas más largas sí llega a la conducta: en el humo de 20 000 pasos, la Score cambia en las semillas 31 y 32 (§6).
