# Prueba de generalidad del cierre de la fase 2: MiniHack (encargo 63)

Agente: Opus. Fecha: 22/12/2026. Rama `mundo/minihack`. Mundo comprometido el 20/12/2026 y revelado al empezar (hash comprobado con `sha256sum` en WSL; commit `ccdd9413`). Regla de la prueba ([`HOJA_MEDIO_PLAZO.md`](../../../docs/HOJA_MEDIO_PLAZO.md), 5.0, punto 5): solo adaptador y Perfil, Perfil congelado antes de la primera ejecución, una sola medición y nada ajustado después.

## 1. Resultado en una frase

En las dos tareas con medida, IdA no supera al azar: en Room-Monster-15x15 queda entre −12 y +12 puntos del azar según la condición; en KeyRoom-S5, sin manual empata con el azar, y con manual queda por debajo (0/200). En Memento (informativa) no gana ningún episodio, frente a 34 % del azar.

## 2. Resultados frente al azar

Comando (en WSL, `~/ida-venv`, árbol en `8cc3255b`), para cada tarea `T` y condición `C`:

```
python herramientas/evaluar_minihack.py --entorno T --condicion C --episodios 200 --semilla 6100 --plazo-logico 40 --salida ~/minihack_e63/<T>_<C>.json
python herramientas/resumen_minihack.py datos/evaluacion/minihack_generalidad/datos
```

200 episodios por tarea y condición, semilla base 6100 (bloque 6100–6109 reservado y escaneado antes de medir, commit `8cc3255b`). Cada episodio es una vida nueva; las tres condiciones ven el mismo nivel en cada episodio. El azar elige uniforme entre las acciones de la tarea de MiniHack, diagonales incluidas. IC 95 % de Wilson; la diferencia frente al azar lleva el IC 95 % híbrido de Newcombe. Latidos cortados por la guillotina en todo el lote: **0** (plazo lógico 40). Entre 2,0 y 2,9 ms por latido. Medido entre las 15:52 y las 16:31 del 22/12/2026, en 2 procesos.

### Room-Monster-15x15 (con medida)

| Condición | Éxito | IC 95 % | Diferencia frente al azar (puntos) | IC 95 % | Causas del fin | Pasos medios |
|---|---|---|---|---|---|---|
| IdA con manual | 27/200 (13,5 %) | [9,4; 18,9] | −5,0 | [−12,3; +2,2] | atasco 109, muerte 64, meta 27 | 18,7 |
| IdA sin manual | 45/200 (22,5 %) | [17,3; 28,8] | +4,0 | [−3,9; +11,9] | muerte 112, meta 45, atasco 42, tiempo 1 | 27,4 |
| Azar | 37/200 (18,5 %) | [13,7; 24,5] | — | — | muerte 124, tiempo 39, meta 37 | 91,4 |

### KeyRoom-S5 (con medida)

| Condición | Éxito | IC 95 % | Diferencia frente al azar (puntos) | IC 95 % | Causas del fin | Pasos medios |
|---|---|---|---|---|---|---|
| IdA con manual | 0/200 (0,0 %) | [0,0; 1,9] | −5,5 | [−9,6; −2,4] | tiempo 200 | 200,0 |
| IdA sin manual | 12/200 (6,0 %) | [3,5; 10,2] | +0,5 | [−4,3; +5,3] | tiempo 188, meta 12 | 191,9 |
| Azar | 11/200 (5,5 %) | [3,1; 9,6] | — | — | tiempo 189, meta 11 | 196,7 |

### Memento-Short-F2 (informativa)

| Condición | Éxito | IC 95 % | Diferencia frente al azar (puntos) | IC 95 % | Causas del fin | Pasos medios |
|---|---|---|---|---|---|---|
| IdA con manual | 0/200 (0,0 %) | [0,0; 1,9] | −34,0 | [−40,8; −27,5] | trampa 200 | 401,8 |
| IdA sin manual | 0/200 (0,0 %) | [0,0; 1,9] | −34,0 | [−40,8; −27,5] | trampa 200 | 401,8 |
| Azar | 68/200 (34,0 %) | [27,8; 40,8] | — | — | trampa 132, meta 68 | 321,6 |

En Memento, las vidas con y sin manual son idénticas episodio a episodio (pasos y causa).

**Causas del fin.** «Meta»: la escalera de bajada, o en Memento matar al *grid bug*. «Muerte»: un monstruo mata al cuerpo. «Trampa»: la de Memento. «Tiempo»: se agota `max_episode_steps` (300 en Room, 200 en KeyRoom). «Atasco»: se agotan los latidos (20 por paso permitido) sin que termine el episodio; IdA deja de actuar y en NetHack el tiempo no corre sin acción (ver 5.1).

## 3. El coste

| Medida | Valor |
|---|---|
| Tiempo del agente desde la parte 0 | 15:27 → 16:33, **1 h 06 min** hasta la medición y su diagnóstico (reloj de Windows). Incluye instalar, leer los documentos, escribir el adaptador, los tests y la herramienta, y medir. La redacción del informe y el push añaden unos minutos |
| Líneas del adaptador | `ida/mundos/minihack/`: **591 líneas de Python** (429 de código, sin comentarios ni docstrings): `adaptador.py` 479 (365), `cuerpo.py` 59 (33), `perfil.py` 47 (28), `__init__.py` 6 (3); y el manual, 61 líneas de JSON. Aparte: herramienta de medición, 184 líneas; tests, 144 |
| Componentes de nicho | **0** (trinquete de piezas propias de MiniHack en 0, `tests/test_trinquete_mundos.py`) |
| Lo que hubo que resolver en el cuerpo o el motor del mundo | (1) **USAR sobre una cosa con locomoción directa:** el motor de la cuadrícula solo traduce USAR como receta y `actua_sobre_cosa(USAR)` es False. Se escribió `MotorMiniHack` (30 líneas, `cuerpo.py`; no es un Componente), montado solo en KeyRoom: USAR sobre una cosa vecina = [mirar hacia ella] + [apply]. El propio MiniHack elige la llave, la dirección y confirma. (2) **`do`, el acto sobre lo de delante:** NetHack no tiene orientación ni acción «interactuar». En el adaptador, `do` coge lo que hay bajo los pies; si no, se mueve hacia delante, que en NetHack ataca, entra o empuja la puerta, y coge lo que haya si entró en una casilla con un objeto. (3) **La orientación** es la del último movimiento, como en Crafter. (4) **Fin por tiempo:** NLE termina con ABORTED (no truncado) y pone blstats a cero; el adaptador lo traduce a «tiempo» y conserva las últimas constantes. (5) **La llave sin identificar** se llama «key» en el inventario |
| Fuera del adaptador | Ningún cambio en la base (`git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3 ida/cuerpos`: vacío). Registro del mundo, extra `minihack` en `pyproject.toml` y tests |

## 4. Los rasgos que entrega el adaptador

- **Entidades:** clase según el tipo de glifo de NLE. Monstruo (especie en `datos["especie"]`), mascota, llave, otros objetos por su clase de NetHack (arma, armadura, comestible, cadáver...), puerta (cerrada; la cerrada con llave se ve igual), puerta abierta, escalera de bajada y de subida, trampa y elementos del terreno. Posición alocéntrica (columna, fila). **Dos rasgos en bruto:** `proximidad` y `agente` (1 en las criaturas). Sin valoraciones (`rasgos_declarados` vacío).
- **Lugares:** las cuatro vecinas transitables, con `lugar` y `proximidad`.
- **Propiocepción:** posición, orientación, lo de delante, las casillas a la vista con su clase (suelo y paredes incluidos), si el último movimiento avanzó e inventario `{"llave": n}`.
- **Constantes vitales desde blstats:** vitalidad (HP/HPmax) y comida y alimentación (estado de hambre en la escala de 9 de Crafter). En estas tareas el hambre no se mueve: las vidas duran como mucho 300 pasos.
- **Lo que no se entrega:** las diagonales (el cuerpo es de cuatro vecinos), el mensaje de NetHack (va en `mensaje`, que el organismo no lee), los colores, la vista de la casilla propia (la «@» tapa lo que hay debajo) y ningún rasgo continuo más.

## 5. Lo que revela la prueba (diagnóstico)

El diagnóstico sale de los datos de la medición y de vidas con la semilla de desarrollo 31: `diagnostico_semilla31.py`, 4 vidas de Room y 3 de KeyRoom por condición; `diagnostico_keyroom_semilla31.py`, una vida rastreada. Lo de la semilla 31 son pocas vidas: indica mecanismos, no tasas.

### 5.1 Room-Monster: IdA se queda quieta y no lucha

- **Atasco: 109 de 200 vidas con manual y 42 sin manual**, con mediana en el paso 12 y 16. En las vidas de la semilla 31, el Tribunal se queda «sin candidatos» (5965 de 6000 latidos en la vida 1). El cuerpo está junto a la pared, con criaturas en las casillas libres vecinas: no hay lugar al que moverse, y nadie propone atacar.
- **IdA no atacó a ningún monstruo en ninguna de las 400 vidas** (hito `ataques`, contado en las primitivas del cuerpo). Sin manual, el monstruo no es peligroso para IdA hasta que la daña; con manual, tampoco, porque la documentación no dice que dañe (D19). Y Afrontar no tiene por qué luchar con algo de lo que no se sabe nada.
- **Muere menos que el azar** (64 y 112 frente a 124), pero gana poco: o llega pronto a la escalera (mediana de 11 y 8 pasos en los éxitos) o se atasca o muere.
- **El atasco es en parte del adaptador.** Una decisión del adaptador: estas tareas no tienen la acción de esperar, así que un latido sin acción no gasta tiempo, y en NetHack los monstruos solo se mueven si el jugador actúa. En MiniGrid, esperar gasta un paso y el mundo cambia mientras el individuo duda; aquí el bloqueo es permanente. Con «esperar = un paso» el atasco se convertiría en otra cosa (probablemente en «tiempo» o en «muerte»), pero no se puede saber sin medir, y la prueba no se repite.
- **Con manual se atasca más que sin manual** (109 frente a 42). Con la meta declarada, PerseguirMetas va hacia la escalera; cuando una criatura tapa el camino, nada propone otra cosa. Sin manual, la exploración sigue proponiendo lugares.

### 5.2 KeyRoom: la llave, bajo los pies, y la meta, sin encadenar

- **La llave:** con manual se coge en 32 de 200 vidas, sin manual en 91; con `apply` intentado en 87 y 86 vidas. Los éxitos, 0 y 12.
- **Lo que se ve en la vida rastreada:**
  1. Explorando, IdA pisa la llave con MOVER (la tarea no coge sola los objetos). NetHack la tapa con la «@» y queda a distancia 0. El cuerpo de cuatro vecinos solo actúa sobre una vecina, así que COGER no tiene primitivas mientras está encima; al salir, la llave reaparece.
  2. El balbuceo motor (M6b) prueba COGER y USAR sobre lo de delante, aunque sea pared, suelo o la escalera de subida («probar a coger pared», «probar a usar escalera_arriba»). La casilla de delante se entrega con su clase aunque no sea una cosa, y gasta pasos en ello (200 por vida).
- **Por qué el manual empeora:**
  1. La meta (llegar a la escalera) no se encadena con la llave ni con la puerta. El manual no tiene una cita que diga que la puerta da a la escalera. La escalera está detrás de la puerta y no se ve, así que PerseguirMetas no tiene plan y se explora.
  2. Además, el manual declara COGER llave como conocido, así que el balbuceo de curiosidad (lo que no se sabe usar) deja de probar con la llave. Sin manual, la llave es algo que no se sabe usar, y se prueba.
- **Sin manual, IdA hace lo mismo que el azar** (6,0 % frente a 5,5 %). Para el azar no se midió si coge la llave: actúa con las acciones de MiniHack (`paso_nativo`), que no anotan los hitos de coger, aplicar ni atacar. Esos hitos solo valen para IdA.

### 5.3 Memento (informativa): explora hasta la trampa

Todas las vidas de IdA terminan en la trampa, tras unos 400 pasos de exploración: en la vida rastreada de la semilla 31, 772 de 777 acciones fueron «explorar · MOVER». IdA no ataca al *grid bug* (no hay razón para ello: no es comida ni peligro conocido) y la exploración acaba pisando la trampa invisible. El azar gana el 34 % porque se mueve contra el *grid bug* sin proponérselo. La señal del principio (el monstruo dormido) no tiene significado para IdA, con o sin manual: la documentación no da ninguna regla citable que la relacione con el camino. No se mide memoria.

### 5.4 Lo que esto dice de IdA (n = 1, tendencia)

1. **Lo general se transfiere a medias.** La exploración, la navegación por el mapa y el balbuceo motor funcionan sin tocar nada (IdA recorre las salas, coge la llave en 91 vidas sin manual y prueba `apply`). Pero el repertorio depende de que el mundo **enseñe** qué daña y qué sacia. En un mundo donde nada sacia (las vidas son cortas y el hambre no se mueve) y lo que daña no se ha probado aún, IdA no tiene motivo para luchar ni para buscar la meta sin manual.
2. **No hay acción por defecto ante el bloqueo.** Cuando no hay lugares ni candidatos, el Tribunal no propone nada: ni empujar, ni atacar lo que tapa el paso, ni esperar. En los mundos conocidos, el tiempo corre solo y lo resuelve; en un mundo por turnos sin «esperar», no.
3. **El manual solo ayuda si encadena.** Un manual estricto con citas literales da metas sueltas. Sin la relación entre la meta y sus requisitos, el planificador no las encadena, y el manual puede quitar la curiosidad sobre lo que ya declara.
4. **El adaptador es barato, pero sus decisiones pesan.** Unas 600 líneas y 1 hora. Pero tres decisiones del adaptador afectan al resultado: (a) «esperar» no gasta tiempo; (b) lo de debajo de los pies no se ve; (c) la casilla de delante se entrega aunque sea pared o suelo. Las tres se tomaron antes de la primera ejecución y no se cambian. En la siguiente prueba convendría fijarlas con una regla general («un latido sin acción gasta un paso si el mundo lo permite», «lo que hay bajo el cuerpo se percibe») antes de ver el mundo.

## 6. Referencia publicada

No hay una referencia comparable por pasos de experiencia.

- **La documentación** de Room, KeyRoom y Memento no da resultados.
- **El artículo de MiniHack** (Samvelyan y colaboradores, 2021, *MiniHack the Planet*, NeurIPS Datasets and Benchmarks, arXiv:2109.13202) entrena IMPALA y otros agentes por tarea. Da sus resultados en figuras (Figura 7 y apéndice E) que no se pudieron leer como cifras. En el texto legible solo dice que KeyRoom-Random-S5 «is solved by all baselines» y que la versión S15 no la resuelve ninguno, y no da el número de pasos de esas curvas.
- **Sin verificar:** según un resumen automático del apéndice D.2 (no es una cita literal), Room-5x5 se entrena con 2 millones de pasos.

Cada vida de IdA dura como mucho 300 pasos y no lleva nada de un episodio a otro: la comparación por pasos no es posible con lo publicado legible.

## 7. Comprobaciones y límites

- **Tests (en WSL, no la suite completa: Neon tenía vidas en marcha en el mismo PC):** `tests/test_minihack.py` (9), `tests/test_pureza.py`, `tests/test_trinquete_mundos.py` y `tests/test_contratos_mundo.py`, todos en verde. Entre ellos, «misma semilla, misma vida» de IdA y el trinquete en 0. La pureza se hace más estricta: `minihack` y `nle` pasan a imports prohibidos en la base, y `minihack` y `nethack` a palabras de mundo.
- **Equivalencia en WSL:** `EQUIVALENCIA: OK` (todos los mundos IDÉNTICO u OK).
- **Lint:** `ruff check ida tests herramientas/evaluar_minihack.py`, sin errores. `mypy ida` da 1 error en `ida/mundos/minigrid/laboratorio/entornos.py:440`, que sale igual en `main` (`daa8f4b5`) dentro de WSL: no viene de este cambio. Probablemente lo causa el gymnasium del entorno (punto siguiente); no está verificado.
- **Instalación:** `uv pip install minihack "nle>=1.0" "setuptools<81" scipy` en `~/ida-venv` instaló minihack 1.0.2, nle 1.3.0, scipy 1.18.1 y setuptools 80.10.2, y **bajó gymnasium de 1.4.0 a 1.2.0** (dependencia de minihack). Por eso el extra `minihack` no entra en `todos` de `pyproject.toml`. La equivalencia sigue en OK con gymnasium 1.2.0.
- **Metadatos de los JSON:** registran `commit: None` y `arbol_limpio: None`, porque el git de Linux no resuelve el worktree creado desde Windows. El árbol estuvo limpio en `8cc3255b` durante todo el lote: no se tocó entre el lanzamiento (15:52) y el final (16:31).
- **Un hito de diagnóstico no es fiable:** `puerta_abierta` también cuenta cuando, tras `apply`, delante hay suelo. Solo sirve para medir (el organismo no lo lee) y no se usa en este informe.
- **Antes de la primera ejecución de IdA**, el adaptador se probó con guiones y con el azar (sin IdA). Así salieron dos fallos, corregidos antes de congelar: el fin por tiempo, que se leía como «abortado» con vitalidad −100, y la llave sin identificar («key»). Después de la primera ejecución de IdA (el test de determinismo) no se cambió nada del adaptador, del Perfil ni del manual.
- **Una estimación de tiempo** con la semilla de desarrollo 31 (2 episodios por tarea, con manual) se hizo antes de reservar el bloque; no cambió nada.
- **Sobriedad (D18):** antes, el mundo no existía; después, 0 Componentes, 0 estrategias y 0 parámetros generales nuevos, y 1 motor de nicho (`MotorMiniHack`, no es un Componente).

## 8. Auditoría de generalidad (D20)

- **Base sin cambios** (diff vacío). Nada de MiniHack en `ida/nucleo`, `ida/core`, `ida/sistemas`, `ida/s1`–`ida/s3` ni `ida/cuerpos`; el test de pureza lo vigila con las palabras nuevas.
- **El mundo no valora:** sin rasgos declarados, y el peligro, lo nutritivo y la novedad los calcula el organismo.
- **El único conocimiento de partida** es el manual estricto: 4 hechos citados (meta, requisitos de la llave y la puerta, la trampa de Memento). Hay medida con y sin manual en las tres tareas, y es la curva de ablación mínima que pide D19.
- **El motor de nicho traduce y no decide:** USAR → `apply` solo cuando la intención ya es USAR sobre una vecina.
