# Fase 2 · paso 0b · Diseño de los instrumentos (respuesta demorada, ahorro y medida de Crafter) · v2

> **Nota del 17/12/2026 (encargo 23):** este documento se fusionó sobre `main` `bee7898` en la rama `mundo/respuesta-demorada-sobre-main`. Sus citas «fichero:línea» son del árbol en que se escribió (`eb31282`). Desde entonces han cambiado `herramientas/evaluar_crafter.py`, `herramientas/laboratorio_estadistica.py`, `ida/cuerpos/cuadricula/__init__.py`, `ida/cuerpos/cuadricula/mapa.py`, `ida/mundos/minigrid/laboratorio/entornos.py`, `ida/nucleo/mundo.py`, `ida/sistemas/piezas.py`: para leer esas citas, `git show eb31282:<fichero>`. El texto no se ha reescrito.

Rama `mundo/respuesta-demorada`, que sale de `origin/main` `db8e8d1`. Fecha: 15/12/2026.

- **Estado:** segunda versión del diseño (v1: `9ba55e9`), **para revisión** del director y del revisor y para la aprobación del autor. Es la segunda iteración de diseño: si aparece otro problema de fondo, decide el autor.
- **Qué se ha ejecutado:** nada se ha implementado ni se ha ejecutado IdA. Las únicas ejecuciones son las simulaciones de sintéticos a nivel de ensayo del anexo [`simulaciones/`](simulaciones/), que no usan IdA, ni mundos, ni semillas de mundo.
- **Contexto:**
  - `docs/HOJA_DE_RUTA.md` (Fase 2 · La memoria);
  - `docs/LABORATORIO_ANIMAL.md` (secciones 4, 5, 7.2 y 12);
  - `docs/PUERTAS_CONDUCTA.md` (apartados 8 y 9);
  - `docs/DISENO_COMPONENTES.md` (D4, D6, D7, D9 y D22);
  - `datos/evaluacion/fase1_paso0d/INFORME.md` (modelo de validación de un instrumento, D1–D5).

Convenciones del documento:
- «Laboratorio» es el laboratorio de MiniGrid (`ida/mundos/minigrid/laboratorio/`); «cámara» es la cámara operante (`ida/mundos/camara/`).
- «W» es la clase del operando que se elige; «F», la comida.
- Las predicciones sobre IdA están razonadas sobre el código y **no se han verificado ejecutando IdA**.

---

## 0. Cambios respecto a la v1

Numerados como los puntos de la revisión de la v1.

1. **La muestra es una recogida forzada** (§1.4, §2.1).
   - En la v1, la primera respuesta alimentaba y retiraba las k W. IdA solo comía en una posición, y elegir las otras k − 1 exigía la regla condicional «las que aparecieron son las buenas» (igualación a la posición, que es de la fase 3). Los sintéticos de la v1 daban esa regla por sabida.
   - Ahora cada recogida alimenta y retira solo esa W. En la respuesta se vuelven a cebar las mismas k posiciones, así que IdA solo tiene que recordar **dónde ha comido**.
   - Si la muestra queda incompleta, el ensayo se anula; hay puerta de anulaciones por celda.
   - Se define la **demora efectiva**, desde que se come en cada posición, y se registran el orden de recogida y la primacía y la recencia.
   - Justificación de «quedarse donde se ganó» y la cautela de Olton y Schlosberg (1978) en §1.4. Citas verificadas en §1.4.
   - Los sintéticos v2 recuerdan **donde comieron** (`simulaciones/sim_rd2.py`).
2. **La medida.** Las fórmulas se fijaron en §3.2 antes de rehacer las simulaciones, incluido el criterio para elegir entre la K de la revisión y la alternativa K_R. Con ese criterio, la medida principal pasa a ser **K_R**, basada en la racha de aciertos antes del primer error. La K de la revisión se informa como secundaria.
   - La K de la revisión no cumple el criterio. El nulo motivacional da una firma de carga falsa en 100 de 100 réplicas. La memoria perfecta con lapsos independientes da otra en 94 de 100, por la no linealidad de K en las posiciones recordadas.
   - Con K_R, **(c) ya no necesita que pase (b)**: ningún nulo da un «aparece» falso por encima del 1 % (§3.3).
   - (c) queda definida sobre K/k en dos contrastes, C_carga y C_demora. El segundo separa la capacidad de la demora efectiva.
3. **La motivación.**
   - Se registran por ensayo las omisiones, m y el valor de W.
   - Se añaden dos sintéticos motivacionales (con capacidad y nulo) y otro de motivación con capacidad 4.
   - Con la K de la revisión, el nulo motivacional da K = −1,0, y entre una «rama» y un «main» motivacionales la diferencia sale inflada en +1,0. Con K_R el sesgo desaparece (§3.3).
   - Se fija la puerta de omisiones.
4. **Raciones y hambre** (§2.1).
   - La ración (0,32) se justifica por la práctica de laboratorio, sin depender de los umbrales de IdA.
   - Se quita el argumento de que el hambre en 50 deja RecordarComida bajo su umbral.
   - La alimentación se fija en 50 **también al empezar la respuesta**, con la justificación aritmética.
5. **El ahorro** (§5): la medida S pasa a ser una versión nueva y opcional de la especificación de olvido, sin tocar la validada. Se planea la revalidación completa y se comprueba el reparto de las vidas excluidas.
6. **La reubicación del laboratorio** (§2.2): es un cambio del mundo, en su adaptador, y solo actúa con la opción encendida. Regla fijada: si en el test del aparato aparece una arista no contigua, se para antes de medir IdA.
7. **Crafter** (§6):
   - Las ejecuciones se alargan a 230 000 pasos por semilla (31–33), unas 2390 vidas por versión, con la potencia recalculada.
   - **Corrección de una cifra de la v1:** los registros dan entre 18,3 y 20,3 ms por paso, no 15 ms. Se recalcula el tiempo de máquina.
   - Se escribe que los diagnósticos no sustituyen a la medida.
8. **Decisiones:**
   - La muestra es el operando W con recogida forzada.
   - U = 1,25 y 120 vidas por condición, **confirmados** con la muestra nueva y los sintéticos motivacionales (§3.3).
   - Las semillas 5090–5109 quedan anotadas en `docs/HOJA_DE_RUTA.md` en este mismo commit.
9. **Otros cambios:**
   - D_L, la demora larga de la carga 1, pasa a ser 48 en el laboratorio (era 24), para que cubra su demora efectiva (§2.2).
   - Las ventanas de muestra y de respuesta se ajustan a la recogida forzada (§2.2, §2.3).
   - Los ficheros de simulación de la v1 se conservan en el anexo como registro; los vigentes son los `v2_*`.

---

## 0bis. Condiciones de la aprobación (15/12/2026)

El autor aprueba el diseño v2 (`463eb2e`) con estas condiciones. Se escriben aquí antes de escribir código; donde contradicen el texto de abajo, mandan ellas.

**0a. Ventanas, fijadas con la aritmética de un agente el doble de lento.**
- En la simulación, una elección cuesta r = 6 pasos en el laboratorio y r = 2 en la cámara (§3.1).
- Un agente el doble de lento (r = 12 y r = 4) necesita, para las k = 6 elecciones, 6 × 12 = 72 pasos en el laboratorio y 6 × 4 = 24 en la cámara.

| | Laboratorio | Cámara |
|---|---|---|
| Ventana de respuesta | **12k + 8** pasos (k = 6: 80 ≥ 72) | **4k + 4** pasos (k = 6: 28 ≥ 24) |
| Ventana de muestra (misma regla, para no anular más a un agente lento: s = 12 y s = 4) | **12k + 8** | **4k + 4** |

- En el laboratorio, la ventana cuenta desde que el agente queda en el inicio, mirando al norte (§2.2).
- **Vida, como mucho:**
  - Laboratorio: por bloque, intervalos 24 + muestras Σ(12k + 8) = 228 + demoras 64 + respuestas 228 + traslados al inicio (≤ 12 pasos cada uno, 2 por ensayo: ≤ 144), es decir, 688. Por vida, 4 × 688 + 8 previos × (4 + 20 + 12) = **3040 pasos**.
  - Cámara: por bloque, intervalos ≤ 36 + 84 + 40 + 84 = 244. Por vida, 4 × 244 + 8 × (6 + 8) = **1088 pasos**.
- Lo típico es bastante menos, porque las ventanas se cierran al completarse la muestra o la respuesta.

**0b. Rachas censuradas.** Una celda con más del 10 % de rachas censuradas (parada tras un acierto o fin de ventana) **no cuenta para el hito**, como las celdas con más del 20 % de ensayos anulados.

**0c. Riesgo 2 de §7.1, corregido.** Un agente que recuerda pero elige con ruido da un K_R menor que su memoria. `main` no recuerda las posiciones (§1.5, §1.7), así que el sesgo solo afecta a la rama: es conservador y **endurece el hito**. No es un sesgo igual para la rama y para `main`, como decía §7.1.

**0d. Sintético nuevo: capacidad con elección por otro criterio** (`ruido_cap2`, `ruido_cap4` en `simulaciones/sim_rd2.py`).
- Es capacidad c (2 y 4) que, mientras le queda algo recordado por elegir, elige con probabilidad 0,3 por otro criterio:
  - en el laboratorio, por cercanía: la posición del semidiamante más próxima a la última elegida, y la primera, desde el inicio equidistante, al azar;
  - en la cámara, por el orden de las piezas: la ranura de menor índice.
- Agotado lo recordado, elige al azar.
- Simulación (100 réplicas × 120 vidas, mismo comando que §3.3 con `RD_AGENTES=sin_memoria,capacidad_2,capacidad_4,ruido_cap2,ruido_cap4`; salidas `v2_0d_camara_v120.txt` y `v2_0d_lab_v120.txt`):

| Sintético | K_R medio (cámara / laboratorio) | (b) pasa | C_carga | C_demora | (c) |
|---|---|---|---|---|---|
| capacidad_2 | 2,00 / 2,00 | 100/100 | +0,584 | +0,584 | ap 100 |
| **ruido_cap2** | **1,37 / 1,38** | **38/100 / 39/100** | +0,363 | +0,402 | ap 100 |
| capacidad_4 | 3,33 / 3,33 | 100/100 | +0,167 | +0,167 | ap 100 |
| **ruido_cap4** | **1,97 / 1,96** | 100/100 | +0,183 | +0,220 | ap 100 |

- **Lectura:**
  - Con un 30 % de elecciones por otro criterio, K_R cae un 31 % con c = 2 y un 41 % con c = 4. Con c = 2, (b) deja de pasar en unas 6 de cada 10 réplicas; con c = 4 sigue pasando.
  - (c) sigue apareciendo en todos.
  - Es el tamaño del sesgo conservador de 0c. La K de la revisión cae menos con c = 4 (2,08 frente a 2,80) y da el mismo resultado de (b) con c = 2 (0 de 100).

**0e. Orden de las elecciones de IdA.** En la línea base se informa, en los ensayos con algún acierto, si las primeras elecciones son posiciones de la muestra: la proporción de ensayos cuya 1.ª elección es una posición cebada, por carga, y la posición del primer acierto dentro de la respuesta.

**0f. Márgenes M_A y M_O.**
- El procedimiento queda fijado: el percentil 99 de la mayor diferencia por celda entre dos sintéticos con la tasa de anulación y de omisión de `main`, con 120 vidas y 100 réplicas.
- Las tasas de `main` y los márgenes resultantes se escriben en un commit al terminar la parte 3 de la implementación, antes de que existan datos de ninguna rama con mecanismo (paso 2).

**0g. Cita de Olton y Samuelson (1976).** La referencia probable es «Remembrance of places passed: spatial memory in rats», *Journal of Experimental Psychology: Animal Behavior Processes*, 2, 97–116. La búsqueda del 15/12/2026 no encontró ninguna fuente que la confirme: **queda como no verificada** (título, revista, volumen y páginas). Autores, año y procedimiento siguen verificados por fuentes secundarias (§1.4).

**0h. Semillas 5090–5109.**
- Siguen anotadas en `docs/HOJA_DE_RUTA.md` (línea 124).
- Escaneo del 15/12/2026, con la expresión `(^|[^0-9.])(509[0-9]|510[0-9])([^0-9.]|$)`, sin contar este diseño ni la hoja de ruta:
  - En el código, los documentos y los tests de esta rama y de todas las ramas remotas, todas las coincidencias son ajenas a las semillas: un hash de commit (`08c5095`), contadores de pasos de registros de Crafter (`5100/100000`, `5107/20000`), un decimal (`0,5108`) y el límite superior exclusivo de `range(5080, 5090)` en `tests/test_laboratorio_eleccion.py:158`.
  - En los campos `semilla`, `semilla_base` y `semillas` de las cabeceras de los 2974 JSON de `datos/`, ninguna.
- **Libres.**

**Nota del implementador (no es una condición de la aprobación; para la revisión del informe de la parte 1).**
- La reubicación instantánea del laboratorio (§2.2) haría fallar R1 por construcción. `Core._aprender` registra una transición cada vez que cambia la ubicación (`ida/core/latido.py:271-273`), y `registrar_transicion` no mira la distancia (`ida/nucleo/memoria/lugares.py:66-75`). Un salto al inicio desde una casilla no vecina crea, por tanto, una arista no contigua.
- **Implementación:** el aparato hace la reubicación como un **traslado pasivo de una casilla por Actuación** por el interior, hasta el inicio, y después un giro pasivo hacia el norte. Mientras dura el traslado, el agente no se mueve por sí mismo. Cada casilla se transduce a la odometría como un desplazamiento pasivo (D22). Así, cada observación consecutiva difiere en una casilla como mucho.
- Es la misma reubicación de §2.2, hecha de forma contigua. R1 lo comprueba.

---

## Ajuste de encaje (15/12/2026)

Decisión del autor sobre la parada de B1 (`INFORME_parte1.md`, §4). Se escribe aquí antes de medir nada. Donde contradice el texto de abajo, manda esta sección. Es la única iteración de encaje entre el aparato e IdA: si B1 vuelve a parar, no se ajusta nada más y decide el autor.

**Lo que no cambia.** El instrumento queda aceptado: R0, R1 y R2 cumplen. No se tocan K_R, las puertas, los márgenes ni los sintéticos.

**Causa probable de la parada.** El aparato fija el hambre en un nivel bajo (alimentación 50). Los laboratorios calibran la privación por la conducta: la mínima con la que el animal trabaja de forma fiable en la fase que no exige memoria.

**1. Piloto.**
- Solo los 8 ensayos previos (carga 1, demora 0, sin respuesta): el horario de la vida sin bloques.
- IdA de `main`, que la rama no cambia (R0). Semillas 31 y 32, 30 vidas cada una (60 por nivel y mundo), con la vida k en `Azar(s).derivar(k)`, como en B1. Plazo lógico 40 y 0 latidos cortados.
- Ventana de muestra del piloto: 2 × D_L, para poder medir la latencia completa. Son 96 pasos en el laboratorio y 48 en la cámara. Se escribe `ventana` = (0, 2·D_L), porque la ventana es a·k + b y k = 1.
- Rejilla de alimentación, fijada al empezar el ensayo y la respuesta: 50, 35 y 20, medidos en ese orden. Se mide un nivel en los dos mundos antes de pasar al siguiente. La rejilla se para en el primer nivel que cumple el criterio en los dos mundos, porque los niveles menos privados ya medidos no lo cumplieron.

**2. Criterio.**
- Se elige el nivel menos privado con el que, en los dos mundos, al menos el 80 % de los ensayos previos se recogen con una latencia ≤ D_L.
- Es el mismo nivel para los dos mundos.
- Si ningún nivel lo consigue: PARAR. El problema no es la motivación.
- Definiciones del implementador, fijadas antes de medir:
  - La **latencia de recogida** son los pasos desde que se abre la muestra (en el laboratorio, al acabar el traslado al inicio) hasta el COMER que recoge la W, contando el paso de ese COMER: el campo `latencia` + 1.
    - Corrección antes de medir. Una prueba de funcionamiento del código (2 vidas por mundo, que no cuentan) mostró que el campo `latencia` empieza en 0: una recogida en el primer paso de la muestra vale 0.
    - Una ventana de v pasos admite las recogidas con `latencia` ≤ v − 1, así que la latencia que se compara con una ventana es `latencia` + 1.
    - Con el campo tal cual, p90 podría ser 0 en la cámara, y la ventana k × 0 + 4 no dejaría recoger 6 W.
  - La **proporción** se calcula sobre todos los ensayos previos del nivel y el mundo (480). Un ensayo anulado (sin recogida en 2 × D_L) cuenta como no recogido.

**3. Diagnóstico, en cada nivel medido y en los dos mundos.**
- Qué estrategias ganan los latidos de la muestra de los previos: la proporción de latidos por estrategia ganadora (el nombre de la estrategia de origen de la Acción) y por primitiva (el verbo de la Acción).
- La distribución de la latencia de recogida: cuartiles, p90, máximo y anulados.
- Solo se lee la Onda, para el registro; el organismo no cambia. Sirve para distinguir la falta de hambre de un problema de navegación o de competencia con la curiosidad.

**4. Ventanas, con el nivel elegido.**
- La ventana de muestra y la de respuesta son k × p90 + c, con c = 8 en el laboratorio y c = 4 en la cámara. Se escribe `ventana` = (p90, c).
- p90 es la latencia de recogida del percentil 90 del piloto en ese nivel y ese mundo. Definición del implementador, fijada antes de medir: es el percentil de rango más próximo (el valor en la posición ⌈0,9·n⌉ de las n latencias ordenadas) sobre los 480 ensayos previos, con los anulados como latencia infinita.
- Tope: si p90 > D_L, PARAR, porque la muestra pesaría más que la demora y C_demora perdería sentido.
- Las ventanas valen igual para los sintéticos y, en el paso 2, para la rama.
- El nivel elegido, p90 y las ventanas se escriben en el informe, con un commit, antes de comprobar los sintéticos.
- La especificación `respuesta_demorada.json` de cada mundo pasa a `iteracion_diseno` 2, con el `nivel_fijado` y la `ventana` nuevos y una entrada en `historial_diseno`. Su hash cambia: los datos de R0–R2 y B1 son de la iteración 1.

**5. Comprobación del instrumento con el aparato ajustado.**
- 5 réplicas (r = 0…4, con las semillas de réplica de R2) de `sin_memoria`, `capacidad_2`, `perfecta`, `decaimiento` y `motiv_nulo`, en los dos mundos, con su base pareada y 60 vidas por semilla, como en R2.
- Puerta: cada sintético da su veredicto esperado de §3.3 en al menos 4 de 5 réplicas. Son las puertas de R2 que le tocan: (b) no pasa y (c) no aparece en los nulos; (b) pasa y (c) aparece en `capacidad_2`; (c) no aparece en `perfecta` y en `decaimiento`.
- Si no la cumple: PARAR.

**6. B1 de nuevo, con el aparato ajustado.**
- Las mismas reglas de parada: anulados ≤ 20 % y omisiones ≤ 40 % en cada celda.
- Si cumple, se calculan M_A y M_O (B2) con la regla de §3.3 y se escriben en un commit antes de que exista ninguna rama con mecanismo.
- Si vuelve a parar, se PARA sin ajustar nada más. No hay más iteraciones de encaje, y decide el autor. Las salidas posibles son posiciones más cercanas en el laboratorio, o la decisión expresa de juzgar el hito solo en la cámara, como limitación escrita.

---

## 1. Cómo respondería IdA de `main` hoy

### 1.1 Qué se guarda del «dónde»

- **`registrar_donde`** (`ida/nucleo/memoria/lugares.py:96-99`) guarda **un lugar por clase**: sobrescribe `donde[clase]`, no decae y no borra nada al ver otra clase en el mismo lugar. `donde_esta` (101–105) lo lee. `olvidar_donde` (107–109) solo lo admite el autor `RecordarComida` (línea 37; D7, `AUTORES_DONDE`).
- **El Componente `Localizacion`** (`ida/core/memoria/localizacion.py`) decide qué lugar se anota:
  - Lo que está a proximidad ≥0,9 se anota en la **ubicación propia** (44–47); el `continue` sale antes de llamar a `ubicacion_de`.
  - Lo lejano se anota con `Cuerpo.ubicacion_de`, solo la instancia más próxima de cada clase (49–50; el `>` es estricto).
  - Si hay a la vez algo cercano y algo lejano de una clase, manda lo cercano (51–52).
  - Tras un éxito de COGER, COMER o USAR, se anota la ubicación propia (54–61).
- **El cuerpo de cuadrícula** da `<nombre>_x_y` (`ida/cuerpos/cuadricula/__init__.py:101-109`). El cuerpo por defecto da `None` (`ida/nucleo/mundo.py:79`).
- **`MapaCuadricula`** guarda la última clase vista de cada casilla (`ida/cuerpos/cuadricula/memoria.py:96-102`). Solo la usa `ir_por_el_mapa` (`ida/cuerpos/cuadricula/mapa.py:20-64`), a través de `perseguir_metas` de S3 (`ida/s3/comun.py:83-97`).

### 1.2 Del «dónde» a la acción

- **`RecordarComida`** (`ida/s2/reaccionar/estrategias/recordar_comida.py`):
  - Se activa con hambre ≥0,35, peligro <0,4 y **nada a la vista con nutritivo ≥0,3** (31–33).
  - Los candidatos son las clases con NUTRITIVO ≥0,55 (41–45).
  - Si el destino es «aquí» y la clase no se ve, olvida (46–48).
  - La ruta exige que la puerta sea un lugar a la vista (50–54).
  - El plan y la evocación están apagados (`ida/nucleo/mundo.py:247,251`).
- **`acercarse_a_clase`** (`ida/s3/comun.py:100-132`) lee `donde_esta` (124).
- **`Alimentarse`** (`ida/s1/reaccionar/estrategias/alimentarse.py`):
  - El hábito va por clase (108–115) y exige `cree` ≥0,5 (122).
  - El primer contacto se sortea por id (204–225).
  - COMER exige alimentación <95 (324–336).
  - Come la mejor pieza por nutritivo (344–349) y se acerca por `_destino_comida` (350–361; `ida/s1/comun.py:139-141`).
  - `mejor` es un `max`: en empate gana la primera pieza (`ida/sistemas/piezas.py:30-32`).
- **`Valor`** (`ida/s2/interpretar/valor.py:29-36`) y **R11** valoran **por clase**; ni la posición ni la instancia intervienen.
- **El Tribunal** da el plus de continuidad por estrategia (`ida/core/actuar/tribunal.py:53-54`) y decide los empates de menos de 0,02 al azar (59).
- **El actuador**:
  - `sobre_que` (`ida/core/actuar/actuador.py:86-106`) devuelve `None` si el destino es la ubicación propia (97).
  - Un COMER sin éxito se marca `sin_evidencia` (52).
  - Un COMER que no nutre llama a `sin_valor` «aunque la cosa cambie o desaparezca» (`ida/nucleo/memoria/proposiciones.py:758-762`).

### 1.3 La muestra «tapar» (descartada en la v1)

Con F tapada por una cubierta C en la misma posición, ocurre lo siguiente:
- `donde[F]` sobrevive (`lugares.py:96-99`).
- Ningún camino lleva de «F estuvo en k» a actuar sobre C en k: R11, Valor y el hábito van por clase (§1.2).
- `RecordarComida` busca F, no C. Se bloquea si C se cree nutritiva (31–33). Si no, o se para al lado de k (la puerta da `None`; 50–54) o llega, no ve F y olvida (46–48).
- Un COMER sobre una C que destapa F no nutre y refuta el NUTRITIVO de C (`proposiciones.py:758-762`).

Conclusión (sin cambios): con «tapar», `main` no puede hacer la prueba.

### 1.4 Cómo lo resuelve el aparato: el operando W con recogida forzada

**El procedimiento.** Es la fase forzada del laberinto radial:
- **Muestra:** se presentan k W, de la misma clase, en k de las N posiciones. **Cada** COMER sobre una W (toggle en el laboratorio, morder en la cámara) da la ración y retira **solo esa** W. Las demás siguen hasta que se recogen o hasta que acaba la ventana. Si al acabar la ventana falta alguna, el ensayo se **anula** (§2.1).
- **Demora.**
- **Respuesta:** W en las N posiciones, con las **mismas k** cebadas de nuevo. Como mucho hay k elecciones sin reposición, y cada elección, acierto o error, retira solo esa W.

Con este diseño, en todas las cargas IdA solo tiene que **volver a donde comió**. No hace falta la regla «lo que apareció en la muestra es lo bueno», que en la v1 era necesaria para las k − 1 posiciones en las que no comía.

En el laboratorio, W es una subclase de `_Comedero` (`ida/mundos/minigrid/laboratorio/entornos.py:47-58`), cuyo toggle llama a `env.responder`. En la cámara, W es una clase de la caja ofrecida por ranura (`ida/mundos/camara/entorno.py:279-281`).

**Por qué «quedarse donde se ganó» (win-stay):**
- La prueba supone que una fuente que dio comida la vuelve a dar tras la demora. Es la contingencia del aparato: las fuentes se reponen.
- Es también lo que ya hace IdA. `Localizacion` anota la ubicación propia tras un COMER con éxito (`localizacion.py:54-61`). `RecordarComida` vuelve a donde estuvo la comida cuando no la ve (`recordar_comida.py:41-54`). No hay en el código ningún mecanismo que favorezca cambiar de sitio tras ganar.
- **Cautela:** en el laberinto radial, las ratas tienden de forma espontánea a **cambiar** de sitio tras ganar (win-shift). La estrategia win-shift se aprende deprisa y la win-stay despacio o nada, y cuando se premia toda elección predomina el cambio (Olton y Schlosberg, 1978).
  - Por tanto, esta prueba no es directamente comparable con el rendimiento de las ratas en el radial: para una rata, la versión win-stay sería la difícil.
  - Si IdA mostrara una tendencia a cambiar, aparecería como un K_R por debajo del nulo. Se informará y no se corregirá en el aparato.

**Citas** (verificadas el 15/12/2026 por búsqueda bibliográfica, con fuentes secundarias; no he leído los artículos completos):
- **Olton, D. S. y Schlosberg, P. (1978).** Food-searching strategies in young rats: win-shift predominates over win-stay. *Journal of Comparative and Physiological Psychology*, 92(4), 609–618. Verificados la referencia y el resumen.
- **Dunnett, S. B. (1985).** Comparative effects of cholinergic drugs and lesions of nucleus basalis or fimbria-fornix on delayed matching in rats. *Psychopharmacology*, 87, 357–363.
  - Verificada la referencia. Que este trabajo y los siguientes de Dunnett establecieran el DMTP con palancas retráctiles consta en fuentes que lo citan, no en el artículo, que no he leído.
  - Se cita solo como precedente de la igualación a la posición, que **ya no** es el diseño de este documento.
- **Olton y Samuelson (1976), el laberinto radial:** autores, año y procedimiento verificados por fuentes secundarias. **Título y revista sin verificar.** La referencia probable («Remembrance of places passed: spatial memory in rats», *J. Exp. Psychol.: Anim. Behav. Process.*, 2, 97–116) tampoco se pudo verificar (condición 0g).

### 1.5 Carga ≥2

- `registrar_donde` guarda **una** instancia por clase. Con la recogida forzada es la ubicación propia tras el **último** COMER con éxito (`localizacion.py:54-61`): en el laboratorio, la casilla desde la que se recogió la última W; en la cámara, `"camara"`.
- `MapaCuadricula` tiene las casillas mientras se ven, y al retirarse cada W la sobrescribe con pared si ve la retirada (§2.2).
- Con carga ≥2, `main` no tiene ningún registro de las k posiciones donde comió. En el mejor caso guarda la última, lo que equivale al sintético `un_lugar`.

### 1.6 La cámara

- Todo se ve a proximidad 1, con id `{clase}_{r}` (`ida/mundos/camara/adaptador.py:117-123`), y la ubicación es constante, `"camara"` (36).
- `Localizacion` anota en la ubicación propia (`localizacion.py:44-47`) y nunca llama a `ubicacion_de`. `CuerpoCamara` no lo define (`ida/mundos/camara/cuerpo.py:79-88`).
- `main` no tiene ningún «dónde» por ranura.

### 1.7 Predicción para `main` (no verificada con IdA)

- **En la respuesta:** W está a la vista y es creída nutritiva, así que `RecordarComida` está bloqueada (`recordar_comida.py:31-33`). La elección sale de `Alimentarse`: la mejor pieza por nutritivo (344–349), con empates por orden (`piezas.py:30-32`). Ninguna vía usa las posiciones donde comió.
- **Predicción en los dos mundos, en todas las cargas y demoras:** K_R ≈ 0 frente a `sin_memoria`, con un posible sesgo de posición determinista que el contrabalanceo reparte. Como mucho, K_R ≈ 1 si alguna vía usara `donde[W]` (como `un_lugar`), por debajo de U = 1,25.
- **Errores:** cada COMER sin efecto devalúa W (`proposiciones.py:758-762`). Se esperan omisiones y paradas tras un error, como en el sintético `motiv_nulo` (§3.1). Por eso la medida principal es K_R (§3.2).

---

## 2. El aparato en los dos mundos

### 2.1 Común a los dos

- **N = 9 posiciones**, con W de la misma clase en todas: «caja» en el laboratorio y «cuenco» en la cámara.
- **Posiciones cebadas** con mazos equilibrados: cada posición sale el mismo número de veces por vida y por carga.
- **Elección con contrabalanceo, sin comparar con el azar:** la medida principal es un ΔK_R pareado con `main` en las mismas semillas.
- **Muestra (recogida forzada, §1.4).** Se registran:
  - la posición y el instante de cada recogida y su orden;
  - la duración de la muestra;
  - si se anuló.
- **Anulación:** si al acabar la ventana de muestra no se han recogido las k, se retiran las W que queden, no se presenta la respuesta y el ensayo cuenta como anulado. La puerta de anulaciones, en §3.2.
- **Respuesta registrada:** como mucho k elecciones sin reposición (un COMER sobre una W). Cada una retira solo esa W; el acierto da la ración y el error no da nada.
  - Se registran: m (las elecciones hechas), H, la racha R, cada elección (posición, acierto y latencia), si la racha quedó censurada (fin de ventana tras un acierto) y la omisión (m = 0).
- **Demora D:** se cuenta desde el final de la muestra (la última recogida). Para cada posición se registra la **demora efectiva**: el tiempo desde comer en ella hasta la primera elección.
- **Horario:**
  - 8 ensayos previos de solo muestra (carga 1, demora 0), para adquirir W.
  - 24 ensayos de prueba en 4 bloques, cada uno con las 6 celdas permutadas: (1, 0), (1, 4), (1, D_L), (2, 4), (4, 4) y (6, 4). D_L es 48 en el laboratorio y 24 en la cámara (§2.2 y §2.3). Demoras y cargas van **intercaladas al azar dentro de la vida**.
- **Ración: 0,32** de alimentación, en [0, 100], por recogida o acierto.
  - Es la práctica del laboratorio: una ración pequeña, para que el animal no se sacie dentro de la sesión, como las bolitas de 45 mg en las ratas.
  - Es la misma ración que ya usa la prueba de extinción (LABORATORIO_ANIMAL, sección 5: «la ración (0,32)»; `ida/mundos/camara/entorno.py:101`).
  - Comprobación posterior: en un ensayo caben como mucho 12 raciones (6 de muestra y 6 de acierto), es decir, +3,84 puntos. Con la alimentación en 50, el máximo dentro del ensayo es 53,84, lejos del tope de 100 y del 95 de COMER.
- **Hambre:**
  - La alimentación se fija en **50** al empezar cada ensayo **y al empezar la respuesta**. Es el precedente `nivel_D` = 50 del laboratorio (LABORATORIO_ANIMAL, sección 8.3: «se fija en 50 al empezar D»).
  - El mecanismo ya existe: las fases con `nivel` fijan la alimentación (`ida/mundos/camara/entorno.py:67-76`; `ida/mundos/minigrid/laboratorio/entornos.py:99-104`). Aquí se aplica por ensayo.
  - **Por qué también en la respuesta:**
    - Sin esa segunda fijación, al empezar la respuesta la carga 6 llevaría 5 raciones más que la carga 1 (+1,6 puntos) y gastaría el tiempo extra de su muestra a 0,04 por paso (LABORATORIO_ANIMAL, sección 5).
    - En la cámara (unos 10 pasos más) quedan unos +1,2 puntos. En el laboratorio (unos 30 pasos más) quedan +0,4. En el laboratorio con un agente el doble de lento (60 pasos), −0,8.
    - En `hambre()` = (70 − alimentación)/70 (`ida/nucleo/soma.py:45-47`), la diferencia es ≤ 0,023.
    - Es pequeña, pero su signo depende de la **velocidad del agente**, que puede diferir entre la rama y `main` (en MiniGrid, el hambre es un reloj). Fijarla elimina ese confusor sin recurrir a ningún umbral interno de IdA.
    - Se registra la alimentación justo antes de fijarla, para informar por carga de la saciedad que se habría producido.
- **Valor de W:** al empezar cada respuesta se registra la confianza del NUTRITIVO de W. Solo se lee para el registro: el aparato no lo usa.
- **Registro por ensayo:**
  - celda (carga y demora);
  - posiciones cebadas;
  - muestra: orden e instantes de recogida, duración y anulación;
  - respuesta: elecciones con latencias, m, H, R, si la racha quedó censurada y la omisión;
  - demora efectiva por posición;
  - posiciones del ensayo anterior (para la PI);
  - alimentación antes y después de cada fijación;
  - valor de W;
  - correcciones de odometría y aristas nuevas (en el laboratorio).

### 2.2 El laboratorio de MiniGrid

- **Geometría:**
  - Inicio en (0,0), mirando al norte.
  - Las 9 posiciones forman un semidiamante a distancia de Manhattan 4 (dx = −4…4, dy = 4 − |dx|), todas a igual distancia del inicio.
  - Una posición sin W es pared, como las retiradas que ya existen (`entornos.py:229,231,280,295`).
- **Vista:** `agent_view_size` = 9. El alcance de proximidad es 12 (`ida/mundos/minigrid/adaptador.py:361`), y a distancia 4 la proximidad es 0,67. El test del aparato comprueba que las 9 posiciones se ven desde el inicio.
- **Reubicación (aceptada en la revisión como cambio del mundo):**
  - Al empezar la muestra y al acabar la demora, el aparato pone al agente en (0,0) mirando al norte.
  - Vive en el adaptador del laboratorio (`MundoLaboratorio`, `ida/mundos/minigrid/laboratorio/adaptador.py`), **solo con la opción encendida**.
  - Se transduce como un desplazamiento pasivo (vestibular) que se suma a `self.odometria` (D22). Sin esa transducción, la odometría no corregiría el salto (solo corrige en radio 1 y con al menos 8 referencias: `ida/cuerpos/cuadricula/odometria.py:76-98`), y `_moviles` marcaría objetos como agentes (`adaptador.py:402-431`).
  - **Regla fijada antes de medir:** el test del aparato recorre vidas con la opción encendida y un agente de prueba, y cuenta las aristas no contiguas que anota `registrar_transicion` (`ida/core/latido.py:271`) y las correcciones de odometría. **Si aparece alguna arista no contigua, o alguna corrección, el aparato no vale tal cual y se PARA antes de medir IdA.**
- **`acceso_en` por W:** la rama de elección actual no llama a `_acceso` (`entornos.py:202-216` frente a 224). El aparato nuevo lo anota por W.
- **Ventanas y aritmética, en pasos (`env.step`):**
  - Muestra: ventana de 8k + 8 pasos. Una recogida cuesta unos 6 pasos (2–4 de movimiento, giros y toggle); es el supuesto de la simulación.
  - Respuesta: ventana de 16 + 6(k − 1).
  - Intervalo entre ensayos: 4.
  - Por bloque, como mucho: intervalos 24 + muestras Σ(8k + 8) = 168 + demoras 0 + 4 + 48 + 4 + 4 + 4 = 64 + respuestas Σ(10 + 6k) = 150, es decir, 406.
  - Por vida, como mucho: 4 × 406 + 8 previos × 20 = **1784 pasos**. Lo típico, estimado con 6 pasos por recogida o elección, son unos 1350.
  - En latidos: 1–3 primitivas por latido (`MAX_SINERGIA` = 3; `ida/mundos/minigrid/adaptador.py:102`), así que entre 450 y 1800 latidos por vida.
  - Demora efectiva simulada con D = 4 (6 pasos por recogida o elección): carga 1 → 10, carga 2 → 13, carga 4 → 19, carga 6 → 25. Con el doble de lentitud: 16, 22, 34 y 46. **D_L = 48** las cubre en los dos casos (regla de interpretación de (c), §3.2).

### 2.3 La cámara operante

- **9 ranuras**, con W = «cuenco».
- **El «dónde» es la ranura,** por `Cuerpo.ubicacion_de` (D22):
  - `CuerpoCamara.ubicacion_de(pieza)` → `"camara_ranura_{r}"`, leyendo `datos["ranura"]` (`adaptador.py:117-123`). Tiene que ser distinto de `"camara"` por `actuador.py:97`.
  - En el cuerpo solo se añade ese método. `Localizacion` no lo llama con proximidad 1 (`localizacion.py:44-47`), así que la conducta no cambia. Se verifica con D4 (§2.7).
- **Ventanas:** muestra 2k + 4, respuesta 2k + 4, intervalo 2–6 y **D_L = 24**.
- **Aritmética:** como mucho 4 × (36 + 54 + 40 + 54) + 8 × 12 = **832 pasos por vida**, con 1 paso = 1 latido.
- Demora efectiva simulada con D = 4 (2 pasos por recogida o elección): 6, 7, 9 y 11 para las cargas 1, 2, 4 y 6, siempre ≤ D_L.

### 2.4 Que equivocarse cueste y que la búsqueda sin memoria no gane

- Con la recogida forzada sigue habiendo **como mucho k elecciones**. Cada error retira esa W sin comida y gasta una elección; en el laboratorio cuesta además pasos.
- **Demostración v2** (§3.3, `v2_camara_v120.txt`):
  - `busqueda` (orden fijo): ΔK_R +0,01; pasa (b) 0 de 100.
  - `busqueda_rotatoria`: +0,00; 0 de 100.
  - Con K_R y U = 1,25, buscar sin memoria no supera al nulo.

### 2.5 La medida y el radial de Olton y Samuelson (1976)

- **En el radial:** se mide cuántas revisitas hace el animal a brazos ya vaciados; aquí se mide cuántas de las k posiciones donde comió elige antes de equivocarse (K_R, §3.2).
- **Por qué no se usa el radial tal cual:** una revisita de IdA se confundiría con la continuidad del Tribunal (`tribunal.py:53-54`). Y retirar lo ya elegido, que es lo que hace que equivocarse cueste, elimina la propia medida de las revisitas.
- **Diferencia de lógica:** el radial clásico es win-shift (no volver), y esta prueba es win-stay (volver) (§1.4).

### 2.6 Opción apagada por defecto

- La opción es `respuesta_demorada`, una por mundo, en `ida/mundos/<mundo>/laboratorio/` y apagada por defecto. Con ella apagada, no actúan ni la reubicación ni las fijaciones de hambre por ensayo.
- `CuerpoCamara.ubicacion_de` existe siempre, pero nadie la llama (§2.3).
- **Comprobación, como D4 del paso 0d:**
  1. Hashes de los registros de todas las pruebas de la cámara y de las de extinción y olvido del laboratorio, en las semillas 31–32, frente a `origin/main`: todos idénticos.
  2. `INSTRUMENTO: OK` con la opción apagada.
  3. `herramientas/equivalencia.py` en `EQUIVALENCIA: OK`.

### 2.7 Variantes reservadas (anotadas en `docs/HOJA_DE_RUTA.md`)

- **Escaneo:** las semillas 5090–5109 no aparecían en el código, la documentación, los tests ni ninguna rama remota.

| Mundo | Variante | Semillas |
|---|---|---|
| Laboratorio | W = «bola», semidiamante reflejado (mirando al sur), D_L = 56 | 5090–5099 |
| Cámara | W = «plato», orden de las ranuras invertido, D_L = 32 | 5100–5109 |

- Se usan una sola vez, cuando la firma y la ablación ya salgan con las semillas de desarrollo (PUERTAS_CONDUCTA, apartado 9).

---

## 3. Sintéticos y puertas del instrumento

### 3.1 Sintéticos v2 (`simulaciones/sim_rd2.py`)

- **Nivel de simulación:** ensayo, con tiempo en pasos (s pasos por recogida y r por elección: cámara s = r = 2; laboratorio s = r = 6; laboratorio lento, 12).
- **Qué recuerdan:** todos los agentes recuerdan **donde comieron**: en la muestra y en los aciertos de la respuesta.
- **Comunes a todos:** fallo de recogida de 0,01 por posición (anulaciones) y omisión de base de 0,05.

| Sintético | Qué es |
|---|---|
| `sin_memoria` | Elige al azar. |
| `busqueda` | Orden fijo de posiciones. |
| `busqueda_rotatoria` | Orden fijo con un inicio que rota de un ensayo a otro. |
| `un_lugar` | Recuerda la última posición donde comió (como `registrar_donde`). |
| `interferencia` | Elige primero donde comió en el ensayo anterior. |
| `perfecta` | Recuerda todas las posiciones donde comió en el ensayo. |
| `perfecta_lapsos` | Igual, pero pierde cada posición con probabilidad 0,1, independiente. |
| `decaimiento` | Sin límite de capacidad; cada posición se recuerda con exp(−edad/τ), con τ = 15 pasos en la cámara y 60 en el laboratorio. Solo el tiempo: es el nulo de la demora efectiva. |
| `capacidad_2`, `capacidad_4` | Almacén de c posiciones por recencia, sin etiqueta de ensayo: lo nuevo desplaza lo más antiguo. |
| `motiv_nulo` | `sin_memoria` con una motivación que se extingue con los errores (abajo). |
| `motiv_cap2`, `motiv_cap4` | Capacidad c con la misma motivación. |

**La motivación:**
- El valor v de W baja con cada error (v ← 0,75·v) y sube al comer (v ← v + 0,15(1 − v)).
- Con v bajo hay más omisiones al empezar la respuesta (probabilidad 0,05 + 0,95(1 − v)), más paradas tras un error (probabilidad 1 − v) y más fallos de recogida (0,01 + 0,2(1 − v)).
- Las paradas son solo tras un error, como la devaluación de R2 (`proposiciones.py:758-762`).

### 3.2 Fórmulas y puertas (fijadas antes de rehacer las simulaciones)

Notación: N = 9 posiciones; k, la carga (las posiciones cebadas, que son aquellas donde se comió en la muestra); en cada ensayo válido, m (1 ≤ m ≤ k) elecciones hechas, H aciertos entre ellas y R, la **racha**: los aciertos antes del primer error (R = H si no hay error). Un ensayo es **válido** si la muestra se completó (no anulado) y m ≥ 1. Los ensayos con m = 0 son **omisiones** y van aparte. α = 0,01; `comparar_medias` (`herramientas/laboratorio_estadistica.py:96-108`): Wilcoxon, IC 95 % y veredictos «aparece», «no aparece» y «sin potencia».

**Medidas por ensayo:**
- **K** (la de la revisión): K = k · (H/m − k/N) / (1 − k/N). Con m = k coincide con (H − k²/N)/(1 − k/N). Con elección al azar sin reposición, E[H/m] = k/N y E[K] = 0; con memoria perfecta, K = k.
- **K_R** (la corrección que se propone si K no aísla la motivación, punto 3 de la revisión): K_R = (R·(N − k + 1) − k) / (N − k).
  - Justificación: si el agente elige primero las m* posiciones que recuerda y luego al azar, el número esperado de aciertos al azar antes del primer error, con g = k − m* buenas y b = N − k malas, es g/(b + 1). Por tanto E[R | m*] = m* + (k − m*)/(N − k + 1), que es **lineal** en m*, y K_R la invierte: E[K_R] = m*. El azar da 0 y la memoria perfecta, k.
  - Una parada **después de un error** no trunca R. Una parada después de un acierto, o el fin de la ventana, sí: se registra como «racha censurada».

**Medidas por vida y celda (carga, demora):** K̄(k, D) es la media de K (o de K_R) en los ensayos válidos de la celda, y K/k es su versión normalizada (la memoria perfecta da 1 en todas las cargas). Una vida sin ensayos válidos en una celda no entra en las medidas que usan esa celda, y se cuenta.

**Puertas del instrumento:**
- **(a) Carga 1, demora 0:** K̄(1, 0) del agente menos el de la base pareada, con margen 0,15.
- **(b) Capacidad:** K_med = media de K̄(k, 4) en k ∈ {2, 4, 6}; ΔK = K_med(agente) − K_med(base), pareado por vida. **Pasa si** Wilcoxon sobre (ΔK − U) da p < 0,01 con media > 0, con U = 1,25.
- **(c) Firma de carga, en dos contrastes de K/k, con margen 0,10 cada uno:**
  - C_carga = ½[K/k(1, 4) + K/k(2, 4)] − ½[K/k(4, 4) + K/k(6, 4)];
  - C_demora = K/k(1, D_L) − ½[K/k(4, 4) + K/k(6, 4)], donde D_L es la demora larga de la carga 1.
  - **(c) aparece si aparecen los dos.**
  - El primero mide la caída con la carga. El segundo comprueba que esa caída no se debe a una **demora efectiva** mayor: con carga 1 y demora D_L la espera es larga, pero no hay nada en medio.
  - **Regla de interpretación:** (c) solo se interpreta si la demora efectiva media de las cargas 4 y 6 (definida abajo) es ≤ D_L + la latencia media de la primera elección con carga 1. Si no, se informa como «no interpretable por demora efectiva».
  - Objetivo: que (c) no necesite que (b) pase antes. Se comprueba con los nulos en §3.3; si no se consiguiera, se mantendría la condición de (b).
- **Interferencia proactiva (PI):** (O − E)/errores, donde O son los errores que caen en las posiciones donde se comió en el ensayo anterior y E los esperados por azar entre las posiciones aún no elegidas. Margen 0,10.
- **Demora efectiva:** para cada posición cebada, el tiempo desde comer en ella en la muestra hasta la primera elección de la respuesta; la demora D se cuenta desde el final de la muestra. Se informan:
  - la media por carga;
  - la duración de la muestra por carga;
  - el acierto por orden de recogida (primacía y recencia, como información): la proporción de ensayos en que la posición recogida en j-ésimo lugar se elige entre las m elecciones.
- **Anulaciones** (muestra incompleta) y **omisiones** (m = 0): la proporción por celda, por versión.
  - **Puerta:** |rama − main| ≤ M_A (anulaciones) y ≤ M_O (omisiones) en cada celda. Los márgenes se fijan con los sintéticos (§3.3) como el percentil 99 de la mayor diferencia entre celdas de dos agentes con el mismo proceso.
  - Una celda con más del 20 % de ensayos anulados no cuenta para el hito.
  - Si las omisiones difieren más de M_O, el hito se interpreta con esa cautela escrita.
- **Se informan además:** la distribución de m por carga y versión, y el valor de W (la confianza de su NUTRITIVO) al empezar cada respuesta.

**Criterio para elegir entre K y K_R**, fijado antes de simular: la medida principal será la que cumpla a la vez que (i) el nulo motivacional (sin memoria, con una motivación que se extingue con los errores) dé «no aparece» frente a `sin_memoria` y (ii) la memoria perfecta con lapsos independientes dé C_carga «no aparece». Si las dos lo cumplen, se queda K.

**Resultado del criterio (§3.3): K_R es la medida principal.**
- K no cumple (i): el nulo motivacional da K_med −1,00 y C_carga «aparece» en 100 de 100 réplicas.
- K tampoco cumple (ii): la memoria perfecta con lapsos da C_carga «aparece» en 99 de 100.
- K_R cumple las dos: 0 de 100 y 1 de 100.
- K se sigue informando como secundaria.

### 3.3 Potencia y firmas por simulación (nunca con IdA)

Comandos (desde la raíz del repositorio; fecha 15/12/2026):

```
IDA_HERRAMIENTAS=herramientas RD_U=1.25 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_rd2.py camara 100 120
IDA_HERRAMIENTAS=herramientas RD_U=1.25 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_rd2.py lab 100 120
IDA_HERRAMIENTAS=herramientas RD_U=1.25 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_rd2.py lab 100 120 2
IDA_HERRAMIENTAS=herramientas RD_U=1.25 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_rd2.py camara 100 60
```

- Salidas: `v2_camara_v120.txt`, `v2_lab_v120.txt`, `v2_lab_lento2_v120.txt` y `v2_camara_v60.txt`.
- 100 réplicas por fila.
- Semillas internas de la simulación, que no son semillas de mundo: el programa usa `random.Random(semilla·100000 + i)` con semilla = 1000 + réplica; el agente, ese número + 7919·(índice + 1); la base pareada, `random.Random(77·100000 + réplica·1000 + i)` con el mismo programa.

**Cámara, 120 vidas** (K_R, la principal; entre paréntesis, las réplicas con cada veredicto):

| Sintético | K_R medio | (b) ΔK_R | (b) pasa | (a) | C_carga | C_demora | (c) | PI |
|---|---|---|---|---|---|---|---|---|
| sin_memoria | −0,00 | −0,00 | 0/100 | no 100 | −0,002 | +0,000 | no 100 | −0,000 (no 100) |
| busqueda | +0,01 | +0,01 | 0/100 | no 100 | −0,002 | −0,001 | no 100 | +0,002 (no 98) |
| busqueda_rotatoria | −0,00 | +0,00 | 0/100 | no 99 | −0,001 | −0,000 | no 100 | +0,001 (no 100) |
| un_lugar | +1,00 | +1,00 | **0/100** | ap 100 | +0,541 | +0,792 | ap 100 | +0,001 (no 100) |
| interferencia | +0,00 | +0,00 | 0/100 | no 100 | +0,000 | −0,001 | no 100 | **+0,416 (ap 100)** |
| perfecta | 4,00 | +4,00 | 100/100 | ap 100 | 0,000 | 0,000 | **no 100** | 0,000 (no 100) |
| perfecta_lapsos | 3,60 | +3,60 | 100/100 | ap 100 | −0,001 | +0,003 | **no 99** (ap 1) | +0,002 (no 100) |
| decaimiento | 2,04 | +2,04 | 100/100 | ap 100 | +0,121 (ap 100) | −0,339 (no 100) | **no 100** | +0,112 (ap 100) |
| capacidad_2 | 2,00 | +2,00 | **100/100** | ap 100 | +0,584 | +0,584 | **ap 100** | −0,002 (no 99) |
| capacidad_4 | 3,33 | +3,33 | **100/100** | ap 100 | +0,167 | +0,167 | **ap 100** | −0,002 (no 100) |
| motiv_nulo | 0,00 | +0,01 | 0/100 | no 100 | +0,001 | +0,001 (no 94, sp 6) | **no 100** | −0,000 (no 100) |
| motiv_cap2 | 2,00 | +2,00 | 100/100 | ap 100 | +0,585 | +0,585 | ap 100 | +0,001 (no 100) |
| motiv_cap4 | 3,33 | +3,34 | 100/100 | ap 100 | +0,166 | +0,166 | ap 100 | +0,001 (no 98) |

**La K de la revisión, en las mismas réplicas** (secundaria):

| Sintético | (b) ΔK | (b) pasa | C_carga | (c) |
|---|---|---|---|---|
| sin_memoria | −0,00 | 0/100 | −0,004 | no 100 |
| un_lugar | +0,62 | 0/100 | +0,608 | ap 100 |
| perfecta_lapsos | +3,32 | 100/100 | **+0,067 (ap 99)** | **ap 94** (falso) |
| decaimiento | +1,43 | 65/100 | +0,269 | no 100 |
| capacidad_2 | +1,42 | **58/100** | +0,751 | ap 100 |
| capacidad_4 | +2,79 | 100/100 | +0,301 | ap 100 |
| motiv_nulo | **−1,01** | 0/100 | **+0,249 (ap 100)** | **ap 100** (falso) |
| motiv_cap2 | +1,45 | 73/100 | +0,738 | ap 100 |

**La rama y `main` con la misma motivación** (`motiv_cap` frente a `motiv_nulo`, pareados), que es la situación del punto 3 de la revisión:

| | K_R | K |
|---|---|---|
| motiv_cap2 − motiv_nulo | **+1,99** (pasa 100/100) | **+2,46** (pasa 100/100) |
| motiv_cap4 − motiv_nulo | **+3,33** | **+3,85** |
| frente a `sin_memoria` (sin motivación en la base) | +2,00 / +3,34 | +1,45 / +2,84 |

- Con K, la diferencia entre rama y main sale inflada en +1,0 porque el main motivacional extingue W, omite y se para tras los errores.
- Con K_R, la diferencia es la misma que sin motivación.
- **Conclusión:** K_R aísla la memoria de la motivación cuando la parada viene tras un error. Una parada tras un acierto (la racha censurada) la sesgaría, y por eso se registra y se informa (§7.1).

**Laboratorio, 120 vidas** (`v2_lab_v120.txt`): idéntico a la cámara en todos los sintéticos que no dependen del tiempo, porque el programa y las semillas son los mismos. Cambia `decaimiento` (τ = 60):
- K_R 2,71; (b) pasa 100 de 100;
- C_carga +0,145, «aparece» 100;
- C_demora −0,306, «no aparece» 100;
- **(c) «no aparece» 100**;
- PI +0,202, «aparece».

**Laboratorio con el doble de lentitud** (`v2_lab_lento2_v120.txt`; demora efectiva de la carga 6: 46, frente a D_L + r = 60):
- `decaimiento`: K_R 2,12; C_carga +0,193 «aparece» 100; C_demora −0,174 «no aparece» 100; **(c) «no aparece» 100**.
- `capacidad_2` y `capacidad_4`: (c) «aparece» 100 de 100.
- Con K, C_demora del decaimiento se queda en −0,008: «no aparece» 87, «sin potencia» 12, «aparece» 1.

**Qué muestran las firmas:**
- **(c) separa la memoria perfecta de la capacidad c:** la perfecta, con lapsos o sin ellos, da «no aparece» y la capacidad c, «aparece».
- **C_carga sola confunde la capacidad con la demora efectiva:** `decaimiento` la da en 100 de 100 réplicas en todas las configuraciones. C_demora lo resuelve: `decaimiento` da «no aparece» 100 de 100 también con el agente lento.
- **Ningún nulo da un «aparece» falso en (c) por encima de 1 de 100** (perfecta con lapsos: 1). Así que **(c) ya no necesita que (b) pase antes**. `un_lugar` da (c) «aparece», que es correcto: es una capacidad de 1. Lo excluye (b).
- **Primacía y recencia** (carga 6, la proporción de ensayos en que se elige la posición según su orden de recogida, de la 1.ª a la 6.ª):

| Sintético | 1.ª | 2.ª | 3.ª | 4.ª | 5.ª | 6.ª |
|---|---|---|---|---|---|---|
| nulos | 0,67 | 0,67 | 0,67 | 0,67 | 0,67 | 0,67 |
| capacidad_2 | 0,57 | 0,57 | 0,57 | 0,57 | 1,00 | 1,00 |
| capacidad_4 | 0,40 | 0,40 | 1,00 | 1,00 | 1,00 | 1,00 |
| decaimiento (laboratorio) | 0,69 | 0,73 | 0,77 | 0,81 | 0,86 | 0,91 |

  - Es solo informativa: la capacidad produce un escalón y el decaimiento, una pendiente.
- **PI:** «aparece» en `interferencia` (+0,416) y en `decaimiento` (que recuerda también el ensayo anterior). Los almacenes de capacidad por recencia dan PI ≈ 0 en este diseño, porque eligen primero lo más reciente.
- **Demora efectiva y duración de la muestra** (D = 4):

| Configuración | Demora efectiva (cargas 1, 2, 4, 6) | Duración de la muestra (cargas 1, 2, 4, 6) |
|---|---|---|
| Cámara | 6, 7, 9, 11 | 2, 4, 8, 12 |
| Laboratorio | 10, 13, 19, 25 | 6, 12, 24, 36 |
| Laboratorio lento | 16, 22, 34, 46 | 12, 24, 48, 72 |

**Márgenes de anulaciones y omisiones:** con 120 vidas, el percentil 99 de la mayor diferencia por celda entre dos agentes con el mismo proceso es **M_A = 0,031** (tasa de anulación 2,5 %) y **M_O = 0,049** (omisión 5 %).
- Los motivacionales frente a la base no motivacional superan esos márgenes:
  - `motiv_nulo`: percentil 99 de 0,317 en anulaciones y 0,329 en omisiones;
  - `motiv_cap2`: 0,148 y 0,196;
  - `motiv_cap4`: 0,094 y 0,112.
  
  Es decir, la puerta detecta una diferencia de motivación.
- Los márgenes dependen de la tasa de base. Si la tasa de `main` es mayor que la simulada, M_A y M_O se recalculan con la misma regla (dos sintéticos con la tasa de `main`) **antes de abrir los datos de la rama**.

**60 frente a 120 vidas** (`v2_camara_v60.txt`):
- Con 60 vidas, `capacidad_2` pasa (b) con K_R 100 de 100, pero los nulos pierden la equivalencia («no aparece»):
  - `sin_memoria`, C_demora: «no aparece» 83 y «sin potencia» 17;
  - `motiv_nulo`, (c): «no aparece» 91 y «sin potencia» 9; C_demora, «no aparece» 48.
- Los márgenes suben a M_A = 0,058 y M_O = 0,059.
- **Decisión: U = 1,25 y 120 vidas por condición** (semillas 31 y 32, 60 cada una), que quedan **confirmados** con la muestra nueva y los sintéticos motivacionales: los positivos pasan 100 de 100 y `un_lugar`, 0 de 100.

### 3.4 Umbral del apartado (b) del hito frente a IdA de `main`

- ΔK_R = K_R,med(rama) − K_R,med(main), pareado por semilla y vida, con la media de K̄_R(k, 4) en k ∈ {2, 4, 6}.
- **Pasa si** Wilcoxon sobre (ΔK_R − 1,25) da p < 0,01 con media > 0, con 120 vidas por mundo.
- Las puertas de anulaciones y omisiones (§3.2) y la regla de la demora efectiva acompañan al hito. Una celda con más del 20 % de ensayos anulados no cuenta.

### 3.5 Validación en el mundo (en el paso de implementación, como D1–D5 del 0d)

- Los sintéticos de §3.1 se implementan como conductas inyectadas en el aparato real, como en `herramientas/laboratorio_sinteticos.py` y `SinteticoLatenciaEleccion` (707–800). Incluyen los motivacionales y `decaimiento`.
- Se ejecutan 20 réplicas × 120 vidas en los dos mundos.
- Se aceptan si reproducen los veredictos de §3.3 con un margen de 10 puntos en las tasas.

---

## 4. Confusores

| Confusor | Riesgo | Control |
|---|---|---|
| Motivación | Los errores devalúan W (R2; `proposiciones.py:758-762`): con menos memoria hay más errores, más omisiones y más paradas. | K_R (inmune a la parada tras un error); las omisiones van aparte; puertas M_O y M_A; valor de W y m registrados (§3.2, §3.3). |
| Demora efectiva | Crece con la carga y con la lentitud del agente. | C_demora, la regla de interpretación y D_L = 48 en el laboratorio (§3.2, §3.3). |
| Saciedad según la carga | La carga 6 llega a la respuesta habiendo comido 6 veces. | La alimentación se fija en 50 al empezar la respuesta, y se registra la alimentación previa (§2.1). |
| Novedad | Las W reaparecen en las N posiciones. | Todas son de la misma clase y aparecen a la vez; 8 ensayos previos. |
| Latencia del primer contacto | La primera elección podría ser un «probar» (`alimentarse.py:204-225`). | Los ensayos previos fuerzan el contacto; se estratifica por la latencia del contacto. |
| Horario de presentación | El orden de las celdas. | Bloques permutados (§2.1). |
| Hambre como reloj (MiniGrid) | Una demora más larga, más hambre. | La fijación en 50 al empezar el ensayo y la respuesta. |
| Práctica | K_R sube con los ensayos. | K_R por bloque; la puerta usa la media de los 4. |
| Mediación conductual | Quedarse orientado hacia una posición cebada. | Reubicación al final de la demora (laboratorio); posición y rumbo registrados. |
| Búsqueda | Recorrer las posiciones en orden. | Como mucho k elecciones; la búsqueda = nulo (§2.4). |
| Valor de clase de R11 | Todo valor es por clase. | Todas las W son de la misma clase; solo distingue la posición. |
| Arista falsa por la reubicación | `latido.py:271` | Regla de parada (§2.2). |
| Acceso | Una W más difícil de alcanzar se elige menos. | Igual distancia; `acceso_en` por W. |
| Tendencia a cambiar de sitio (win-shift) | Daría K_R por debajo del nulo. | Se informa y no se corrige (§1.4). |

---

## 5. El ahorro (F1-13) y F1-14

### 5.1 La causa de F1-13 (sin cambios)

En `ensayos_hasta_criterio` (`herramientas/laboratorio_estadistica.py:417-431`), L = criterio − primera, y vale `n` si no se llega al criterio (429): L(A) incluye la espera hasta el primer contacto. En D5 del 0d, las medias por latencia del contacto 1/5/8 fueron:
- MiniGrid: −1,03 / −1,20 / +0,28;
- cámara: −1,27 / −0,18 / +1,48.

### 5.2 La corrección: versión nueva de la especificación de olvido

**La medida:** S = la tasa de respuesta en los H = 4 ensayos siguientes a la primera respuesta, en la readquisición T menos en la adquisición A, con T de 20 ensayos. Las vidas sin H ensayos tras la primera respuesta se excluyen y se cuentan.

**Cómo entra, sin tocar la especificación validada:**
- Es una **versión nueva** de la especificación de olvido. Lleva su propio `iteracion_diseno` y el campo `medida_ahorro: "S"` (lo que hoy hay es la medida L), y se elige como opción.
- La especificación validada en el 0d y sus registros no cambian. Con la opción apagada, D4: hashes idénticos.

**Juguete** (`simulaciones/sim_ahorro.py`; `AH_T=20 AH_H=4 … sim_ahorro.py 50 180`; 50 réplicas × 180 vidas):

| Sintético, contacto | L antigua (T = 12) | S (T = 20, H = 4) | Vidas excluidas (T = 20) |
|---|---|---|---|
| borrado, 1 | −3,11 | +0,000, «no» 48/50 | 33,9 / 180 |
| borrado, 5 | −2,59 | +0,002, «no» 49/50 | 32,9 / 180 |
| borrado, 8 | −1,22 | −0,006, «no» 48/50 | 33,2 / 180 |
| positivo, 1 | −0,38 | +0,492, «aparece» 50/50 | 33,9 / 180 |
| positivo, 5 | −0,03 | +0,432, «aparece» 50/50 | 32,9 / 180 |
| positivo, 8 | +0,89 | +0,344, «aparece» 50/50 | 33,2 / 180 |

Las vidas excluidas son un 18–19 % (33/180).

**Revalidación completa** (en el paso de implementación, no solo de S):
1. **Todas las firmas** de la especificación de olvido con la versión nueva, en los dos mundos: adquisición, olvido, ahorro (S) y las que el 0d validó (D1–D3).
2. **Todos los sintéticos** de olvido de `herramientas/laboratorio_sinteticos.py` (`Olvido`, 182–208, y los de latencia de elección, 707–800): positivo, borrado, sin olvido y azar, más los nulos de D5 con contacto forzado en 1, 5 y 8. Son 20 réplicas × 180 pares por sintético y mundo.
   - Puertas: los nulos dan «no aparece» en ≥18 de 20 réplicas en cada latencia de contacto; el positivo da «aparece» en ≥18 de 20.
   - Las firmas que no son S deben reproducir los veredictos de la especificación validada.
3. **Reparto de las vidas excluidas:**
   - En la revalidación con sintéticos (3600 vidas por condición), la diferencia de proporciones excluidas entre condiciones (IC de Newcombe, como en LABORATORIO_ANIMAL, sección 3) debe quedar dentro de ±0,05.
   - En la medición de IdA (180 vidas por condición) se informan la proporción por condición y su IC. Si la diferencia entre condiciones es significativa (p < 0,01), S se interpreta con esa cautela escrita.
4. **D4:** con la opción apagada, hashes idénticos a `main` en todas las pruebas.

### 5.3 F1-14 (sin cambios)

- Hipótesis, no verificada: en el modo elección del laboratorio, la recuperación mide también el acceso, porque esa rama no llama a `_acceso` (`entornos.py:202-216` frente a 224).
- Arreglo barato: anotar `acceso_en` por objeto y filtrar D_ini por acceso. Después, 20 réplicas del positivo. Si no basta, queda pendiente.

---

## 6. Crafter: el aprovechamiento

### 6.1 Medida

- **Medida principal:** la duración de la vida en pasos del entorno (`env.step`).
- **Análisis:** la diferencia en el logaritmo de la duración entre versiones (Wilcoxon de rangos, IC 95 %). De respaldo, Kaplan–Meier y log-rank, con la última vida de cada ejecución censurada.
- **Score como no inferioridad** (D17): Δ ≥ −0,3 y límite inferior del IC 95 % ≥ −1,0, con bootstrap pareado.
- **Los diagnósticos (§6.4) explican el mecanismo, pero no sustituyen a la medida:** el aprovechamiento se acepta o se rechaza por la duración de la vida y la Score, nunca por un diagnóstico.

### 6.2 Datos existentes (orientación)

Datos: `datos/evaluacion/cierre_fase1/crafter/crafter_main_sh_91…97.json.gz`, 7 ejecuciones de 100 000 pasos sin herencia, con plazo lógico 40 y 0 latidos cortados.

- **Duración:** 2421 vidas (sin la última de cada ejecución); media 288,8 pasos, desviación 128,6, mediana 235; desviación del logaritmo 0,385.
- **Muertes:** zombi 71 %, sed 11,7 %, hambre 9,4 %, flecha 7,4 %.
- **Censura:** ninguna vida llegó al límite de 10 000 de `herramientas/evaluar_crafter.py:551`; la más larga duró 1260 pasos.
- **Tiempo:** `ms_por_paso` de 18,28 a 20,29 por ejecución (campo `ms_por_paso` de cada JSON). La v1 decía 15 ms, y era un error. No consta si esas 7 ejecuciones corrieron en paralelo.

### 6.3 Qué medir y con qué potencia (fijado antes de medir)

- Como el 71 % de las muertes son por zombis, el efecto de la memoria sobre la duración puede ser pequeño. Por eso se alargan las ejecuciones en lugar de añadir semillas (cada vida genera un mundo nuevo).
- **Semillas 31, 32 y 33, con 230 000 pasos cada una**, sin herencia. Son unos 690 000 / 288,8 ≈ **2390 vidas por versión**.
- **Potencia recalculada** (desviación del logaritmo 0,385; Wilcoxon de rangos con la eficiencia asintótica 3/π; α 0,01 bilateral):

| | 3 × 100 000 (≈1035 vidas) | 3 × 230 000 (≈2390 vidas) |
|---|---|---|
| Diferencia mínima detectable (potencia 0,8) | 6,1 % | **4,0 %** |
| Potencia para un 5 % | 0,60 | **0,96** |
| Potencia para un 3 % | 0,19 | 0,51 |

  - Calculado con la aproximación de `potencia_wilcoxon` (`herramientas/laboratorio_estadistica.py:76-83`: la t con la eficiencia 3/π), con las vidas independientes entre versiones; diferencia mínima detectable = (z₀,₉₉₅ + z₀,₈)·0,385·√(2/n)/√(3/π), en logaritmo, pasada a escala multiplicativa.
  - La v1 daba, para 1035 vidas, 5,9 % en logaritmo (6,7 % en la escala de pasos), sin la eficiencia de Wilcoxon. La que vale es esta.
- **Se informan:** la distribución de la duración, las vidas censuradas (se espera 1 por ejecución), la Score con su IC y la potencia recalculada con la desviación medida en `main`.

**Tiempo de máquina:**
- `main`, la rama y la ablación son unas 9 ejecuciones de 230 000 pasos.
- A 18,3–20,3 ms por paso, cada una tarda **70–78 min**.
- Con 3 procesos son 3 tandas: **3,5–3,9 h** si el paralelo no ralentiza cada proceso, y unas 5,8 h si lo ralentiza 1,5 veces (supuesto, no medido).
- **Cabe en una noche** (8 h) con margen. Con plazo lógico y 0 latidos cortados en todo el lote (AGENTS.md).

### 6.4 Diagnósticos

**Los que existen:**
- `por_episodio` (`evaluar_crafter.py:449-452`): pasos, pasos del entorno, latidos, causa de muerte, causa creída, vivo, recompensa, logros y constantes.
- `s1.confort`, `s1.deficit_max` y `s1.muerte_necesidad` (`ida/telemetria/constantes.py`).
- `vivencia` y `fraccion_hambre` se calculan (302–307), pero no se guardan por episodio.

**Los que faltan** (instrumentación de `herramientas/evaluar_crafter.py`, sin tocar IdA):
1. Recorrido para beber o comer con sed o hambre.
2. Tiempo con sed o hambre altas, por necesidad.
3. Idas directas a un recurso recordado: motivos «volver a {clase} (recordado)» (`ida/s3/comun.py:130`), «(mapa, d pasos)» (96) y «orientación: recordar {clase}» (`recordar_comida.py:127`) que acaban en consumo.
4. Vueltas a una mesa o un horno ya construidos.

Los hechos del motor de Crafter solo se usan para interpretar.

---

## 7. Riesgos, preguntas abiertas y coste

### 7.1 Riesgos

1. **Racha censurada.** K_R supone que las paradas vienen tras un error. Si IdA se para tras un acierto, o si se acaba la ventana, R queda truncada y K_R sesgada a la baja. Se registra la proporción de rachas censuradas por versión y carga; si pasa del 10 % en alguna celda, se informa y K_R de esa celda se marca.
2. **K_R supone que lo recordado se elige primero.** Un agente que recuerda pero elige con ruido da un K_R menor que su memoria. Corregido por la condición 0c: `main` no recuerda, así que el sesgo solo afecta a la rama y endurece el hito; su tamaño, en 0d.
3. **Reubicación:** regla de parada (§2.2).
4. **Márgenes M_A y M_O dependientes de la tasa de base:** regla de recálculo antes de abrir los datos de la rama (§3.3).
5. **La validación en el mundo** puede no reproducir las tasas del nivel de ensayo (§3.5).
6. **Crafter:** con los zombis como causa dominante, un efecto real menor del 4 % no se detectará.

### 7.2 Preguntas abiertas para el autor

1. ¿Se acepta K_R como medida principal (con K de la revisión como secundaria), según el criterio fijado en §3.2?
2. ¿Se acepta fijar la alimentación en 50 también al empezar la respuesta (§2.1)?
3. ¿Se acepta la regla de recálculo de M_A y M_O con la tasa de `main` antes de abrir los datos de la rama?

### 7.3 Coste

- **Código:** unas 2000 líneas, 2–3 días. Incluye:
  - los aparatos de los dos mundos con la recogida forzada;
  - la reubicación;
  - las fijaciones de hambre;
  - `ubicacion_de` de la cámara;
  - los 13 sintéticos en el mundo;
  - la versión nueva de la especificación de olvido;
  - `acceso_en` en la elección;
  - los diagnósticos de Crafter.
- **Medición** (estimación):

| Medida | Tiempo de reloj |
|---|---|
| Laboratorio, por condición (vidas de unos 1350 pasos) | ~25 min |
| Cámara, por condición | ~5 min |
| Revalidación del olvido | ~2 h |
| Crafter (9 × 230 000 pasos, 3 procesos) | 3,5–5,8 h, una noche |
