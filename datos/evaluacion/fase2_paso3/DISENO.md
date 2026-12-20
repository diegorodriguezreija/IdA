# Fase 2, pasos 3 y 4: memoria episódica y consolidación. Diseño conjunto

Encargo 30 (v2). Primera versión, 18/12/2026; **segunda versión, 19/12/2026**, con la respuesta del director. Rama `conducta/memoria-episodica`, desde `main` en `eca9ecd7`. **Estado: paso 3 implementado y medido; cumple todas sus puertas ([`INFORME.md`](INFORME.md), 19/12/2026). El paso 4 se aprueba aparte.** Todas las predicciones son de simulación (sin IdA); las únicas medidas con IdA son las del apartado A.2.

## Resumen

1. **Lo apagado (E1, E2, E4, E5) no sirve como almacén episódico:** ninguno guarda qué, dónde y cuándo de un suceso.
2. **La prueba del paso 3 separa por capacidad.** Entre la muestra y la respuesta hay 5 recogidas de otra clase, todas con alimento. `main` queda en K_R ≈ 0; la propuesta, en 1,35 y 2,03 (cargas 2 y 4). El diseño inicial llevaba además 4 vacías; se quitaron tras el piloto (véase «Decisiones tras la parada del punto 1»).
3. **El organismo completo conserva la capacidad limitada, pero no con el diseño de la primera versión.** Aquel pasaba la puerta de C_carga sin que el acierto bajara entre las cargas 2 y 6 (B.7). Lo arregla la competición en la recuperación entre episodios de la misma clase, sin parámetros nuevos.
4. **El paso 4:** sin consolidar, un episodio dura 150 latidos; cada repaso en calma lo alarga. Con una firma que no está garantizada: consolidar lo «valioso» rinde más que consolidar el mismo número de sucesos al azar.
5. **Tres predicciones cambian de veredicto** respecto a la primera versión (D5).

## Decisiones tomadas (director, 19/12/2026)

| Punto | Decisión |
|---|---|
| Caducidad | En el paso 3. El 3 demuestra capacidad con demoras cortas con sucesos; el 4, lo que dura gracias a la consolidación |
| Firma del paso 4 | Además de la disociación, un control: consolidar al azar un subconjunto del mismo tamaño debe rendir peor |
| Mundos | Decide el laboratorio; la cámara, como información |
| Señal de consolidación | El juicio «valioso» del Core, sin gradación. Es un límite declarado |
| «Dónde suele haber» y retirada de `registrar_donde` | Aparte, después del paso 4, con su propia prueba |
| Defecto de la fijación (F2-10) | Se corrige solo en la especificación nueva |
| Sucesos vacíos | **0 en el paso 3** (tras la parada del punto 1). El número del paso 4 queda pendiente de su diseño |
| Qué guarda el almacén | Cada suceso con su resultado; los nulos compiten y no promueven (tras la parada del punto 1) |
| Especificación nueva | Es un instrumento nuevo: R0–R2 con 5 réplicas antes del piloto de `main` |
| Capacidad limitada, hito (c) | Debe verse con todo encendido, en el aparato del paso 2. En la regresión de cada paso se vuelve a medir el hito |

---

# Parte A. Lo que está escrito y apagado

## A.1 Inventario

| | Qué guarda | Qué, dónde, cuándo | Cuánto dura | Quién lo lee | ¿Llega a una decisión? |
|---|---|---|---|---|---|
| **E1**, búfer diurno (`ida/nucleo/memoria/mecanismos.py:35-48`) | Por pieza: tipo, id, clase, sistema, arousal y latido. Además, un resumen por latido (`dia`) | Qué y cuándo; **sin posición** | Hasta dormir o acabar la vida; 256 piezas y 1000 latidos | E2; E6 si no hay grafo (`mecanismos.py:188-194`) | No |
| **E2**, consolidación del día (`mecanismos.py:58-86`) | Un grafo por `tipo:clase`, con fuerza, valencia y usos; 30 días de `dias` | Qué; sin dónde; solo el último latido de la clase | Sin límite (lo reduce E4) | Grafo: E6, F1 (`mecanismos.py:142`) y `RecordarComida` con plan (F2, apagado). `dias`: nadie | Solo como desempate del plan F2 |
| **E4**, reducción nocturna (`mecanismos.py:226-248`) | Nada: baja fuerzas y poda | — | Corre solo al dormir | — | Por las hipótesis que poda |
| **E5**, evocación (`ida/s2/sentir/recuerdo.py:46-67`) | Nada propio: trae piezas `Recuerdo` con `donde_esta` | Qué y **un solo dónde por clase**; sin cuándo | Un latido | `RecordarComida`, `Valor` | Sí: cambia el orden y el refresco de lo recordado |

`registrar_donde` (`ida/nucleo/memoria/lugares.py:96-99`, escrito por `ida/core/memoria/localizacion.py`) tampoco es episódico: guarda el último sitio en que se **vio** cada clase, uno por clase.

## A.2 Comprobación ejecutando (regla a)

Laboratorio, respuesta demorada, 10 vidas por semilla (31 y 32), plazo lógico 40, 0 latidos cortados, 3 procesos. Orden: `a/lanzar_a.sh`. Resultado: `a/identidad.txt`.

| Configuración | Vidas idénticas a `main` | Lectura |
|---|---|---|
| E1 + E2 | 20 de 20 | Actúan (112 nodos de grafo y 20 días guardados en total), y nadie los lee al decidir |
| E4 | 20 de 20 | No llega a correr: el laboratorio no duerme. **La identidad no dice nada de su efecto** |
| E5 | 6 de 20 | Cambia la conducta. En el paso 2 se midió ΔK_R 0,000 |

`main` de hoy da 20 de 20 vidas idénticas a las del hito del paso 2, así que aquellas medidas sirven como `main` (regla d).

## A.3 Conclusión

**Ninguno es el sustrato.** Para que E1 lo fuera habría que añadirle la posición, cambiar su criterio de entrada y darle un lector; E2 pierde el suceso al agrupar por clase. Se reutilizan tres piezas:

- el Componente `Consolidacion` y su fase «descanso», para la consolidación al dormir;
- la condición de E6 (en calma y con al menos la mitad de la potencia libre, `recuerdo.py:36-40`), para la consolidación en vigilia. Se da en el 49 % de los latidos sin comida a la vista (5519 de 11 176, en `main`);
- `CAPACIDAD_DIURNO` = 256, como cota del almacén.

**El criterio de relevancia de E1 no discrimina aquí.** Su puntuación suma el feedback de S1–S3, y en 2089 de 2383 comidas los tres valen 0,0 al redondear a una décima. Ver D2.

---

# Parte B. Las pruebas

## B.1 Qué demuestra la del paso 3, y en qué sentido

La premisa del encargo (la demora larga separa la memoria de trabajo de la episódica) no se cumple en este código. Con la opción B, cualquier activación mayor que 0 desempata, y exp(−edad/150) nunca llega a 0: `main` conserva la primera elección tras 600 latidos. Lo que sí la vence es la **capacidad** (4): cada suceso valioso nuevo desplaza una entrada (`ida/nucleo/memoria/activo.py`).

**La prueba:** muestra, 9 sucesos (5 valiosos), demora y respuesta con las 9 posiciones. Acertar exige recuperar qué se comió, dónde y en qué episodio, entre más sucesos de los que caben en la memoria de trabajo.

**Es memoria de tipo episódico en sentido débil:**

- **Qué, dónde y cuándo** es el criterio de Clayton y Dickinson (1998), con arrendajos que recuperan comida escondida. Aquí el «cuándo» es solo recencia: distingue este ensayo de los anteriores, no una fecha ni un intervalo.
- **Qué, dónde y en qué contexto** es el de Eacott y Norman (2004), con ratas. IdA no representa el contexto hasta la fase 2b, así que no se puede preguntar «cuál» de dos episodios igual de recientes.
- **Límite:** una memoria de trabajo de capacidad mucho mayor (12 entradas) resuelve la demora corta con sucesos. La prueba descarta la memoria de trabajo de `main` y su versión sin decaimiento, no cualquier almacén grande.

## B.2 El aparato

> **Cambiado el 19/12/2026:** el paso 3 lleva 5 sucesos valiosos y 0 vacíos. Lo que sigue sobre las vacías describe el diseño inicial, y vale como punto de partida del paso 4. Las 5 posiciones se sortean entre las 9 sin mirar las cebadas.

Ampliación de la respuesta demorada del paso 0b, en el laboratorio (MiniGrid). **No se puede configurar hoy:** las celdas están fijas en el código (`ida/mundos/respuesta_demorada.py:47-49`) y el protocolo no tiene fase de sucesos.

| Celda (carga, demora, sucesos) | Para qué |
|---|---|
| (2, corta, 0) | Enlace con el paso 2 |
| (2, larga, 0) | Control: sin sucesos, `main` conserva la primera elección; la duración sola no explica su fallo |
| (2, corta, con) y (4, corta, con) | **Deciden el paso 3:** capacidad superada, episodio reciente |
| (2, larga, con) y (4, larga, con) | **Deciden el paso 4:** capacidad superada, episodio antiguo |

- **Programa:** 16 ensayos previos (8 por clase) y 4 bloques con las 6 celdas intercaladas. Cargas 2 y 4, porque con carga 1 una memoria de un solo lugar ya acierta todo.
- **Demora corta:** 4 pasos tras el último suceso. La recogida más antigua tiene 97–111 latidos (mediana); en todas las simulaciones, menos del 0,1 % pasa de 150.
- **Demora larga:** 300 latidos (unos 330 pasos) desde la última recogida de la muestra: el doble del horizonte de 150.

### Los sucesos: cuáles son valiosos, fijado antes de medir

Tras la muestra hay **9 recogidas forzadas de otra clase** («bola»; la muestra es «caja»), de una en una, en orden sorteado y cada una tras volver al inicio:

| Tipo | Cuántas | Qué pasa al comerla | Juicio del Core |
|---|---|---|---|
| **Valiosas** | 5 | Da la ración | «valioso» |
| **No valiosas** | 4 | Está vacía: se come y no alimenta | «sin valor» |

A la vista son iguales; solo el efecto las distingue, y lo juzga el Core como hoy (`Memoria.aprender`). Las recogidas de la muestra son todas valiosas. Los errores de la respuesta también son sucesos no valiosos.

**Riesgo, para el piloto:** las bolas vacías bajan la creencia en «bola», e IdA podría dejar de comerlas. La simulación supone que las come por hábito. Si en el piloto se anula más del 20 % de una celda, se para.

### Que ni ayudan ni estorban

| Vía | Garantía | Comprobación |
|---|---|---|
| Posición | Las 9 cubren las 9 posiciones; cuáles alimentan se sortea sin mirar las cebadas | Errores hacia las que alimentaron, frente al azar: menos de 0,01 con la propuesta |
| Clase | No hay «bolas» en la respuesta | El agente que no recuerda la clase falla |
| Creencia | Cada clase tiene la suya | v de «caja» al abrir la respuesta |
| Hambre | Mantenimiento en la demora y nivel 20 al abrir la respuesta, igual en todas las celdas | Registro de las fijaciones |
| Número | Válido con 4 o más valiosas; con menos, se anula | Con 3, a `main` le queda una entrada y sube a K_R ≈ 1; con 4, ≈ 0 |

**El hambre.** Sin mantenimiento, 330 pasos × 0,04 bajarían la alimentación de 20 a 6,8, por debajo de `HAMBRE_CRITICA` = 15 (`ida/nucleo/soma.py:29`). Como en el olvido, el intervalo se divide en tramos, aquí de 50 pasos, y al empezar cada uno se fija en 20. Ninguna fijación cae en el paso de un COMER, alimente o no (F2-10, corregido aquí).

### R0–R2, antes del piloto

| Puerta | Qué comprueba |
|---|---|
| R0 | Con la especificación del paso 2, vidas idénticas a las de `main` (semillas 31 y 32); `EQUIVALENCIA: OK` |
| R1 | Una vida de IdA: todas las W a la vista al abrir, 0 aristas no contiguas, 0 correcciones, 0 latidos cortados. Y ninguna fijación en el paso de un COMER |
| R2 | Sintéticos inyectados en el aparato real, 5 réplicas de 120 vidas; veredicto esperado en al menos 4 de 5 |

| Sintético de R2 | (b) en las cortas | (b) en las largas |
|---|---|---|
| Sin memoria, búsqueda, nulo motivacional, un solo lugar | No | No |
| Capacidad 4 (los sucesos la desplazan) | No | No |
| Capacidad 12 | Sí (límite conocido de la prueba) | Sí |
| Decaimiento con horizonte de 150 latidos | Sí | No |
| Memoria perfecta, con y sin lapsos | Sí | Sí |

Estos veredictos salen del diseño de cada sintético. Falta simular sus tasas con los sintéticos del paso 0b: se hace al implementar el instrumento, antes de R2.

## B.3 La recencia relativa y la competición

> **Ampliado el 19/12/2026:** entre los que compiten están los sucesos sin valor. Suman en el denominador y no promueven su pieza.

Entre los episodios de la clase buscada que aún pueden ser respuesta (a la vista, o fuera de ella y vueltos a ver):

> a = (1/edad) / (suma de 1/edad de todos los que compiten)

- **Qué hace:** lo reciente gana a lo antiguo, y cuantos más episodios compiten, menos destaca cada uno. Con uno solo, a = 1; con seis iguales, a ≈ 0,17, y la distancia puede más que el recuerdo.
- **Base:** la regla de elección por razón, fuerza entre suma de fuerzas, que usan modelos de búsqueda en la memoria (Raaijmakers y Shiffrin, 1981), y la sobrecarga de la clave: cuantos más recuerdos cuelgan de una clave, peor sirve (Watkins y Watkins, 1975). Que los recuerdos anteriores dañen a los nuevos es la interferencia proactiva (Underwood, 1957).
- **Qué es nuestro:** usar 1/edad como fuerza y aplicar la razón como orden, no como probabilidad.
- **Cambio frente a la primera versión:** antes se dividía por la fuerza mayor, no por la suma. Por qué se cambia, en B.7.

## B.4 La prueba del paso 4: dos firmas

Las dos demoras llevan sucesos; si no, la memoria de trabajo resolvería la corta.

**Firma 1, la disociación.**

| K_R, demora larga de 300 latidos | (2, corta) | (2, larga) | (4, corta) | (4, larga) | Corta − larga, en K_R/k |
|---|---|---|---|---|---|
| Con consolidación | 1,27 | 1,21 | 1,97 | 1,62 | +0,06 |
| Consolidación lesionada (= paso 3) | 1,48 | 0,01 | 2,22 | 0,01 | +0,64 |

La interacción predicha es +0,58; margen 0,10. **Está en parte construida:** lo no consolidado caduca a los 150 latidos por diseño, así que la demora de 300 tiene que caer. Sigue el patrón biológico (lo que ocurre después de aprender decide si el recuerdo dura; McGaugh, 2000), pero verlo no prueba que IdA lo haya descubierto.

**Firma 2, la selección (no garantizada).** La consolidación elige y repasa en calma, sin sueño.

- **Rama:** repasa los n sucesos nuevos que el Core juzgó valiosos.
- **Control:** repasa n sucesos nuevos elegidos al azar entre todos, valiosos o no. **Mismo número elegido, misma condición de calma.** La elección se hace en el primer latido de calma, sobre lo ocurrido desde la anterior.
- **Firma:** rama − control, en K_R/k de las celdas largas con sucesos, pareada por vida. Aparece si Wilcoxon da p < 0,01 con media positiva (la regla del instrumento).

| | (2, larga) | (4, larga) | Diferencia en K_R/k | Aparece |
|---|---|---|---|---|
| Elige lo valioso | 1,21 | 1,62 | **+0,109** | 10/10 |
| Al azar, mismo número | 0,91 | 1,37 | — | — |
| Control: la rama contra sí misma | — | — | +0,002 | 0/10 |

**Su límite:** prueba que elegir por «valioso» sirve, no que gradúe entre sucesos más y menos valiosos. Además, en la simulación el tiempo de calma sobra: no mide qué pasa si el repaso es escaso. Se registra el número de repasos por episodio.

## B.5 Nulos, positivos y potencia

Demora larga de 300 latidos, 5 sucesos valiosos y 4 vacíos, 10 réplicas × 120 vidas pareadas con `main`. (b) = ΔK_R sobre 1,25 (Wilcoxon, α = 0,01).

| Agente | Cortas (paso 3): ΔK_R | (b) | Largas (paso 4): ΔK_R | (b) |
|---|---|---|---|---|
| `main` (código real de `Activo`) | −0,00 | 0/10 | +0,00 | 0/10 |
| Memoria de trabajo sin decaimiento | +0,01 | 0/10 | −0,00 | 0/10 |
| Un solo lugar | +0,53 | 0/10 | +0,52 | 0/10 |
| Memoria de trabajo de 12 entradas | +1,63 | **10/10** | +1,01 | 0/10 |
| Paso 3 sin «qué» | +0,01 | 0/10 | −0,02 | 0/10 |
| Paso 3 sin recencia (solo caducidad) | +1,77 | **10/10** | −0,00 | 0/10 |
| **Paso 3** | **+1,85** | **10/10** | −0,00 | 0/10 |
| Paso 3, codifica el 70 % | +1,58 | 10/10 | −0,00 | 0/10 |
| Paso 4 sin recencia | +0,36 | 0/10 | +0,36 | 0/10 |
| Paso 4, consolidación al azar | +1,67 | 10/10 | +1,13 | 0/10 |
| **Paso 4** | +1,62 | 10/10 | **+1,40** | **8/10** |
| Paso 4, codifica el 70 % | +1,40 | 8/10 | +1,26 | 0/10 |

**Lo que el paso 3 demuestra:** una memoria de un solo ensayo, con qué y dónde, y con capacidad por encima de la memoria de trabajo. **No demuestra la recencia:** un almacén sin recencia, o una memoria de trabajo de 12 entradas, también pasarían. La recencia se juzga en el paso 4.

**En detalle, lo que no demuestra:**

- **El orden por recencia.** Sin él también pasa, porque la caducidad de 150 latidos ya separa este ensayo de casi todos los anteriores. Ese «cuándo» grueso es lo único que exige el paso 3; la recencia se vuelve necesaria en el 4 (sin ella, +0,36).
- **Que no sea una memoria de trabajo grande.** Una de 12 entradas pasa las cortas; falla las largas.

**Tamaño:**

- **Paso 3:** 120 vidas.
- **Paso 4: 240 vidas** (120 por semilla, 31 y 32). Con 120 pasa 8 de 10; con 240, 10 de 10 (+1,42).
- **Riesgo del paso 4:** el margen sobre 1,25 es pequeño (0,15–0,17). Si IdA codifica o usa algo menos de lo simulado, (b) falla: codificando el 70 %, da +1,26 y no pasa ninguna de 10 ni con 240 vidas. No se toca el umbral.

**Puertas de cada paso** (α y márgenes, los del paso 2):

| | Criterio |
|---|---|
| Validez | `main` con K_R < 0,25 en las celdas con sucesos y > 0,5 en (2, larga, 0); anulados ≤ 20 % por celda; 0 latidos cortados |
| (b) | ΔK_R > 1,25: frente a `main` en las cortas (paso 3); frente al paso 3 en las largas (paso 4) |
| Firmas del paso 4 | La interacción (margen 0,10) y la selección (B.4) |
| **Capacidad limitada** | El hito del paso 2, con todo encendido, cumple (b), (c) y la pendiente de B.7 |
| Ablación | Interruptor apagado: vidas idénticas a la base |
| Informativo | Interferencia proactiva y curva por celda |
| Variante reservada | Una sola vez, al final: **5110–5119** para el paso 3 y **5120–5129** para el 4. Solo reservadas |

Decide el laboratorio; la cámara, como información.

## B.6 El simulador: qué fallaba y cómo valida

El simulador del paso 2 (`iter3/sim_mt3.py`) predecía mal las celdas de carga 1. Causas, corregidas en `sim/sim_ep.py`, que usa las clases reales `Activo` y `Proposicion`:

1. Registraba la comida con retraso, y ese registro no avanzaba durante el traslado.
2. No incluía el ahorro de R10, y la creencia caía demasiado.
3. Con la creencia baja elegía al azar lo que tenía al alcance; IdA lo ordena con la memoria.
4. **Un defecto del aparato, no del simulador.** Si la última elección es un error, la fijación de la alimentación del ensayo siguiente cae en ese mismo paso, porque el aparato solo espera tras un acierto. Cuando la fijación sube 0,12 o más, la creencia no registra el error en ninguno de los casos que se explican (165; otros 24 quedan sin explicar): se comporta como si no hubiera contado o como si hubiera alimentado.

El punto 4 se comprueba pasando las elecciones medidas en el hito por la `Proposicion` real (`sim/fijacion_como_comida.txt`). De 2730 respuestas, 531 acaban en error, y en 186 de ellas (el 7 % de las respuestas) ese error no contó como evidencia en contra. Otras 29 no se explican con ninguna de las tres lecturas.

| | Medido (hito) | Simulado | Sim. sin el defecto |
|---|---|---|---|
| ΔK_R | +2,47 | +2,36 | +2,23 |
| K_R (1,0) · (1,4) · (1,48) | 0,99 · 0,97 · 1,00 | 0,86 · 0,86 · 1,00 | 0,75 · 0,75 · 1,00 |
| K_R (2,4) · (4,4) · (6,4) | 1,61 · 2,97 · 2,82 | 1,50 · 2,88 · 2,73 | 1,32 · 2,69 · 2,69 |
| C_carga | +0,284 | +0,220 | +0,143 |
| Interferencia proactiva | +0,043 | +0,042 | +0,044 |
| Carga 6, por orden de recogida | 0,48 · 0,55 · 0,80 · 0,89 · 0,90 · 1,0 | 0,56 · 0,60 · 0,79 · 0,80 · 0,82 · 1,0 | 0,56 · 0,60 · 0,80 · 0,79 · 0,80 · 0,98 |

- **Lo que sigue sin cuadrar:** las celdas de carga 1 con demora corta (0,86 frente a 0,98). La creencia simulada cae por debajo de 0,5 más a menudo que la real. No afecta a las celdas que deciden: tras los sucesos, la creencia está recuperada en casi el 100 % de los casos.
- **Consecuencia para el paso 2:** según la simulación, el defecto subió ΔK_R en 0,13. Su conclusión no cambia (+2,23 sigue muy por encima de 1,25). Es una estimación: no se ha vuelto a medir.
- **En el aparato nuevo:** la espera se aplica también tras un error. Activado solo en la especificación nueva, para que la del paso 2 dé vidas idénticas.

## B.7 La capacidad limitada con las dos memorias encendidas

**La pregunta del director:** con la episódica, ¿sigue bajando el acierto con la carga en el aparato del paso 2, tal como está? 10 réplicas × 120 vidas; (b) frente al azar.

| K_R/k por carga (demora 4) | 1 | 2 | 4 | 6 | C_carga | (c) |
|---|---|---|---|---|---|---|
| `main`, simulado | 0,86 | 0,75 | 0,72 | 0,46 | +0,220 | aparece 10/10 |
| Primera versión, paso 3 | 0,98 | 0,82 | 0,82 | 0,88 | +0,048 | aparece 10/10 |
| **Paso 3, con competición** | 0,93 | 0,77 | 0,67 | 0,66 | **+0,182** | aparece 10/10 |
| **Paso 4, con competición** | 0,90 | 0,75 | 0,62 | 0,59 | **+0,223** | aparece 10/10 |

**Con la primera versión, la puerta pasaba y (c) no se conservaba.** El acierto no bajaba de la carga 2 a la 6, subía. C_carga salía positivo solo porque la carga 1 está casi en el techo. La interferencia proactiva no bastaba.

**Con la competición se conserva, y por la razón buscada:** más episodios de la misma clase, menos destaca cada uno.

| Firmas del hito, todo encendido | `main` simulado (medido) | Paso 3 | Paso 4 |
|---|---|---|---|
| K_R (1,0) · (1,4) · (1,48) | 0,86 · 0,86 · 1,00 (0,99 · 0,97 · 1,00) | 0,91 · 0,92 · 1,00 | 0,88 · 0,90 · 1,00 |
| K_R (2,4) · (4,4) · (6,4) | 1,50 · 2,88 · 2,73 (1,61 · 2,97 · 2,82) | 1,54 · 2,68 · 3,95 | 1,51 · 2,47 · 3,53 |
| (b) ΔK_R | +2,36 (+2,47) | +2,72, 10/10 | +2,50, 10/10 |
| (c) C_carga | +0,220 (+0,284) | +0,182, 10/10 | +0,223, 10/10 |
| (c) C_demora | +0,413 (+0,394) | +0,335, 10/10 | +0,397, 10/10 |
| C_carga sin la carga 1 | +0,163 | +0,105, 10/10 | +0,150, 10/10 |
| Interferencia proactiva | +0,042 (+0,043) | +0,182 | +0,126 |

- **La carga 6 mejora** (de 2,73 a 3,95): es lo que la episódica debe aportar.
- **La carga 4 empeora un poco** (de 2,88 a 2,68 y 2,47): es el coste de la competición.
- **De la carga 4 a la 6 casi no baja** (0,67 → 0,66 en el paso 3). La bajada está entre la 1 y la 4.

**Puerta añadida a (c), fijada el 19/12/2026 antes de medir: la pendiente.**

- **Medida:** la pendiente por mínimos cuadrados de K_R/k sobre las cargas 2, 4 y 6 (demora 4), una por vida. Se da siempre con su intervalo del 95 %, pase o no.
- **Puerta:** pendiente < 0 (media negativa y p < 0,01 de Wilcoxon, el α del instrumento).
- **Tamaño:** las 120 vidas del hito (60 por semilla, 31 y 32).
- **Tasa simulada** (`sim/pendiente_c.py`, 100 réplicas, `sim/v2/pendiente_*.txt`):

| Todo encendido | Pendiente media, por unidad de carga | Semianchura del intervalo del 99 % | Pasa |
|---|---|---|---|
| `main` | −0,073 | ±0,013 | 100/100 |
| **Paso 3** | **−0,028** | ±0,014 | **100/100** |
| Paso 4 | −0,042 | ±0,014 | 100/100 |
| Primera versión, paso 3 | +0,015 | ±0,010 | 0/100 |
| Azar | −0,001 | ±0,013 | 0/100 |

Con tres cargas equidistantes, la pendiente depende solo de la primera y la última: es (carga 6 − carga 2)/4. La carga 4 no pesa en ella, así que se informa aparte.

**Variantes probadas.** El candidato, la interferencia por parecido entre episodios de la misma clase (Underwood, 1957, verificada solo por citas de otros), **lo fijó el revisor antes de simular**. Su forma concreta se eligió viendo la simulación, no datos de IdA, y ninguna tiene un parámetro ajustado. La variante de distintividad temporal se probó y se descartó. La garantía frente al ajuste son la medición y la variante reservada 5110–5119.

| Regla, en el paso 3 | Cortas con sucesos: K_R | C_carga (hito) | Veredicto |
|---|---|---|---|
| Fuerza / fuerza mayor (primera versión) | 1,64 · 3,18 | +0,048 | No conserva (c) |
| Fuerza / suma, **compiten todos** los de la clase | 1,04 · 0,94 | +0,214 | No pasa el paso 3: lo recién comido (edad 1) se lleva toda la suma |
| **Fuerza / suma, compite lo que aún puede elegirse** | 1,48 · 2,22 | +0,182 | **Elegida** |
| Distintividad temporal (Brown, Neath y Chater, 2007, con c = 1), todos | 0,60 · 0,83 | +0,326 | No pasa el paso 3 |
| Distintividad temporal, lo que aún puede elegirse | 0,61 · 0,87 | +0,319 | No pasa el paso 3 |

La definición elegida tiene un criterio propio: en la competición sesgada compiten las respuestas posibles, y un sitio que se acaba de vaciar no lo es. Aun así, **es una elección hecha después de ver fallar otra**; la prueba con IdA es la que decide.

## B.8 Costes

Con 3,9 ms por latido en este PC (medido en A.2) y 5470 latidos por vida, unos 22 s por vida. El coste del almacén nuevo está sin medir.

| | Vidas | Con 3 procesos |
|---|---|---|
| Paso 3, por condición | 120 | unos 14 min |
| Paso 4, por condición | 240 | unos 29 min |
| Hito del paso 2, en cada regresión | 120 | unos 6 min (paso 2) |

---

# Parte C. Las decisiones D1–D9

## D1. El almacén

- **Componente nuevo `MemoriaEpisodica`** (CORE.Memoria, junto a `MemoriaTrabajo`), dueño de la sección «episodios» (D7), en la fase «general» (D6): después del juicio del efecto del Core.
- **Un episodio:** id de la pieza → clase, relación, posición, latido, si fue valioso, si se ha vuelto a ver y número de repasos. Entra todo acto sobre una cosa cuyo efecto juzga el Core, valioso o no, no solo comida. **Solo los valiosos atraen.**
- **Por qué no ampliar `MemoriaTrabajo`** (D18): tienen reglas contrarias. La de trabajo se desplaza y se vacía al dormir; la episódica no. Con un solo Componente no se podrían lesionar por separado.
- **Qué recibe de lo activo:** nada. Las dos leen el mismo juicio. Si la episódica copiara de la de trabajo, heredaría sus desplazamientos.
- **Cuándo deja de atraer:** cuando el suceso más reciente de esa pieza no fue valioso. Los anteriores siguen guardados (decisión del 19/12/2026). Ver vacía su posición solo le quita la marca de «vuelto a ver»; el episodio se conserva y vuelve a contar si la pieza reaparece.
- **Cota:** 256. Al llenarse, sale el que antes caduca.

## D2. La consolidación (paso 4)

- **Qué elige:** los episodios nuevos que el Core juzgó valiosos. Sin gradación: es un límite declarado. Los votos de S1–S3 no sirven aquí (A.3).
- **En vigilia:** con la condición de E6 (en calma y con potencia libre), un repaso por latido, al elegido que antes caduca. Base: la reactivación hipocampal en vigilia, propuesta como sustrato de la consolidación (Carr, Jadhav y Frank, 2011).
- **Al dormir:** la misma regla, en `Consolidacion`. El laboratorio no duerme, así que **esta prueba no la mide**.
- **El control al azar no entra en `ida/`:** lo pone la herramienta de medición, sustituyendo la regla de elección. Así no queda código de control en la base.
- **Fuera de estos pasos:** «dónde suele haber», la retirada de `registrar_donde`, su lector en `RecordarComida` (F2-5) y qué pasa al legado. Van después, con su propia prueba. Hasta entonces, ningún episodio pasa al legado: las posiciones se miden desde el inicio de cada vida y no valen en otra.

## D3. La lectura

**Ordena y no toca el umbral,** como la opción B: el valor es v + (1 − v)·a, con a = máximo de la activación de trabajo y la episódica. Que algo merezca la pena lo sigue diciendo v. Base: lo mantenido en memoria sesga la competición entre estímulos (Desimone y Duncan, 1995, ya citada en el paso 2; extenderla a la memoria episódica es una inferencia nuestra).

Entra por `Valoracion`: en `activacion_de`, en `_fuentes` y en `recordadas`. No hace falta tocar las estrategias.

## D4. Duración y olvido

| Estado | Duración | De dónde sale |
|---|---|---|
| Sin repasos | 150 latidos | El horizonte de `_olvidar_hipotesis` y `TAU_OLVIDO` (R10) |
| Con n repasos | 150·(1 + n) latidos | La forma de R10, τ·(1 + práctica), con los repasos como práctica |

No hay parámetros libres nuevos. Extender las constantes de las creencias a los episodios es una decisión de diseño, no un hecho medido.

La caducidad entra en el paso 3. El paso 4 añade los repasos.

## D5. Predicciones

Fijadas antes de tocar el código. Demora larga de 300 latidos; «c» corta, «l» larga, «+» con sucesos.

| K_R | (2,c) | (2,l) | (2,c)+ | (2,l)+ | (4,c)+ | (4,l)+ | Interf. proactiva |
|---|---|---|---|---|---|---|---|
| `main` | 1,03 | 1,04 | −0,01 | 0,00 | −0,00 | 0,02 | +0,01 |
| Paso 3 | 1,24 | 1,03 | 1,48 | 0,01 | 2,22 | 0,01 | +0,06 |
| Paso 4 | 1,39 | 1,19 | 1,27 | 1,21 | 1,97 | 1,62 | +0,22 |

Las del hito del paso 2 con todo encendido están en B.7.

**Lo que cambia de veredicto frente a la primera versión:**

| Predicción | Antes | Ahora |
|---|---|---|
| (c) del hito, en su significado | «Probablemente desaparece» | **Se conserva**, con la competición |
| Una memoria sin recencia, en la prueba del paso 3 | No pasa (demora larga, sin caducidad) | **Pasa:** la caducidad ya da un «cuándo» grueso. Sigue fallando en el paso 4 |
| Paso 4 con 120 vidas | 10/10 (+1,79) | **8/10 (+1,40):** hacen falta 240 vidas |
| Codificando el 70 %, demora larga | 10/10 (sin caducidad ni competición) | **0/10** (+1,26) |

La memoria de trabajo de 12 entradas ya pasaba las cortas y fallaba las largas: no cambia, pero ahora son las cortas las que deciden el paso 3.

Avisos: la simulación supone calma en la mitad de los latidos de la demora, repartida al azar; que IdA sigue comiendo bolas aunque algunas estén vacías; y (2,c) depende mucho de la creencia, la parte que peor valida (B.6).

## D6. Qué puede cambiar

| Dónde | Qué puede cambiar | Cómo se trata |
|---|---|---|
| Paso 2, el hito entero | (b) y (c) se conservan en la simulación (B.7); la carga 6 sube y la 4 baja un poco | **Se vuelve a medir con todo encendido** en la regresión de cada paso, y debe cumplir sus puertas |
| Paso 2, interferencia proactiva | Sube (+0,18 en el paso 3, +0,13 en el 4) | Se declara |
| Fase 1 (instinto, ahorro, olvido, extinción) | Más atracción hacia sitios ya premiados. Con una sola fuente a la vista no hay competición y no debería cambiar nada | Inventario ejecutando las dos versiones (regla a) |
| Crafter | Agua y plantas que siguen en su sitio; las vacas se mueven y su posición queda vacía, así que pierden la marca | Humo 8.4. No verificado |
| Mundos que entregan `nutritivo` hecho | Nada: se guarda y no se lee | Equivalencia |
| Coste por latido | Una pasada sobre los episodios, 256 como máximo | Medir; 0 latidos cortados |

## D7. Orden de trabajo y puertas

Para cada paso, parando en el primer fallo:

1. Solo en el paso 3, y en su propia rama de medición: **el instrumento**, con R0, R1 y R2 (5 réplicas, sintéticos incluidos).
2. **Piloto de `main`**, 30 vidas, plazo 40, 0 cortados. Si `main` no falla con sucesos, no conserva la primera elección sin ellos o anula más del 20 % de una celda, se para.
3. Código y tests; identidad con el interruptor apagado (`EQUIVALENCIA: OK`).
4. Inventario ejecutando (regla a) y regresión rápida.
5. **El hito del paso 2 con todo encendido:** (b), (c) y la pendiente de B.7. Va pronto porque es barato (6 min) y es el requisito nuevo.
6. La prueba del paso, con su ablación y, en el 4, el control al azar.
7. Regresión completa de la fase 1.
8. Humo: Crafter (semillas 31, 32 y 33, 20 000 pasos) y MiniGrid (niveles 1 a 3), según 8.4.
9. Variante reservada, una sola vez.

El paso 4 no empieza hasta que el 3 esté en `main`.

## D8. Ablaciones

- **Paso 3:** `MemoriaEpisodica.ACTIVA`. Apagado, da `main`.
- **Paso 4:** `MemoriaEpisodica.CONSOLIDA`. Apagado, da el paso 3: la ablación y la lesión son el mismo interruptor.

## D9. Sobriedad, generalidad y tiempo

| | Antes | Paso 3 | Paso 4 |
|---|---|---|---|
| Componentes | — | +1 (`MemoriaEpisodica`) | 0 |
| Piezas propias de un mundo | — | 0 | 0 |
| Parámetros libres nuevos | — | 0 (usa 150 y 256) | 0 (usa la calma de E6) |

- **Las tres preguntas de D18 y la auditoría D20** se responden con datos en el informe de cada paso. Por diseño, no hay nombres de mundo ni de clase en la base, y ningún rasgo del arquetipo lo modula.
- **Tiempo de máquina por paso**, con los tiempos del informe del paso 2: prueba, unos 30 min en el paso 3 y 1 h 30 min en el 4 (tres condiciones de 240 vidas); regresión de la fase 1, 1 h; humo de Crafter, unos 25 min por condición con 3 procesos (435 s por semilla en serie: unos 22 min); pytest, 5 min. **Entre 3 y 5 h por paso**, más R2, sin estimar. La regresión y el humo, de noche.

---

# Nota: la memoria de trabajo no olvida del todo (punto 3 del director)

En la opción B, cualquier activación mayor que 0 desempata. Mientras una entrada no se desplace ni se duerma, sigue ordenando sin límite de tiempo: en la simulación, `main` conserva la primera elección tras 600 latidos sin sucesos (K_R 1,04). **No se cambia aquí.**

**Pregunta:** ¿debe una entrada desaparecer con un criterio que ya existe? Candidatos de R10: el horizonte de 150 latidos, o el sorteo con la probabilidad de no recordar (`alimentarse.py`, `_nueva`). Anotado en `docs/PENDIENTES.md`, F2-9. Si se adopta, el control (2, larga, 0) deja de valer, porque `main` fallaría también por duración; habría que medirlo antes.

# Parada en el punto 1 de la implementación (19/12/2026)

El aparato está escrito y pasa R0 y R1. **R2 y el piloto no se han pasado:** una premisa de B.2 es falsa con 4 sucesos vacíos, y cambiar su número es una decisión del director.

| Puerta | Resultado |
|---|---|
| R0 | 160 de 160 vidas idénticas a `main` con la especificación del paso 0b (laboratorio y cámara, IdA y 3 sintéticos, semillas 31 y 32, 10 vidas cada una; `r/r0_identidad.txt`). `EQUIVALENCIA: OK` |
| R1 | Una vida de IdA: todas las W y los sucesos a la vista al abrir, 0 aristas no contiguas, 0 correcciones, 0 latidos cortados, 0 de 175 fijaciones en el paso de un COMER |
| Tasas simuladas de los sintéticos | Las esperadas, 0/100 o 100/100 (`sim/sinteticos_rds.txt`) |

**La premisa falsa.** B.2 decía que en las celdas cortas con sucesos menos del 0,1 % de las recogidas pasa de 150 latidos, la caducidad del episodio. Medido con IdA de `main` (15 vidas, semillas 33, 34 y 35, plazo 40, 0 cortados; `r/edades.txt`), pasa el 26 % con carga 2 y el 31 % con carga 4.

**La causa.** Las vacías bajan la creencia en «bola» por debajo de 0,5 en dos de cada tres sucesos, y entonces IdA tarda 14,5 pasos en comer en vez de 5,4. El simulador suponía que iba directo. No es una omisión (los anulados no pasan del 13 %), es tiempo.

**La consecuencia.** Con las edades medidas, la predicción del paso 3 baja de +1,85 a +1,12 y (b) no pasa en ninguna de 20 réplicas. La prueba fallaría por la duración de los sucesos, no por la capacidad.

| Sucesos vacíos | Edad de las recogidas, p50 (cargas 2 y 4) | Más de 150 latidos | ΔK_R en las cortas, simulado con esas edades | Con el 70 % codificado | Firma de selección del paso 4 |
|---|---|---|---|---|---|
| 4 (aprobado) | 141 y 142 | 26 % y 31 % | +1,12, 0/20 | — | +0,109, 10/10 |
| **2 (propuesto)** | 91 y 99 | 0 % y 0,4 % | **+1,86, 20/20** | +1,57, 20/20 | +0,037, 10/10 |
| 1 | 65 y 74 | 0 % | +1,83, 20/20 | — | +0,006, 0/10 |
| 0 | 53 y 62 | 0 % | +1,83, 20/20 | +1,57, 20/20 | No existe |

Órdenes: `r/vacias.py` y `r/edades.py` (edades), `sim/edad_real.py` (predicción) y `sim_ep.py par` con 240 vidas (selección). La simulación de la selección no incluye la lentitud de las vacías.

**Propuesta: 5 valiosos y 2 vacíos.** Recupera la premisa y la predicción ya fijada, y deja el mismo aparato para el paso 4, con una firma de selección más pequeña. `main` falla por capacidad igual con 4, 2, 1 y 0 (K_R entre −0,16 y −0,00 en las cortas con sucesos). Las 7 posiciones de los sucesos se sortean sin mirar las cebadas.

**Garantías:** ninguna medida usa `MemoriaEpisodica`, que no está escrita, y no se toca ni la caducidad, ni la regla, ni el umbral.

# Decisiones tras la parada del punto 1 (director, 19/12/2026)

**1. El paso 3 lleva 5 sucesos valiosos y 0 vacíos.** Las vacías solo sirven al control de selección del paso 4, y aquí añaden riesgo sin beneficio. No se adoptó la propuesta de 2 vacías. Ajustar el aparato con un piloto de `main`, antes de medir nada del mecanismo, es legítimo.

**2. El almacén guarda cada suceso con su resultado: valioso, nulo o dañino.** La episódica registra lo que pasó; seleccionar es tarea de la consolidación (paso 4). Si solo guardara lo valioso sería una memoria de trabajo sin límite, y en el paso 4 «la consolidación elige lo valioso» se cumpliría por construcción.

- **Para ordenar cuenta el suceso más reciente de cada pieza.** Si no fue valioso, la pieza no se promueve.
- **En la competición entran también los no valiosos.** Un COMER en una caja vacía es un episodio de la clase «caja» y suma en el denominador.
- Sin parámetros nuevos.

**3. El número de vacías del paso 4 queda pendiente de su diseño,** que debe simular la lentitud y la devaluación (F2-11).

**La simulación con la regla decidida** (`sim/v3/`, `sim/lanzar_v3.sh`; agente `p3_todo`). Ninguno de los tres criterios de parada se cumple:

| Criterio de parada | Regla anterior, 0 vacías | **Regla decidida, 0 vacías** |
|---|---|---|
| (b) del paso 3 deja de pasar | 10/10 | **10/10**; con la pérdida de sucesos simulada, 20/20 |
| ΔK_R del paso 3 por debajo de 1,5 | +1,81 | **+1,68**; con la pérdida de sucesos simulada, +1,70 |
| La pendiente de (c) deja de ser negativa en 8 de 10 | −0,028, 100/100 | **−0,030, 100/100** |

Guardar los nulos cuesta 0,13 de ΔK_R: los errores de un ensayo compiten en los siguientes. **Con el 70 % de los sucesos codificado, ΔK_R da +1,46 (9/10) y +1,48 (20/20):** pasa con menos holgura que antes (+1,57).

**Predicciones del paso 3 que se juzgan.** Sustituyen a la fila «Paso 3» de D5 y a la columna «Paso 3» de B.7; fijadas antes de escribir el código:

| K_R | (2,c) | (2,l) | (2,c)+ | (2,l)+ | (4,c)+ | (4,l)+ | Interf. proactiva |
|---|---|---|---|---|---|---|---|
| `main` | 0,98 | 1,04 | −0,00 | −0,00 | −0,02 | −0,02 | +0,01 |
| **Paso 3** | 1,19 | 1,04 | **1,35** | −0,01 | **2,03** | 0,01 | +0,06 |

| Hito del paso 2, todo encendido | Predicho |
|---|---|
| K_R (1,0) · (1,4) · (1,48) | 0,91 · 0,92 · 1,00 |
| K_R (2,4) · (4,4) · (6,4) | 1,54 · 2,66 · 3,94 |
| (b) ΔK_R | +2,71, 10/10 |
| (c) C_carga · C_demora | +0,183 · +0,339, 10/10 los dos |
| Pendiente | −0,030 por unidad de carga (de −0,042 a −0,018 entre réplicas) |
| Interferencia proactiva | +0,177 |

**Nulos con 0 vacías** (ΔK_R en las cortas; 10 réplicas × 120 vidas): `main` −0,03 (0/10); memoria de trabajo sin decaimiento −0,02 (0/10); un solo lugar +0,94 (0/10); paso 3 sin «qué» +0,01 (0/10); memoria de trabajo de 12 entradas +1,65 (10/10); paso 3 sin recencia +1,49 (10/10). Los dos últimos pasan, como antes: **la prueba no demuestra la recencia.**

**Las edades, medidas con la especificación nueva** (IdA sin episódica, 15 vidas, semillas 33–35, plazo 40, 0 cortados; `r/edades.txt`): 0 recogidas por encima de 150 latidos en las celdas cortas. La mediana es 53 (carga 2) y 62 (carga 4), y el máximo, 94. R1, una vida: todo a la vista al abrir, 0 aristas no contiguas, 0 correcciones, 0 de 154 fijaciones en el paso de un COMER.

---

# Antes de aprobar el paso 4

Las bolas vacías y las 240 vidas están aprobadas en principio. Faltan dos cosas (también en `docs/PENDIENTES.md`, F2-11):

1. **Simular las omisiones por la devaluación de «bola».** Las 4 vacías son comer sin efecto (R2): bajan la creencia en la clase e IdA puede dejar de recogerlas. Es el mecanismo que hizo fallar la cámara en el paso 0b. Hay que simularlo con la dinámica de v.
2. **Revisar la fragilidad:** si IdA codifica el 70 % de los episodios, el paso 4 no pasa en ninguna de 10 réplicas, ni con 240 vidas.

# Referencias

| Cita | Para qué | Comprobado |
|---|---|---|
| Clayton y Dickinson (1998), *Nature* 395, 272–274 | Qué, dónde y cuándo | Ficha y parte del resumen |
| Eacott y Norman (2004), *J. Neurosci.* 24(8), 1948–1953 | Qué, dónde y contexto | Ficha y resumen |
| McGaugh (2000), *Science* 287, 248–251 | Consolidación | Ficha y parte del resumen. No he confirmado que afirme que la memoria corta y la larga son independientes, y no se le atribuye |
| Underwood (1957), «Interference and forgetting», *Psychol. Rev.* 64, 49–60 | Interferencia proactiva | Solo por citas de otros: el recuerdo baja con el número de listas aprendidas antes (de ~0,80 a ~0,20 con 20 listas). Warr cuestionó parte de la conclusión por el número de ensayos. No he visto el artículo ni he podido contrastar las páginas |
| Watkins y Watkins (1975) | Sobrecarga de la clave | Solo por citas de otros |
| Raaijmakers y Shiffrin (1981), *Psychol. Rev.* 88, 93–134 | Fuerza entre suma de fuerzas | Ficha y resumen; la regla, por citas de otros |
| Brown, Neath y Chater (2007), *Psychol. Rev.* 114(3), 539–576 | Distintividad temporal (variante descartada) | Ficha y resumen |
| Carr, Jadhav y Frank (2011), *Nat. Neurosci.* 14(2), 147–153 | Reactivación en vigilia | Ficha y resumen |

# Cómo repetirlo

**Las cifras de B.3, B.4, B.5, B.7 y D5 salen de `sim/v2/`** (`lanzar_v2.sh` y `lanzar_v2b.sh`), y las variantes descartadas, de `sim/comp_*.txt`. En `sim/v2/`, `p4_lesion` y `ep` son la primera versión con y sin caducidad. Los demás ficheros de `sim/` son de la primera versión (commit `a8791aeb`); con el código actual pueden variar en el último decimal, porque el sorteo de los sucesos ha cambiado.

Desde la raíz del repositorio. La simulación no usa semillas de IdA ni escribe fuera de su carpeta.

| Fichero | Qué da |
|---|---|
| `a/lanzar_a.sh`, `a/ejecutar_apagado.py` | Las identidades de A.2 |
| `sim/lanzar_sim.sh` | Todos los agentes con demora 400 (`ep_*.txt`) y la validación (`validacion_*.txt`) |
| `sim/lanzar_sens.sh` | Demora 300 y 600, 60 vidas, sucesos fallidos, 3 y 4 sucesos (`sens_*.txt`) |
| `sim/sim_ep.py ep 10 120 p4,p4_lesion L=300` | El paso 4 de la primera versión (`p4_regla_L300.txt`; también con 600) |
| `sim/sim_ep.py ep 10 120 mt_cap_12,mt_tau_largo,ep_sin_cuando,ep_exp L=300` | Los nulos con demora 300 (`nulos_L300.txt`) |
| `sim/fijacion_como_comida.py` | El defecto del aparato |

En `ep_c.txt` y `sens_*.txt`, los agentes `p4` y `p4_lesion` son de una versión anterior de la regla, en la que un solo repaso consolidaba sin límite. Se conservan como registro.
