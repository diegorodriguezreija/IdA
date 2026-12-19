# Pradera: especificación del mundo (borrador para congelar)

19 dic 2026 · @Diego

Escrita por el revisor y aprobada por el autor (19/12/2026). Congelada: no se modifica

## Propósito, alcance y reglas de diseño

La pradera es un mundo de rejilla grande y disperso, inspirado en la ecología del forrajeo, donde la comida se concentra junto a los ríos, las manchas de bayas se agotan y se reponen, y los lobos bajan a beber al río al amanecer y al atardecer. Sirve para medir si la memoria de la fase 2 mejora la conducta en un ambiente que la exige.

**Qué mide.** En la fase 2: si IdA vuelve a las manchas recordadas cuando se reponen, en vez de buscar al azar (la memoria de trabajo, la episódica y el «dónde suele haber» que consolida el paso 4). En la fase 3, más adelante: si esconde comida cuando está saciada, para una necesidad futura. Esta especificación solo fija lo necesario para la fase 2; la fase 3 la ampliará cuando se diseñe.

**Lo que no es.** No es la prueba que cierra la fase por sí sola: para cerrar una fase hace falta además una mejora en un mundo que no hayamos diseñado nosotros (MiniGrid o Crafter), o el diagnóstico del punto (c) si no la hay.

**Reglas de diseño:**

1. La especificación la escribe el revisor y la aprueba el autor. El director no la ve hasta que esté congelada.
2. Los parámetros salen de la ecología o de una regla escrita, nunca de lo que haría pasar a IdA. Donde la ecología solo da una proporción, se convierte a pasos con una regla explícita.
3. El mundo no contiene ningún conocimiento de IdA: ningún aviso, ningún rasgo que señale dónde estará la comida ni cuándo vendrán los lobos. Lo que IdA sepa, lo aprende viviendo.
4. La calibración se hace solo con un piloto de main, con reglas fijadas aquí antes de ejecutarlo, y después se congela todo (sección del piloto). Nada se toca después de medir la rama con el mecanismo.
5. Mundo ligero, sin dibujo, determinista por semilla y rápido (menos de 1 ms por paso).

## El paisaje: tamaño, terrenos y generación

Un mapa de 96 × 96 casillas, generado por semilla, con uno o dos ríos que lo cruzan, una franja fértil a cada orilla y llanuras y zonas áridas alrededor.

**Por qué 96 × 96.** Más grande que Crafter (64 × 64), para que lo que se deja de ver quede lejos y recordarlo valga la pena. La vista de IdA (sección del cuerpo) cubre menos del 1 % del mapa.

| Terreno | Qué es | Se puede pisar | Recursos |
| --- | --- | --- | --- |
| Río | Agua corriente, de 2 a 3 casillas de ancho | No (salvo los vados) | Agua, desde la orilla |
| Vado | Paso estrecho para cruzar el río | Sí | — |
| Orilla fértil | Franja de 3 a 6 casillas a cada lado del río | Sí | La mayoría de las manchas de bayas |
| Llanura | Hierba, la mayor parte del mapa | Sí | Algunas manchas sueltas |
| Árida | Suelo seco y pedregoso, lejos del agua | Sí | Ninguno |

**Generación (por semilla, determinista):**

1. Los ríos: uno o dos (mitad de probabilidad cada caso), como un paseo aleatorio con inercia que cruza el mapa de un borde al opuesto, de modo que serpentee sin dar vueltas sobre sí mismo. Entre 2 y 4 vados por río, repartidos al azar a lo largo de su curso.
2. La orilla fértil: las casillas a 3–6 de distancia del río (el ancho varía a lo largo del curso).
3. La aridez: las casillas a más de 25 de distancia del agua más cercana son áridas; el resto, llanura. Así, las zonas áridas quedan lejos del río, como en un paisaje real donde la vegetación sigue al agua.
4. Las manchas de bayas (siguiente sección).
5. El punto de partida de IdA: al azar en la llanura, a entre 10 y 20 casillas del río más cercano, para que tenga que descubrir el agua y la comida.

El mapa es el mismo durante toda la vida, pero distinto en cada vida: igual que en Crafter, cada vida genera un mapa nuevo con su semilla. (El mapa fijo para varias vidas de un linaje queda para la fase 4.)

## Los recursos: manchas de bayas y agua

La comida está en manchas de arbustos que se agotan al comer y se reponen despacio; el agua está en el río y no se agota.

**Las manchas.** Entre 16 y 24 manchas por mapa; el 75 % en la orilla fértil y el 25 % en la llanura. Cada mancha tiene entre 3 y 6 arbustos en casillas vecinas. Ninguna en zona árida.

**Cada arbusto:**

- tiene como mucho 5 bayas;
- cada acción de comer sobre él le quita 1 baya y alimenta a IdA (sección del cuerpo);
- recupera 1 baya cada 60 pasos, hasta su máximo: un arbusto vacío tarda 300 pasos (un día) en llenarse;
- se ve de dos formas: con bayas o sin bayas (dos clases distintas). En la naturaleza, la fruta madura se ve; lo que no se ve es cuándo volverá.

**Por qué así (la regla ecológica).** Es el escenario del teorema del valor marginal (Charnov, 1976): la ganancia en una mancha baja a medida que se agota, y conviene irse cuando la ganancia cae por debajo de la media del paisaje. La reposición lenta (un día) crea el problema que la memoria resuelve: recordar dónde había bayas y volver cuando se han repuesto, en vez de buscar al azar o volver demasiado pronto.

**El agua.** Beber es la acción de interactuar desde una casilla junto al río. El agua no se agota. Como los lobos bajan a beber al río, beber tiene un riesgo que depende de la hora (sección de los lobos).

## Los lobos y el paisaje del miedo

Unos pocos lobos recorren el mapa, bajan al río al amanecer y al atardecer y evitan las zonas áridas: el peligro se concentra donde están el agua y la comida, a ciertas horas.

**Por qué (la regla ecológica).** Es el «paisaje del miedo» (Lima y Dill, 1990; Laundré y otros, 2001): las presas reparten su tiempo entre comer y estar a salvo, y el riesgo depende del lugar y de la hora. Los lobos son sobre todo crepusculares. Esto crea el compromiso que hace útil la memoria (dónde y cuándo hay peligro) y prepara la fase 3 (anticipar), sin que matar sea su papel principal en la fase 2.

**Cuántos.** De partida, 3 lobos por mapa. El número final lo fija el piloto con su regla (sección del piloto), entre 1 y 5.

**Cómo se mueven (cada lobo, en cada paso):**

- **Al amanecer y al atardecer** (los tramos de 30 pasos alrededor del cambio de luz, sección del día): se dirige a la casilla de orilla más cercana, se queda allí unos pasos y vuelve a su zona.
- **El resto del tiempo:** deambula al azar por llanura y orilla, alrededor de su zona (un centro sorteado al empezar). Cada movimiento hacia una casilla árida se rechaza con probabilidad 0,8: los lobos entran poco en las zonas áridas, que funcionan como refugio.
- **Si ve a IdA** (a 5 casillas o menos y en su vista): la persigue, avanzando hacia ella con probabilidad 0,8 por paso. Abandona si la pierde de vista durante 10 pasos o si IdA entra en una zona árida.
- **De noche** se mueven igual, pero con la vista reducida a 3 casillas, igual que IdA.

**El ataque.** Junto a IdA, un mordisco le quita 3 de salud (sobre 9), con 5 pasos de espera entre mordiscos. Si IdA duerme, el mordisco quita el doble. IdA puede huir: los lobos persiguen con probabilidad 0,8 por paso, así que IdA, que se mueve siempre que quiere, puede ganar distancia.

**Lo que no hay.** Ningún aviso de que vienen los lobos ni ningún rasgo de la casilla que diga dónde es peligroso. Si IdA lo aprende, es por experiencia.

## El día, la noche y el sueño

Un día dura 300 pasos, con 180 de luz y 120 de noche, y IdA necesita dormir: es lo que permite probar en la pradera la consolidación durante el sueño, que el laboratorio no puede probar.

**El ciclo.** Paso 0 a 179: día; 180 a 299: noche. El amanecer y el atardecer son los tramos de 30 pasos alrededor de cada cambio (285 a 14 y 165 a 194, en el paso del día módulo 300). Se elige la misma longitud de día que Crafter (300 pasos) para que las escalas de tiempo de IdA sean comparables entre los dos mundos.

**La noche.** La vista baja de 4 a 2 casillas para IdA, y de 5 a 3 para los lobos. No cambia nada más.

**El sueño:**

- IdA tiene una energía (sección del cuerpo) que baja despierta y sube dormida; si llega a 0, pierde salud.
- Dormir es una acción; IdA se despierta sola al recuperar la energía, o si la muerden.
- Dormida no ve nada y no se mueve, y un mordisco le quita el doble: dormir en la orilla al atardecer es arriesgado; dormir en una zona árida, mucho menos.
- El sueño es la fase `descanso` de D6, donde actúa la consolidación del paso 4.

**Por qué las vidas serán largas.** Con la comida y el agua al alcance de un buen forrajeador y una presión de los lobos moderada (fijada en el piloto), IdA de main debería vivir varios días. Es la condición para que la consolidación tenga algo que consolidar, y lo que Crafter no permite (la vida media allí es de unos 292 pasos, menos de un día).

## El cuerpo: necesidades, observación y acciones

IdA usa en la pradera el cuerpo de cuadrícula que ya comparten Crafter y MiniGrid, con las mismas necesidades que en Crafter y una vista parcial con coordenadas de la rejilla.

**Necesidades** (las escalas de Crafter, para comparar):

| Necesidad | Máximo | Baja despierta | Sube con |
| --- | --- | --- | --- |
| Alimentación | 9 | 1 cada 30 pasos (la mitad de rápido dormida) | 1 por baya comida |
| Agua | 9 | 1 cada 20 pasos (la mitad de rápido dormida) | 1 por trago en el río |
| Energía | 9 | 1 cada 30 pasos despierta | 1 cada 10 pasos dormida |
| Salud | 9 | 1 cada 10 pasos si alguna necesidad está a 0; 3 por mordisco | 1 cada 10 pasos si ninguna está a 0 |

IdA muere cuando la salud llega a 0. Las causas de muerte se registran: hambre, sed, agotamiento o lobo.

**Observación** (simbólica, sin imágenes):

- una ventana centrada en IdA, de radio 4 de día (9 × 9 casillas) y de radio 2 de noche (5 × 5);
- cada casilla, con su clase: río, vado, orilla, llanura, árida, arbusto con bayas, arbusto sin bayas, lobo;
- la posición de cada casilla en coordenadas de la rejilla (alocéntricas), como en MiniGrid, para que el mapa de lugares y la memoria funcionen igual;
- el estado del cuerpo: las cuatro necesidades, y si es de día o de noche (la luz se percibe).

Nada más: ni cuántas bayas tiene un arbusto, ni cuándo se repondrá, ni dónde están los lobos fuera de la vista.

**Acciones:** moverse en las cuatro direcciones, interactuar con la casilla de enfrente (comer de un arbusto con bayas, beber del río), dormir y no hacer nada. Interactuar con un arbusto sin bayas no tiene efecto.

**El Perfil.** Las necesidades (hambre, sed, energía y peligro) son las mismas que en Crafter, así que el Perfil de la pradera es el de Crafter con las clases de esta tabla. Se escribe antes de la primera ejecución y no se toca después. Componentes de nicho, solo los de D22 (producen rasgos, no decisiones), y ninguno se prevé.

## Las medidas y las predicciones de la fase 2

La medida principal es la eficiencia del forrajeo, no la supervivencia: así la mejora de la memoria no queda tapada por las muertes que corresponden a la fase 3, como pasó en Crafter con los zombis.

| Medida | Qué es | Tipo | Qué memoria refleja |
| --- | --- | --- | --- |
| Eficiencia del forrajeo | Bayas comidas por cada 100 pasos despierta | Principal | El conjunto: volver a buscar donde hay comida |
| Vuelta a lo recordado | Proporción de llegadas a un arbusto con bayas que empezaron con ese arbusto fuera de la vista | Específica de la memoria | La memoria de lo que no se ve (el lector y lo consolidado) |
| Visitas en vano | Interacciones con arbustos sin bayas por cada 100 pasos despierta | Específica de la memoria | Recordar lo que ya se agotó y volver demasiado pronto |
| Tiempo hasta la siguiente comida | Pasos desde que se agota una mancha hasta la siguiente baya comida | Secundaria | Saber adonde ir después |
| Duración de la vida | En pasos | Secundaria, no inferioridad | Que la memoria no cueste vida |
| Causas de muerte | Hambre, sed, agotamiento, lobo | Información | Si la presión de los lobos sigue moderada |

**Las predicciones, fijadas antes de medir** (rama con la memoria frente a main, y frente a la ablación de cada mecanismo):

- la eficiencia del forrajeo y la vuelta a lo recordado, mayores en la rama;
- las visitas en vano, menores en la rama (o, si la memoria lleva a volver demasiado pronto, mayores: sea cual sea el signo, se informa y no se ajusta nada);
- la duración de la vida, no inferior.

**Lo que dirá cada paso de la fase 2:**

- el paso 2 (la memoria de trabajo, ya en main) ordena entre candidatos a la vista: se espera una mejora pequeña, sobre todo en las visitas en vano;
- el paso 3 (la episódica) y el paso 4 (la consolidación y el «dónde suele haber») deberían notarse en la vuelta a lo recordado y en la eficiencia.

**Los tamaños, los márgenes y la potencia** se fijan con los datos del piloto de main (la variabilidad entre vidas), antes de medir ninguna rama, con la misma estadística que el aprovechamiento de Crafter: dos medidas principales con Holm si se añade una segunda, y la no inferioridad con su margen.

## El piloto de main, la calibración y la congelación

Antes de medir ningún mecanismo, un piloto con IdA de main calibra solo dos parámetros, con reglas fijadas aquí, y después la especificación se congela.

**El piloto:** IdA de main, con las semillas de desarrollo, 30 vidas por semilla, hasta 3 000 pasos por vida (10 días); plazo lógico 40 y 0 latidos cortados. Antes, un agente aleatorio con las mismas semillas, para tener el suelo.

**Lo que se calibra, y con qué regla:**

1. **El número de lobos** (entre 1 y 5, empezando por 3): el mayor número con el que los lobos causan como mucho el 25 % de las muertes de main. Así el peligro existe, pero no tapa la medida de la fase 2.
2. **La reposición de las bayas** (1 baya cada 60 pasos de partida; valores posibles: 30, 60 o 120): la que deja a main con la mediana de la vida en al menos 2 días (600 pasos) y la eficiencia del forrajeo por encima de la del agente aleatorio y por debajo del máximo posible. Si varias cumplen, la más lenta (la que más exige recordar).

**El orden, para que el piloto quepa en unas 2–3 horas:** primero la reposición, con 3 lobos (los tres valores); después el número de lobos, subiendo o bajando de uno en uno desde 3 hasta que se cumpla su regla. La calibración usa 10 vidas por semilla; las 30 vidas por semilla se miden solo con la configuración elegida. Si ninguna combinación cumple, se PARA y decide el autor; no se añaden más parámetros.

**Lo que no se calibra nunca:** el tamaño del mapa, el número de manchas, el comportamiento de los lobos, el día y la noche, las necesidades, la observación ni las acciones. Están fijados en esta especificación.

**Comprobaciones del piloto, además:**

- que el mundo corre a menos de 1 ms por paso, sin dibujo;
- que es determinista: la misma semilla da la misma vida;
- las medidas de la sección anterior en main, con su variabilidad entre vidas, para fijar tamaños, márgenes y potencia.

**La congelación.** Con los dos valores elegidos, la especificación (este documento, el Perfil y la configuración del mundo) se congela en un commit, con su hash anotado en la HOJA, antes de medir ninguna rama con mecanismo. Después no se toca.

## Implementación, semillas y referencias

Un módulo de Python propio, sin dependencias nuevas, construido en paralelo por un agente en su propia carpeta, con el adaptador y el Perfil como cualquier otro mundo de IdA.

**Implementación:**

- un entorno propio en `ida/mundos/pradera/` (el mundo, el adaptador y el Perfil), sin dibujo ni ventanas, con el número aleatorio de cada vida sacado de su semilla; sin recorrer el mapa entero en cada paso: las bayas de un arbusto se calculan solo cuando se miran, a partir del paso en que se comió por última vez (como mucho 5, más una cada periodo de reposición transcurrido), y los ríos se generan una vez por vida;
- el cuerpo de cuadrícula existente, sin cambios en la base del framework (D20: la base no nombra ningún mundo);
- tests propios: la generación determinista, la reposición de las bayas, el movimiento y el ataque de los lobos, el ciclo del día y las necesidades;
- con la pradera añadida, la equivalencia de los demás mundos debe salir idéntica (no toca nada de ellos);
- mientras otro agente mide, solo sus propios tests; la suite completa, cuando nadie mida.

**Semillas:**

- desarrollo y piloto: 31–33;
- un bloque reservado para la medición del mecanismo en el cierre de la fase 2, por fijar al congelar: el siguiente libre a partir de 6000, comprobado con el escaneo de semillas.

**Fuera de esta versión** (para más adelante): las ovejas, como presas que se mueven; esconder comida (la prueba de la fase 3); el mapa a partir de un paisaje real; las estaciones.

**Referencias** (verificadas el 19/12/2026):

- Charnov, E. L. (1976). Optimal foraging: the marginal value theorem. *Theoretical Population Biology*, 9, 129–136.
- Lima, S. L. y Dill, L. M. (1990). Behavioral decisions made under the risk of predation: a review and prospectus. *Canadian Journal of Zoology*, 68, 619–640. doi:10.1139/z90-092.
- Laundré, J. W., Hernández, L. y Altendorf, K. B. (2001). Wolves, elk, and bison: reestablishing the «landscape of fear» in Yellowstone National Park, U.S.A. *Canadian Journal of Zoology*, 79, 1401–1409. doi:10.1139/z01-094.
- La actividad crepuscular de los lobos: Kohl y otros (2018), en Yellowstone, el riesgo para los alces sigue el patrón crepuscular de los lobos (*Ecological Monographs*); Kirilyuk, Kirilyuk y Minaev (2021), picos de movimiento crepusculares en lobos con collar GPS (*Nature Conservation Research*, 6(4), 95–109). Matiz: en otras poblaciones los lobos son sobre todo nocturnos (Merrill y Mech, 2003, *Wildlife Society Bulletin*, 31(4), 947–960).
- Raby, C. R., Alexis, D. M., Dickinson, A. y Clayton, N. S. (2007). Planning for the future by western scrub-jays. *Nature*, 445, 919–921. Para la fase 3.
