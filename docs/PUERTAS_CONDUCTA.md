# Puertas de los pasos de conducta

> Pausa de consolidación (4/12/2026), antes de M6. Redacción del arquitecto principal, con la revisión doble del segundo arquitecto. **Aprobado por el autor (4/12/2026).** Vive en `docs/PUERTAS_CONDUCTA.md`; `PROTOCOLO_MINIGRID.md`, `AGENTS.md`, `DISENO_COMPONENTES.md` (D17) y `HOJA_DE_RUTA.md` enlazan aquí. Manda sobre ellos **solo en los pasos de conducta**; los pasos de limpieza siguen con las reglas de siempre.

## 1. Por qué

En los pasos 4, 4b y 4c, mejoras claras quedaron atascadas por puertas sin potencia para un cambio de conducta: con 400 pares y un 25–30 % de discordantes, el IC de MiniGrid mide ±5 pp con Δ = 0; en Crafter, con unos 670 pares y una desviación típica por episodio de unos 16,5 pp, D17 de limpieza mide ±1,3 pp con Δ = 0. Las puertas estaban pensadas para cambios casi equivalentes (limpieza), en los que los episodios apenas cambian. Un paso de conducta cambia muchos episodios en las dos direcciones, y eso exige más muestra o un margen coherente con ella. Este documento fija ambos **antes** de medir M6.

## 2. Qué es un paso de conducta

El que cambia, a propósito, lo que el organismo hace (hoy: 3, 4, 4b, 4c, M6). Lo declara el encargo antes de medir. Un paso de limpieza (equivalencia OK esperada) sigue con D17 de limpieza tal cual.

## 3. MiniGrid: dos fases fijadas de antemano

La puerta exige que **todas** las tareas pasen. Con unas cinco tareas variables y un 80 % de potencia en cada una, una rama idéntica a `main` pasaría solo un 0,8⁵ ≈ 33 % de las veces. Por eso la potencia se fija por tarea en un 96 % (≈ 0,96⁵ ≈ 82 % conjunta), y solo se paga donde hace falta:

1. **Fase 1:** todas las tareas de desarrollo de los niveles 1 y 2, 200 episodios por semilla de validación (400 pares), en las dos versiones.
2. **Fase 2, automática, solo para las tareas NO CONCLUYENTE de la fase 1:** se amplían, en las dos versiones y con las mismas semillas, hasta los pares que dan un 96 % de potencia para el margen de 5 pp con la proporción de discordantes `d` observada en la fase 1 (mínimo 0,05): `n = (1,96 + 1,75)² · d / 0,05²`, redondeado hacia arriba a un múltiplo de 100 por semilla, con un máximo de 1000 por semilla (2000 pares). Con `d` = 0,30, unos 1650 pares.
3. Los veredictos se dan con los pares finales. `resumen_minigrid.py` calcula el `n` de la fase 2 (orden nueva `muestra`) y lo escribe antes de medirla.

**Veredictos**, sin cambios: MEJORA (McNemar), NO INFERIOR (límite inferior ≥ −5 pp, Newcombe 1998b), INFERIOR, NO CONCLUYENTE; la regla de **coste tolerado** sigue vigente. En los pasos de conducta, estas dos fases sustituyen a la ampliación única.

## 4. Crafter: un filtro por paso y un control por fase

| | D17 de limpieza (sin cambios) | D17 de conducta, por paso (nuevo) | Control de fase (nuevo) |
|---|---|---|---|
| Para qué | Refactorizaciones | Cada paso de conducta, como filtro | Lo acumulado en la fase, para que pérdidas pequeñas no se sumen sin verse |
| Compara | Rama frente a `main` | Rama frente a `main` | `main` al cerrar la fase frente a `main` al empezarla |
| Margen | −1,0 pp | **−1,5 pp** | **−1,0 pp** |
| Media mínima | Δ ≥ −0,3 pp | Δ ≥ −0,3 pp | Δ ≥ −0,3 pp |
| Semillas | 31 y 32, secuencial | **31, 32 y 33**, 100 000 pasos, sin parada temprana | El bloque de la fase (apartado 5), **7 semillas**, sin parada temprana |
| Pares | ~670 | ~1000 | ~2350 |
| IC | Secuencial (O'Brien-Fleming) | Pareado 95 %, bootstrap estratificado por semilla | Igual |
| Potencia con Δ real 0 | ~30 % | ~80 % | ~80 % |
| Coste | ~1 h | ~2,5 h (las dos versiones) | Una noche de máquina |

Desviación típica de la diferencia por episodio: ≈ 16,5 pp (ampliación del paso 4c). **Referencia:** `main` medido con las mismas semillas.

**Logros:** informan, no deciden. Se informan los 22 con su IC pareado y su p corregida por Holm; **un logro solo se cita como cambio (en un informe, el registro o la hoja de ruta) si su p de Holm es < 0,05**. Un logro que baja con p de Holm < 0,05 obliga a escribir su diagnóstico en el informe, sin bloquear.

**Constantes O22:** se informan, no deciden.

**Referencia del control de la fase actual:** `main` en **`ef9a235`**, el último commit antes del primer paso de conducta de la fase (paso 3), medido en las mismas 7 semillas (61–67). El control mide así todo lo que la fase cambió en Crafter: pasos 3, 4c y M6. Coste: 7 semillas en las dos versiones, unas 6 horas. Cada fase siguiente fija su commit de referencia al empezar, en `HOJA_DE_RUTA.md`.

**Si el control de fase falla,** la fase no se cierra: se diagnostica con las semillas de desarrollo qué paso aportó la pérdida, antes de la evaluación reservada.

## 5. Semillas, reservadas por bloques

Cada bloque decide una sola vez. Una semilla de validación que ya decidió no vuelve a decidir. **Crafter 2000–2009 (gastadas en el cierre de la fase B) y MiniGrid 3000–3009 (gastadas en G5, bloques A y B) quedan bloqueadas; MiniGrid 3100–3109 quedan reservadas para la evaluación reservada del linaje, fuera de todos los bloques.**

**Al día (10/12/2026):** esta tabla es el registro histórico; las semillas vigentes de cada fase están en `HOJA_DE_RUTA.md`, que manda. Desde que se escribió la tabla se han gastado: MiniGrid 81–84 (cierre de la fase B, 5/12/2026) y Crafter 61–67 (control de la fase B). Los bloques de Crafter por paso (7.1) están asignados hasta el 121 (119–121, en el paso 1 de la fase 1). Con el modo rápido (8.4), las parejas y los bloques por paso solo se usan si el director los pide.

| Mundo | Uso | Semillas | Estado |
|---|---|---|---|
| MiniGrid | Desarrollo | 31, 32 | En uso |
| MiniGrid | Validación, gastadas | 41–42 (pasos 2, 3, 4 y 4b), 51–52 (paso 4c) | No vuelven a decidir |
| MiniGrid | Validación por paso de conducta | **43–44** (M6), **45–46**, **47–48**, **53–54**, **55–56**, **57–58**, **59–60** | Una pareja por paso, en este orden |
| MiniGrid | Validación de fin de fase | **81–84** | Fin de la fase actual; la fase siguiente, 85–88; también para la transferencia a las tareas de G4 en el cierre de la fase (tareas distintas; solo informa) |
| MiniGrid | Reservadas, gastadas | 3000–3009 | G5, bloques A y B |
| MiniGrid | Evaluación reservada del linaje | 3100–3109 y la tarea LavaCrossingS9N2 | tras los pasos T y M |
| Crafter | Desarrollo y D17 de limpieza | 31, 32 | En uso |
| Crafter | D17 de conducta, por paso | 31, 32, 33 | Filtro de regresión: se repiten en cada paso (no seleccionan nada) |
| Crafter | Validación, gastadas | 41, 42 (paso 1 y ampliación del 4c) | No vuelven a decidir |
| Crafter | Control de fin de fase | **61–67** | Fin de la fase actual (tras M6); la fase siguiente, 71–77 |
| Crafter | Reservadas | 2000–2009 | Evaluación publicable (paso 7) |
| Crafter | Gastadas | 1000–1009 | M7 |

## 6. Puerta de M6 (conjunta con la exploración del 4c)

M6 se construye sobre la rama `conducta/explorar-c`. Su puerta compara **exploración + M6** frente a `main`:

1. **Atribución en desarrollo** (31 y 32; Crafter 31): `main`, 4c y 4c + M6, con las tasas por tarea y los logros de Crafter. Solo informa.
2. **MiniGrid en validación** (43 y 44, dos fases del apartado 3), con y sin manual: ninguna tarea INFERIOR; NO CONCLUYENTE según el coste tolerado; y el criterio propio de M6: éxito sin manual **por encima del azar** en al menos una tarea del nivel 2 (`--m6`).
3. **Crafter, D17 de conducta por paso** (apartado 4).
4. **Mundos vivos:** el barrido de hambre de siempre (archivos y mínimo, semillas 1–50; 4 o más muertes por hambre que `main`, no se fusiona).
5. Sin segundo intento con las mismas semillas. Si falla, el resultado es negativo y se decide con el autor.

Después de M6 viene el cierre de la fase: control de fase en Crafter (61–67), validación de fin de fase en MiniGrid (81–84) y, si pasan, la evaluación reservada de Crafter.

## 7. Reglas que siguen igual, y revisión tras la fase B

Las semillas de validación no se miran episodio a episodio; las reglas se escriben y se suben antes de medir; una regla no se cambia después de ver los datos a los que afecta.

**Excepciones del autor (5/12/2026):** como mucho una por fase, escrita en el registro con magnitud, IC, McNemar, historial por semillas y razón, y declarando que no redefine la regla. Una segunda excepción en la misma fase detiene los pasos de conducta y obliga a revisar las puertas antes de seguir.

### Revisión tras el cierre de la fase B (6/12/2026)

**Motivo.** El control de la fase B en Crafter no se cumplió: Δ −0,79 pp, IC 95 % [−1,45; −0,15], en las semillas 61–67 frente a `ef9a235`. La atribución sitúa el coste en el tramo de la exploración del 4c (−0,77 pp [−1,43; −0,11]), con la misma firma de logros que ya había hecho fallar la puerta del propio 4c (plántulas y plantas). Ese tramo entró en `main` dentro de M6c, cuya puerta en Crafter salió +0,23 pp. Las puertas de los pasos sumaban +1,0 pp; el control, en semillas nuevas, dio −0,8 pp. El diagnóstico en desarrollo (`docs/historico/PASO_R4C.md`) no encontró un mecanismo claro: con tres semillas, la dispersión es mayor que el efecto. El autor acepta el coste como segunda excepción de la fase B, con esta revisión.

**7.1 Semillas nuevas en cada puerta de Crafter.** Las semillas 31–33 quedan solo para iterar en desarrollo. Cada puerta de conducta de Crafter se mide en un bloque de tres semillas que nadie haya usado antes, asignado en orden: 101–103 para el primer paso que llegue a la puerta, 104–106 para el segundo, y así sucesivamente. El bloque se anota en la HOJA antes de medir. La ampliación con semillas, cuando proceda, usa el bloque siguiente sin usar.

**7.2 Resultado por semilla.** Toda puerta o control de Crafter informa, junto al IC del bootstrap, la media de las diferencias por semilla con su IC t. Solo informa: el veredicto sigue siendo el de cada regla.

**7.3 Lo que falló su puerta no entra de paquete.** Si una parte de un paso ya falló su propia puerta de Crafter y luego viaja dentro de otro paso, esa parte se mide sola (con y sin ella, en un bloque nuevo de 7.1) antes de la fusión. Si no la cumple, no se fusiona sin una excepción explícita del autor para esa parte.

**7.4 Excepciones.** La fase B usó dos: M6c (KeyCorridorS3R2) y el cierre (Crafter, −0,79 pp). Desde la fase siguiente vuelve el máximo de una por fase.

**7.5 Cancelar mediciones.** Para cancelar una medición en paralelo, primero se detiene el lanzador (`xargs` o equivalente) y después los procesos hijos; antes de seguir, se comprueba que no queda ninguno en marcha. Los ficheros de una medición cancelada no se abren ni se suben, y sus semillas no cuentan como usadas.

**7.6 Semillas reservadas.** El control de la próxima fase en Crafter usará 91–97. Las 71–77 siguen sin usarse para decidir (la medición cancelada de `ef9a235`, con la 71 y la 72 terminadas, no se abrió). La evaluación reservada de Crafter de este cierre gasta 2000–2009; la evaluación final de G5 en Crafter queda reservada en 4000–4009.

## 8. El modelo ligero de puertas (acordado el 7/12/2026; escrito el 8/12/2026)

> Redacción del arquitecto director, con la revisión doble del segundo arquitecto. **Aprobado por el autor (8/12/2026).** Manda sobre los apartados 3, 4 y 6 en los pasos de conducta que empiecen desde esta fecha. Siguen vigentes el apartado 5 (semillas), las reglas del 7 y la revisión 7.1–7.6.

**Motivo.** Las puertas completas por paso (apartados 3 y 4) son caras y ralentizan descubrir capacidades. El objetivo es el mecanismo, no la cifra ([`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md)): basta con que cada paso demuestre su mecanismo con una prueba dirigida y que nada se rompa, y con que la fase, al cerrarse, lo compruebe todo junto con semillas nuevas.

### 8.1 Por paso

1. **Desarrollo libre**, con las semillas de desarrollo, como mucho **dos iteraciones** de diseño. Si tras la segunda no funciona, el paso se para y se diagnostica con el autor.
2. **Prueba dirigida:** la prueba animal del mecanismo (apartado 9) o, si no la hay, una pareja de semillas de validación (apartado 5, en orden) **solo en la tarea objetivo**.
3. **Las firmas deciden qué más se mide.** El encargo dice antes de medir qué partes de IdA toca el paso. Si la equivalencia en Crafter sale idéntica, no hace falta D17 de conducta; si no sale idéntica, se mide la D17 de conducta con un bloque nuevo (7.1). Lo mismo para las tareas de MiniGrid que el paso no debería tocar: si su equivalencia es idéntica, no se miden.
4. **Un commit fusionable por paso**, con su informe.
5. **Lo que falló no viaja dentro de otro paso** (7.3).

### 8.2 Mover un mecanismo del Core a un Componente

Cuando un paso tenga que cambiar un mecanismo que vive en el Core (curiosidad, dopamina tónica, atribución del daño, episodios, sueño), primero lo mueve a un Componente **sin cambiar la conducta**, en un commit propio cuya puerta es la equivalencia: **idéntico** en Crafter y en MiniGrid. Para que lo sea, el Componente nuevo corre en la misma fase del latido que el mecanismo que sustituye (como gancho de `aprender` o del cierre, patrón D6) y está exento de la guillotina, como los preatentivos. Después, en otro commit, el cambio de conducta, con su puerta de 8.1.

Lo mismo para **declarar las entradas** de un Componente: activa el filtro `activo()`, así que se hace con la equivalencia como puerta; si algo cambia, es un paso de conducta.

### 8.3 Por fase

Al cerrar cada fase de la hoja a medio plazo:
1. **Validación completa de MiniGrid** con las semillas de fin de fase (apartado 5), en las dos fases del apartado 3.
2. **Control de fase en Crafter** (apartado 4) con el bloque reservado para esa fase (7.6), frente al commit de referencia fijado al empezarla.
3. **Sensibilidad al arquetipo**, con la medida que ya existe. Solo informa.
4. Las pruebas animales de la fase, repetidas con el código final (su variante reservada no se repite: ya decidió).
5. Si algo falla, la fase no se cierra: se diagnostica qué paso aportó la pérdida (apartado 4).

### 8.4 El modo rápido (aprobado por el autor, 9/12/2026)

> Manda sobre los puntos 2 y 3 de 8.1. Siguen vigentes 8.1.1 (como mucho dos iteraciones de diseño, salvo que el encargo diga otra cosa), 8.1.4, 8.1.5, 8.2 y 8.3.

**Motivo.** En la fase B, las puertas de cada paso sumaron +1,0 pp en Crafter y el control de la fase dio −0,8 pp (apartado 7): el coste por paso no protegía. El objetivo es el mecanismo, y las pruebas animales lo miden en minutos.

**Por paso:**
1. Los tests.
2. La prueba animal del mecanismo, en dos mundos cuando exista el segundo (la cámara operante), con su ablación. La variante reservada se mide una sola vez, cuando la firma y la ablación ya salen en desarrollo.
3. Las firmas de equivalencia, solo como información: dicen qué cambia, no deciden.
4. Un control de humo, frente a main:
   - Crafter: evaluar_crafter.py, semilla 31, 20 000 pasos, plazo lógico 40. El paso se para si la Score de la rama baja del 80 % de la de main, o si desaparece un logro que main consigue en 3 episodios o más.
   - MiniGrid: evaluar_minigrid.py, niveles 1 a 3, semilla 31, 50 episodios, con y sin manual, plazo lógico 40. El paso se para si alguna tarea baja más de 20 puntos de éxito.
No hay D17 ni pareja de validación de MiniGrid por paso, salvo que el director la pida.

> **Modificación (17/12/2026, aprobada por el autor):** el control de humo de Crafter pasa a ser `evaluar_crafter.py` sin herencia, semillas 31, 32 y 33, 20 000 pasos cada una, plazo lógico 40. El paso se para si, en alguna semilla, la Score de la rama baja del 80 % de la de `main`, o si desaparece un logro que `main` consigue en esa semilla en 3 episodios o más. Rige desde el paso siguiente al 0d; el 0d se midió con la norma anterior (semilla 31). Ver también las reglas de medición de [`HOJA_DE_RUTA.md`](HOJA_DE_RUTA.md) (17/12/2026).

**Por fase:** 8.3 sin cambios. Si el cierre falla, se busca el paso responsable con git bisect (cada paso es un commit separado) y se rehace.

**Las referencias (autorizado por el autor, 11/12/2026).** Después de cada fusión que cambie la conducta, el primer commit del paso siguiente regenera `datos/equivalencia/` y `datos/invariancia/referencia.json` desde un worktree limpio de `origin/main`, en serie y sin carga, con el hash de main en el mensaje, y comprueba que main da OK contra las dos. Nunca desde una rama.

**Higiene de cada paso (lecciones del bloque 1 y del paso 1c):** pytest completo, ruff y mypy justo antes del último push; ningún código después de los datos sin volver a medir lo afectado; un test que use una dependencia opcional (scipy, minigrid) lleva `pytest.importorskip`; no se ajusta nada contra la semilla del control de humo (si algo queda cerca del límite, se confirma con la semilla 32 sin cambiar nada).

**Encargos y revisión:**
- Un encargo por bloque de pasos. Dentro del bloque, el agente decide los detalles con las reglas fijadas en el encargo, y solo para ante una decisión irreversible, una regla rota o un control de humo que falla.
- Una sola revisión, sobre el resultado del bloque. Revisión doble solo en los cierres de fase y ante decisiones irreversibles.
- El autor aprueba las fusiones.

## 9. Las pruebas animales (8/12/2026)

> Redacción del arquitecto director, con la revisión doble del segundo arquitecto. **Aprobado por el autor (8/12/2026).**

Una prueba animal es un mundo diminuto, construido sobre MiniGrid, que mira una sola conducta con un referente en la psicología animal (extinción, instinto, superstición, olvido, aprendizaje latente, medios y fines…). La lista y la regla a la que sirve cada una están en [`HOJA_MEDIO_PLAZO.md`](HOJA_MEDIO_PLAZO.md), secciones 3 y 4.

**Criterio para darla por pasada** (las tres cosas):
1. **La firma conductual:** la conducta aparece, medida con la estadística que la prueba fija antes de medir.
2. **La ablación:** la firma desaparece al quitar el mecanismo. Si no desaparece, la conducta sale de otra parte y el mecanismo no queda demostrado.
3. **Una variante reservada:** otra geometría, otra demora u otro objeto, escrita y subida antes de medir, y no usada al desarrollar. Decide una sola vez, como una semilla de validación.

**Qué se escribe antes de medir:** el mundo diminuto, la firma esperada y su estadística, la ablación y la variante reservada, en el encargo y en el repositorio.

**Semillas:** el desarrollo de cada prueba usa las semillas que quiera; la variante reservada se mide con un bloque propio de 10 semillas, en orden, desde la 5000 (5000–5009 para la primera prueba que llegue a medirse, 5010–5019 para la segunda…). El bloque se anota en la HOJA antes de medir.
