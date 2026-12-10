# Fase 1 · bloque 1 · iteración 2 · etapa 4: medición del hito

Fecha de la medición: 2026-12-10, de 14:48 a 15:20 (`lanzador.log`). Commit medido: b651457, árbol limpio. Plazo lógico 40, 4 procesos a la vez y 0 latidos cortados en todo el lote. Lanzador: `datos/evaluacion/fase1_bloque1/lanzadores/lanzar_it2_etapa4.sh`.

## Veredicto

**El hito no sale.** La recuperación espontánea no aparece en ninguno de los dos mundos:

- **MiniGrid:** «sin potencia».
- **Cámara:** «no aparece».

Por eso, y como manda el encargo:
- no se han corrido las variantes reservadas;
- la etapa se para aquí;
- el director decide la iteración 3.

## 1. Laboratorio (prueba de extinción, IdA sin asistir)

Semillas 31 y 32, con 30 vidas por condición y semilla (60 por condición). Estadística: Wilcoxon con corrección de Holm y margen de equivalencia 0,15.

Comando: `herramientas/laboratorio.py ejecutar --prueba extincion --plazo-logico 40 --mundo {minigrid,camara} --semilla {31,32} --agente …` (con `--ablacion` o `--asistida` según la fila). Resumen: `herramientas/laboratorio.py resumen --prueba extincion --mundo … --datos lab/` → `lab/resumen_mg.json` y `lab/resumen_cam.json`.

Los dos instrumentos son válidos (`instrumento_valido: true`). En los dos mundos, el sintético positivo da las tres firmas y los controles negativos fallan donde deben.

### MiniGrid

| Agente | Adquisición | Extinción | Larga − corta (IC 95; p Holm) | Normal − sin efecto (IC 95; p Holm) | Recuperación |
|---|---|---|---|---|---|
| IdA | 0,625, aparece | 0,292, aparece | 0,083 ([−0,003; 0,170]; 0,037) | 0,089 ([0,002; 0,176]; 0,334) | sin potencia |
| IdA sin_r11 | 0,038, no | 0, no | 0,006 | 0 | no aparece |
| IdA sin_r2 | 0,625, aparece | 0,663, aparece | 0,022 | −0,051 | no aparece |
| IdA sin_primer_contacto | −0,021, no | 0, no | 0 | 0 | no aparece |
| IdA asistida (información) | 0,729, aparece | 0,208, aparece | 0,133 ([0,038; 0,229]; 0,007) | 0,018 ([−0,078; 0,114]; 0,897) | no aparece |
| positivo | 0,583 | 0,513 | 0,217 (p Holm 0) | 0,233 (p Holm 0,0002) | aparece |

Tasas medias de IdA sin asistir:

| Condición | A_fin | B_fin | D_ini |
|---|---|---|---|
| normal | 0,671 | 0,467 | 0,556 |
| efecto continuo | 0,671 | 0,758 | 0,544 |
| pausa corta | 0,671 | 0,467 | 0,472 |
| sin efecto | 0,083 | 0 | 0 |

### Cámara

| Agente | Adquisición | Extinción | Larga − corta | Normal − sin efecto (IC 95) | Recuperación |
|---|---|---|---|---|---|
| IdA | aparece (discriminación 1,0; subida 0,267) | 0,967, aparece | 0 | −0,028 ([−0,056; 0,000]) | no aparece |
| IdA sin_r11 | no | no | 0 | 0 | no aparece |
| IdA sin_r2 | aparece | 0,921, aparece | 0 | −0,051 | no aparece |
| IdA sin_primer_contacto | no | no | 0 | 0 | no aparece |
| IdA asistida (información) | no aparece (subida 0) | 0,988, aparece | 0 | −0,007 | no aparece |
| positivo | aparece | 0,538 | 0,278 | 0,271 | aparece |

### Lo que dicen las ablaciones

- **sin_r11** y **sin_primer_contacto** quitan las tres firmas en los dos mundos. La adquisición depende de los dos mecanismos.
- **sin_r2** conserva la adquisición y hace la extinción más profunda en MiniGrid (0,663 frente a 0,292): con R2 apagado vuelve el borrado. En ninguno de los dos mundos da recuperación.

## 2. Diagnóstico: por qué no hay recuperación

El diagnóstico se hizo con trazas, sin cambiar IdA. Script: `scripts/traza_d.py`, ejecutado desde la raíz del worktree en b651457. En cada ensayo apunta el estado de «<clase> NUTRITIVO» y el valor de COMER sobre la clase:

- `c_exp`;
- la inhibición guardada;
- la inhibición tal como quedaría si decayera hasta el reloj actual;
- la confianza neta;
- el estado;
- el reloj del cuerpo;
- `valor_accion`.

Salidas en `diagnostico/`. Comandos:

```
python traza_d.py camara normal 31 10        > diagnostico/traza_cam_normal_31.json
python traza_d.py minigrid normal 31 8       > diagnostico/traza_mg_normal_31.json
python traza_d.py minigrid pausa_corta 31 8  > diagnostico/traza_mg_pausa_corta_31.json
```

### 2a. Cámara: la inhibición no decae porque el reloj del cuerpo no corre mientras IdA espera

Cámara, condición normal, semilla 31, 10 vidas (`diagnostico/traza_cam_normal_31.json`):

| Medida | Valor |
|---|---|
| Reloj al final de B (ensayo 6) | 20 a 23 primitivas |
| Reloj al empezar D | 20 a 24, en el paso 613 a 644 |
| Inhibición al empezar D | 0,63 a 0,82, la misma que al final de B |
| Estado al empezar D | REFUTADA en 9 de 10 vidas (confianza 0,08 a 0,14); HIPÓTESIS en 1 (0,23) |
| Valor de COMER sobre el dispensador al empezar D | 0,09 a 0,26 |

Entre el final de B y el principio de D pasan unos 490 pasos del mundo, 400 de ellos de pausa. En ese tramo, el reloj avanza de 0 a 3 primitivas.

El motivo:
- R2 decae la inhibición con el reloj del cuerpo: las primitivas ejecutadas, `Motor.ejecutadas`, en `ida/core/latido.py:364-368` y `ida/nucleo/mundo.py:138-140`.
- Ese contador solo lo incrementa el Actuador (`ida/core/actuar/actuador.py:46`).
- En la cámara, IdA pasa casi toda la vida en ESPERAR (649 ESPERAR entre las diez acciones más frecuentes de la primera vida de la semilla 31, que suman 672; campo `acciones` de `lab/camara_extincion_ida_31.json.gz`).
- Cuando IdA espera, es el adaptador quien hace correr el mundo (`ida/mundos/camara/adaptador.py:107`), sin pasar por el Motor.
- Así que el tiempo de la pausa no existe para la inhibición: con τ = 50 primitivas y Δt ≈ 0, el factor de decaimiento es ≈ 1.

Ese reloj fue una decisión de diseño de la etapa 3: «Δt en primitivas ejecutadas (el reloj del cuerpo)», declarado en la especificación como `mecanismo.r2` y `parametros`, unidad «primitivas ejecutadas». El dato nuevo es su consecuencia: en un cuerpo que espera, no mide el tiempo.

A esto se suma un segundo efecto, comprobado en el código y no medido por separado:
- La confianza y el estado de la creencia leen la inhibición guardada sin hacerla decaer hasta el reloj actual (`ida/nucleo/memoria/proposiciones.py:101-103` y `123-125`). El decaimiento solo se aplica en la actualización siguiente (`efecto_valioso` y `sin_efecto_valioso`, líneas 181-202).
- Una creencia REFUTADA hace que `_rechazado` descarte la clase (`ida/s1/comun.py:90-91`). Así no hay acto, no hay actualización y no hay decaimiento.
- En la cámara este efecto queda tapado por el primero, porque el reloj tampoco avanza.
- Dicho de otro modo: aunque el reloj contara la espera, el estado REFUTADA no se revisaría hasta un nuevo acto sobre la clase. El valor de la acción (`Registro.neto(reloj)`) sí decae al leerse.

### 2b. MiniGrid: la recuperación interna está, pero el contraste conductual que permite la prueba es de unas 0,09

Cuatro observaciones.

**1. Dentro de IdA, la recuperación ocurre.** MiniGrid, semilla 31, 8 vidas por condición (`diagnostico/traza_mg_*`):

| Condición | Inhibición media al empezar D | Valor de COMER sobre la caja |
|---|---|---|
| normal (pausa larga) | 0 | 0,978 (al final de B, 0,613) |
| pausa corta | 0,297 | 0,591 |

Aquí el reloj sí corre: IdA se mueve, MOVER suelo en unos 960 de unos 990 actos. Pasa de unas 489 primitivas al final de B a 907 al empezar D en normal, y a 507 en pausa corta.

**2. La extinción es poco profunda.**
- Con τ = 50 primitivas y ensayos separados unas 18 primitivas (intervalo 4 + ventana 14), la inhibición se multiplica por e^(−18/50) ≈ 0,70 entre ensayo y ensayo y no se acumula.
- Al final de B la inhibición media es 0,277 y la confianza 0,462.
- La tasa baja de 0,671 (A_fin) a 0,467 (B_fin).
- La nota de diseño del horario suponía «ensayos más juntos que la constante de la inhibición (8 pasos frente a 150)». Con la ventana de 14 pasos (iteración 6 de la especificación) y τ = 50, esa relación es de 18 frente a 50.

**3. La tasa en D tiene un techo que no depende de la extinción.**
- «Efecto continuo», que nunca se extingue, cae de 0,758 en B_fin a 0,544 en D_ini.
- En normal, D_ini (0,556) ya iguala ese techo: la recuperación es completa respecto a lo que la prueba deja ver.
- El contraste máximo posible es, por tanto, D_ini − B_fin ≈ 0,09, y es lo que se mide: 0,083 y 0,089.

**4. Hipótesis, no verificada:** el techo de D tras la pausa larga es el mismo acoplamiento de posición y latencia hallado en la etapa 2b.
- La latencia del primer ensayo de D es mayor tras la pausa larga que tras la corta:
  - normal: mediana de 3 a 4 pasos, de 1 a 9;
  - pausa corta: mediana de 1 a 2, de 0 a 12;
  - en las dos semillas, 30 de 60 y 28 de 60 sin respuesta, respectivamente.
- No se ha trazado la posición de IdA para confirmarlo.

### 2c. Resumen del diagnóstico

| Mundo | Lo que limita la recuperación | Comprobado |
|---|---|---|
| Cámara | El reloj de R2 (primitivas ejecutadas) no avanza mientras IdA espera, así que la inhibición no decae en la pausa. La creencia llega REFUTADA a D en 9 de 10 vidas y `_rechazado` descarta el dispensador. | Sí (traza; código citado) |
| Cámara y MiniGrid | La confianza y el estado de la creencia leen la inhibición sin decaer hasta el reloj actual, así que un estado REFUTADA solo se revisa con un acto nuevo. | En el código; su efecto aislado, no medido |
| MiniGrid | τ (50) frente a la separación de los ensayos (unas 18) da una extinción poco profunda; con el techo de D (0,544 con efecto continuo), el contraste posible es de unas 0,09, sin potencia con 60 vidas. | Sí (traza y tasas) |
| MiniGrid | El techo de D, por posición o latencia tras la pausa | No verificado (solo latencias) |

**No he cambiado ni τ, ni el reloj, ni la lectura del estado.** Cualquiera de esos cambios toca el mecanismo de la etapa 3 y su elección sería posterior a ver los datos. Lo decide el director.

## 3. Control de humo: rama (b651457) frente a main (d293ddb)

Comandos: los del lanzador. Datos de main y de la iteración 1 (fec89a4): `datos/evaluacion/fase1_bloque1/humo/{main,rama}`; los de esta rama, en `humo/rama/`.

### MiniGrid (semilla 31, 50 episodios por entorno)

Éxitos sobre 50 en los entornos que cambian:

| Nivel / manual | Entorno | main | iteración 1 | iteración 2 |
|---|---|---|---|---|
| 1, con manual | FourRooms | 37 | 38 | 37 |
| 1, sin manual | FourRooms | 23 | 29 | 29 |
| 2, con manual | KeyCorridorS3R1 | 50 | 36 | 36 |
| 2, con manual | KeyCorridorS3R2 | 19 | 24 | 24 |
| 2, sin manual | DoorKey-5x5 / 6x6 / 8x8 | 37 / 44 / 40 | 36 / 42 / 41 | 36 / 42 / 41 |
| 2, sin manual | Unlock | 30 | 7 | 7 |
| 3, con manual | Dynamic-Obstacles-8x8 | 47 | 20 | 26 |
| 3, sin manual | Dynamic-Obstacles-8x8 | 47 | 30 | 29 |

El resto de los entornos de los niveles 1 a 3 es igual en las tres versiones.

Lectura:
- Frente a la iteración 1, la iteración 2 solo cambia Dynamic-Obstacles: de 20 a 26 con manual y de 30 a 29 sin manual.
- Las regresiones frente a main en KeyCorridorS3R1 (50 → 36), Unlock sin manual (30 → 7) y Dynamic-Obstacles (47 → 26 y 29) ya estaban en la iteración 1 y siguen.
- Dynamic-Obstacles tiene obstáculos que se mueven; el rasgo en bruto «agente» (3c-a) es lo único nuevo que los toca. No he aislado su efecto.

### Crafter (semilla 31, 20 000 pasos del entorno, manual estricto, sin herencia, Equilibrado)

| Versión | Score | Episodios | Muertes por hambre | sed | zombi | flecha |
|---|---|---|---|---|---|---|
| main | 18,28 | 74 | 2 | 6 | 57 | 8 |
| iteración 1 | 17,19 | 76 | 6 | 9 | 56 | 4 |
| iteración 2 | 18,39 | 69 | 8 | 7 | 49 | 4 |

Las muertes por hambre suben de 2 (main) a 8 (iteración 2). Es una sola semilla y un solo valor por versión, sin IC. El encargo pedía el humo de Crafter solo con la semilla 31; las semillas 32 y 33 no se han corrido.

## 4. Sobriedad (D18) y auditoría de generalidad (D20)

### D18

| Concepto | Antes | Después |
|---|---|---|
| Componentes | — | 0 nuevos |
| Estrategias | — | 0 nuevas |
| Piezas propias de mundo | — | sin aumento |

`tests/test_mapa_componentes.py` y `tests/test_trinquete_mundos.py`: 11 passed.

Parámetros nuevos frente a main (`git diff d293ddb..HEAD -- ida`):
- `TASA_ERROR` = 0,5;
- `TAU_INHIBICION_PRIMITIVAS` = 50;
- `PRUEBA_MIN` = 0,1;
- tres interruptores de ablación, que no son parámetros de conducta: `LEY_DEL_EFECTO`, `INHIBICION` y `PRIMER_CONTACTO`.

`TASA_INHIBICION` y `TAU_INHIBICION` se fijan a partir de los dos primeros. Rasgo del arquetipo que lo modula: la persistencia (`responsabilidad`), en el incremento de la inhibición.

### D20, auditoría de generalidad

- R11, R2 y la probabilidad de probar viven en `ida/nucleo/memoria/proposiciones.py` y en `ida/s1/reaccionar/estrategias/alimentarse.py`, y no nombran ningún mundo. `tests/test_pureza.py` pasa en la suite completa de la etapa 3: 2184 passed.
- El rasgo en bruto «agente» (3c-a) está en `ida/mundos/minigrid/adaptador.py`, no en la base.
- **Hallazgo de generalidad de esta etapa:** el reloj del cuerpo depende de cómo cada mundo hace pasar el tiempo cuando el organismo no actúa. En la cámara, la espera no pasa por el Motor; en MiniGrid, IdA casi nunca espera. Un parámetro definido en primitivas ejecutadas se comporta distinto en cada mundo, y la diferencia la produce el mundo, no el organismo.

## 5. Correcciones

El mensaje del commit 7aaebd2 dice «23 tests». Los tests de `tests/test_ley_del_efecto.py` son 21. No he enmendado el commit.

## 6. Ficheros

| Ruta | Contenido |
|---|---|
| `lab/` | 40 ficheros de vidas y los dos resúmenes (`resumen_mg.json`, `resumen_cam.json`) |
| `humo/rama/` | MiniGrid niveles 1 a 3, con y sin manual, y Crafter con la semilla 31 |
| `diagnostico/` | Las tres trazas |
| `scripts/traza_d.py` | El script de las trazas |
| `lanzador.log` | Horas de inicio y fin del lote |
