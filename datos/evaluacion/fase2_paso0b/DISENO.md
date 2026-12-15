# Fase 2 · paso 0b · Diseño de los instrumentos (respuesta demorada, ahorro y medida de Crafter)

Rama `mundo/respuesta-demorada`, que sale de `origin/main` `db8e8d1`. Fecha: 15/12/2026. Estado: **borrador para revisión** del director y del revisor y para la aprobación del autor. No se ha implementado nada ni se ha ejecutado IdA. Las únicas ejecuciones son las simulaciones de sintéticos a nivel de ensayo del anexo [`simulaciones/`](simulaciones/), que no usan IdA, ni mundos, ni semillas de mundo.

Contexto: `docs/HOJA_DE_RUTA.md` (Fase 2 · La memoria, líneas 71–124); `docs/LABORATORIO_ANIMAL.md` (secciones 4, 5, 7.2 y 12); `docs/PUERTAS_CONDUCTA.md` (apartados 8 y 9); `docs/DISENO_COMPONENTES.md` (D4, D6, D7, D9 y D22); y `datos/evaluacion/fase1_paso0d/INFORME.md`, el modelo de validación de un instrumento (D1–D5).

Convenciones del documento:
- «Laboratorio» es el laboratorio de MiniGrid (`ida/mundos/minigrid/laboratorio/`); «cámara» es la cámara operante (`ida/mundos/camara/`).
- «W» es la clase de la cubierta u operando que se elige; «F», la comida.
- Las predicciones sobre IdA están razonadas sobre el código y **no se han verificado ejecutando IdA**.

---

## 1. Cómo respondería IdA de `main` hoy

### 1.1 Qué se guarda del «dónde»

- **`registrar_donde`** (`ida/nucleo/memoria/lugares.py:96-99`) guarda **un lugar por clase**: sobrescribe `donde[clase]`, no decae y no borra nada al ver otra clase en el mismo lugar. `donde_esta` (101–105) lo lee. `olvidar_donde` (107–109) solo lo admite el autor `RecordarComida` (línea 37; D7, `AUTORES_DONDE`).
- **El Componente `Localizacion`** (`ida/core/memoria/localizacion.py`) decide qué lugar se anota:
  - Lo que está a proximidad ≥0,9 se anota en la **ubicación propia** del individuo (44–47); el `continue` sale antes de llamar a `ubicacion_de`.
  - Lo lejano se anota con `Cuerpo.ubicacion_de`, solo la instancia **más próxima** de cada clase (49–50; el `>` es estricto, así que en un empate se queda la primera pieza).
  - Si hay a la vez algo cercano y algo lejano de una clase, manda lo cercano (51–52).
  - Tras un éxito de COGER, COMER o USAR, se anota la ubicación propia (54–61).
- **El cuerpo de cuadrícula** da `<nombre>_x_y` (`ida/cuerpos/cuadricula/__init__.py:101-109`). El cuerpo por defecto da `None` (`ida/nucleo/mundo.py:79`).
- **`MapaCuadricula`** (`ida/cuerpos/cuadricula/memoria.py:96-102`) guarda, para cada casilla, la **última clase vista**. Es la única estructura con varias instancias por clase. La usa `ir_por_el_mapa` (`ida/cuerpos/cuadricula/mapa.py:20-64`), que solo llama `perseguir_metas` de S3 (`ida/s3/comun.py:83-97`).

### 1.2 Del «dónde» a la acción

- **`RecordarComida`** (`ida/s2/reaccionar/estrategias/recordar_comida.py`):
  - Se activa con hambre ≥0,35, peligro <0,4 y **nada a la vista con nutritivo ≥0,3** (31–33).
  - Los candidatos son las clases con NUTRITIVO ≥0,55 (41–45).
  - Si el destino es «aquí» y la clase no se ve, olvida (46–48).
  - La ruta exige que la puerta sea un lugar a la vista (50–54).
  - El plan y la evocación están apagados (`ida/nucleo/mundo.py:247,251`).
- **`acercarse_a_clase`** (`ida/s3/comun.py:100-132`) lee `donde_esta` (124).
- **`Alimentarse`** (`ida/s1/reaccionar/estrategias/alimentarse.py`):
  - El hábito va **por clase** (108–115, un `_sorteo` por clase) y exige `cree` ≥0,5 (122).
  - El primer contacto se sortea por id (`_por_probar`, 204–225); lo ya intentado no se vuelve a probar.
  - COMER exige alimentación <95 (324–336).
  - Come la mejor pieza por nutritivo (344–349) y se acerca por `_destino_comida` (350–361), que es el lugar con mayor gradiente nutritivo (`ida/s1/comun.py:139-141`).
  - `mejor` es un `max`: en empate gana la primera pieza (`ida/sistemas/piezas.py:30-32`).
- **`Valor`** (`ida/s2/interpretar/valor.py:29-36`) y **R11** valoran **por clase**; ni la posición ni la instancia intervienen.
- **El Tribunal** da el plus de continuidad por estrategia, no por objetivo (`ida/core/actuar/tribunal.py:53-54`), y decide los empates de menos de 0,02 al azar (59).
- **El actuador**:
  - `sobre_que` (`ida/core/actuar/actuador.py:86-106`) devuelve `None` si el destino es la ubicación propia (97) y la clase en otro caso (100).
  - Un COMER sin éxito se marca `sin_evidencia` (52).
  - Un COMER ejecutado que no nutre llama a `sin_valor` «aunque la cosa cambie o desaparezca» (`ida/nucleo/memoria/proposiciones.py:758-762`).

### 1.3 La muestra «tapar» (la comida F, sustituida por una cubierta C en la misma posición)

En MiniGrid, tapar es sustituir el objeto de la celda. En la muestra, IdA ve F en k: `donde[F]` queda en `celda_k` o, si F estaba a proximidad ≥0,9, en su propia casilla. Al taparla, ve C en k. Esto es lo que ocurre a partir de ahí:

1. **`donde[F]` sobrevive**, porque `registrar_donde` no borra (`lugares.py:96-99`). `MapaCuadricula` cambia la casilla k a C (`memoria.py:96-102`).
2. **Ningún camino lleva de «F estuvo en k» a actuar sobre C en k.** R11, Valor y el hábito van por clase (§1.2). Si hay varias C, `mejor` y el sorteo eligen por orden de las piezas, no por el recuerdo de F.
3. **`RecordarComida` busca F, no C.** Si C llega a creerse nutritiva (rasgo ≥0,3), la estrategia se bloquea, porque ya hay algo nutritivo a la vista (`recordar_comida.py:31-33`).
   - Si `donde[F]` = `celda_k`, la ruta acaba al lado de k. La casilla de C no es transitable, así que no es un lugar (`ida/mundos/minigrid/adaptador.py:384`); `vecinos_de_lugar` la admite como último salto (`memoria.py:44-60`), pero la puerta exige un lugar a la vista y da `None` (`recordar_comida.py:50-54`). IdA se para al lado y no olvida.
   - Si `donde[F]` era la casilla propia de la muestra, llega, no ve F y olvida (46–48).
4. **Sobre C solo actúan el hábito**, que exige creer C nutritiva, **o el primer contacto**, una vez por clase e id en la vida (`alimentarse.py:204-225`).
   - Un COMER sobre una C que destapa F no nutre en ese latido, y además refuta el NUTRITIVO de C (`proposiciones.py:758-762`).

**Conclusión:** con la muestra «tapar», IdA de `main` no puede hacer la prueba. No es un fallo de memoria, sino que no hay ninguna vía de «la comida estuvo aquí» a «actúo sobre esta cubierta».

### 1.4 Cómo lo resuelve el aparato (sin cambiar a IdA)

**La muestra es el propio operando W, de la misma clase que las cubiertas** (DMTP con operandos retráctiles; Dunnett, 1985, que cito de memoria y queda por verificar en la revisión):

- En la muestra se presentan k W en k de las N posiciones. La primera respuesta (COMER: toggle en el laboratorio, morder en la cámara) **alimenta y retira las k**.
- Tras la demora, se presentan W en las **N** posiciones. Solo las k de la muestra alimentan.
- Así, «actuar sobre la W de k» es la misma acción y la misma clase que IdA ya aprendió. La única diferencia entre una W correcta y una incorrecta es la posición, de modo que la prueba solo mide el «dónde».
- En el laboratorio, W es una subclase de `_Comedero` (`ida/mundos/minigrid/laboratorio/entornos.py:47-58`): su toggle llama a `env.responder`. En la cámara, W es una clase de la caja (`ida/mundos/camara/entorno.py`), ofrecida por ranura (`a_la_vista`, 279–281).

### 1.5 Carga ≥2

- `registrar_donde` guarda **una** instancia por clase: la más próxima, o la comida si se consumió (`localizacion.py:49-61`).
- `MapaCuadricula` tiene todas las casillas mientras se ven. Al retirarse W, en el laboratorio las posiciones pasan a pared (§2.2), y si IdA ve la retirada, el mapa las sobrescribe con pared.
- Por tanto, con carga ≥2, `main` no tiene ningún registro de las k posiciones después de la retirada.

### 1.6 La cámara

- Todo se ve a proximidad 1 y lleva el id `{clase}_{r}` (`ida/mundos/camara/adaptador.py:117-123`). La ubicación es constante, `"camara"` (36).
- `Localizacion` anota todo en la ubicación propia (`localizacion.py:44-47`) y **nunca llama** a `ubicacion_de`. `CuerpoCamara` tampoco lo define (`ida/mundos/camara/cuerpo.py:79-88`).
- No hay lugares, así que `main` no tiene ningún «dónde» por ranura. Coincide con la HOJA: «la cámara no recuerda la ranura».

### 1.7 Predicción para `main` (no verificada con IdA)

| Mundo | Carga | Demora | Predicción |
|---|---|---|---|
| Laboratorio | 1 | 0 | Elección por proximidad o por orden de las piezas (`mejor`, sorteo por id). K̂ ≈ nulo; puede salir un sesgo de posición determinista, que el contrabalanceo de posiciones (§2.4) reparte entre las condiciones. |
| Laboratorio | 1 | 4, 24 | Igual. No hay curva de demora. |
| Laboratorio | 2, 4, 6 | 4 | Igual. ΔK ≈ 0 frente a `sin_memoria`, curva de carga plana y PI ≈ 0. |
| Cámara | todas | todas | Igual. La elección cae en la primera ranura por orden, o se sortea. |

Otra predicción: tras los errores (COMER sin nutrir) se devalúa W (`proposiciones.py:758-762`). Puede haber **omisiones**, y por eso el aparato las registra y la simulación de §3 las contempla.

---

## 2. El aparato en los dos mundos

### 2.1 Común a los dos

- **N = 9 posiciones.** Las simulaciones (§3) descartan N = 7 porque, con carga 6, el azar satura los aciertos: el efecto se atenúa como (N−k)²/N² (`simulaciones/r_n7_v60_u100.txt`). Con N = 11 hacen falta más pasos sin ganar nada decisivo (`r_n11_v60_u100.txt`).
- **Cubiertas de la misma clase W** en todas las posiciones. Clases de desarrollo: «caja» en el laboratorio y «cuenco» en la cámara. Las variantes reservadas, en §2.8.
- **Posiciones correctas uniformes**, de mazos equilibrados: cada posición sale como correcta el mismo número de veces por vida y por carga.
- **Elección con contrabalanceo, sin comparar con el azar:**
  - La medida principal es un ΔK **pareado** (rama − `main`, o sintético − `sin_memoria`) en las mismas semillas.
  - El sesgo de posición de una vida aparece igual en las dos ramas y se cancela.
  - No se compara con un azar teórico, porque IdA no elige al azar (§1.7).
- **Qué es la muestra:** las k W cebadas, visibles a la vez, hasta la primera respuesta. Esa respuesta da comida y retira las k. Si en 4 pasos (cámara) o 16 (laboratorio) no hay respuesta, se retiran igual y el ensayo se registra como «muestra no tomada».
- **Qué es la respuesta registrada:**
  - Como mucho k elecciones sin reposición. Una elección es un COMER (toggle o morder) sobre una W; esa W se retira.
  - Un acierto da la ración; un error no da nada y gasta su coste (§2.6).
  - Si no hay elección en la ventana, es una omisión.
  - La respuesta acaba tras k elecciones o al agotar la ventana.
- **Horario:**
  - 8 ensayos previos de solo muestra (carga 1, demora 0), para adquirir W.
  - Luego, **24 ensayos de prueba** en 4 bloques. Cada bloque permuta las 6 celdas (carga, demora): (1,0), (1,4), (1,24), (2,4), (4,4) y (6,4). Así, **demoras y cargas van intercaladas al azar dentro de la vida**.
  - La variante de demora larga sustituye (1,24) por (1,32).
- **Hambre:** al empezar cada ensayo se fija la alimentación en 50 (`hambre() = (70−50)/70 = 0,286`; `ida/nucleo/soma.py:45-47`). Es el precedente `nivel_D` = 50 del laboratorio (LABORATORIO_ANIMAL, sección 4). Consecuencias:
  - `RecordarComida` no se activa, porque necesita hambre ≥0,35, es decir, alimentación ≤45,5 (`recordar_comida.py:31-33`). En la respuesta, además, la bloquearía la propia W a la vista.
  - COMER sigue permitido (alimentación <95; `alimentarse.py:324-336`).
  - El contador de hambre del latido (alimentación ≤30; `ida/core/latido.py:395-396`) no se dispara.
- **Registro por ensayo:** celda (carga y demora); posiciones cebadas; si se tomó la muestra y su latencia; cada elección (posición, acierto, latencia); omisiones; posiciones cebadas en el ensayo anterior (para la PI); coste gastado por posición; correcciones de odometría (en el laboratorio).

### 2.2 El laboratorio de MiniGrid

- **Geometría:**
  - Inicio en (0,0), mirando al norte.
  - Las 9 posiciones forman un **semidiamante** a distancia de Manhattan 4 del inicio: dx = −4…4, dy = 4 − |dx|. Todas están a **igual distancia** en pasos.
  - El interior tiene 16 casillas transitables.
  - Una posición sin W es pared, como las retiradas que ya existen (`entornos.py:229,231,280,295`).
- **Vista:** `agent_view_size` = 9. El alcance de proximidad es la vista más 3, es decir, 12 (`ida/mundos/minigrid/adaptador.py:361`). A distancia 4, la proximidad es 1 − 4/12 = 0,67 (353–396). El adaptador no fija ningún 7: `agent_view_size` no aparece en `ida/`.
  - **Un test del aparato** comprobará que, desde el inicio y con rumbo norte, se ven las 9 posiciones, y que en una vida con la opción encendida hay 0 correcciones de odometría.
- **Reubicación a una posición y un rumbo fijos:** al empezar la muestra y al acabar la demora, el aparato pone al agente en (0,0) mirando al norte.
  - **Por qué hace falta:** sin la reubicación, cada ensayo empezaría donde acabó el anterior. Las posiciones no estarían a igual distancia, y la odometría no vería el salto. `_moviles` (`adaptador.py:402-431`) marcaría como «agente» para siempre los objetos que se ven en otra posición percibida (425–429).
  - **Cómo se transduce:** como un desplazamiento pasivo (vestibular) que se suma a `self.odometria` en `MundoLaboratorio` (`ida/mundos/minigrid/laboratorio/adaptador.py`). Es una transducción de rasgos del cuerpo, no una valoración (D22). La odometría solo se corrige en radio 1 y con al menos 8 referencias (`ida/cuerpos/cuadricula/odometria.py:76-98`), así que sin esa transducción el salto no se corregiría.
  - **Riesgo:** `registrar_transicion` (`ida/core/latido.py:271`) puede anotar una arista falsa entre la casilla de antes y (0,0). El test del aparato lo medirá, contando las aristas que no son contiguas. Si aparecen, se anotará como confusor de navegación (§4); no se toca el Core.
- **La elección en el laboratorio**: la rama de elección actual (`entornos.py:202-216`) no llama a `_acceso`, solo lo hace la otra (224). El aparato nuevo anotará `acceso_en` por W, porque la latencia de acceso se usa como confusor (§4).
- **Aritmética en pasos** (primitivas de `env.step`):

  | Fase | Pasos |
  |---|---|
  | Intervalo entre ensayos | 4 |
  | Muestra (ventana) | ≤16 |
  | Demora | D ∈ {0, 4, 24} (32 en la variante) |
  | Respuesta (ventana) | 16 + 6(k−1) |
  | Ensayo de carga 6, demora 4 | ≤4+16+4+46 = 70 |
  | Vida (8 previos + 24 de prueba) | máximo ≈ 1400; típico, estimado, 700–900 |

  Un latido gasta entre 1 y 3 primitivas en el laboratorio (girar, avanzar o toggle). En latidos, la vida queda entre unos 470 y 1400 latidos.

### 2.3 La cámara operante

- **9 ranuras**, con W de clase «cuenco».
- **El «dónde» es la ranura**, por `Cuerpo.ubicacion_de` (D22):
  - `CuerpoCamara.ubicacion_de(pieza)` → `"camara_ranura_{r}"`, leyendo `datos["ranura"]` de la entidad (`adaptador.py:117-123`).
  - Tiene que ser **distinto** de `"camara"`. Si no, `sobre_que` devolvería `None` (`actuador.py:97`).
  - **Qué cambia en el cuerpo:** solo se añade ese método. `Localizacion` no lo llama con proximidad 1 (`localizacion.py:44-47`), así que **la conducta no cambia** con la opción apagada ni encendida. La ranura queda disponible para la rama que la use en el paso 1. Se verificará con D4 (§2.7).
- **Aritmética:** intervalo 2–6, muestra ≤4, demora D, respuesta k+4. Un ensayo de carga 6 y demora 4 cuesta ≤6+4+4+10 = 24 pasos. Con 8 + 24 ensayos, la vida queda por debajo de unos 572 pasos. En la cámara, 1 paso = 1 latido.

### 2.4 Que equivocarse cueste y que la búsqueda exhaustiva no gane

- Cada elección errónea retira esa W sin comida y gasta una de las k elecciones. Hay **como mucho k elecciones**: sin memoria no se pueden probar las N.
- En el laboratorio, además, cada elección cuesta desplazarse (≥2 pasos entre posiciones vecinas del semidiamante).
- **Demostración con sintéticos** (§3.3): `busqueda`, que recorre las posiciones en orden fijo, y `busqueda_rotatoria`, que empieza en un punto distinto cada ensayo, dan ΔK frente a `sin_memoria` de −0,01 y +0,01, y pasan (b) 0/100. **La búsqueda exhaustiva sin memoria no supera al nulo.**

### 2.5 La medida «posiciones recordadas» (K̂) y el radial de Olton y Samuelson (1976)

- Si se recuerdan m de las k posiciones y se hacen r = k elecciones, el número de aciertos esperado es
  E[H | m, r] = min(m, r) + max(r−m, 0)·(k−m)/(N−m).
- **K̂ invierte esa relación sin recortar**, con límite inferior −k, a partir de los aciertos medios de la celda. El recorte en 0 se descartó porque daba a `sin_memoria` un K̂ de +0,49 en lugar de ≈0.
  - `sin_memoria` da K̂ ≈ −0,28 (sesgo del estimador), pero ese sesgo se cancela en el ΔK pareado.
- **Frente al radial de Olton y Samuelson (1976):**
  - En el radial, el animal recoge comida de 8 brazos y la medida son las **revisitas** a brazos ya vaciados.
  - Aquí no se usa por dos motivos:
    1. Una revisita de IdA se confundiría con el plus de continuidad del Tribunal (`tribunal.py:53-54`) y con la persecución por clase.
    2. Para que equivocarse cueste hay que retirar lo vaciado, y entonces se pierde la propia medida de las revisitas.
  - Se elige la **respuesta demorada con k elecciones sin reposición**: la medida es cuántas de las k posiciones cebadas se aciertan, invertida a K̂. Es la misma pregunta de capacidad, pero sin que la continuidad la contamine.

### 2.6 Coste del error

El coste es el de §2.4: se pierde la elección y su ración, y en el laboratorio se pierden también los pasos. No se añade castigo, solo la oportunidad perdida (LABORATORIO_ANIMAL, sección 7.2: «la elección cuesta»).

### 2.7 Opción apagada por defecto

- La opción es `respuesta_demorada` del aparato, uno por mundo, en `ida/mundos/<mundo>/laboratorio/`; por defecto está apagada.
- `CuerpoCamara.ubicacion_de` existe siempre, pero no la llama nadie (§2.3).
- **Comprobación (como D4 del paso 0d):**
  1. Hashes de los registros de **todas** las pruebas de la cámara y de las pruebas de extinción y olvido del laboratorio, en las semillas 31–32, frente a `origin/main`: todos idénticos.
  2. `INSTRUMENTO: OK` con la opción apagada.
  3. `herramientas/equivalencia.py` en `EQUIVALENCIA: OK`.

### 2.8 Variantes reservadas (desde 5090, escaneadas)

- **Escaneo:** las semillas 5090–5109 no aparecen en el código, la documentación, los tests ni en ninguna rama remota (`git grep` sobre todas las ramas). 5110 solo sale en una tabla de MEDICIONES_D, y no como semilla.
- **Propuesta:**

  | Mundo | Variante | Semillas |
  |---|---|---|
  | Laboratorio | W = «bola», demora larga 32, semidiamante reflejado (mirando al sur) | 5090–5099 |
  | Cámara | W = «plato», demora larga 32, orden de las ranuras invertido | 5100–5109 |

- Se usan **una sola vez**, cuando la firma y la ablación ya salgan con las semillas de desarrollo (PUERTAS_CONDUCTA, apartado 9).

---

## 3. Sintéticos y puertas del instrumento

### 3.1 Sintéticos (`simulaciones/sim_rd.py`)

Simulación a nivel de ensayo: posiciones, cargas, demoras, k elecciones sin reposición y omisiones; sin mundo ni IdA.

| Sintético | Qué es | Firma esperada |
|---|---|---|
| `sin_memoria` | Elige al azar. | ΔK = 0; demora y carga planas; PI = 0. |
| `busqueda` | Orden fijo de posiciones. | Igual que el nulo (§2.4). |
| `busqueda_rotatoria` | Orden fijo con un inicio distinto en cada ensayo. | Igual que el nulo. |
| `un_lugar` | Recuerda una posición, la última vista (como `registrar_donde`). | ΔK ≈ +1; (c) positiva, porque solo recuerda una; PI = 0. |
| `interferencia` | Elige entre las posiciones del ensayo anterior. | ΔK = 0; PI > 0. |
| `perfecta` (lapso 0 y 0,1) | Recuerda todas. | ΔK alto; **curva de carga plana**: (c) = 0. |
| `capacidad_c` (c = 2 y c = 4) | Capacidad c por recencia, con decaimiento (τ = 40 pasos) y desplazamiento; sin etiqueta de ensayo. | ΔK ≈ c; (c) > 0; decae con la demora; PI > 0. |

### 3.2 Medidas y puertas (α = 0,01; `comparar_medias` de `herramientas/laboratorio_estadistica.py:96-108`: Wilcoxon, IC 95 % y veredictos «aparece», «no aparece» y «sin potencia»)

- **(b) Capacidad:** ΔK pareado, la media de K̂ sobre las cargas {2, 4, 6} menos la del nulo de referencia. **Pasa si** Wilcoxon sobre (ΔK − U) da p < 0,01 con media > 0, con **U = 1,25**.
  - Con U = 1,25, `un_lugar` (ΔK ≈ +1) no pasa nunca. Así, «un lugar por clase» (lo que ya hace `main`) no puede pasar por memoria de varias posiciones.
- **(a) Memoria a corto plazo con carga 1:** K̂ con D = 0 frente al nulo, con margen 0,15.
- **(c) Firma de carga:** media(K1 con la demora corta, acierto con la carga mínima) − acierto con la carga máxima, con margen 0,10.
  - Es lo que **distingue la memoria perfecta de la capacidad c**: la perfecta da (c) = 0, «no aparece»; la capacidad c da (c) > 0.
  - **Solo se interpreta si pasa (b).** En los nulos sale un falso «aparece» en el 8–17 % de las réplicas por el sesgo del estimador (tabla 3.3).
- **Interferencia proactiva (PI):** (O − E) / errores, donde O son los errores que caen en posiciones cebadas en el ensayo anterior y E los esperados por azar entre las posiciones no elegidas. Margen 0,10.
- **Demora:** la pendiente de K1 entre D = 0, 4 y 24 (o 32), como firma descriptiva. Se informa con su IC y no es puerta, porque la capacidad c con τ = 40 da una pendiente pequeña en 24 pasos.

### 3.3 Potencia por simulación (nunca con IdA)

Comando (desde la raíz del repositorio):
`IDA_HERRAMIENTAS=herramientas RD_N=9 RD_CARGAS=2,4,6 RD_U=1.25 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_rd.py 100 120 [0.2]`.

Las semillas son internas de la simulación: `random.Random(semilla·100000 + i)`, con semilla = 1000 + réplica, y 50000 + réplica para la segunda base de `sin_memoria`. No son semillas de mundo. Hay 100 réplicas por fila. Fecha: 15/12/2026.

**120 vidas, sin omisiones** (`r_n9_v120_u125.txt`):

| Sintético | K̂ medio | (b) ΔK | (b) pasa | (a) | (c) carga | PI |
|---|---|---|---|---|---|---|
| sin_memoria | −0,28 | +0,01 | 0/100 | no 99 | +0,103 (aparece 15, sin pot. 82) | −0,000 (no 100) |
| busqueda | −0,29 | −0,01 | 0/100 | no 100 | +0,109 (aparece 16) | +0,002 (no 99) |
| busqueda_rotatoria | −0,28 | +0,01 | 0/100 | no 100 | +0,101 (aparece 8) | −0,001 (no 100) |
| un_lugar | 0,73 | +1,02 | **0/100** | aparece 100 | +0,693 | −0,001 (no 100) |
| interferencia | −0,30 | −0,01 | 0/100 | no 99 | +0,104 (aparece 17) | **+0,394 (aparece 100)** |
| perfecta | 4,00 | +4,28 | 100/100 | aparece 100 | **+0,000 (no 100)** | +0,000 (no 100) |
| perfecta con lapsos | 3,65 | +3,93 | 100/100 | aparece 100 | −0,008 (no 100) | −0,001 (no 100) |
| capacidad_2 | 1,52 | +1,81 | **97/100** | aparece 100 | **+0,668 (aparece 100)** | +0,044 (aparece 100) |
| capacidad_4 | 2,82 | +3,11 | **100/100** | aparece 100 | **+0,308 (aparece 100)** | +0,109 (aparece 100) |

**120 vidas, 20 % de omisiones** (`r_n9_v120_u125_om20.txt`):
- Nulos: (b) 0/100 y (c) sin falsos «aparece».
- `un_lugar`: (b) 0/100 (ΔK +1,07).
- `capacidad_2`: 100/100 (ΔK +1,81).
- `capacidad_4`: (b) 100/100, (c) «aparece» 90/100.
- `perfecta`: (c) −0,111, «no aparece» 100/100.

**60 vidas** (`r_n9_v60_u125*.txt`): `capacidad_2` pasa (b) solo 65/100 (89/100 con omisiones). **Por eso se proponen 120 vidas por condición** (semillas 31 y 32, 60 vidas cada una).

Con U = 1,0 (`r_n9_v60_u100*.txt`), `un_lugar` pasa (b) 1/100 (4/100 con omisiones) y `capacidad_2` 98/100. Se elige U = 1,25 para que `un_lugar` quede en 0.

### 3.4 Umbral del apartado (b) del hito frente a IdA de `main`

- ΔK = K̂_rama − K̂_main, **pareado por semilla y vida**, con la media de las cargas {2, 4, 6}.
- **Pasa si** Wilcoxon sobre (ΔK − 1,25) da p < 0,01 con media > 0, con 120 vidas por mundo.
- Sobre `main` la predicción es K̂ ≈ nulo (§1.7), así que el umbral equivale a «más de un lugar y cuarto por encima de lo que hace `main`».
- Si la medida de `main` no da K̂ ≈ nulo, se informa y el umbral sigue pareado con `main`.

### 3.5 Validación en el mundo (en el paso de implementación, como D1–D5 del 0d)

Los sintéticos de §3.1 se implementan como **conductas inyectadas en el aparato real**, como hacen `herramientas/laboratorio_sinteticos.py` y `SinteticoLatenciaEleccion` (707–800), con 20 réplicas × 120 vidas en los dos mundos. Las puertas se aceptan si se repiten las tasas de §3.3 con un margen de 10 puntos.

---

## 4. Confusores

| Confusor | Riesgo | Control |
|---|---|---|
| Novedad | La W retirada y reaparecida podría atraer o repeler por novedad. | Todas las W son de la misma clase y aparecen a la vez en las N posiciones. Los 8 ensayos previos habitúan W. |
| Latencia del primer contacto | Si W no se ha probado, la primera elección es un «probar» (`alimentarse.py:204-225`), no una elección por memoria. | Los ensayos previos fuerzan el contacto. Se registra la latencia del primer contacto y se estratifica por ella (como en D5 del 0d). |
| Horario de presentación | Un orden fijo de celdas confundiría la carga con la práctica o con la saciedad. | Bloques con las 6 celdas permutadas (§2.1). |
| Hambre | En MiniGrid, la alimentación baja con los pasos (es un reloj): una demora larga = más hambre. | La alimentación se fija en 50 al empezar cada ensayo (§2.1). Se registra la alimentación en la respuesta y se comprueba que no difiere entre demoras. |
| Práctica | K̂ puede subir con los ensayos. | Bloques: se informa K̂ por bloque y la puerta es la media de los 4. |
| Mediación conductual | Quedarse orientado hacia la posición cebada durante la demora («apuntar con el cuerpo») imita la memoria. | En el laboratorio, la reubicación al final de la demora borra la postura. En la cámara no hay postura. Se registra la posición y el rumbo durante la demora. |
| Búsqueda | Recorrer las posiciones en orden. | k elecciones sin reposición: la búsqueda = nulo (§2.4, §3.3). |
| Valor de clase de R11 | Los errores devalúan W (`proposiciones.py:758-762`) y provocan omisiones. | Las omisiones se registran y la simulación con un 20 % de omisiones mantiene las puertas (§3.3). La tasa de omisión se informa por celda. |
| Arista falsa de la reubicación | `registrar_transicion` (`latido.py:271`) | Se cuentan las aristas no contiguas (§2.2). |
| Acceso | En el laboratorio, una W más difícil de alcanzar se elige menos. | Igual distancia (semidiamante); `acceso_en` por W (§2.2). |

---

## 5. El ahorro (F1-13) y F1-14

### 5.1 La causa de F1-13

En `ensayos_hasta_criterio` (`herramientas/laboratorio_estadistica.py:417-431`), L = criterio − primera, y vale `n` si no se llega al criterio (429). Así, L(A) **incluye la espera hasta el primer contacto**. Por eso, en D5 del 0d, las medias del ahorro dependían de la latencia del contacto forzado 1/5/8:
- MiniGrid: −1,03 / −1,20 / +0,28;
- cámara: −1,27 / −0,18 / +1,48.

### 5.2 La corrección propuesta

- **S = tasa de respuesta en los H = 4 ensayos siguientes a la primera respuesta, T − A**, medida en las dos fases (adquisición A y readquisición T) **desde la primera respuesta**.
- T se alarga a 20 ensayos.
- En MiniGrid se aplica con el filtro de acceso que ya existe (`_con_acceso`, `entornos.py:233-249`).
- Las vidas sin H ensayos tras la primera respuesta se **excluyen y se cuentan**.

**Juguete a nivel de ensayo** (`simulaciones/sim_ahorro.py`):
- Comando: `AH_T=20 AH_H=4 .venv/Scripts/python.exe datos/evaluacion/fase2_paso0b/simulaciones/sim_ahorro.py 50 180`.
- 50 réplicas × 180 vidas; A = 12, contacto forzado c ∈ {1, 5, 8}, q0 = 0,1 y α del aprendizaje = 0,3.
- El fichero incluye también T = 12, 16 y 20 y H = 3 (`a_ahorro.txt`).

| Sintético, contacto | L antigua (T = 12) | S (T = 20, H = 4) | Vidas excluidas (T = 20) |
|---|---|---|---|
| borrado, 1 | −3,11 | +0,000, «no» 48/50 | 33,9 / 180 |
| borrado, 5 | −2,59 | +0,002, «no» 49/50 | 32,9 / 180 |
| borrado, 8 | −1,22 | −0,006, «no» 48/50 | 33,2 / 180 |
| positivo, 1 | −0,38 | +0,492, «aparece» 50/50 | 33,9 / 180 |
| positivo, 5 | −0,03 | +0,432, «aparece» 50/50 | 32,9 / 180 |
| positivo, 8 | +0,89 | +0,344, «aparece» 50/50 | 33,2 / 180 |

- La L antigua confunde el borrado con el positivo según la latencia del contacto, y S no.
- Con T = 12, se excluyen unas 78 de 180 vidas, así que hace falta alargar T.

**Validación que haría falta en el mundo:**
- Los nulos de D5 (contacto 1/5/8), el positivo, «sin olvido» y el azar.
- 20 réplicas × 180 pares, en los dos mundos.
- Puertas: los nulos «no aparece» ≥18/20 en cada latencia de contacto; el positivo «aparece» ≥18/20.

El juguete **no sustituye** esa validación.

### 5.3 F1-14

- Puede haber un arreglo barato. La **hipótesis, no verificada**, es que en el modo elección del laboratorio la recuperación mide también el acceso, porque esa rama no llama a `_acceso` (`entornos.py:202-216` frente a 224).
- **Arreglo:** anotar `acceso_en` por objeto en el modo elección y filtrar D_ini por acceso, como ya se hace en el modo de una opción. Después, 20 réplicas del positivo.
- Si no basta, F1-14 queda pendiente.

---

## 6. Crafter: el aprovechamiento

### 6.1 Medida

- **Medida principal:** la duración de la vida en pasos del entorno (`env.step`).
- **Análisis:** la diferencia en el logaritmo de la duración (Wilcoxon, IC 95 %), y, de respaldo, Kaplan–Meier y log-rank con la **última vida de cada ejecución censurada**.
- **La Score como no inferioridad** (D17): Δ ≥ −0,3 y límite inferior del IC 95 % ≥ −1,0, con bootstrap pareado.

### 6.2 Datos existentes (solo como orientación; no son la medida sobre `main` que se pide)

Datos: `datos/evaluacion/cierre_fase1/crafter/crafter_main_sh_91…97.json.gz`, 7 ejecuciones de 100 000 pasos sin herencia.

- **Duración:** 2421 vidas, sin contar la última de cada ejecución. Media 288,8 pasos, desviación 128,6, mediana 235, P10 184, P90 479; desviación del logaritmo 0,385.
- Salen unas 345 vidas por cada 100 000 pasos.
- **Muertes:** zombi 71 %, sed 11,7 %, hambre 9,4 %, flecha 7,4 %.
- **Censura:** ninguna vida llegó al límite de 10 000 de `herramientas/evaluar_crafter.py:551`; la más larga duró 1260. Solo la última vida de cada ejecución queda cortada por el presupuesto (censura administrativa).
- **Diferencia mínima detectable** (α 0,01, potencia 0,8, con la desviación de arriba):
  - 210 vidas por grupo: 14,8 % (13,7 % en logaritmo);
  - 1035 vidas por grupo (3 semillas × 100 000 pasos): 6,7 % (5,9 % en logaritmo).

### 6.3 Qué medir sobre `main`

- Semillas 31–33, 100 000 pasos cada una, sin herencia.
- Distribución de la duración, número de vidas censuradas (se espera 1 por ejecución) y potencia recalculada con la desviación medida.
- Score con su IC.

### 6.4 Diagnósticos

- **Los que existen:**
  - `por_episodio` (`evaluar_crafter.py:449-452`): pasos, pasos del entorno, latidos, causa de muerte, causa creída, vivo, recompensa, logros y constantes.
  - En `ida/telemetria/constantes.py`: `s1.confort`, `s1.deficit_max` (el mayor déficit, no por necesidad) y `s1.muerte_necesidad`.
  - `vivencia` y `fraccion_hambre` se calculan (302–307), pero no van al JSON por episodio.
- **Los que faltan** (instrumentación en `herramientas/evaluar_crafter.py`, sin tocar IdA):
  1. **Recorrido para beber o comer con sed o hambre:** los pasos desde que la necesidad (adaptador de Crafter, 224–226) cruza el umbral hasta el consumo.
  2. **Tiempo con sed o hambre altas,** por necesidad.
  3. **Idas directas a un recurso recordado:** decisiones con motivo «volver a {clase} (recordado)» (`ida/s3/comun.py:130`), «volver a {clase} (mapa, d pasos)» (96) u «orientación: recordar {clase}» (`recordar_comida.py:127`) que acaban en consumo sin cambiar de objetivo.
  4. **Vueltas a una mesa o un horno ya construidos:** place_table o place_furnace con una mesa u horno ya en memoria (adaptador de Crafter, 67), frente a los usos de los que ya existen.
- Los hechos del motor de Crafter solo se usan para **interpretar**, nunca como medida.

---

## 7. Riesgos, preguntas abiertas y coste

### 7.1 Riesgos

1. **La reubicación del laboratorio** puede crear aristas falsas (`latido.py:271`). Se mide, no se corrige en el Core.
2. **Las omisiones por devaluación de W** (`proposiciones.py:758-762`) pueden superar el 20 % simulado. Si superan el 40 % en `main`, se informa y se replantea la ventana.
3. **K̂ tiene sesgo** (−0,28 en el nulo). Se compensa con el pareado, pero (c) solo se interpreta si pasa (b).
4. **La validación en el mundo** (§3.5) puede no reproducir las tasas del nivel de ensayo, por ejemplo por los pasos de desplazamiento en el laboratorio.

### 7.2 Preguntas abiertas para el autor

1. ¿Se acepta que la muestra sea el propio operando W (§1.4) en lugar de «tapar»? Es la única forma de hacer la prueba sin cambiar a IdA.
2. ¿U = 1,25 y 120 vidas por condición?
3. ¿La reubicación vestibular en `MundoLaboratorio` cuenta como cambio de un mundo (permitido) y no del Core?
4. ¿Alargar T a 20 en el ahorro?
5. ¿Las semillas 5090–5109 para las variantes?

### 7.3 Coste

- **Código:** unas 1800 líneas, en 1,5–2,5 días. Incluye los aparatos de los dos mundos, `ubicacion_de` de la cámara, los sintéticos en el mundo, la medida S del ahorro, `acceso_en` en la elección y los diagnósticos de Crafter.
- **Medición** (estimaciones):

  | Medida | Tiempo de reloj |
  |---|---|
  | Laboratorio, por condición | ~20 min |
  | Cámara, por condición | ~5 min |
  | Crafter, por semilla (15 ms/paso, según los registros existentes) | ~25–30 min |
  | **Total** | **3–4 h**, paralelizable con plazo lógico |
