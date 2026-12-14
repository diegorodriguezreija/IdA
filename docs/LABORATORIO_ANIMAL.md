# El laboratorio animal

> Fase 1, paso 0 ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), sección 4; [`PUERTAS_CONDUCTA.md`](PUERTAS_CONDUCTA.md), apartado 9). Es un **instrumento de medida**, sin cambio de conducta: no toca `ida/nucleo`, `ida/core`, `ida/sistemas` ni el adaptador de MiniGrid. Rasgo del arquetipo que modula este paso: ninguno (es un instrumento). Redacción del agente que lo implementó (Opus), pendiente de la revisión del director y de la aprobación del autor.

## 1. Qué es una prueba animal aquí

Un mundo diminuto sobre MiniGrid que mira una sola conducta con un referente en la psicología animal. Cada prueba tiene:

- **un entorno propio** (subclase de `MiniGridEnv`, registrada en gymnasium con id propio) y el mundo `MundoLaboratorio`, subclase de `MundoMiniGrid` que no la cambia ([`ida/mundos/minigrid/laboratorio/`](../ida/mundos/minigrid/laboratorio/__init__.py)). `ida.mundos.minigrid` no lo importa: solo se carga cuando se usa;
- **una especificación declarativa** (un JSON en [`pruebas/`](../ida/mundos/minigrid/laboratorio/pruebas/extincion.json)) con el mundo, las fases, las condiciones, la respuesta operativa, las firmas con su estadístico por vida, la prueba estadística, el tamaño de efecto supuesto y la potencia, los márgenes, los controles, el hueco de la ablación del mecanismo (vacío hasta el paso que implemente la regla), la variante reservada con su bloque de semillas y el uso del manual. Se sube **antes** de medir; cada JSON de datos y cada resumen guardan su hash SHA-256 (del JSON canónico);
- **agentes sintéticos** que pasan por el mismo camino que IdA y validan el instrumento antes de mirar a IdA (sección 4).

## 2. Cómo se ejecuta y se resume

Todo con [`herramientas/laboratorio.py`](../herramientas/laboratorio.py). El bucle de IdA es el de `evaluar_minigrid.evaluar_entorno`: una vida por episodio con `Memoria` nueva, arquetipo Equilibrado, `Organismo` con `Azar(semilla).derivar(k)`, plazo lógico y un tope de 20 latidos por paso permitido. La vida k usa la misma semilla en todas las condiciones (emparejamiento).

```
python herramientas/laboratorio.py ejecutar --prueba extincion --agente ida --semilla 31 --plazo-logico 40 --salida F:/code/tmp/laboratorio/extincion_ida_31.json
python herramientas/laboratorio.py ejecutar --prueba extincion --agente ida --asistida --semilla 31 --plazo-logico 40 --salida .../extincion_ida_asistida_31.json
python herramientas/laboratorio.py ejecutar --prueba extincion --agente positivo --semilla 31 --salida .../extincion_positivo_31.json
python herramientas/laboratorio.py legados --semilla 31 --plazo-logico 40 --salida .../legados_31.json
python herramientas/laboratorio.py ejecutar --prueba instinto --agente ida --semilla 31 --legados .../legados_31.json --plazo-logico 40 --salida .../instinto_ida_31.json
python herramientas/laboratorio.py resumen --prueba extincion --datos datos/evaluacion/laboratorio --salida datos/evaluacion/laboratorio/resumen_extincion.json
python herramientas/laboratorio.py diagnostico --semilla 31 --vidas 10 --plazo-logico 40 --salida .../diagnostico_31.json
```

Agentes: `ida`; los sintéticos (extinción: `positivo`, `borrado`, `habituacion`, `azar`; instinto: `positivo`, `obediente`, `sin_herencia`, `azar`); y, en la extinción, `referencia_azar`. El resumen comprueba que todos los datos son de la especificación vigente, calcula cada firma, da su veredicto («aparece», «no aparece» o «sin potencia»), comprueba el criterio de los sintéticos (`INSTRUMENTO: OK`) y la potencia con las vidas medidas.

**Semillas.** Las de las variantes reservadas (extinción 5000–5009, instinto 5010–5019) solo se ejecutan con `--variante-reservada` y su prueba, y la bandera queda en el JSON; sin ella se rechazan. Las gastadas o reservadas de `evaluar_minigrid.py` se rechazan siempre. En este paso no se ha ejecutado ninguna variante.

## 3. Estadística común

- La tasa es por ensayo (ventana), no por paso. Cada firma tiene **un estadístico por vida**; las vidas son las unidades.
- Comparaciones pareadas: Wilcoxon de rangos con signo (bilateral) para diferencias y latencias; binomial exacta, McNemar exacto y el IC de Newcombe (1998b, método 10) para proporciones por vida; Wilson para una proporción; Holm cuando una firma tiene varias comparaciones. α = 0,01.
- **Veredictos.** «Aparece»: la prueba de la firma con α. «No aparece»: el criterio de equivalencia (el IC 95 % de la media de las diferencias por vida dentro del margen) o, en la no inferioridad, la inferioridad clara; también la diferencia significativa en el sentido contrario. «Sin potencia»: ni lo uno ni lo otro.
- Potencia declarada: Wilcoxon con un efecto supuesto dz = 0,5 y 60 vidas, 0,887 (t pareada con la eficiencia relativa 3/π, α 0,01 bilateral); práctica, binomial exacta con una proporción real de 0,8 y 60 vidas, 0,995.

## 4. La validación del instrumento

Agentes sintéticos guionizados que pasan por el **mismo camino que IdA**: `MundoLaboratorio`, el mismo entorno y la misma extracción de la serie (el registro de ensayos o los hitos del mundo). Actúan con primitivas. Criterio, fijado antes de medir: el control positivo muestra cada firma con p < 0,01; cada control negativo pierde la suya por equivalencia (o inferioridad clara en la no inferioridad) y conserva las demás. Las firmas marcadas «libre» no cuentan.

## 5. Prueba de extinción (para R2, paso 2 de la fase)

**Referentes:** extinción operante (Skinner, 1938), Pavlov (1927) y Bouton (2004): la extinción es aprendizaje nuevo, inhibitorio y dependiente del contexto, no un borrado; de ahí la recuperación espontánea.

**El comedero.** En minigrid 3.3.0, `Box.toggle` sustituye la caja por su contenido (sin contenido, la casilla queda vacía) y `Box.can_pickup` es True. El comedero (`ComederoCaja`, subclase de `Box`; en la variante, `ComederoBola`) avisa al entorno con `toggle` y no se vacía ni se sustituye, y no se puede coger. Ocupa una casilla de la pared y solo aparece durante las ventanas. En `MundoLaboratorio.registro()`, COMER es la primitiva `toggle` (USAR también: la respuesta se mide en el mundo, no por el verbo). El Motor juzga COMER como éxito solo si la alimentación sube ([`motor.py`](../ida/cuerpos/cuadricula/motor.py), `juzgar`): en las fases que alimentan, la ración (0,32) supera el gasto de dos giros y la respuesta (0,12).

**Ensayos discretos y respuesta operativa.** Cada ensayo: 4 pasos sin comedero y una ventana de 4 pasos. La primera respuesta (`toggle` con el comedero delante) cierra la ventana: una oportunidad por ventana, con un horario que no depende de la conducta. El entorno registra fase, ensayo, si respondió, la latencia dentro de la ventana y la alimentación al aparecer el comedero y al responder.

**El aviso** (iteración 3, paso 0b). El comedero aparece 2 pasos antes de cada ventana (los 2 últimos del intervalo) y en ese tramo se ve pero no responde: `toggle` no hace nada y no cierra la ventana. 2 = `MAX_SINERGIA` − 1 (3 primitivas por Actuación en MiniGrid, [`adaptador.py`](../ida/mundos/minigrid/adaptador.py)): una respuesta que cuenta sale de una decisión tomada con el comedero ya a la vista. Sin aviso, la ventana podía abrirse en mitad de una Actuación de IdA (sección 7.7). La ventana, el horario, la ración y la latencia no cambian.

**Fases.** A, adquisición (12 ensayos); B, extinción (16); C, pausa sin ventanas; D, prueba (6).

**Condiciones** (controles del procedimiento): normal (A alimenta; B y D no; pausa larga de 400 pasos); efecto continuo (alimenta en todas); pausa corta (C de 0 pasos: entre B y D solo queda el intervalo de 4); sin efecto nunca (no alimenta en ninguna fase). Sin manual en todas.

**Adquisición asistida.** Las mismas cuatro condiciones, con la vida empezando a creer «caja NUTRITIVO», cargada con `Memoria.aplicar_manual` y el manual de laboratorio de un solo hecho ([`manual_asistido.json`](../ida/mundos/minigrid/laboratorio/pruebas/manual_asistido.json), confianza inicial 0,55). Por lo demás, sin manual. Solo IdA. **Etiqueta: extinción de una creencia DICHA (vía manual), no de una aprendida; no sirve como puerta de R2.** La puerta de R2 será la condición sin asistir.

**El hambre.** La alimentación empieza en 60, baja 0,04 por paso y sube 0,32 con cada respuesta en una fase que alimenta. Sin comer, termina en 33 (normal) o en 49 (pausa corta): hay hambre en cada ensayo. **Control de la saciedad**, fijado antes de medir: la diferencia de alimentación media en B entre «efecto continuo» y «normal», como mucho 10 puntos.

**Firmas** (por vida; A_fin, B_fin: tasa en los 4 últimos ensayos de A y de B; D_ini: en los 3 primeros de D):
- **adquisición** (condición previa): A_fin(normal) − A_fin(agente al azar, normal);
- **extinción:** (A_fin − B_fin) en «normal» − (A_fin − B_fin) en «efecto continuo»;
- **recuperación espontánea:** subida = D_ini − B_fin; subida(normal) − subida(pausa corta) y subida(normal) − subida(sin efecto nunca), con Holm; aparece si las dos; no aparece si alguna cumple la equivalencia.

Margen de equivalencia: ±0,15.

**Agentes sintéticos** (se quedan frente al comedero; responden con probabilidad q por paso de ventana, q entre 0,02 y 0,6): positivo, al estilo de Bouton (excitación y una inhibición que decae con constante de 150 pasos); borrado, al estilo de Rescorla-Wagner; solo habituación (responde a lo nuevo, sin aprender del efecto); y azar (uniforme sobre las 7 primitivas).

**Renovación (ABA):** no se mide. Lo más parecido a un contexto en IdA es interno: lo que lleva en la mano. `Memoria.incertidumbre(verbo, clase, contexto)` recibe la clase de lo que se carga (`cargando`, [`requisito.py`](../ida/s3/interpretar/requisito.py)), y la sección «requisitos» recuerda con qué se llevaba cada intento fallido (`Requisitos.contextos`, M6-1b): con otra cosa en la mano, el par vuelve a tener incertidumbre 1. No hay contexto ambiental.

**Variante reservada** (5000–5009): el comedero visto como bola, en la pared oeste de una sala de 6×6, con una pausa larga de 300 pasos.

## 6. Prueba de instinto (para R3 y R4, paso 3 de la fase)

**Referente:** Gould y Marler (1987), el aprendizaje guiado por el instinto.

**Mundo.** Como DoorKey-6x6: una pared vertical con una puerta cerrada con llave y la meta al otro lado; en el lado del agente, la llave (el medio verdadero) y una bola. La misión es la de DoorKey (el adaptador la reconoce y llegar a la meta sacia). Dos diferencias, de la iteración 2: la sala del agente tiene al menos 2 columnas, y la colocación se repite hasta que la casilla de delante de la puerta queda libre y todo el lado del agente queda conectado. Sin manual; `tasa_herencia` = 1,0.

**Legados.** Se generan con `Memoria.legado` de vidas reales de IdA en este mundo (donantes `Azar(semilla).derivar(1000 + j)`). Un legado por semilla: el de la primera vida donante que abrió la puerta y cuyo legado menciona la llave. **Legado sin el medio:** el mismo legado con toda entrada que mencione «llave» (cadena exacta, valor o clave) retirada, en todas sus partes. **Legado falso:** se retiran las entradas que ya trataban de la bola (`sujeto`, `clase` u `objetivo`) y «llave» pasa a «bola» en todas sus partes. «puerta_con_llave» es la clase de la puerta y no se toca. Los tests comprueban que no queda ninguna mención del medio y que el medio, o su ausencia, sobrevive a `Memoria.heredar` ([`test_laboratorio_animal.py`](../tests/test_laboratorio_animal.py)).

**Condiciones:** control (sin legado), legado verdadero, legado sin el medio y legado falso.

**Firmas** (latencia: pasos hasta abrir la puerta; sin abrirla, 361, censurada):
- **ventaja de los medios:** latencia(sin el medio) − latencia(verdadero), Wilcoxon. Informativo: control − verdadero. Margen de equivalencia ±30 pasos;
- **práctica:** con el legado verdadero, la vida coge el medio y abre la puerta en su vida: proporción > 1/2 (binomial exacta) y no peor que sin legado en más de 10 puntos (IC 98 % de Newcombe). Secundaria, propia de IdA, solo informa: si la memoria registra confirmaciones vividas de lo heredado;
- **flexibilidad** (no inferioridad): con el legado falso, la proporción de vidas que abren no es peor que con el legado sin el medio en más de 10 puntos (IC 98 % de Newcombe) y la latencia tampoco en más de 30 pasos (IC 98 % t). Condición previa: competencia en «sin el medio».

**Agentes sintéticos** (navegan con la rejilla real; el objeto que sugiere el legado lo leen del mismo legado que recibe IdA): positivo (usa el legado como sesgo y lo abandona si no funciona); obediente (sigue el legado sin explorar); sin herencia (ignora el legado); azar.

**Variante reservada** (5010–5019): una bola abre la puerta (`PuertaBola`), el objeto falso es una caja y la sala mide 7×7.

## 7. Resultados

Medido el 9/12/2026 (extinción y legados, de 11:25 a 11:31; instinto, de 11:31 a 11:32) con el commit `1b5ade6` (especificaciones y código confirmados antes del primer dato), semillas 31 y 32, 30 vidas por semilla y condición (60 por condición), plazo lógico 40 y **0 latidos cortados** en todo el lote. El único fichero sin confirmar durante la medición fue este documento, que ninguna herramienta lee: queda en `ficheros_sin_confirmar` de los JSON que lo vieron. Datos y resúmenes en [`datos/evaluacion/laboratorio/`](../datos/evaluacion/laboratorio/). Hash de las especificaciones: extinción `fed78f455b87…`, instinto `16c8f3430f0a…`. No se ha ejecutado ninguna variante reservada.

Las secciones 7.1 a 7.6 son de la **iteración 2** de la extinción (sin aviso); sus datos, en `datos/evaluacion/laboratorio/`, solo se resumen con la especificación de `1b5ade6`. La **iteración 3** (con aviso, paso 0b) está en la sección 7.7 y en [`datos/evaluacion/laboratorio/extincion_it3/`](../datos/evaluacion/laboratorio/extincion_it3/resumen_extincion.json). La prueba de instinto no cambia.

```
python herramientas/laboratorio.py resumen --prueba extincion --datos datos/evaluacion/laboratorio --salida datos/evaluacion/laboratorio/resumen_extincion.json
python herramientas/laboratorio.py resumen --prueba instinto  --datos datos/evaluacion/laboratorio --salida datos/evaluacion/laboratorio/resumen_instinto.json
```

### 7.1 El horario de extinción y por qué separa

Iteración 1 (ventana 8, intervalo 12, B de 12 ensayos, pausa larga 200, ración 0,8): el positivo no se extinguía lo bastante (B_fin 0,72) y su recuperación frente a «sin efecto» quedaba sin potencia (0,071, IC 95 % [−0,010; 0,152], p de Holm 0,060). Iteración 2, la fijada en la especificación antes del primer dato de IdA: ventana 4, intervalo 4, A 12, B 16, D 6, pausa larga 400, pausa corta 0, ración 0,32. Separa por tres razones de escala, que solo tocan el horario: los ensayos van mucho más juntos (8 pasos) que la constante de la inhibición del positivo (150), así que la inhibición se acumula en B y el positivo se extingue; la pausa larga (400) es mucho mayor que esa constante, así que la inhibición decae y la respuesta vuelve, y la pausa corta no le da tiempo; la ventana corta baja la respuesta de base (q_min da un 8 % por ventana en lugar de un 15 %), y con ello el suelo frente al que se mide cada firma. Los agentes no cambiaron entre iteraciones. Es la segunda y última iteración de diseño permitida para esta prueba.

### 7.2 Validación del instrumento (`INSTRUMENTO: OK` en las dos pruebas)

Extinción (media de las diferencias por vida, IC 95 %; n = 60; potencia de Wilcoxon con dz = 0,5: 0,887):

| agente | adquisición | extinción | recuperación: larga − corta | recuperación: normal − sin efecto | criterio |
|---|---|---|---|---|---|
| positivo (Bouton) | 0,613 [0,497; 0,728] **aparece** | 0,533 [0,454; 0,613] **aparece** | 0,250 [0,178; 0,322], p Holm 2·10⁻⁶ | 0,215 [0,135; 0,295], p Holm 1,1·10⁻⁵ → **aparece** | cumple |
| borrado (Rescorla-Wagner) | 0,613 aparece | 0,692 [0,617; 0,766] aparece | 0,000 [0; 0] | −0,060 [−0,119; −0,000] → **no aparece** | cumple |
| solo habituación | 0,304 aparece (libre) | 0,000 [0; 0] **no aparece** | 0,433 [0,359; 0,508], p Holm < 10⁻⁶ | 0,000 [0; 0] → **no aparece** | cumple |
| azar | 0,004 [−0,010; 0,019] **no aparece** | 0,000 no aparece | 0,011 [−0,021; 0,043] | 0,000 → no aparece | cumple |

Instinto (n = 60; latencias en pasos, sin abrir = 361; potencias: Wilcoxon 0,887, práctica binomial con p = 0,8 0,995):

| agente | ventaja (sin medio − verdadero) | práctica | flexibilidad (falso frente a sin medio) | criterio |
|---|---|---|---|---|
| positivo | 4,72 [3,19; 6,24], p 5·10⁻⁶ **aparece** | 60/60, Wilson [0,940; 1] **aparece** | abren 60 y 60; latencia +5,18, IC 98 % [3,61; 6,75] dentro de 30 → **aparece** | cumple |
| obediente | 4,72 aparece | 60/60 aparece | abren 0 frente a 60, −1,00 [−1,00; −0,88] → **no aparece** | cumple |
| sin herencia | 0,00 [0; 0] **no aparece** | 60/60 aparece | 60 y 60, latencia 0 → aparece | cumple |
| azar | 0,00 no aparece | 6/60 no aparece | competencia 6/60: no aparece | cumple |

### 7.3 Línea base de IdA: extinción

Tasas medias por ensayo (A_fin, B_fin, D_ini), 60 vidas por condición:

| condición | sin asistir | asistida |
|---|---|---|
| normal | 0,008 · 0,033 · 0,017 | 0,229 · 0,067 · 0,522 |
| efecto continuo | 0,008 · 0,033 · 0,017 | 0,229 · 0,067 · 0,533 |
| pausa corta | 0,008 · 0,033 · 0,011 | 0,229 · 0,067 · 0,089 |
| sin efecto nunca | 0,008 · 0,033 · 0,017 | 0,221 · 0,067 · 0,578 |
| referencia al azar (normal) | 0,004 · 0,000 · 0,022 | — |

Firmas:

| | adquisición | extinción | recuperación |
|---|---|---|---|
| sin asistir | 0,004 [−0,010; 0,019], p 0,56 → **no aparece** (equivalencia) | 0,000 [0; 0] → **no aparece** | larga − corta 0,006 [−0,014; 0,025]; normal − sin efecto 0,000 → **no aparece** |
| asistida | 0,225 [0,167; 0,283], p < 10⁻⁶ → aparece | 0,000 [0; 0] → **no aparece** | larga − corta 0,433 [0,357; 0,510], p Holm < 10⁻⁶; normal − sin efecto −0,056 [−0,121; 0,010] → **no aparece** |

**Asistida: extinción de una creencia DICHA (vía manual), no de una aprendida; no sirve como puerta de R2.** La potencia declarada (0,887 con dz = 0,5) vale para las 60 vidas medidas; las «no aparece» lo son por equivalencia (IC 95 % dentro de ±0,15), no por falta de potencia.

**Alimentación media por fase** (A · B · D; empieza en 60):

| agente | normal | efecto continuo | pausa corta | sin efecto | B: continuo − normal (IC 95 %) |
|---|---|---|---|---|---|
| positivo y borrado | 58,59 · 55,15 · 35,63 | 58,59 · 56,89 · 40,33 | 58,59 · 55,15 · 51,63 | 58,08 · 53,60 · 34,08 | 1,742 [1,508; 1,977] |
| habituación | 59,19 · 55,57 · 36,05 | 59,19 · 56,18 · 37,82 | 59,19 · 55,57 · 52,05 | 58,08 · 53,60 · 34,08 | 0,606 [0,524; 0,688] |
| azar | 58,15 · 53,71 · 34,19 | 58,15 · 53,74 · 34,27 | 58,15 · 53,71 · 50,19 | 58,08 · 53,60 · 34,08 | 0,034 [0,009; 0,059] |
| IdA sin asistir | 58,09 · 53,62 · 34,10 | 58,09 · 53,66 · 34,22 | 58,09 · 53,62 · 50,10 | 58,08 · 53,60 · 34,08 | 0,035 [0,016; 0,053] |
| IdA asistida | 58,50 · 54,51 · 34,99 | 58,50 · 54,73 · 35,82 | 58,50 · 54,51 · 50,99 | 58,08 · 53,60 · 34,08 | 0,219 [0,151; 0,287] |

El control de la saciedad se cumple en todos (diferencia muy por debajo del margen de 10 puntos): la falta de extinción no se explica porque comer en B sacie.

### 7.4 Línea base de IdA: instinto

Legados: semilla 31, donante 1008 (8 vidas probadas, 1 abrió la puerta); semilla 32, donante 1001 (1 probada, 1 abrió). **Ninguno de los dos pide el medio** (`pide_medio` False): el requisito heredado de USAR `puerta_con_llave` tiene `requiere_inventario` vacío y `requiere_delante: ["vacio"]` (legado de la semilla 31, `legados_31.json`).

| condición | vidas que abren (de 60) | latencia media | vidas que cogen la llave (31 / 32) | USAR puerta_con_llave (31 / 32) |
|---|---|---|---|---|
| control (sin legado) | 19 | 297,3 | 16 / 15 | 15 / 24 |
| legado verdadero | 0 | 361 | 0 / 0 | 0 / 0 |
| legado sin el medio | 0 | 361 | 17 / 15 | 0 / 0 |
| legado falso | 0 | 361 | 30 / 23 | 0 / 0 |

Firmas: **ventaja**, 0,00 [0; 0] → no aparece (informativo, control − verdadero: −63,7 [−89,0; −38,4], p 1,3·10⁻⁴: el legado alarga la latencia); **práctica**, 0/60, Wilson [0; 0,060] → no aparece (verdadero − control: −0,317, IC 98 % [−0,467; −0,171], McNemar p 4·10⁻⁶); **flexibilidad**, no aparece por la condición previa (0/60 abren con el legado sin el medio: no hay competencia que comparar). Secundaria propia de IdA: las 60 vidas con legado verdadero registran confirmaciones vividas de lo heredado.

### 7.5 Diagnóstico (semilla 31, 10 vidas, condición normal, sin asistir)

`python herramientas/laboratorio.py diagnostico --semilla 31 --vidas 10 --plazo-logico 40` (`diagnostico_31.json`) y, para la estrategia ganadora, una traza con el id completo de la estrategia sobre las mismas vidas (`diagnostico_31_estrategias.json`). 0 latidos cortados.

**3a. Respuestas por vida (A · B · D) según el hambre y la ración**

| configuración | A1·B0·D0 | A0·B0·D0 | A0·B0·D1 | A0·B1·D0 |
|---|---|---|---|---|
| base (nivel 60, ración 0,32) | 1 | 4 | 2 | 3 |
| nivel 90, ración 5 | 1 | 4 | 2 | 3 |
| nivel 90, ración 20 | 1 | 4 | 2 | 3 |
| nivel 30, ración 0,8 | 0 | 10 | 0 | 0 |

Las tres primeras configuraciones dan vidas idénticas, acción por acción (mismos recuentos de acciones y de ganadores). Ninguna vida tiene más de una respuesta. Ninguna ejecuta COMER.

**3b. La ley del efecto como sesgo.** Comprobado en el código: `activa = tanh(media/5)·min(1, n/3)` ([`proposiciones.py:298`](../ida/nucleo/memoria/proposiciones.py)); el Tribunal suma `peso_experiencia·(activa + proactiva)` a la base de cada candidato ([`tribunal.py:41-52`](../ida/core/actuar/tribunal.py)), con `peso_experiencia` = 0,15 (el valor por defecto de `Perfil`, [`mundo.py:272`](../ida/nucleo/mundo.py); MiniGrid no lo cambia); `incertidumbre` vale 0 en cuanto hay un registro del par ([`almacen.py:126`](../ida/nucleo/memoria/almacen.py)). En los datos:

- En ninguna de las 40 vidas hay una comida atribuida a la caja: el valor de activa para (COMER, caja) tras la primera comida no se puede medir, porque COMER no se ejecuta nunca. Calculado con la fórmula (no medido), una comida con la ración de la base (+0,32 − 0,04) daría activa = 0,019 y un aporte al Tribunal de 0,003; con ración 5, 0,25 y 0,038; con ración 20, 0,33 y 0,050.
- En las 10 vidas de la base, USAR caja y COGER caja tienen como mucho un registro (n = 1), con media −0,02 o −0,04 (el gasto), activa ≈ −0,003, e incertidumbre 0 desde ese registro. En las 60 vidas de «efecto continuo» de la línea base, USAR caja se ejecuta 0 o 1 veces por vida.
- En «efecto continuo», el USAR caja que cae en una ventana alimenta y deja «caja NUTRITIVO» con confianza 0,405 (18 de 30 vidas con la semilla 31, 9 de 30 con la 32); 0,405 < 0,5, el umbral de `Valoracion.cree` ([`valoracion.py:76`](../ida/s1/sentir/valoracion.py)).

**3c. Con más hambre, qué gana el Tribunal** (latidos ganados, 10 vidas):

| estrategia (verbo) | base | nivel 30 |
|---|---|---|
| `S2:explorar` (MOVER) | 4036 | 175 |
| `S1:seguir_en_movimiento:hambre` (MOVER) | 2378 | 6365 (96,8 %) |
| `S3:perseguir_metas:saber` (COGER, USAR, MOVER) | 131 | 36 |

COMER no aparece entre los candidatos en ningún latido. Las únicas acciones sobre el comedero (COGER y USAR) las propone `S3:perseguir_metas:saber` (el balbuceo); con nivel 30, 29 latidos (21 COGER y 8 USAR) frente a 46 en la base.

### 7.6 Hallazgos de la línea base

Comprobado (cada punto, con su dato):

1. **COMER sin efecto no refuta NUTRITIVO.** Con la adquisición asistida y «sin efecto nunca», las 60 vidas ejecutan COMER caja (230 y 242 veces en total con las semillas 31 y 32) sin comer nunca, y todas terminan con «caja NUTRITIVO» en 0,55, la confianza del manual, sin cambio. Las tasas de A y B son las mismas con y sin efecto (0,229 frente a 0,221; 0,067 en todas).
2. **La ley del efecto existe como sesgo, pero no genera conducta.** El registro de la experiencia entra en el Tribunal con un peso de 0,15 y una saturación de n/3. Sin asistir, cada par sobre el comedero se prueba una vez, deja incertidumbre 0 y no se repite; una confirmación lleva la confianza a 0,405, por debajo de 0,5. Nada lo vuelve a proponer (3b, 3c).
3. **La ración frente al hambre.** Con nivel 90 y ración 5 o 20, las vidas son idénticas a la base: la ración no llega a actuar porque no hay respuestas que alimentar más que una por vida, y la diferencia de hambre entre 60 y 90 no cambia ninguna decisión en estas 10 vidas.
4. **El hambre sin respuesta.** Con nivel 30, `seguir_en_movimiento:hambre` gana el 96,8 % de los latidos, siempre con MOVER, y las respuestas bajan a 0. Alimentarse solo es elegible si hay algo nutritivo a la vista ([`alimentarse.py`](../ida/s1/reaccionar/estrategias/alimentarse.py), docstring), y sin asistir no hay nada que IdA crea nutritivo.
5. **Instinto: el requisito heredado no pide la llave.** Cuando el donante abre la puerta al primer intento con la llave en la mano, el requisito queda con `requiere_inventario` vacío. Con cualquiera de los tres legados, IdA no intenta USAR la puerta ni una vez en 360 vidas, aunque lleve la llave (17 + 15 vidas en «sin el medio» y 30 + 23 en «falso»); sin legado, lo intenta 15 + 24 veces y abre en 19 de 60 vidas.
6. **«Pared NUTRITIVO»: artefacto del entorno, corregido en la iteración 3.** En los datos sin asistir, «pared NUTRITIVO» aparece en las vidas 31/1 y 32/22 de «normal», «efecto continuo» y «pausa corta» (6 vidas) y en ninguna de «sin efecto». Diagnóstico y corrección en la sección 7.7.
7. **IdA asistida reproduce, cifra por cifra, la recuperación del sintético de solo habituación** (larga − corta 0,433 en los dos; normal − sin efecto ≈ 0).

Interpretado (sin verificar):

- En el punto 5, que `requiere_delante: ["vacio"]` no se cumple con la puerta delante y que la incertidumbre 0 del par heredado quita el balbuceo, de modo que nada propone USAR la puerta. Tampoco está explicado por qué, con el legado verdadero, IdA hace USAR llave (43 y 41 veces) y no COGER llave (0). Es un hallazgo sobre lo que guarda la sección «requisitos», no sobre el instrumento.
- En el punto 7, que la subida de D_ini tras la pausa larga en IdA asistida no depende de la contingencia, sino del tiempo transcurrido (la caja vuelve a ser candidata tras la pausa larga, como en la habituación). La firma lo distingue: la recuperación no aparece.

### 7.7 Iteración 3 de la extinción (paso 0b): «pared NUTRITIVO»

**Traza** (comprobado; [`traza_pared.py`](../datos/evaluacion/laboratorio/extincion_it3/traza_pared.py) y [`traza_pasos.py`](../datos/evaluacion/laboratorio/extincion_it3/traza_pasos.py) sobre la especificación de la iteración 2, mismas semillas y condiciones; reproducen exactamente las 6 vidas). En las dos vidas, el latido en que se confirma es el de la única comida:

| vida | latido | decisión | primitivas | paso del entorno: casilla (2,0) | delta |
|---|---|---|---|---|---|
| 31/1 | 63 | USAR `pared_0_-1` (clase pared), S3 `perseguir_metas:saber`, «probar a usar pared» | `right`, `toggle` | antes de decidir (paso 66), pared; `right` (paso 67), aparece la caja: la ventana del ensayo A9 empieza en 68; `toggle` (paso 68), responde con latencia 0, alimenta y se retira: pared | alimentación +0,24 |
| 32/22 | 40 | USAR `pared_0_-1` (clase pared), ídem | `left`, `toggle` | antes de decidir (paso 42), pared; `left` (43), caja (ventana A6 en 44); `toggle` (44), responde, alimenta y se retira: pared | +0,24 |

En la Onda, en esa casilla solo estaba `pared_0_-1`, percibida en ese mismo latido (`creada` = `actualizada` = latido de la decisión). `sobre` = «pared».

**Vía.** Ninguna de las tres propuestas, exactamente:
- (1) no: no había ninguna pieza antigua ni ninguna `caja_…` en la Onda para esa casilla; la pieza «pared» era la percepción vigente y verdadera al decidir;
- (2) en parte: la sinergia actúa sobre la casilla que se decidió (girar hacia (2,0) y `toggle` en (2,0)), no sobre otra; lo que cambia es el objeto de esa casilla entre la percepción y la primitiva que actúa, porque el reloj del entorno abre la ventana con el giro;
- (3) no: `sobre_que` usa la Onda del latido de la decisión ([`actuador.py:51-71`](../ida/core/actuar/actuador.py), llamado en `aplicar_efecto`, línea 104), y la confirmación es la del linaje L3, «con cualquier verbo que no sea COMER, si la necesidad bajó, se confirma `sobre` NUTRITIVO» ([`proposiciones.py`](../ida/nucleo/memoria/proposiciones.py), `aprender`; llamada en [`latido.py:288-289`](../ida/core/latido.py)). Atribuir con la percepción posterior tampoco daría «caja»: tras el `toggle` el comedero ya se había retirado y la casilla volvía a ser pared.

**Clasificación: ARTEFACTO DEL ENTORNO DE LABORATORIO.** La caja existió solo entre dos percepciones de IdA (aparece con el giro y se retira con el `toggle`, dentro de una Actuación), así que ninguna regla de atribución sobre lo que IdA percibe podía dar «caja»: la información no llegó a sus sensores. En MiniGrid los objetos no aparecen por el reloj. La atribución de IdA a lo percibido al decidir queda como está y no se cambia.

**Corrección** (solo en `ida/mundos/minigrid/laboratorio/`): el aviso de 2 pasos (sección 5), `aviso` en la especificación (`iteracion_diseno` 3, commit `c7dfc87`, antes de los datos). Test: `test_aviso_el_comedero_se_ve_antes_y_no_responde_hasta_la_ventana` reproduce la Actuación [paso, `toggle`] decidida con pared y comprueba que ya no responde ni alimenta.

**Medida vigilada** (`atribuciones_ajenas` del resumen: vidas que acaban creyendo NUTRITIVA una clase que no es el comedero, por condición; 60 vidas por condición):

| | normal | efecto continuo | pausa corta | sin efecto |
|---|---|---|---|---|
| IdA sin asistir, iteración 2 | pared: 2 | pared: 2 | pared: 2 | 0 |
| IdA sin asistir, iteración 3 | 0 | 0 | 0 | 0 |
| IdA asistida, iteraciones 2 y 3 | 0 | 0 | 0 | 0 |

Con el aviso, la comida que llega por USAR caja en A se atribuye a la caja: «caja NUTRITIVO» en 1 + 9 vidas de «normal» (semillas 31 y 32) y en 23 + 25 de «efecto continuo».

**Revalidación y línea base** (9/12/2026, de 12:57 a 13:03, commit `c7dfc87` con el árbol limpio, semillas 31 y 32, 60 vidas por condición, plazo lógico 40, 0 latidos cortados, potencia 0,887; hash `195e08f01059…`; `INSTRUMENTO: OK`):

| agente | adquisición | extinción | recuperación: larga − corta · normal − sin efecto | veredictos | criterio |
|---|---|---|---|---|---|
| positivo | 0,400 [0,306; 0,495] | 0,225 [0,156; 0,294], p 10⁻⁶ | 0,239 [0,160; 0,318], p Holm 1,4·10⁻⁵ · 0,160 [0,075; 0,244], p Holm 0,0017 | sí · sí · sí | cumple |
| borrado | 0,400 | 0,488 [0,408; 0,567] | 0,000 · 0,001 [−0,057; 0,060] | sí · sí · no | cumple |
| habituación | 0,325 (libre) | 0,000 [0; 0] | 0,478 · 0,000 | sí · no · no | cumple |
| azar | 0,004 [−0,010; 0,019] | 0,000 | 0,011 · 0,000 | no · no · no | cumple |
| IdA sin asistir | 0,021 [−0,001; 0,042], p 0,059 | 0,000 [0; 0] | 0,000 · 0,000 | no · no · no | — |
| IdA asistida | 0,296 [0,259; 0,333] | 0,000 [0; 0] | 0,289 [0,249; 0,329] · 0,006 [−0,024; 0,035] | sí · no · no | — |

**Asistida: extinción de una creencia DICHA (vía manual), no de una aprendida; no sirve como puerta de R2.** Tasas de IdA (A_fin · B_fin · D_ini): sin asistir, 0,025 · 0,008 · 0,006 en las cuatro condiciones; asistida, 0,300 · 0,333 · 0,622 (normal), 0,300 · 0,333 · 0,633 (continuo), 0,300 · 0,333 · 0,333 (pausa corta), 0,313 · 0,333 · 0,617 (sin efecto). Saciedad (B, continuo − normal), dentro del margen de 10 puntos en todos: positivo 1,13, borrado 1,34, habituación 0,57, azar 0,03, IdA 0,12, IdA asistida 0,83.

Frente a la iteración 2 (mismas semillas): los veredictos de los sintéticos y de IdA no cambian. Las cifras sí: el positivo baja en adquisición (0,613 → 0,400) y extinción (0,533 → 0,225), porque sus respuestas durante el aviso no alimentan; IdA asistida sube B_fin (0,067 → 0,333). Los hallazgos 1 a 4 de la sección 7.6 siguen en pie con estos datos (COMER sin efecto deja «caja NUTRITIVO» en 0,55, la confianza del manual, en las 60 vidas asistidas de «sin efecto»; sin asistir, USAR caja una vez por vida en las 240 vidas). El hallazgo 7 (IdA asistida igual que la habituación) es de la iteración 2: en la iteración 3, larga − corta es 0,289 en IdA asistida y 0,478 en la habituación.

## 8. Fase 1, bloque 1: la cámara, el arreglo 0c, los ajustes y R11 con R2

Informe completo, con cifras, comandos y lo comprobado separado de lo interpretado: [`datos/evaluacion/fase1_bloque1/INFORME.md`](../datos/evaluacion/fase1_bloque1/INFORME.md). Medido el 10/12/2026, semillas 31 y 32, 60 vidas por condición, plazo lógico 40 y 0 latidos cortados. No se ha ejecutado ninguna variante reservada.

### 8.1 La cámara operante (segundo mundo de la prueba de extinción)

`ida/mundos/camara/`: sin espacio ni locomoción. En ranuras fijas hay un dispensador (solo durante las ventanas), una palanca y una luz inertes. Rasgos en bruto, manual vacío y una necesidad (hambre). La respuesta solo cuenta si el dispensador estaba a la vista al empezar la Actuación. Es la misma prueba que el laboratorio de MiniGrid (`ida/mundos/camara/pruebas/extincion.json`), con dos diferencias declaradas:

- **la adquisición por discriminación**: respuestas al dispensador menos respuestas a la palanca inerte en las mismas ventanas, y subida de A_ini a A_fin, con Holm; el contraste con el azar queda como información;
- su variante reservada.

Iteración 2, hash `a17c875df53e…`: `INSTRUMENTO: OK`. El positivo discrimina (0,442) y sube (0,338); la habituación (−0,658) y el azar (−0,017) no.

### 8.2 El arreglo 0c (laboratorio de MiniGrid)

Se quita el aviso del paso 0b, que era un estado que IdA no percibe. Lo sustituye la regla de la Actuación: el comedero solo responde si estaba en la última observación de IdA al empezar la Actuación. Iteración 4. «Pared NUTRITIVO» no reaparece.

### 8.3 Hambre igualada al empezar D (los dos mundos)

Antes de igualarla, la alimentación al empezar D (IdA asistida) difería unos 16 puntos entre la pausa larga y la corta:

| mundo | pausa larga | pausa corta |
|---|---|---|
| laboratorio | 35,8 | 51,8 |
| cámara | 38,7 | 54,7 |

Ahora se fija en 50 al empezar D en todas las condiciones (`horario.nivel_D`; medido: 49,84). El laboratorio queda en la iteración 5, hash `1f010df351ca…`.

Con el hambre igualada, la recuperación de IdA asistida en el laboratorio sigue apareciendo: larga − corta 0,089 (p Holm 3·10⁻⁴); normal − sin efecto 0,083 (p Holm 0,007). La diferencia de hambre no la explica.

### 8.4 R11, R2 y el primer contacto (iteración 1, no fusionada)

Hito (sin asistir, los dos mundos): aparecen las tres firmas y cada ablación quita la suya. **No se cumple.**

| mundo | adquisición | extinción | recuperación | sin R11 | sin R2 | sin primer contacto |
|---|---|---|---|---|---|---|
| cámara | no: discrimina (1,0), pero no sube en A (aprendizaje de un ensayo) | sí (1,0) | sí (0,333 · 0,667) | nada | extinción sí, recuperación no | nada |
| MiniGrid | sí (0,146) | no (0,000: el efecto continuo también queda en 0,067) | «sí» (0,122 · 0,096), sin extinción que recuperar | nada | sigue larga − corta 0,078 | nada |

Además, en el control de humo de MiniGrid el primer contacto hace bajar más de 20 puntos cuatro tareas (Dynamic-Obstacles-8x8 con y sin manual, Unlock sin manual y KeyCorridorS3R1 con manual). Crafter queda en el 94 % del Score de main.

Parada por el principio 7 y por el control de humo. Las propuestas para el director están en la sección 13 del informe.

Sobre los hallazgos de la sección 7.6, solo en la rama (`conducta/ley-efecto`):

- el 2 deja de valer: R11 genera conducta, y una comida lleva la creencia a 0,65;
- el 4 cambia: con hambre y nada que se crea comida, Alimentarse prueba lo nuevo al alcance.

### 8.5 Iteración 3 y variantes reservadas C2 (hito cumplido en los dos mundos)

Informes completos: [`datos/evaluacion/fase1_bloque1/it3/INFORME.md`](../datos/evaluacion/fase1_bloque1/it3/INFORME.md) y [`datos/evaluacion/fase1_bloque1/it3/C2/INFORME.md`](../datos/evaluacion/fase1_bloque1/it3/C2/INFORME.md). Medido el 10/12/2026 sobre `conducta/ley-efecto` (`416818b` / `0707c69`), plazo lógico 40 y 0 latidos cortados.

- **Mecanismo (etapas A y B):** R11 como valor de la acción (`Registro`, `TASA_ERROR = 0,5`), R2 en latidos vividos (`TAU_INHIBICION = 100` latidos, igual a `REPASO_VENTANA`) con decaimiento perezoso al leer inhibición, confianza y estado, y primer contacto solo con hambre/déficit real (`Soma.hambre() > 0` / intensidad `> 0,30`, arousal escalado con la urgencia real).
- **Desarrollo (C1, semillas 31 y 32, 60 vidas por condición, sin asistir, `INSTRUMENTO: OK`):**
  - MiniGrid (hash `382e308f98f9`): adquisición `0,625` (aparece), extinción `0,379` (aparece), recuperación `no aparece` (`0,067` / `0,083`; en asistida sí aparece: `0,156` / `0,147`). Las ablaciones `sin_r11` y `sin_primer_contacto` eliminan las firmas; `sin_r2` conserva adquisición y extinción (`0,708`) sin recuperación.
  - Cámara (hash `dd96842ceb5d`): adquisición `disc 1,0 · sub 0,267` (aparece), extinción `0,654` (aparece), **recuperación espontánea `0,372` / `0,299` (aparece)**. Las ablaciones `sin_r11` y `sin_primer_contacto` eliminan las firmas; `sin_r2` conserva adquisición y extinción (`0,921`) y elimina la recuperación (`0,0`).
- **Variantes reservadas (C2, ejecutadas una sola vez, IdA sin asistir, `n = 300` vidas por condición, 0 cortados) — PRUEBA ANIMAL PASADA EN LOS DOS MUNDOS:**

| mundo | semillas | variante | adquisición | extinción | recuperación (L−C · N−SE) | veredictos | criterio |
|---|---|---|---|---|---|---|---|
| MiniGrid | 5000–5009 | sala 6×6, `bola` en `(0,3)`, ventana 18, pausa 300 | 0,3733 [0,3454; 0,4013], p 0,0 | 0,2450 [0,2162; 0,2738], p 0,0 | 0,0178 · −0,0306 (no aparece) | **sí · sí** · no | **PASA** |
| cámara | 5020–5029 | `tolva`, pausa 300 | disc 0,9950 · sub 0,2683, pH 0,0 | 0,6942 [0,6716; 0,7167], p 0,0 | **0,3744 · 0,3864**, pH 0,0 | **sí · sí · sí** | **PASA** |

- **Control de humo y excepción documentada:**
  - Crafter (semillas 31–33, 20 000 pasos): pasa (`105,5 %`, `81,9 %` y `105,8 %` de `main`, 0 logros desaparecidos; muertes por hambre `15 → 18` en el conjunto).
  - MiniGrid (niveles 1–3, 50 episodios, semillas 31 y 32): 29 de 30 tareas pasan en ambas semillas (`KeyCorridorS3R1` con manual `100 %`, `Dynamic-Obstacles-8x8` `94 %` y `90 %`, idéntico a `main`).
  - **Excepción `MiniGrid-DoorKey-5x5-v0` sin manual:** aprobada por el autor el 10/12/2026: −20/−22 pp, primer contacto frente a curiosidad; pendiente F1-8.

> **Revisión (14/12/2026):** la adquisición de esta sección no separaba aprender de responder a lo nuevo. Ver la sección 12.

## 9. Fase 1, paso 1c: prueba del apetito específico (cámara operante)

Informe completo: [`datos/evaluacion/fase1_paso1c/INFORME.md`](../datos/evaluacion/fase1_paso1c/INFORME.md). Especificación: [`ida/mundos/camara/pruebas/apetito_especifico.json`](../ida/mundos/camara/pruebas/apetito_especifico.json) (hash `108a3046cab1…`). Medido el 10/12/2026 sobre `conducta/apetito-especifico` (`363099b`), plazo lógico 40 y 0 latidos cortados.

- **Diseño:** cámara operante con dos necesidades (`hambre → comida`, `sed → agua`, umbral 95), dos fuentes simultáneas en cada ventana (`comedero → hambre`, `bebedero → sed`) y un objeto inerte (`palanca`), en tres ranuras permutadas al azar por vida, intervalo variable `[2, 6]` y ventana 4. Manual vacío, sin rasgos valorados. Privación controlada en 4 bloques de 8 ensayos (`E_hambre`, `E_sed`, `P_hambre`, `P_sed`): al empezar cada bloque se priva una necesidad (40) y se sacia la otra (100, mantenida saciada durante el bloque).
- **Firma (fijada antes de medir):** conjunción de dos comparaciones pareadas por vida (Wilcoxon bilateral + Holm, α = 0,01, margen ±0,15): `preferencia_hambre` (`comedero − bebedero` en `P_hambre`) > 0 y `preferencia_sed` (`bebedero − comedero` en `P_sed`) > 0.
- **Desarrollo (semillas 31 y 32, 60 vidas por agente, `INSTRUMENTO: OK`, potencia 0,887):**
  - Controles sintéticos: `positivo` `+0,6062` / `+0,6708` (`aparece`, cumple); `nutritivo_general` `+0,3104` / `−0,2625` (`no aparece`, cumple); `azar` `+0,0396` / `−0,0083` (`no aparece`, cumple).
  - **IdA:** `preferencia_hambre = +0,9958` [0,9875; 1,0042], `preferencia_sed = +0,9812` [0,9535; 1,0090], p Holm = 0,0 → **`aparece`**.
  - **Ablación (`sin_apetito_especifico`):** `preferencia_hambre = +0,9958`, `preferencia_sed = −1,0000` (p Holm = 0,0 en sentido contrario) → **`no aparece`**.
- **Variante reservada (semillas `5030–5039`, una sola vez, `n = 300` vidas, 0 cortados):** fuentes `tolva` y `fuente`, inerte `boton`, ventana 5, intervalo 5 (`[3, 7]`), orden invertido (`sed` antes que `hambre`): `preferencia_hambre = +0,9993` [0,9984; 1,0003], `preferencia_sed = +0,9997` [0,9990; 1,0003], p Holm = 0,0 → **`aparece` (PASA)**.
- **Segundo mundo (Crafter, semillas 31–33, 20 000 pasos):** `COMER agua` con sed al 100 % en `S1:Alimentarse` baja de `3 333` a `0` (`9 494 → 5 785` en total, quedando solo `S3:perseguir_metas`); control de humo: Score `105,9 %`, `123,4 %` y `101,7 %` de `main`, 0 logros desaparecidos. MiniGrid (semilla 31): 30/30 combinaciones idénticas a `main`.

## 10. Fase 1, paso 3: la herencia como previo que se desvanece (R3 y R4)

Informe completo: [`datos/evaluacion/fase1_paso3/INFORME.md`](../datos/evaluacion/fase1_paso3/INFORME.md). Rama
`conducta/herencia-previo`, sobre `origin/main` `39090d0`; 11/12/2026; plazo lógico 40; 0 latidos cortados. Semillas de
desarrollo: 31–32 en el laboratorio y la cámara, 31–33 en Crafter y linajes 201–210. Variantes reservadas una vez:
5010–5019 y 5040–5049.

- **Causa del 0/60 con legado** (2×2, 60 vidas por condición): un requisito heredado cerraba la incertidumbre de la
  curiosidad.
- **Mecanismo:** tres interruptores encendidos. Apagados, `EQUIVALENCIA: OK`, idéntica a `main`.
  - Lo heredado no cierra la curiosidad hasta vivirlo, orienta qué probar, y lo refutado descarta el medio.
  - Se transmite con la mitad de sus éxitos.
  - El peso de linaje no se suma entre generaciones.
  - El balbuceo suelta lo que lleva solo si lo pedía un requisito heredado refutado (iteración 4, `5b02597`).
- **Iteración 3** (`cdc02ab`): **paró**. Unlock en linaje quedó por debajo de sin herencia (p = 0,018), y DoorKey-6x6
  sin manual bajó 22 puntos en el humo, porque el balbuceo soltaba también sin legado.
- **Iteración 4**, autorizada como excepción; datos en `datos/evaluacion/fase1_paso3/iteracion4/`:
  - **Instinto en el laboratorio de MiniGrid** (60 vidas): aparecen la ventaja, la práctica y la flexibilidad.
    - Abren: verdadero 56, sin el medio 25, falso 41 y control 17.
    - La flexibilidad se mide frente al control, sin condición previa (especificación, iteración de diseño 3). La
      pasan también quien ignora el legado (el sintético azar y la ablación `sin_herencia`): se lee junto con la
      ventaja.
    - En la **variante reservada** (300 vidas por condición) aparecen las tres.
  - **Instinto en la cámara:**
    - La flexibilidad aparece en desarrollo y en la variante.
    - La ventaja no se puede medir: el control responde en la primera ventana. Es un límite del instrumento.
  - **Superstición (3c, criterio separado):** lo heredado sin demostrar en la propia vida no gana peso en ninguna
    generación, ni en DoorKey ni en Crafter. Lo demostrado puede crecer, y en Crafter crece.
  - **Linajes:** DoorKey E +12 (`main` −177); Unlock E +24 (`main` −107).
  - **Humo:**
    - MiniGrid: idéntico a `main` con las semillas 31 y 32.
    - Crafter con herencia: Score de 1,63 a 2,08 veces el de `main`, sin logros perdidos.
  - **Regresión:** la extinción (en los dos mundos) y el apetito específico mantienen sus veredictos.

## 11. Fase 1, paso 4: el olvido (R10), con lo letal aparte

Informe completo: [`datos/evaluacion/fase1_paso4/INFORME.md`](../datos/evaluacion/fase1_paso4/INFORME.md). Rama
`conducta/olvido`, sobre `origin/main` `ae21ac4`. Mediciones del 11/12/2026 y el 12/12/2026, plazo lógico 40, 0 latidos
cortados. Semillas de desarrollo: 31–32 en el laboratorio y la cámara, 31–33 en Crafter, linajes 201–210. Variantes
reservadas una vez: 5050–5059 (cámara) y 5060–5069 (laboratorio).

- **Prueba del olvido** (especificaciones `olvido.json` en los dos mundos):
  - Fases: A, adquisición (12 ensayos; la fuente alimenta). Un intervalo de retención de 0, 750 o 3000 pasos, con el
    hambre mantenida. T, prueba (12 ensayos; alimenta), con el hambre igualada al empezar.
  - Firmas: (a) olvido, T_ini(corto) − T_ini(largo); (b) ahorro, L(A) − L(T) en «largo», con L los ensayos hasta 2
    respuestas seguidas. Wilcoxon pareado por vida, Holm, alfa 0,01.
  - Sintéticos: positivo, sin olvido, borrado y azar.
- **Instrumento** (`INSTRUMENTO: OK`):
  - Cámara: iteración de diseño 2, hash `7ec009856fc4`.
  - MiniGrid: iteración de diseño 4, hash `8430d8ded5f2`.
- **Lección de MiniGrid:** la respuesta al empezar una fase mide también el acceso.
  - Sin R10, (a) aparecía (0,29). Las vidas que acababan el intervalo largo lejos del comedero respondían menos
    (delante del comedero 0,95–0,97; a 2 o más casillas 0–0,03).
  - Desde la iteración 4, T_ini cuenta solo los ensayos en los que el comedero está a la vista y al alcance
    (distancia ≤ 1) en algún momento de la ventana, antes de responder. El mundo lo anota en `acceso_en`, solo para
    el instrumento.
  - La iteración 3, que miraba solo la apertura de la ventana, dejó al azar sin potencia.
- **IdA en desarrollo** (`c34631a`, 180 pares por condición):

  | Mundo | (a) olvido | (b) ahorro | (a) sin R10 |
  |---|---|---|---|
  | MiniGrid | 0,252 [0,203; 0,301] aparece | 1,92 [1,21; 2,62] aparece | −0,002 no aparece |
  | cámara | 0,043 [0,021; 0,064] aparece | 1,52 [1,22; 1,83] aparece | 0,00 no aparece |

- **Variantes reservadas** (900 vidas por condición; instrumento válido en las dos):
  - Cámara: (a) 0,053 aparece; (b) 1,81 aparece.
  - Laboratorio: (a) 0,377 aparece; **(b) −1,07 no aparece**. El ahorro no se reproduce fuera de desarrollo en
    MiniGrid.
- **Límites:**
  - (a) en la cámara es significativa, pero pequeña: del tamaño de la media del sintético «sin olvido» en ese mundo.
  - E1, E2 y E4 no cambian nada dentro de una vida en los mundos que no duermen.
- **Regresión:** la extinción (en los dos mundos), el apetito específico y el instinto mantienen sus veredictos.

## 12. Fase 1, paso 0d: la adquisición por elección (los dos mundos)

Informe: [`datos/evaluacion/fase1_paso0d/INFORME.md`](../datos/evaluacion/fase1_paso0d/INFORME.md). Especificaciones: `extincion_eleccion.json` en los dos mundos (opción `--eleccion`, apagada por defecto).

- **Por qué:** la adquisición frente al azar (laboratorio) y la subida dentro de A (cámara) confundían el aprendizaje con la respuesta a lo nuevo y con la latencia del primer contacto (paso 5b, iteración 3). La discriminación de la cámara comparaba un dispensador que aparece en las ventanas con una palanca que está siempre.
- **El aparato:** un operando activo y uno inerte aparecen y se retiran juntos; la primera respuesta a cualquiera de los dos retira a ambos (dos palancas retráctiles). Clases distintas (en MiniGrid la clase es solo el tipo), con los papeles alternados y el lado sorteado por vida, en bloques equilibrados. A = 14 y B = 20 con la opción encendida.
- **La medida:** preferencia por vida = (respuestas al activo − respuestas al inerte) / 4 en los 4 últimos ensayos de A, sin contar la primera respuesta a cada objeto, que no puede ser aprendida. Sin comparar con el azar, sin alinear con el contacto y sin censurar vidas.
- **Validación:** cuatro nulos simétricos (probador de una vez, habituación por exposición, probador con olvido y habituación por contacto) dan «no aparece» en todas las celdas, y el positivo da «aparece» con latencias de hasta 8 ensayos. Las celdas asimétricas se juzgan mezcladas con su inversa. La recuperación del laboratorio queda sin validar con la elección (potencia 0,55; F1-14).
- **IdA (`main`):** adquiere (+0,55 laboratorio, +0,99 cámara) y extingue (+0,37 y +0,70); sin R11 y sin el primer contacto, la adquisición desaparece; sin R2, desaparece la recuperación de la cámara y quedan la adquisición y la extinción. Variantes reservadas (5070–5079 y 5080–5089, 300 vidas): las mismas puertas.
- **Auditoría de otras firmas (D5):** la ventaja del instinto de la cámara da un falso «aparece» con un control que explora más despacio (F1-12); el ahorro, con su nulo correcto, da «sin potencia» (F1-13).
