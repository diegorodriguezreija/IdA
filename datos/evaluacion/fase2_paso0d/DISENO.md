# Fase 2, paso 0d: las decisiones por encuentro, a una tasa por latido. Diseño (con parada)

> Encargo 20, 16/12/2026. Rama `conducta/tasa-por-latido`, desde `main` `d528a08`, que ya incluye el 0c y las referencias del encargo 19. Este documento no toca `ida/`. La única ejecución es la simulación a nivel de ensayo (`sim_ensayo.py`, sin el organismo). La escala (D4) quedó escrita antes de ejecutarla.

## 0. Resumen y motivo de la parada

- **Alcance (D1):** los tres sorteos pasan a ser una tasa: el hábito, el primer contacto y el olvido.
- **Modelo (D2):** en cada latido sin compromiso, la probabilidad de empezar a responder es `h = 1 − (1 − x)^(1/τ)`, con x = v (hábito y olvido) o x = p (probar). Un «sí» compromete y se mantiene hasta consumar, hasta perder la cosa de vista o hasta que el Tribunal ejecute otra estrategia.
- **Clave (D3):** la de `main` en cada sorteo: la clase en el hábito y en el olvido, el objeto al probar.
- **Escala (D4):** el criterio preferente del encargo, la conservación de la propensión, con **τ = `Perfil.latidos_por_episodio` = 6 latidos** (`ida/nucleo/mundo.py:299`).
- **Interruptor (D5):** `Alimentarse.TASA_POR_LATIDO`.
- **Predicción (D6), con τ = 6:** en la ventana de la elección de la cámara (4 pasos = 4 latidos), la proporción de encuentros sin respuesta con v = 0,5 es **0,630**, frente al **21 %** de P2 (y al 50 % de `main`). **Supera P2: el diseño se para aquí, como pide el encargo.**
- **La causa es estructural.** Con el criterio de conservación, la ventana de 4 latidos solo baja del 21 % con v = 0,5 si τ ≤ 1,78 latidos. La única constante del organismo que cumple eso es el propio latido (τ = 1), y su fundamento no lo he podido verificar (D4.3). Cualquier constante de varios latidos (3, 6, 8 o 10) deja la ventana de la elección **peor** que `main`.

Las preguntas para el autor están en el apartado 9.

## 1. D1. Alcance e inventario

### 1.1. Los tres sorteos

`Alimentarse._sorteo` (`ida/s1/reaccionar/estrategias/alimentarse.py:92-106`) hace una sola extracción de `ctx.azar.probabilidad(p)` (`ida/nucleo/azar.py:24`) cuando la clave no estaba en el latido anterior. Después mantiene la decisión mientras la clave se consulte en latidos consecutivos (`ctx.latido − previo[0] ≤ 1`, línea 101). Con p ≥ 1 o p ≤ 0 no extrae nada (líneas 95-98). Lo llaman tres sitios:

| Sorteo | Llamada | Clave | p | Pasa a tasa |
|---|---|---|---|---|
| Hábito (3a, R11) | `_habito`, `alimentarse.py:108-115` | `("habito", clase)`, o `("habito", impulso, clase)` por necesidad | `valor_accion(COMER, clase)` (`ida/nucleo/memoria/proposiciones.py:596-603`) | Sí: es el que anula los ensayos (DIAGNOSTICO, 1a y 1b) |
| Primer contacto (3c-b) | `_por_probar`, `alimentarse.py:224-225` | `("probar", o.id)` | `_prob_probar` (`alimentarse.py:141-149`), es decir, `probabilidad_de_probar` (28-32) | Sí |
| Olvido (R10) | `_nueva`, `alimentarse.py:227-236` | `("olvidado", clase)` o `("olvidado", impulso, clase)` | `1 − recuerdo_probada` (`proposiciones.py:567-574`) | Sí |

**Por qué entran los tres.** El defecto es el mismo en los tres: un «no» al empezar el encuentro dura todo el encuentro.
- En la cámara, los anulados del aparato los causa el hábito. Los 12 + 11 recogidos con el hábito en «no» los rescató el olvido, que lleva a probar (DIAGNOSTICO, 1a). Sus «no» también se mantenían toda la ventana.
- Dejar uno fuera crearía una asimetría sin fundamento: dos propensiones de la misma estrategia repartidas en el tiempo de dos maneras distintas.
- Lo que no cambia en ninguno es la p: `probabilidad_de_probar`, su dependencia de la urgencia, `valor_accion` y `recuerdo_probada` se quedan como están. Así este paso no es la regla 5b.

### 1.2. Quién llama a `_sorteo` o lee `_encuentros`

| Dónde | Qué hace | Efecto del cambio |
|---|---|---|
| `alimentarse.py:115`, `:225`, `:236` | Las tres llamadas | El cambio |
| `alimentarse.py:117-118` (`_con_habito`), `:173-181` (`_comestible`), `:312-315` (`_habituales_a_la_vista`) | Consultan `_habito` a través de `comestible` | Ninguno en el código: leen el resultado |
| `elegible` (`:317-322`), `paso` (`:324-336`), `actuar` (`:338-373`) y sus versiones por necesidad (`:252-309`) | Consultan el hábito y el primer contacto varias veces en el mismo latido | En el mismo latido, la decisión tiene que ser la misma en todas las consultas (D2.2) |
| `ida/mundos/archivos/s1/reaccionar/estrategias/alimentarse_con_prudencia.py:10` (`AlimentarseConPrudencia(Alimentarse)`, `nombre = "alimentarse"`, línea 20) | Hereda los tres sorteos | Hereda el cambio y el interruptor |
| `tests/test_ley_del_efecto.py:263-271` (`test_la_decision_se_sortea_una_vez_por_encuentro`) | Comprueba que la decisión se mantiene en latidos seguidos | Con la tasa encendida, un «no» ya no se mantiene. **Propuesta, para aprobar:** el test fija `TASA_POR_LATIDO = False` (prueba el modo de `main`, que sigue existiendo como ablación). Se añade otro test para la tasa. No se relaja ninguna aserción |
| Rama `mundo/respuesta-demorada`: `datos/evaluacion/fase2_paso0b/diagnostico/traza_camara.py:44`, `traza_eleccion_camara.py:60`, `traza_laboratorio.py:57` | Leen `_encuentros` como `{clave: (latido, decisión)}` | Se conserva ese formato (D2.2), así que siguen sirviendo. No están en `main` |
| `datos/evaluacion/fase1_bloque1/it2_etapa2/scripts/intervencion.py:6-7` | Envuelve `_por_probar` con dos argumentos | Histórico (se cita, no se edita). Ya no encaja con la firma actual de tres argumentos |

No hay otros lectores en `ida/`, `herramientas/` ni `tests/` (`git grep "_encuentros\|_sorteo"`, 16/12/2026).

### 1.3. Pruebas de la fase 1 que pasan por cada sorteo (para P3)

Todas las pruebas animales nacen sin conocimiento de lo que se come: el manual de la cámara está vacío (`ida/mundos/camara/adaptador.py:130-131`), y el aprendizaje ocurre con COMER sobre lo nuevo.

| Prueba (los dos mundos, salvo que se diga) | Hábito | Primer contacto | Olvido | Fuente |
|---|---|---|---|---|
| Extinción con elección (adquisición, extinción y recuperación), `ida` | Sí: tras la primera comida y antes de la creencia (DIAGNOSTICO, 1b) | Sí: el primer contacto con cada objeto | Sí, con R10 activo | DIAGNOSTICO 1b; `alimentarse.py:204-236` |
| Ídem, `sin_r11` | No: sin valor de la acción no se sortea (`_habito`, línea 115, `v > 0`) | Sí | Posible | `herramientas/laboratorio.py:220-256` |
| Ídem, `sin_r2` | Sí | Sí | Sí | ídem |
| Olvido (R10) | Sí | Sí | **Sí: es su mecanismo** (`_nueva`) | `datos/evaluacion/fase1_paso4/INFORME.md:118` |
| Apetito específico (cámara) | Sí, por necesidad (`("habito", impulso, clase)`) | Sí, por necesidad | Sí | `alimentarse.py:114`, `:235` |
| Instinto del laboratorio (MiniGrid) | Previsiblemente (se come la caja) | Previsiblemente | Previsiblemente | **No verificado línea a línea** |
| Instinto de la cámara | Ídem | Ídem | Ídem | No es puerta (F1-12) |

## 2. D2. Modelo

### 2.1. La regla

Para cada clave, en cada latido:
1. Si ya hay una decisión para la clave **en este mismo latido**, se devuelve esa: una sola extracción por clave y latido, aunque `elegible`, `paso` y `actuar` consulten varias veces.
2. Si la decisión del latido anterior era «sí» (`ctx.latido − previo[0] ≤ 1`, la misma continuidad que hoy, `alimentarse.py:101`) y el compromiso no se ha soltado (2.3), sigue «sí». No se extrae nada.
3. En los demás casos (no hay decisión, la anterior era «no» o hubo un hueco) se extrae `ctx.azar.probabilidad(h)`, con `h = tasa(x, τ)` (D4).
4. Con x ≥ 1, «sí»; con x ≤ 0, «no». En los dos casos sin extracción, como hoy (`alimentarse.py:95-98`).

Se guarda `{clave: (latido, decisión)}` en el mismo `_encuentros`.

**El «no» deja de mantenerse:** cada latido sin compromiso es una oportunidad nueva, con probabilidad h.

**El «sí» es asimétrico y compromete.** Una vez «sí», la decisión no vuelve a sortearse mientras dure el encuentro. No hay vaivén en la decisión (acercarse y abandonar), que reabriría por otra vía el problema que cerró el 0c. El compromiso dura hasta:
- **consumar:** al comer, la cosa se retira (cámara) o pasa a creerse comestible, y deja de consultarse por el hábito. El hábito solo se consulta si `comestible(o)` es falso (`alimentarse.py:118`);
- **perder la cosa de vista:** la clave no se consulta en un latido, la misma definición de fin de encuentro que hoy (línea 101);
- **que el Tribunal ejecute otra estrategia** (2.3).

### 2.2. El compromiso es interno de la estrategia

- **Lo único que cambia** es el booleano que devuelven `_habito`, `_por_probar` (la lista de candidatos) y `_nueva`. Esos valores solo entran en `comestible` y en las ramas de `elegible`, `paso` y `actuar` de `Alimentarse` (`alimentarse.py:117-118`, `:216-225`, `:317-373`).
- **No cambian las propuestas.** Las fórmulas de arousal y confianza de cada `Propuesta` siguen igual: `alimentarse.py:250`, `:287`, `:299`, `:303`, `:308`, `:349`, `:357`, `:361`, `:367`, `:373`.
- **El Tribunal no lee el estado de la estrategia.** Puntúa cada candidato con su arousal, su confianza, el estrés, el sesgo de la experiencia y el plus de continuidad (`ida/core/actuar/tribunal.py:36-63`). El plus depende del agotamiento y del progreso de la pieza `Estrategia` (`:53-54`), no del compromiso, y el empate lo decide el azar (`:59-60`).
- **No cambia la competición entre estrategias.** La puntuación (valor aprendido más prioridad innata) y la histéresis (`ida/sistemas/estrategia.py:118-135`, `:142-160`) no leen el compromiso.
- **No cambia el agotamiento.** Una `alimentarse` comprometida y sin progreso se sigue agotando y cerrando (`ida/sistemas/estrategia.py:93-97`; `ida/nucleo/estrategia.py:236-246`).
- **No cambia la seguridad.**
  - El reflejo de sobresalto se activa en `Estrategia.reactiva` sin consultar a `Alimentarse` (`ida/sistemas/estrategia.py:104-115`).
  - Las estrategias de Seguridad proponen sus propios candidatos y, con estrés, el Tribunal pesa el arousal (`tribunal.py:50`).
  - El compromiso no añade candidatos ni sube el arousal de ninguno.

### 2.3. Si el Tribunal elige otra estrategia, el compromiso se suelta

- **La comprobación.** Al empezar cada latido se mira la `Accion` ejecutada en el anterior, `ctx.onda.ei("Accion")`, el mismo dato que usan `Estrategia.reactiva` (`ida/sistemas/estrategia.py:63-65`) y el Tribunal (`tribunal.py:94-99`).
  - Si su `origen.estrategia` no está vacío y no es una pieza de esta estrategia, se borran todos los compromisos de `_encuentros`. Las piezas de esta estrategia tienen el id `"{sistema}:alimentarse:{impulso}"` (`ida/nucleo/estrategia.py:216`).
  - Un ESPERAR «sin candidatos» tiene el origen vacío y no suelta nada.
- **Al volver se empieza un encuentro nuevo:** sin compromiso, con la tasa h desde ese latido.
- **El caso típico:** se huye (Seguridad), y el hábito vuelve a sortearse al retomar.
- **Lo que no es un vaivén de la decisión:** soltar el compromiso porque el Tribunal eligió otra cosa es una decisión del Tribunal.

### 2.4. Forma de la tasa

`h(x) = 1 − (1 − x)^(1/τ)`, para x en (0, 1); 0 con x ≤ 0 y 1 con x ≥ 1.

- **Monótona creciente** en x.
- **Con v ≤ 0 nunca responde, y con v ≥ 1 siempre**, en el primer latido, como hoy.
- **Riesgo constante por latido:** la latencia es geométrica, una tasa por unidad de tiempo y no un sorteo por encuentro. Su intensidad continua, `−ln(1 − x) / τ`, crece con x sin cota.
- **Fundamento** (Herrnstein, R. J., 1970, «On the law of effect», *JEAB*, 13(2), 243–266, doi:10.1901/jeab.1970.13-243; volumen, número y páginas comprobados el 16/12/2026 en el índice de PubMed Central y en CiNii): la tasa de respuesta crece con el valor del refuerzo.
  - **Límite:** la hipérbola de Herrnstein relaciona la tasa con la *tasa* de refuerzo. Aquí x es una probabilidad aprendida (R11), no una tasa de refuerzo.
  - Se toma de Herrnstein solo la propiedad cualitativa (monótona, con la respuesta repartida en el tiempo). La forma concreta sale del criterio de conservación (D4), no de su ecuación.

## 3. D3. La clave

**Se mantiene la de `main` en cada sorteo: la clase en el hábito y en el olvido, el objeto al probar.**

- **El criterio de conservación es por clave.** «En τ latidos, la misma probabilidad que hoy por encuentro» solo conserva lo que hoy se decide si la clave no cambia. Cambiarla cambiaría *cuánto* se responde con varios objetos, que queda fuera de este paso (la lección de la regla 5b).
- **Hábito y olvido, por clase.**
  - Lo aprendido que fija su x es de la clase: `valor_accion(verbo, clase)` (`proposiciones.py:596-603`) y `recuerdo_probada(clase)` (`:567-574`).
  - La conducta que regula es hacia la clase («esto es comida»), y el Motor ejecuta un acto por latido.
  - **Con k objetos iguales a la vista, la tasa total NO se multiplica:** una sola extracción por clase y latido, con probabilidad h. Igual que hoy, que hace un sorteo por clase y encuentro (DIAGNOSTICO, 1b: «el número de W de la clase a la vista» no influye).
- **Probar, por objeto.**
  - Hoy, cada objeto nuevo tiene su sorteo (`alimentarse.py:225`), y luego se elige uno al azar entre los aceptados (`:249`).
  - **Con k objetos nuevos iguales, la tasa total SÍ se multiplica:** P(algún «sí» en un latido) = `1 − (1 − h)^k`. En τ latidos da `1 − (1 − p)^k`, exactamente lo de hoy por encuentro.
  - En cuanto se prueba uno, `probada` es por clase (`proposiciones.py:576-594`) y los demás de la clase dejan de ser nuevos.
  - Con dos comprometidos a la vez, `_probar` elige uno al azar en cada latido (`:249`). En la cámara y en el laboratorio, probar exige tener la cosa al alcance (`:216`), así que el acto es inmediato y no hay aproximación que pueda oscilar.

## 4. D4. La escala

### 4.1. Criterio: la conservación de la propensión

`1 − (1 − h)^τ = x`: la probabilidad de responder en τ latidos es igual a la probabilidad por encuentro de `main`. El valor aprendido de R11 conserva su significado, «la probabilidad de emitir el acto en cada encuentro» (`proposiciones.py:407-408`). Lo único que cambia es que un «no» deja de ser definitivo.

### 4.2. τ: la constante del organismo que corresponde a un encuentro

τ tiene que ser la duración, en latidos, de un encuentro como unidad de experiencia. El organismo ya segmenta su experiencia en **episodios**:
- un episodio se cierra al llegar a `Perfil.latidos_por_episodio` latidos, o antes si hay calma, si se duerme o si se muere (`ida/core/latido.py:449-450`);
- **`latidos_por_episodio = 6`** (`ida/nucleo/mundo.py:299`);
- ningún mundo lo cambia (`git grep "latidos_por_episodio\s*="` solo lo encuentra en `ida/nucleo/mundo.py`).

**Se fija τ = `ctx.perfil.latidos_por_episodio` = 6 latidos.** Se lee del `Perfil` (las constantes de escala van ahí, AGENTS.md), así que no hay parámetro nuevo.

El encuentro de `main` dura lo que la cosa esté a la vista y no tiene duración propia. El episodio es la unidad de experiencia del organismo con la duración más larga sin calma. Con τ = 6, un encuentro de un episodio completo conserva exactamente la propensión de hoy.

### 4.3. Las otras constantes que se miraron, y por qué no

| Constante | Valor | Dónde | Por qué no |
|---|---|---|---|
| El latido (el período de decisión: una `Accion` por latido; en la cámara, una primitiva por Actuación, `ida/mundos/camara/cuerpo.py:29`) | 1 | `ida/core/latido.py:100-106` | Es el caso degenerado (h = v). No conserva el encuentro: convierte v en una probabilidad por latido. La lectura que lo justificaría es que, en los modelos lineales de respuesta libre, p es la probabilidad por intervalo de la duración de una respuesta. Eso se atribuye a Bush y Mosteller (1951) y a Estes (1950), pero **no está verificado**: el texto de Norman que lo resume devolvió 403 y los resúmenes de los originales no lo dicen. No se usa como fundamento. |
| `duracion_reflejo` | 3 | `ida/nucleo/mundo.py:306` | Es la duración de un reflejo, no de un encuentro |
| `corto_plazo` | 8 | `ida/nucleo/mundo.py:300`; `ida/core/latido.py:89` | Es una capacidad (ondas guardadas), no una duración de la experiencia de una cosa |
| `gracia_estrategia` | 10 | `ida/nucleo/mundo.py:307`; `ida/sistemas/estrategia.py:93` | Es el margen de una conducta antes de juzgarla, no la duración de un encuentro |
| `TAU_OLVIDO_LATIDOS` | 150 | `ida/nucleo/memoria/proposiciones.py:378` | Es la escala del olvido |

**Declaración de orden.** τ = 6 se escribió aquí antes de ejecutar `sim_ensayo.py`. La condición de P2, (1 − v)^(L/τ) ≤ 0,21, es una cuenta cerrada y la conocía al elegir: con v = 0,5 y L = 4, solo la cumple τ ≤ 1,78. Por eso no se eligió τ mirando P2, y por eso se para. No se ha usado la duración de ninguna ventana para elegir τ.

### 4.4. Lo que implica (lo exige el encargo)

**Un encuentro más corto que τ responde con menos probabilidad que hoy:** `1 − (1 − x)^(L/τ) < x` si L < τ.
- Con τ = 6, la ventana de la elección de la cámara (4 latidos) responde con v = 0,5 en el **37 %** de los encuentros, frente al 50 % de `main`.
- Los encuentros de un solo latido responden con 1 − 0,5^(1/6) = **10,9 %**.

**Un encuentro más largo responde con más probabilidad:** en los 48 latidos de la respuesta demorada, el 99,6 %.

## 5. D5. Ablación

- **El interruptor:** `Alimentarse.TASA_POR_LATIDO`, de clase, como `PRIMER_CONTACTO` (`alimentarse.py:86`).
- **Apagado (False):** `_sorteo` sigue el camino de hoy (líneas 95-106) sin ninguna otra diferencia. No lee el `Perfil`, no mira `ei("Accion")` y no extrae nada más. Da exactamente la conducta de `main` (P1).
- **En la rama, encendido por defecto.** Si el autor lo prefiere al revés hasta pasar las puertas, el valor por defecto es lo único que cambia.
- **Rasgo del arquetipo que lo modula:** ninguno.
- **D18:** 0 Componentes, 0 estrategias, 0 piezas y 0 parámetros nuevos (τ se lee de un campo del `Perfil` que ya existe). Se añade 1 interruptor de clase, para la ablación.
- **El framework base:** se toca `ida/s1/` (`alimentarse.py`), con el permiso del encargo y en un commit propio.

## 6. D6. Consecuencias previstas (simulación a nivel de ensayo, sin el organismo)

`sim_ensayo.py` (salida en `sim_ensayo.json`): fórmula cerrada y Monte Carlo (200 000 encuentros por celda, semilla 31). Las dos coinciden en ±0,003. Estas cifras no vuelven a la escala.

### 6.1. Conversión de las ventanas a latidos

**Cámara: 1 paso = 1 latido.**
- Cada latido observa una vez (`ida/core/latido.py:106`).
- Si en el latido no se actuó, la observación gasta un paso con `esperar` (`ida/mundos/camara/adaptador.py:117-119`).
- Cada Actuación es una sola primitiva (`ida/mundos/camara/cuerpo.py:29`, `:37-43`), y cada primitiva avanza un paso (`ida/mundos/camara/entorno.py:288-298`).
- La ventana está presente en los pasos `inicio` a `inicio + ventana − 1` (`entorno.py:221-227`). Así:
  - la ventana de la elección (`"ventana": 4`, `ida/mundos/camara/pruebas/extincion_eleccion.json`) son **4 latidos**;
  - la de la respuesta demorada (48 pasos) son **48 latidos**. El DIAGNOSTICO, 1a, lo confirma: «48 de 48» latidos con la misma decisión.

**Laboratorio de MiniGrid** (solo información; ventana de 16 pasos):
- una Actuación son los giros más el acto final, hasta 3 primitivas, y en el modo cambiante solo los giros (`ida/cuerpos/cuadricula/motor.py:150-161`);
- un latido sin acto gasta un paso (`ida/mundos/minigrid/adaptador.py:352-354`);
- en la elección del laboratorio, que entra en el modo cambiante (DISENO del 0c, apartado 0d), 16 pasos son **entre 8 y 16 latidos**.

### 6.2. Proporción de encuentros sin respuesta y latencia

La latencia es el índice del primer «sí» en latidos (0 = el primer latido), condicionada a responder. En `main` es siempre 0.

| Ventana (latidos) | v | `main` | **τ = 6 (fijada)** | Latencia, τ = 6 | Solo información: τ = 1 · 3 · 8 · 10 |
|---|---|---|---|---|---|
| **Elección, cámara (4)** | **0,50** | 0,500 | **0,630** | 1,36 | 0,063 · 0,397 · 0,707 · 0,758 |
| Elección, cámara (4) | 0,75 | 0,250 | 0,397 | 1,22 | 0,004 · 0,158 · 0,500 · 0,574 |
| Respuesta demorada, cámara (48; información) | 0,50 | 0,500 | 0,004 | 7,98 | 0,000 · 0,000 · 0,016 · 0,036 |
| Respuesta demorada, cámara (48; información) | 0,75 | 0,250 | 0,000 | 3,85 | 0,000 · 0,000 · 0,000 · 0,001 |
| Elección, laboratorio (8 a 16; información) | 0,50 | 0,500 | 0,397 a 0,158 | 2,90 a 5,18 | — |
| Elección, laboratorio (8 a 16; información) | 0,75 | 0,250 | 0,158 a 0,025 | 2,35 a 3,44 | — |

**Frente a P2: 0,630 > 0,21. PARA.** El τ más alto que cumpliría P2 en la ventana de 4 latidos es 1,78 con v = 0,5, y 3,55 con v = 0,75.

### 6.3. Para P3 (información, no puerta)

Probabilidad de responder en una ventana de 4 latidos según v (`respuesta_en_4_latidos_segun_v` del JSON):

| v | `main` | τ = 6 | τ = 1 |
|---|---|---|---|
| 0,1 | 0,10 | 0,07 | 0,34 |
| 0,2 | 0,20 | 0,14 | 0,59 |
| 0,5 | 0,50 | 0,37 | 0,94 |
| 0,9 | 0,90 | 0,78 | 1,00 |

- **Con τ = 6**, en ventanas de 4 latidos se responde menos con cualquier v. Previsiblemente baja la adquisición de la elección en la cámara.
- **Con τ = 1**, se responde mucho más con v bajos. En la extinción (fase B, v en descenso), la respuesta al activo se mantendría más, y la firma A_fin − B_fin podría perder magnitud.
- No medido.

### 6.4. Qué mediciones dejarán de ser idénticas a `main` (desde el código, sin medir)

Con el interruptor encendido hay una extracción de `ctx.azar` por clave y latido sin compromiso con 0 < x < 1, donde hoy hay una por encuentro. Las extracciones extra desplazan todos los usos posteriores de `ctx.azar`: el empate del Tribunal (`tribunal.py:59-60`), la elección al probar (`alimentarse.py:249`) y la exploración de `Estrategia`. A partir de la primera extra, la vida deja de ser idéntica.

| Medición | Se espera que difiera | Por qué |
|---|---|---|
| Pruebas animales, `ida` y `sin_r2` (cámara y laboratorio) | Sí | Sin manual: hábito tras la primera comida (DIAGNOSTICO, 1b) |
| Pruebas animales, `sin_r11` | Probablemente | Sin hábito (v = 0), pero con el primer contacto (x = p < 1 si hay fuente creída) y con el olvido |
| MiniGrid sin manual (P4) | Sí | La meta se aprende comiéndola: hábito y primer contacto |
| MiniGrid con manual | Posible, **no verificado** | La meta está declarada NUTRITIVO (`ida/mundos/minigrid/minigrid_manual.json:11-12`), así que no hay sorteo del hábito sobre ella. Puede haber primer contacto con p < 1 (fuente conocida, cosa nueva al alcance, hambre > 0) |
| Crafter con manual | Probablemente | Fuentes conocidas por el manual (`ida/mundos/crafter/crafter_manual.json:9-36`) y cosas nuevas al alcance con hambre: primer contacto con p < 1 |
| `equivalencia.py` con el interruptor apagado | No (P1) | Camino de `main` |

## 7. Las puertas (fijadas antes de medir; nada se cambia después)

Copiadas del encargo. Lo que propongo cambiar va marcado **[PROPUESTA]** y espera la aprobación del autor.

**P1.** Con el interruptor apagado, `EQUIVALENCIA: OK` (idéntico a `main`).

**P2. El vacío de la elección.**
- **Medida:** con la misma definición que el DIAGNOSTICO, la proporción de encuentros tras la primera comida sin respuesta en la extinción con elección. **Puerta:** ≤ 21 % (la mitad del 42 % de `main`).
- **Muestra:** semillas de desarrollo 31 y 32, 60 vidas.
- **Definición operativa** (la de `analiza_eleccion_camara.py` del 0b, en la rama `mundo/respuesta-demorada`), condición «normal» de la cámara, fase A:
  - **Universo:** las ventanas con al menos una comida previa del activo y una confianza de NUTRITIVO del activo < 0,5 en su primer latido. En `main`, 201.
  - **«Sin respuesta»:** en ningún latido de la ventana con el activo a la vista la decisión del hábito sobre su clase es «sí». Es lo mismo que en `main` era «sorteo en no» (84/201 = 41,8 %), porque allí la decisión era una por ventana.
- **Trazador de solo lectura:** una copia en esta carpeta de `traza_eleccion_camara.py` del 0b, sin su dependencia de `laboratorio_rd`. Lee `_encuentros` después de cada latido.
- **Comprobaciones:**
  - con el interruptor apagado, el objeto respondido en cada ensayo es idéntico a los datos de `main` (60/60) y la cuenta da 84/201;
  - la traza no cambia la vida: también 60/60 con el interruptor encendido, frente a `laboratorio.py` sin traza.

**P3. Regresión de la fase 1.**
- **Pruebas que entran, según el inventario de 1.3:**
  - extinción con elección (adquisición, extinción y recuperación) en la cámara y en el laboratorio, con `ida`, `sin_r11` y `sin_r2`;
  - olvido (R10);
  - apetito específico (cámara);
  - instinto del laboratorio.
- **Puerta:**
  - mismos veredictos que `main`;
  - cada firma que en `main` da «aparece» conserva al menos el 50 % de su magnitud;
  - 60 vidas por celda (semillas 31 y 32);
  - la ventaja del instinto de la cámara no es puerta (F1-12): solo se informa.
- **Línea base de `main`:** los datos de `datos/evaluacion/fase2_paso0c/iteracion2/rama2/`, medidos con el código de conducta de `main` (`ce92040`, el que se fusionó en `20c329f`). Se reutilizan, como pide la HOJA («la línea base de `main` se mide una vez»). No incluyen el olvido del laboratorio de MiniGrid.
- **[PROPUESTA] El olvido del laboratorio de MiniGrid queda fuera.** Cuesta unos 58 min de CPU por versión y no tiene línea base de `main` tras el 0c (la de `datos/evaluacion/fase2_paso0c/main/` es de `893589d`, anterior al cambio de conducta del laboratorio). Con él, P3 sola pasa de 2 h de CPU (apartado 8). R10 se mide en la cámara, donde el DIAGNOSTICO observó el sorteo del olvido (1a).

**P4. DoorKey-5x5 sin manual, no inferior a `main`.**
- **Pareja de validación libre:** 65–66 (`docs/HOJA_DE_RUTA.md`, líneas 50 y 147), una sola vez.
- **Margen:** −5 pp (PROTOCOLO_MINIGRID; `herramientas/resumen_minigrid.py:68`), con el IC 95 % de Newcombe para proporciones pareadas y `veredicto_pareado`. Las semillas 65 y 66 son de validación, así que vale `resumen_minigrid.py pareada` (no hace falta `pareada_desarrollo.py`).
- **Potencia.** Con la fórmula del protocolo, `n = (1,96 + 1,75)² · d / 0,05²` (`resumen_minigrid.py:24`):
  - el éxito de `main` es p = 0,54 en 31 y en 32 (`rama2/mg_n2_sin_{31,32}.json.gz`, 27/50 cada una);
  - las extracciones extra desacoplan el azar, así que se supone el peor caso de pares independientes, d = 2p(1 − p) = 0,497;
  - sale n = 2735 pares: **1400 episodios por semilla (2800 pares)**, rama y `main`.
- **Veredicto:** INFERIOR o NO CONCLUYENTE: el paso no pasa.
- **Pendiente de comprobar antes de medir:** que las semillas por episodio de 65 y 66 con 1400 episodios no entren en ningún bloque reservado.

**P5. Control de humo.**
- **MiniGrid**, semilla 31 (PUERTAS 8.4): las 15 tareas de los niveles 1 a 3, con y sin manual, 50 episodios. **Ninguna tarea INFERIOR.** Línea base de `main`: `rama2/mg_n{1,2,3}_{con,sin}_31.json.gz`.
- **Crafter**, semilla 31, 3 vidas: sin errores. Las cifras, como información frente a la línea base C2 (Score 21,49; duración media de 292,5 pasos).

**En todas las mediciones:**
- plazo lógico 40 y 0 latidos cortados en todo el lote;
- como mucho 3 procesos;
- datos en `F:\code\tmp\fase2_paso0d\` y copiados al final;
- pytest nunca a la vez que las mediciones.

Se para en el primer fallo, en el orden P1, P2, P3, P4, P5.

## 8. Tiempo estimado

Estimado con los `t_segundos` por vida de las mismas órdenes en `main` (`rama2/` y `main/` del 0c; `suma_tiempos.py`, en esta carpeta) y con el tiempo de `equivalencia.py` del paso 0 (3 min 35 s).

| Puerta | CPU (suma de vidas) |
|---|---|
| P1, equivalencia | 4 min |
| P2, traza de la elección de la cámara (60 vidas, interruptor apagado y encendido) | 1 min |
| P3, cámara: elección × 3 agentes (8), olvido (20), apetito (0,4), instinto (0,4) | 29 min |
| P3, laboratorio: elección × 3 agentes (50), instinto (2) | 52 min |
| P4, DoorKey-5x5, 2800 episodios × 2 versiones × 0,3 s | 28 min |
| P5, MiniGrid 31, 15 tareas con y sin manual (10); Crafter 31, 3 vidas (1) | 11 min |
| **Total sin el olvido del laboratorio** | **≈ 125 min de CPU; ≈ 45–50 min de reloj con 3 procesos** |
| Con el olvido del laboratorio (58 por la rama y 58 por la línea base de `main`) | ≈ 241 min de CPU; ≈ 85 min de reloj |

- **Si las 2 h cuentan como tiempo de reloj** con 3 procesos, caben las dos variantes.
- **Si cuentan como CPU**, la variante sin el olvido del laboratorio queda en el límite (≈ 2 h 5 min). Para bajarla:
  - P4 con potencia 0,80 en lugar de 0,96: `(1,96 + 0,84)² · 0,497 / 0,05²` = 1559 pares, 800 por semilla, −12 min;
  - o P5 de MiniGrid solo con manual: −7 min.

## 9. Preguntas para el autor

1. **P2 frente a la escala.** Con el criterio de conservación y τ = `latidos_por_episodio` = 6, la previsión es del 63 % sin respuesta (peor que el 50 % de `main`) frente al 21 % de P2. Cualquier τ de varios latidos falla P2, y solo τ ≤ 1,78 lo cumple. Opciones (no elijo yo):
   - **(a)** Mantener τ = 6 y aceptar que el paso no mejora la elección de 4 latidos. Solo mejora los encuentros de más de 6 latidos (respuesta demorada: del 50 % al 0,4 % sin respuesta). Exigiría redefinir P2.
   - **(b)** τ = 1 (h = x por latido). Previsión de P2: 6 %. Su fundamento, la respuesta libre de Bush y Mosteller y de Estes, no está verificado. Reinterpreta v (no lo conserva por encuentro) y sube mucho la respuesta con v bajos (riesgo para la extinción en P3, 6.3).
   - **(c)** Otro criterio independiente que el autor proponga.
2. **[PROPUESTA] P3:** dejar fuera el olvido del laboratorio de MiniGrid (coste y falta de línea base tras el 0c).
3. **[PROPUESTA] El test `test_la_decision_se_sortea_una_vez_por_encuentro`:** fijarlo al modo de `main` (`TASA_POR_LATIDO = False`) y añadir uno para la tasa.
4. **El interruptor:** ¿encendido o apagado por defecto en la rama hasta pasar las puertas?
5. **El presupuesto:** ¿las 2 h son de CPU o de reloj con 3 procesos?
6. **La clave de probar por objeto** (3): con k objetos nuevos iguales, la tasa total se multiplica como hoy. ¿De acuerdo?

## 10. Ficheros

- `DISENO.md`: este documento.
- `sim_ensayo.py`: la simulación a nivel de ensayo. `.venv\Scripts\python.exe datos/evaluacion/fase2_paso0d/sim_ensayo.py datos/evaluacion/fase2_paso0d/sim_ensayo.json`, 16/12/2026, unos 4 s.
- `sim_ensayo.json`: su salida.
- `suma_tiempos.py`: suma los `t_segundos` por vida de unas carpetas de datos (para el apartado 8).
