# Fase 2, pasos 3 y 4: memoria episódica y consolidación. Diseño conjunto

Encargo 30 (v2), 18/12/2026. Rama `conducta/memoria-episodica`, desde `main` en `eca9ecd7`. **Estado: propuesta, con parada antes del código.** No se ha tocado `ida/`. Todas las predicciones son de simulación (sin IdA); las únicas medidas con IdA son las del apartado A.2.

## Resumen

1. **Lo apagado (E1, E2, E4, E5) no sirve como almacén episódico:** ninguno guarda qué, dónde y cuándo de un suceso. Se reutilizan el gancho de `Consolidacion`, la condición de calma de E6 y la cota de 256 de E1.
2. **La prueba del paso 3 separa por capacidad, no por duración.** Entre la muestra y la respuesta hay 5 recogidas de otra clase. En la simulación, `main` pasa de K_R 1,04 sin sucesos a 0,01 con ellos, con la misma demora de 300 latidos.
3. **La propuesta: un almacén por suceso con recencia relativa.** Predicción con demora de 300 latidos: ΔK_R +1,78 (umbral 1,25; 10 de 10 réplicas). No pasan las versiones sin «qué», sin «cuándo» o con un solo lugar, ni la memoria de trabajo sin decaimiento.
4. **El paso 4:** sin consolidar, un episodio dura 150 latidos (el horizonte de R10); cada repaso en calma lo alarga. Con la consolidación lesionada cae la demora larga (2,28 → 0,02 con carga 4) y no la corta (2,90 → 3,18).
5. **Dos hallazgos que afectan a lo ya hecho:** un defecto del aparato del paso 0b (B.6) y que la firma de capacidad del paso 2 dejará de medirse con la episódica encendida (D6).
6. **Hay cinco decisiones para el autor y el director** (al final). La principal: si el episodio caduca ya en el paso 3 (recomendado) o solo desde el paso 4.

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

**La prueba:** muestra, 5 sucesos valiosos, demora y respuesta con las 9 posiciones. Acertar exige recuperar qué se comió, dónde y en qué episodio, entre más sucesos de los que caben en la memoria de trabajo.

**Es memoria de tipo episódico en sentido débil:**

- **Qué, dónde y cuándo** es el criterio de Clayton y Dickinson (1998), con arrendajos que recuperan comida escondida. Aquí el «cuándo» es solo recencia: distingue este ensayo de los anteriores, no una fecha ni un intervalo.
- **Qué, dónde y en qué contexto** es el de Eacott y Norman (2004), con ratas. IdA no representa el contexto hasta la fase 2b, así que no se puede preguntar «cuál» de dos episodios igual de recientes.
- **Límite:** una memoria de trabajo de capacidad mucho mayor (12 entradas) resuelve la demora corta con sucesos. La prueba descarta la memoria de trabajo de `main` y su versión sin decaimiento, no cualquier almacén grande.

## B.2 El aparato

Ampliación de la respuesta demorada del paso 0b, en el laboratorio (MiniGrid). **No se puede configurar hoy:** las celdas están fijas en el código (`ida/mundos/respuesta_demorada.py:47-49`) y el protocolo no tiene fase de sucesos. Por eso no hay piloto de `main`; es el primer paso de la implementación.

| Celda (carga, demora, sucesos) | Para qué |
|---|---|
| (2, corta, 0) | Enlace con el paso 2 |
| (2, larga, 0) | Control: sin sucesos, `main` conserva la primera elección; la duración sola no explica su fallo |
| (2, corta, 5) y (4, corta, 5) | Capacidad superada, episodio reciente |
| (2, larga, 5) y (4, larga, 5) | Capacidad superada, episodio antiguo |

- **Programa:** 16 ensayos previos (8 por clase) y 4 bloques con las 6 celdas intercaladas. Cargas 2 y 4, porque con carga 1 una memoria de un solo lugar ya acierta todo.
- **Demora corta:** 4 pasos tras el último suceso. El episodio tiene entonces 57–65 latidos de media y 130 como máximo en todas las simulaciones: menos de 150.
- **Demora larga:** 300 latidos (unos 330 pasos) desde la última recogida de la muestra. Es el mínimo del intervalo del encargo (300–600), y el doble del horizonte de 150. Con 400 y 600 la predicción apenas cambia (+1,76 y +1,70).

**Los sucesos.** Cinco recogidas forzadas, de una en una, de otra clase («bola»; la muestra es «caja»), cada una tras volver al inicio. Cómo se garantiza que ni ayudan ni estorban:

| Vía | Garantía | Comprobación |
|---|---|---|
| Posición | Salen de un mazo distinto del de las cebadas, sin mirarlas | Errores hacia posiciones de sucesos frente al azar: menos de 0,01 con la propuesta. Los agentes que prefieren o evitan esas posiciones quedan en K_R ≈ 0 |
| Clase | Las «bolas» no están en la respuesta; no compiten si se recuerda qué había | El agente `ep_sin_que` falla |
| Creencia | Cada clase tiene su creencia; los sucesos no refuerzan la de la muestra | v de «caja» al abrir la respuesta, como hoy |
| Hambre | Mantenimiento durante la demora (abajo) y nivel fijado a 20 al abrir la respuesta, igual en todas las celdas | Registro de las fijaciones |
| Número | Válido con 4 o más sucesos; con menos, el ensayo se anula | Con 3 sucesos, a `main` le queda una entrada y sube a K_R ≈ 1; con 4, ≈ 0 |

**El hambre.** Sin mantenimiento, 330 pasos × 0,04 bajarían la alimentación de 20 a 6,8, por debajo de `HAMBRE_CRITICA` = 15 (`ida/nucleo/soma.py:29`). Como en el olvido (`pruebas/olvido.json`), el intervalo se divide en tramos, aquí de 50 pasos, y al empezar cada uno se fija en 20: queda entre 18 y 20. Los saltos (2 como mucho) nunca caen en el paso de un COMER.

## B.3 La recencia relativa

En la simulación, exp(−edad/150) es tan pequeña tras 300–400 latidos que pierde frente a la distancia después de la primera elección. Propuesta, sin parámetros nuevos:

> a = (edad del episodio más reciente entre los que compiten) / (edad de este episodio)

Es una regla de razón temporal: lo que distingue dos recuerdos es la proporción entre sus edades al recuperarlos, no la diferencia (Brown, Neath y Chater, 2007, que sitúan su modelo en la línea de Bjork y Whitten, 1974).

**Su precio es la interferencia proactiva.** Con la propuesta, los errores van a lo cebado en el ensayo anterior más de lo esperado por azar: +0,42, frente a +0,01 de `main`. Se declara antes de medir, como predicción. La causa es que no hay contexto: el ensayo anterior solo se distingue por ser más viejo.

## B.4 La prueba del paso 4: la disociación, revisada

Antes, la demora corta la habría resuelto la memoria de trabajo. Por eso **las dos demoras llevan ahora sucesos**: en las dos, la memoria de trabajo está vacía de la muestra y solo queda el episodio.

| Condición, demora de 300 latidos | (2, corta, 5) | (2, larga, 5) | (4, corta, 5) | (4, larga, 5) | Corta − larga, en K_R/k |
|---|---|---|---|---|---|
| Con consolidación | 1,50 | 1,32 | 2,90 | 2,28 | +0,125 |
| Consolidación lesionada | 1,64 | 0,01 | 3,18 | 0,02 | +0,803 |

**Firma:** la interacción, es decir, (corta − larga) con la lesión menos (corta − larga) sin ella. Predicción +0,68; margen 0,10. Además, la demora corta con la lesión no debe bajar más de 0,10.

**Qué vale y qué no.** Reproduce el patrón que se asocia a la consolidación: alterar lo que ocurre después de aprender daña la memoria duradera (McGaugh, 2000, revisión). En parte **está construida**: si lo no consolidado caduca a los 150 latidos, la demora de 300 tiene que caer. Lo que no está garantizado, y la prueba mide, es que el repaso en calma llegue a tiempo, que elija bien y que la conducta lo use.

## B.5 Nulos, positivos y potencia

Demora de 300 latidos, 10 réplicas × 120 vidas, cada una pareada con `main`. (b) = ΔK_R sobre 1,25 en las dos celdas largas con sucesos (Wilcoxon, α = 0,01).

| Agente | ΔK_R | (b) pasa | Qué descarta |
|---|---|---|---|
| `main` (código real de `Activo`) | +0,01 | 0/10 | La memoria de trabajo actual |
| Memoria de trabajo sin decaimiento | +0,00 | 0/10 | Que baste con durar más (sin sucesos sube a 1,64) |
| Memoria de trabajo de 12 entradas | +1,02 | 0/10 | Solo en la demora larga; en la corta tiene 1,31 y 2,04 |
| Un solo lugar | +0,96 | 0/10 | Recordar solo la última posición (`registrar_donde`) |
| Episódica sin «cuándo» | +0,33 | 0/10 | Acumular sitios sin recencia: el paso 3 no se supera con capacidad ilimitada |
| Episódica sin «qué» (demora 400) | +0,05 | 0/10 | Recordar sitios sin la clase |
| Episódica con exp(−edad/150) | +1,27 | 0/10 | La recencia absoluta. Queda en el umbral: exclusión débil a 300 (+0,99 a 400) |
| Azar; preferir o evitar los sucesos (demora 400) | ≈ 0 | 0/10 | Sesgos de posición |
| **Propuesta** | **+1,78** | **10/10** | — |
| Propuesta, codifica el 70 % | +1,50 | 10/10 | Potencia con un efecto menor |
| Propuesta, codifica el 50 % (demora 400) | +1,19 | 0/10 | Por debajo del umbral, como debe |

- **Tamaño:** con 60 vidas (demora 400), la propuesta pasa 20 de 20 y la que codifica el 70 %, 18 de 20. Se proponen **120 vidas** (60 por semilla, 31 y 32), como en el paso 2.
- **Sucesos fallidos:** si falla el 10 %, se anula un 8–9 % de los ensayos y la predicción no cambia (+1,75).

**Puerta propuesta para cada paso** (α y márgenes, los del paso 2):

| | Criterio |
|---|---|
| Validez | `main` en K_R < 0,25 en las celdas con sucesos y > 0,5 en (2, larga, 0); anulados < 25 %; 0 latidos cortados |
| (b) | ΔK_R frente a la base > 1,25, en las celdas del paso (ver D4) |
| Firma del paso 3 | Con sucesos, la propuesta supera a `main`; sin ellos y con demora corta, no es inferior (margen 0,10 en K_R/k) |
| Firma del paso 4 | La interacción de B.4, margen 0,10 |
| Ablación | Interruptor apagado: vidas idénticas a la base |
| Informativo | Interferencia proactiva y curva por celda |
| Variante reservada | Una sola vez, al final: **5110–5119** para el paso 3 y **5120–5129** para el 4. Solo reservadas; ningún uso previo en las ramas remotas (búsqueda en documentos, especificaciones y herramientas) |

**Mundos:** decide el laboratorio. La cámara, solo como información, igual que en el paso 2: sus ranuras no tienen distancia ni vista parcial. La puerta de conducta pide dos mundos cuando exista el segundo (`docs/PUERTAS_CONDUCTA.md`, 8.4), así que esto necesita el visto bueno del autor.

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

## B.7 Costes

Con 3,9 ms por latido en este PC (5,3 s por vida de 1345 latidos, medido en A.2) y 5200 latidos por vida con demora 300:

| | Por vida | 120 vidas, 3 procesos |
|---|---|---|
| Demora 300 (propuesta) | unos 21 s | unos 14 min |
| Demora 400 | unos 25 s | unos 17 min |
| Demora 600 | unos 35 s | unos 23 min |

Cabe en el presupuesto. Si hubiera que reducirlo, lo primero sería bajar a 60 vidas. La estimación no incluye el coste del almacén nuevo, que está sin medir.

---

# Parte C. Las decisiones D1–D9

## D1. El almacén

- **Componente nuevo `MemoriaEpisodica`** (CORE.Memoria, junto a `MemoriaTrabajo`), dueño de la sección «episodios» (D7), en la fase «general» (D6): después del juicio del efecto del Core.
- **Un episodio:** id de la pieza → clase, relación, posición, latido, si se ha vuelto a ver y número de repasos. Entra con cualquier efecto que el Core juzgue valioso, no solo comida.
- **Por qué no ampliar `MemoriaTrabajo`** (D18): tienen reglas contrarias. La de trabajo se desplaza y se vacía al dormir; la episódica no. Con un solo Componente no se podrían lesionar por separado.
- **Qué recibe de lo activo:** nada. Las dos leen el mismo juicio. Si la episódica copiara de la de trabajo, heredaría sus desplazamientos.
- **Cuándo deja de atraer:** un efecto nulo borra el episodio. Ver vacía su posición solo le quita la marca de «vuelto a ver»; el episodio se conserva y vuelve a contar si la pieza reaparece.
- **Cota:** 256. Al llenarse, sale el que antes caduca.

## D2. La consolidación (paso 4)

- **En vigilia:** con la condición de E6, un repaso por latido, al episodio que antes caduca. Base: la reactivación hipocampal en vigilia, propuesta como sustrato de la consolidación (Carr, Jadhav y Frank, 2011).
- **Al dormir:** la misma regla, en `Consolidacion`. El laboratorio no duerme, así que **esta prueba no la mide**.
- **Relevancia: no hay criterio independiente, y paro aquí.** Los votos de S1–S3 no distinguen una comida de 0,32 (A.3). Hoy el único filtro sería el juicio «valioso» del Core, que es sí o no. El aparato tampoco puede probar una gradación, porque todos sus sucesos valen lo mismo. Pregunta 3.
- **«Dónde suele haber»:** el sitio donde se acumulan al menos 3 episodios consolidados (`CONFIRMACIONES_MINIMAS`), ponderados por distancia con el gradiente de `Valoracion`. No es una lista de casillas por clase. Sustituye a `registrar_donde` en dos tiempos: primero se mueve sin cambiar la conducta (identidad ejecutada) y después cambia. Ojo: `registrar_donde` anota lo **visto**, y los episodios, solo lo que tuvo efecto.
- **Lector (F2-5):** `RecordarComida`, que hoy lee `donde_esta`; con varias necesidades, filtrado por «satisface».
- **Al legado: ninguna posición.** La posición se mide desde el inicio de cada vida y no vale en otra. «Qué clase suele estar junto a qué» sí se podría heredar, pero necesita el contexto (2b).

## D3. La lectura

**Ordena y no toca el umbral,** como la opción B: el valor es v + (1 − v)·a, con a = máximo de la activación de trabajo y la episódica. Que algo merezca la pena lo sigue diciendo v. Base: lo mantenido en memoria sesga la competición entre estímulos (Desimone y Duncan, 1995, ya citada en el paso 2; extenderla a la memoria episódica es una inferencia nuestra).

Entra por `Valoracion`: en `activacion_de`, en `_fuentes` y en `recordadas`. No hace falta tocar las estrategias.

## D4. Duración y olvido

| Estado | Duración | De dónde sale |
|---|---|---|
| Sin repasos | 150 latidos | El horizonte de `_olvidar_hipotesis` y `TAU_OLVIDO` (R10) |
| Con n repasos | 150·(1 + n) latidos | La forma de R10, τ·(1 + práctica), con los repasos como práctica |

No hay parámetros libres nuevos. Extender las constantes de las creencias a los episodios es una decisión de diseño, no un hecho medido.

**Cuándo entra la caducidad: dos opciones.**

| | A. Paso 3 sin caducidad; el 4 añade caducidad y consolidación | B. Caducidad ya en el paso 3 (recomendada) |
|---|---|---|
| Qué decide el paso 3 | Demora larga con sucesos: +1,78 | Demora corta con sucesos: +2,4 (K_R 1,64 y 3,18) |
| Qué decide el paso 4 | Solo la lesión: el paso entero predice +1,79, lo mismo que el 3 | **Una mejora medible:** la demora larga pasa de ≈ 0 a +1,79 |
| A favor | Sigue el encargo: el paso 3 resuelve la demora larga. Descarta también la memoria de trabajo de 12 entradas | Cada paso aporta algo que el anterior no hacía. Menos conducta nueva de golpe |
| En contra | El paso 4 no mejora la conducta: solo se justifica por su lesión | El paso 3 no cumple la demora de 300–600 del encargo, y no descarta una memoria de trabajo de 12 entradas |

## D5. Predicciones

Demora de 300 latidos. Fijadas antes de tocar el código.

| | (2,c,0) | (2,l,0) | (2,c,5) | (2,l,5) | (4,c,5) | (4,l,5) | Interf. proactiva |
|---|---|---|---|---|---|---|---|
| `main` | 0,98 | 1,04 | −0,01 | 0,01 | 0,01 | 0,02 | +0,01 |
| Paso 3, opción A | 1,57 | 1,30 | 1,51 | 1,31 | 2,94 | 2,26 | +0,42 |
| Paso 3, opción B (= paso 4 lesionado) | 1,40 | 1,04 | 1,64 | 0,01 | 3,18 | 0,02 | +0,09 |
| Paso 4 | 1,58 | 1,29 | 1,50 | 1,32 | 2,90 | 2,28 | +0,42 |

Dos avisos sobre la simulación: supone que la condición de calma se da en la mitad de los latidos de la demora, repartida al azar; y en (2, corta, 0) el valor de `main` depende mucho de la creencia, la parte que peor valida (B.6).

## D6. Qué puede cambiar

| Dónde | Qué puede cambiar | Cómo se trata |
|---|---|---|
| Paso 2, firma de capacidad | **Probablemente desaparece:** la episódica recuerda las 6 posiciones de la carga 6 | Se juzga con la episódica apagada. Encendida, es información |
| Paso 2, interferencia proactiva | Sube | Se declara (B.3) |
| Fase 1 (instinto, ahorro, olvido, extinción) | Más atracción hacia sitios ya premiados. Con una sola fuente a la vista no hay competición y no debería cambiar nada | Inventario ejecutando las dos versiones (regla a) |
| Crafter | Agua y plantas que siguen en su sitio; las vacas se mueven y su posición queda vacía, así que pierden la marca | Humo 8.4. No verificado |
| Mundos que entregan `nutritivo` hecho | Nada: se guarda y no se lee | Equivalencia |
| Coste por latido | Una pasada sobre los episodios, 256 como máximo | Medir; 0 latidos cortados |

## D7. Orden de trabajo y puertas

Para cada paso, parando en el primer fallo:

1. Solo en el paso 3: ampliar el aparato. La especificación del paso 2 debe dar vidas idénticas. Después, **piloto de `main`**, 30 vidas, plazo 40, 0 cortados. Si `main` no falla con sucesos o no conserva la primera elección sin ellos, se para.
2. Código y tests; identidad con el interruptor apagado (`EQUIVALENCIA: OK`).
3. Inventario ejecutando (regla a) y regresión rápida.
4. La prueba, con su ablación.
5. Regresión completa de la fase 1 y del paso 2.
6. Humo: Crafter (semillas 31, 32 y 33, 20 000 pasos) y MiniGrid (niveles 1 a 3), según 8.4.
7. Variante reservada, una sola vez.

El paso 4 no empieza hasta que el 3 esté en `main`.

## D8. Ablaciones

- **Paso 3:** `MemoriaEpisodica.ACTIVA`. Apagado, da `main`.
- **Paso 4:** `MemoriaEpisodica.CONSOLIDA`. Apagado, da el paso 3 con la opción B, y entonces **la ablación y la lesión son el mismo interruptor**. Con la opción A harían falta dos.

## D9. Sobriedad, generalidad y tiempo

| | Antes | Paso 3 | Paso 4 |
|---|---|---|---|
| Componentes | — | +1 (`MemoriaEpisodica`) | 0; si se aprueba, se retira `registrar_donde` |
| Piezas propias de un mundo | — | 0 | 0 |
| Parámetros libres nuevos | — | 0 (usa 150 y 256) | 0 (usa la calma de E6 y 3) |

- **Las tres preguntas de D18 y la auditoría D20** se responden con datos en el informe de cada paso. Por diseño, no hay nombres de mundo ni de clase en la base, y ningún rasgo del arquetipo lo modula.
- **Tiempo de máquina por paso**, con los tiempos del informe del paso 2: prueba con ablación, unos 45 min; regresión de la fase 1, 1 h; humo de Crafter, unos 25 min por condición con 3 procesos (435 s por semilla en serie: unos 22 min); pytest, 5 min. **Entre 3 y 4 h por paso.** La regresión y el humo, de noche.

---

# Nota: la memoria de trabajo no olvida del todo (punto 3 del director)

En la opción B, cualquier activación mayor que 0 desempata. Mientras una entrada no se desplace ni se duerma, sigue ordenando sin límite de tiempo: en la simulación, `main` conserva la primera elección tras 600 latidos sin sucesos (K_R 1,04). **No se cambia aquí.**

**Pregunta:** ¿debe una entrada desaparecer con un criterio que ya existe? Candidatos de R10: el horizonte de 150 latidos, o el sorteo con la probabilidad de no recordar (`alimentarse.py`, `_nueva`). Anotado en `docs/PENDIENTES.md`, F2-9. Si se adopta, el control (2, larga, 0) deja de valer, porque `main` fallaría también por duración; habría que medirlo antes.

# Decisiones para el autor y el director

1. **¿La caducidad entra en el paso 3 (opción B) o en el 4 (opción A)?** Recomiendo B: cada paso tendrá una mejora propia que medir. Cuesta que el paso 3 no cubra la demora larga.
2. **¿Se acepta que decida solo el laboratorio,** con la cámara como información? Recomiendo que sí, como en el paso 2.
3. **¿Con qué señal se decide qué consolidar?** Recomiendo empezar con el juicio «valioso» del Core, sin gradación, y declararlo como límite. La alternativa es diseñar antes un aparato con sucesos de distinto valor.
4. **¿«Dónde suele haber» y la retirada de `registrar_donde` van en el paso 4 o aparte?** Recomiendo aparte, después: la disociación no lo mide y necesita su propia prueba.
5. **¿Se corrige el defecto de la fijación también en la prueba del paso 2?** Recomiendo que no por ahora: cambiaría sus referencias sin cambiar la conclusión. Anotado en F2-10.

# Referencias

| Cita | Para qué | Comprobado |
|---|---|---|
| Clayton y Dickinson (1998), *Nature* 395, 272–274 | Qué, dónde y cuándo | Ficha y parte del resumen |
| Eacott y Norman (2004), *J. Neurosci.* 24(8), 1948–1953 | Qué, dónde y contexto | Ficha y resumen |
| McGaugh (2000), *Science* 287, 248–251 | Consolidación | Ficha y parte del resumen. No he confirmado que afirme que la memoria corta y la larga son independientes, y no se le atribuye |
| Brown, Neath y Chater (2007), *Psychol. Rev.* 114(3), 539–576 | Regla de la razón temporal | Ficha y resumen. Nuestra fórmula es una simplificación, no la suya |
| Bjork y Whitten (1974) | Recencia a largo plazo | Solo por citas de otros |
| Carr, Jadhav y Frank (2011), *Nat. Neurosci.* 14(2), 147–153 | Reactivación en vigilia | Ficha y resumen |

# Cómo repetirlo

Desde la raíz del repositorio. La simulación no usa semillas de IdA ni escribe fuera de su carpeta.

| Fichero | Qué da |
|---|---|
| `a/lanzar_a.sh`, `a/ejecutar_apagado.py` | Las identidades de A.2 |
| `sim/lanzar_sim.sh` | Todos los agentes con demora 400 (`ep_*.txt`) y la validación (`validacion_*.txt`) |
| `sim/lanzar_sens.sh` | Demora 300 y 600, 60 vidas, sucesos fallidos, 3 y 4 sucesos (`sens_*.txt`) |
| `sim/sim_ep.py ep 10 120 p4,p4_lesion L=300` | El paso 4 con la regla de D4 (`p4_regla_L300.txt`; también con 600) |
| `sim/sim_ep.py ep 10 120 mt_cap_12,mt_tau_largo,ep_sin_cuando,ep_exp L=300` | Los nulos con demora 300 (`nulos_L300.txt`) |
| `sim/fijacion_como_comida.py` | El defecto del aparato |

En `ep_c.txt` y `sens_*.txt`, los agentes `p4` y `p4_lesion` son de una versión anterior de la regla, en la que un solo repaso consolidaba sin límite. Las cifras de este documento para el paso 4 son las de `p4_regla_*`.
