# IdA · Estado del proyecto

**Actualizado:** 27/12/2026 (versión 17, **cerrada: el proyecto está en pausa**). Para retomarlo, empieza por `docs/CIERRE_2026-12-27.md`: corrige y completa lo que aquí queda como estaba el 26/12.

**Qué documento manda:** este, en el orden de trabajo y el estado; `docs/DISENO_COMPONENTES.md`, en el diseño; los informes y los datos, en las cifras. `HOJA_DE_RUTA.md` y `RESULTADOS_VIGENTES.md` no recogen todavía la v2.

## Objetivo

Un núcleo bioinspirado que aprenda de las consecuencias y sirva en mundos distintos, sin nada hecho a medida de uno. Orden de prioridades: avance real, generalidad, honestidad y rapidez.

## Decisiones de Diego (26/12)

- **Lo que debe sobrevivir es el linaje o la especie.** Una mala primera vida no es un fracaso: no basta para descartar nada. Si ya la primera es buena, cuenta a favor y se informa aparte.
- **Competente en más mundos antes que el mejor en unos pocos.** El examen cuenta tipos de mundo, no tareas. No cambia los veredictos del 25/12 ni las reglas del 79.
- **Competente:** el límite inferior del IC llega al menos a un tercio del camino entre el mejor control (azar o sin aprender) y el techo. En mundos sin techo, el listón se fija antes de medir.
- **Estrategias propias de un tipo de mundos: permitidas** si se activan por algo que IdA percibe, se escriben antes de medir, mejoran en dos mundos nuevos con esa propiedad y no pierden más de 5 puntos en otros dos sin ella. Pendiente: que A2 reforme D18 y D22. La v2 hoy no monta estrategias de un mundo, solo sus sensores.
- **Quién elige:** nosotros ofrecemos, el individuo elige y el linaje hereda la preferencia.
- **Extinción (aparcada el 26/12 por la tarde):** si un linaje pasa cierto número de vidas seguidas sin lograr nada, se extingue y empieza otro con un individuo 0 distinto y sin herencia. Primero solo se mide. Siempre se informa de cuántos se extinguieron.
- **Prioridad:** ver pronto `minimo`, Snake, ajedrez y Crafter.

## Dónde estamos

Candidato congelado: etiqueta `congelado-2026-12-25`. La v2 está en `main` (fa6c2524) con el 80, el 82 y el 84, apagada por defecto.

Examen del 25/12, porcentaje de éxito en las vidas 81-100:

| Tarea | IdA nueva | IdA anterior (mejor) | Sin aprender | Mejor azar |
| --- | ---: | ---: | ---: | ---: |
| River-Narrow | 39,3 | 5,8 | 21,8 | 15,3 |
| MazeWalk-9x9 | 86,5 | 100 | 49,3 | 69,8 |
| LockedDoor | 98,8 | 0 | 68,0 | 61,3 |
| Corridor-R3 | 3,8 | 24,3 | 6,8 | 2,3 |

A (supera al azar), B (es porque aprende) y C (sobrevive): cumplidas, aunque solo Corridor ponía a prueba C. D: no evaluable. E (supera a la anterior): **no** cumplida.

**Foto de partida (26/12, código del 84, semilla 7044, 20 linajes, vidas 21-40). La v2 todavía no es competente en ningún mundo con techo:**

| Mundo | v2 | Mejor control | IdA anterior sin herencia | Techo | Camino recorrido (listón: 33 %) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Pradera, pasos | 1081 | 673 | 484 | 2308 | 25 % |
| Snake, comidas | 2,57 | 0,17 | 1,19 | 63,3 | 4 % |
| `minimo`, latidos | 74 | 74 | 879 (con ayudas del mundo) | 995 | 0 % |
| Crafter, latidos (Score) | 186 (0,78 %) | 175 (0,95 %); azar, 166 (1,32 %) | 198 (0,70 %) | – | Sin listón fijado |

Hitos:

| Hito | Estado |
| --- | --- |
| 1 | Cumplido y confirmado |
| 2 | **Parcial.** Room-Monster: +13,5 sobre «sin aprender», donde se pedía +15. Pradera: 1050 pasos frente a 442 de la IdA anterior sin herencia, +608 [509; 706], ya con el sueño arreglado |
| 3 | **Parcial.** KeyCorridorS3R2: 92, donde se pedía 40. Que planificar aporte no está demostrado |

## Qué sabemos

| Afirmación | Apoyo |
| --- | --- |
| Aprende el **linaje**. Que aprenda el individuo no está demostrado en la v2 | Sin herencia menos «sin aprender»: River-Narrow +5,5 [0,2; 10,8], al límite; en las otras tres, el IC incluye el 0. El control no es limpio: «sin aprender» hereda el miedo |
| La mente aporta, no solo el cuerpo | Sin `ir` ni `recorrer`, IdA / sin aprender / azar: DoorKey 72 / 42 / 16; KeyRoom 94 / 73 / 44. Aprender suma 31 y 21 puntos (M1) |
| En las tareas fáciles, el cuerpo tapa a la mente | Con el cuerpo completo, el azar logra 93 y 84 en esas dos (M1) |
| En LockedDoor, la mayor parte de la ventaja viene de tener actos nuevos | De los 98,8 puntos de ventaja sobre la anterior, 61,3 los logra ya el azar con esos actos |
| Explora peor que la anterior solo en MazeWalk y Corridor, por lo medido hasta ahora | En desarrollo, v2 y anterior: FourRooms 88,4 y 87,6; MultiRoom-N2-S4 97,6 y 0,2; KeyCorridorS4R3 30,4 y 0 (79, 20 linajes, semilla 48). La causa en Corridor sigue sin demostrarse |
| Ninguna forma de explorar de las probadas sirve en todos los mundos | Novedad del destino: KeyCorridorS4R3 +8,0, FourRooms −42,6. Compromiso: FourRooms +6,0. Las dos pierden más de 400 pasos en la pradera, sin diagnosticar |
| No puede actuar donde el mundo no registra un cuerpo | En `minimo` solo espera: 21-33 latidos (M2). En Snake, 13 latidos y 0 puntos; en ajedrez, ninguna jugada en 1000 latidos (M5) |
| En Crafter, el linaje aprende a beber y vive algo más, pero pierde logros, sobre todo dormir | Completa frente a sin herencia: 192 y 175 latidos; 1,82 y 2,51 logros. Score 0,85 %, por debajo del azar de su cuerpo (1,27 %). Muere sobre todo por zombis en la primera noche (el riguroso, 16 linajes, semilla 7020) |
| Con el repertorio general (80), la v2 aprende Snake y supera al azar en `minimo` | Código de Opus con el sueño arreglado, 16 linajes, 60 vidas, semilla 7036. Snake: 2,4 comidas por vida frente a 0,15 del azar. `minimo`: 81 latidos frente a 68, justo en el listón del 20 %; en la primera vida, 102 |
| Cuánta curiosidad conviene **depende del mundo** | Sobre el 84, no heredar el recuento de novedad da KeyCorridorS3R2 +14,0 [8,8; 18,8], pero Room-Monster −16,6 [−21,8; −12,1] y −9,2 [−13,8; −4,6] (40 linajes, dos semillas). Con tope de una vez, Room-Monster −11,6 [−17,1; −6,5]. Callarla en apuros salva Room-Monster (+1,0) y pierde la mejora de KeyCorridor (+3,5) (M15) |
| En Crafter, la herencia gradual retrasa la pérdida, no la evita | Mesa, vidas 21-40: hoy 8 %, gradual 39 %, sin novedad heredada 29 %, las dos 49 %; esta última baja al 36 % a 120 vidas. Sin herencia, 53 % (semilla 7035). A igual experiencia heredada, casi lo mismo con mezcla que sin ella |
| En ajedrez, sin la ayuda del sensor, aprende a cuidar el material, pero no a ganar | Prototipo, nivel 1: material −8,5 frente a −15,2 sin aprender y −25,2 del azar. Una victoria en 320 partidas. Puntos: +5,3 [1,7; 8,9] sobre sin aprender, y se pedían 10. Heredar ayuda: +5,8 de material [4,3; 7,2] («nada es verdad», 16 linajes, semilla 7010) |
| En Crafter, si el cuerpo ofrece fabricar, el linaje lo pierde al heredar | Mesa, vidas 21-40: IdA 8 % (50 % en la vida 1), sin herencia 53 %, sin aprender 59 %, azar 38 %. Score 1,80 / 3,91 (sin aprender) / 2,49 (azar). Sin la novedad heredada, 29 %. Fabricar no alivia ninguna necesidad ni alarga la vida todavía (prototipo, 16 linajes, semilla 7035) |
| En ajedrez, aunque ganar alivie una necesidad, no busca el mate | Victorias 1,9 % contra el nivel 0. Jugó 6 de 121 mates en una jugada: para ella, un mate y un jaque cualquiera tienen el mismo nombre (prototipo, semilla 7010) |
| La herencia gradual ayuda en mundos de supervivencia y **hunde MiniGrid** | Auditoría del riguroso, semilla 7034. Pradera: +153 [−16; 322]; con las dos semillas, +195 [66; 324], y a 142 vidas ya no se demuestra. Crafter: logros de 1,87 a 2,47. UnlockPickup: de 99,7 % a 39-74 %; KeyCorridorS4R3: de 22,7 % a 7-12 %. Vivir más no es ir mejor donde llegar a la meta acaba la vida |
| En Crafter faltaba un motivo para fabricar, y la novedad heredada también estorba | Con un premio artificial grande (0,5) la primera vez que fabrica cada cosa, y sin heredar la novedad: mesa 52 % en las vidas 21-40 y 79 % [68; 88] en las 101-120. Con el premio pequeño (0,12), 35 %. No vive más («nada es verdad», 16 linajes, semilla 7035) |
| En la pradera, heredar de quien llega al tope (3000) ayuda mucho, pero la mejora no se acumula | Hijos con la herencia que él recibió: 651 pasos; con la que él deja: 1120. Diferencia +469 [277; 678]. Descendientes 7-12: 1153 (M7) |
| Un motivo que se sacia, como el hambre, hace que fabrique sin señalarle las recetas | Sobre el 84. Crafter: mesa de 36 a 93 %, +57 [48; 65]; espada de 1 a 17 %; no vive más, bebe menos y sigue sin dormir. Pradera: +10 [−176; 192], sin demostrar que no perjudique. Pasa los juguetes del botón y de las setas. Defecto: en la pradera, el 32 % de los premios sigue a actos que no causan el efecto («nada es verdad», semillas 7041 y 7043) |
| El linaje acaba por no probar nada nuevo | En el juguete, tras 30 vidas casi nunca prueba una clase desconocida; en la primera vida, entre el 70 y el 85 % muere envenenada. El miedo va por nombre: una clase nueva nace siempre inocente |

## Debilidades conocidas

- **Sueño (82):** arreglados tres errores: dormir siempre parecía nuevo, a menudo no se aprendía, y con hambre crítica la mente elegía actos con el cuerpo dormido. El error ayudaba: la pradera baja de 784 a 600 pasos, −184 [−366; −3] (40 linajes, semilla 7033), con más muertes por agotamiento (133 → 213). El cansancio del sueño se retira: no pasó su puerta.
- **El cuerpo agotado se duerme (84): arreglado y confirmado.** Pradera, 40 linajes, semilla 7039: 712 → 1050 pasos, +338 [197; 479]; linajes por debajo de 400, de 18 a 0; muertes por agotamiento, de 149 a 0. A cambio, más muertes por lobo dormida (44 → 81). Lo repiten el riguroso (+468 [262; 674]) y A1. En Crafter casi no actúa y no recupera el dormir que se pierde al heredar.
- **IdA recuerda a los lobos y zombis donde los vio por última vez, aunque ya no estén:** en la pradera cree ver uno el 30 % del tiempo y lo ve el 7 %. Olvidarlos no cambia nada claro: +23 [−143; 192] (M14).
- **Dos defectos del adaptador de ajedrez**, arreglados en un prototipo (`contrato=2`): perder material mataba a mitad de partida, y ganar no aliviaba ninguna necesidad. Las cifras antiguas de ajedrez pueden estar afectadas.
- **El cuerpo de la v2 no ofrece fabricar ni colocar**, y en Crafter tocar a un zombi no lo golpea.
- **Heredar o aprender perjudica en varios sitios**, y no se sabe si la causa es común: Corridor y KeyCorridorS4R3 en la v2; Crafter, DoorKey y Unlock en el núcleo anterior.
- **Linajes hundidos:** 10 de 40 viven menos de 400 pasos en la pradera. En M7, 13 de 40 no llegan nunca al tope en 30 vidas y se quedan en unos 310.
- **Constantes frágiles** (medido antes de F, W y B): subir γ de 0,97 a 0,985 baja UnlockPickup 70,5 puntos; subir λ de 0,8 a 1, 62,5.
- **Pendiente para otra versión:** `Organismo._dormir` despierta a la mente leyendo `peligro`, que calcula el adaptador. Solo actúa donde el mundo no informa del sueño, como `minimo`.
- **Límites declarados:** los recuentos heredados crecen sin tope y apenas aprende a temer algo que antes era inofensivo.
- **Deriva del arnés:** cada pieza aceptada pasa a ser la nueva referencia, y pueden acumularse pérdidas pequeñas. Falta una referencia fija.

## Qué se está haciendo

| Encargo | Quién | Estado |
| --- | --- | --- |
| 79 · Explorar por lo que falta por ver | Opus | **Cerrado.** Ninguna variante vale. Rama `diagnostico/exploracion` |
| 80 · Repertorio general de actos | Opus | **Cerrado.** 2758 tests bien, Room-Monster incluido |
| 81 · Medidor del mapa de cobertura | Neon | Hecho, en `medicion/mapa-cobertura`. Techos: `minimo` 1000 latidos (con tope 1000), Snake 62,5 puntos en 1000 pasos, pradera 2975 de 3000 pasos |
| 82 · Arreglo del sueño | Neon | **Cerrado.** Se quedan los cambios 1, 2 y 4 |
| Auditoría de la herencia gradual | El riguroso | **Hecha:** no se adopta |
| Prototipos: arreglo del ajedrez, y fabricar y colocar en Crafter | «Nada es verdad» | Hechos. Falta revisión de A2 |
| Crafter: ¿falta un motivo o falla la forma de aprender? | «Nada es verdad» | **Hecho:** las dos cosas |
| 84 · El cuerpo agotado se duerme | Opus | **Cerrado: se queda** |
| Foto de partida del mapa | Opus | **Hecha.** Rama `medicion/foto-de-partida` |
| 86 · Los fallos que encontró Carbono | Opus | Esta noche. Falta la revisión de A2 para adoptarlo |
| 85 · Fabricar en Crafter y ajedrez corregido | Opus | Construido. 2782 tests bien y 1 por actualizar. Falta la revisión de A2 |
| Auditoría a fondo del núcleo v2 | Carbono (Gemini) | **Hecha:** cinco bloques de fallos; A1 confirma tres. Ninguno lo causa el 84 |
| Un motivo general: provocar efectos nuevos | «Nada es verdad» | Pasa su puerta sobre el 84. Falta resolver las coincidencias y la revisión de A2 |
| 83 · Curiosidad no heredada, o con tope de una vez | – | **No se lanza:** no pasaría su regla en Room-Monster |
| Lista privada del segundo examen | Neon | Cerrada: 11 tareas, 6 familias, SHA-256 `52a1863a10f8…`. Falta el filtro de azar y techo |

## Hoja de ruta

1. **Explorar** (79): cerrado sin cambios. Corridor se retoma tras el mapa, con tareas que reproduzcan el fallo.
2. **Arreglar el sueño** (82, hecho) y **que el cuerpo agotado se duerma** (84). Después, pasar la versión nueva a `main`.
3. **Actos para cualquier mundo** (80): `minimo`, Snake y ajedrez.
4. **Un motivo para provocar efectos nuevos** (prototipo) y **cuánta curiosidad en cada mundo**: candidata a rasgo de la personalidad que el linaje selecciona.
5. **Fabricar y colocar en Crafter; arreglar el ajedrez.** Prototipos hechos y revisados por A2.
6. **Mapa de cobertura** (medidor del 81): en cuántos mundos es competente. Snake, sin la ayuda del adaptador.
7. **Planificador**, con Crafter como mundo principal.
8. **Segundo examen, por tipos de mundo.** La lista actual solo tiene MiniGrid y MiniHack: harán falta mundos más distintos.
9. **Informantes:** fuentes cuya fiabilidad se aprende. Primero, otra IdA o un consejero que a veces miente; un LLM, al final y en mundos que no conozca.

Las piezas entran **de una en una**, cada una con su medida. Aparcadas: la extinción y la herencia gradual, que se revisa después del 84. Después: detectar que algo no funciona y cambiar, estrategias propias de un tipo de mundos, y selección entre linajes (supera a no seleccionar en 4 de 5 comparaciones, pero a copiar al azar solo en 1 de 5).

## Descartado: no volver a proponer sin un dato nuevo

- Paso al azar que evita paredes: KeyCorridorS4R3 bajó unos 15 puntos con dos semillas.
- Las variantes de exploración del 79 (novedad del destino, compromiso y las dos juntas) como cambio para todos los mundos. Solo valen como hipótesis nueva para un tipo de mundos, con otras semillas.
- Premiar cada efecto nuevo con un extra que baja con las repeticiones, sin saciarse: en el mundo de juguete, IdA pulsa botones hasta morir de hambre (llega viva el 1,5 % de las vidas, frente al 99,5 %).
- Heredar «preguntas» en vez de valores: 49 frente a 100 de la herencia normal en UnlockPickup (M3).
- Miedo a las puertas y extinción heredada de «recorrer» como causas de Corridor (M4).

## Aparcado: pocas pruebas, se puede retomar

- Miedo por encuentro: −6,0 [−13,4; +1,4], una semilla, antes de F, W y B.
- Transmitir según el éxito del padre: empeora la pradera (−151 [−261; −42]); en DoorKey→UnlockPickup, +29,5 [−1,3; +60,3].
- Persistencia en la pelea: premisa refutada; el mecanismo no se midió.
- Descriptores de apariencia: nunca se midieron.
- Valor con confianza, alivio de amenaza y no cansarse al golpear: sin informe en el repositorio.

## Cambios acordados para el próximo examen

- «Sobrevive» solo cuenta donde el azar muera al menos el 20 % de las veces.
- «Es porque aprende» se compara con el control más fuerte.
- Separar cuerpo y mente al comparar con la IdA anterior.
- Subir antes de medir el hash del protocolo, las predicciones y el sorteo.

## Tareas y semillas

- **Gastadas:** River-Narrow, MazeWalk-9x9, LockedDoor y Corridor-R3. Solo para diagnóstico, nunca para ajustar.
- **Publicadas, ya no sirven de examen:** River, River-Monster, ExploreMaze-Easy, CorridorBattle y HideNSeek.
- **Semillas para medidas nuevas: del 7000 al 7099, en orden.** No aparecen en ningún documento ni nombre de fichero de datos del repositorio. Asignadas: 7000-7005 (M6), 7010 (prototipo del 80), 7020 (Crafter), 7030 (M7), 7031 (81), 7032 (M8 y M9), 7033 (82) 7034 (confirmar M8) y 7035 (Crafter con fabricar). También la 7036 (comprobar el 80) y la 7037 (M11). Asignada la 7038 (83). Asignada la 7039 (84). La 7040, usada en parte por A1; la 7041, para el motivo. De la 7050 a la 7059, para la auditoría PRO. La 7042, del riguroso (84). La 7043, para el juguete de las setas; la 7044, para la foto de partida; de la 7045 a la 7048, de A1. La 7049, de A1; la 7060 y la 7061, para el 86. La 7062, para la prueba de la fruta; la 7063, para los linajes largos. La 7064 y la 7065, del auditor (pradera); de la 7066 a la 7069, de A1. De la 7070 a la 7077, del 87; la 7078, de «nada es verdad» (motivo). **La siguiente es la 7079.** A1 asigna una por encargo y la apunta aquí.
- **No usar ninguna otra**, salvo la 49, que quedó sin usar en el 79. La 48 ya se usó con el núcleo anterior; no afecta al 79, que compara variantes de la v2.
- **Prohibidas por el arnés** (`paradas.toml`): 63-68, 89-92, 125-134, 3000-3009, 3100-3119, 4000-4009, 5070-5189, 6000-6019, 6100-6109 y 6200-6219.
- Los nombres de las retenidas y de la lista del segundo examen no se comparten con nadie que diseñe o construya. Neon conoce la lista y dos de las retenidas.

## Quién es quién

| Papel | Hace |
| --- | --- |
| Diego | Autor y director: decide, lanza y fusiona |
| A1 | Coordina, contrasta y mantiene este documento |
| A2 | Diseña y revisa. Nada cambia en el núcleo ni en la medición sin su visto bueno |
| Opus | Construye y diagnostica |
| Neon | Mide y custodia lo privado. Es el único con otro modelo: sirve de contraste independiente |
| El riguroso | Audita lo que damos por demostrado |
| «Nada es verdad» | Cuestiona las bases |
| Equipo anterior | Conoce la IdA anterior |

A1, A2, Opus, los consultores y el equipo anterior comparten modelo: que coincidan **no** es una confirmación.

## Mediciones de A1 sin informe en el repositorio

Diagnósticos rápidos con el candidato congelado. Orientan, pero no deciden nada sin repetirse.

| Clave | Condiciones |
| --- | --- |
| M1 | 16 linajes (301-316), semilla base 33, 60 vidas; cuentan las 41-60. Sin IC calculado |
| M2 | `minimo`, semillas 33-44, una vida sin herencia por semilla, tope de 1000 latidos |
| M3 | Como M1, en UnlockPickup. Sin herencia: 25 |
| M4 | Corridor-R3, 20 linajes, vidas 2-10. «Recorrer» es el 32-34 % de los actos con o sin herencia y peligro; daño aprendido a las puertas, 0 |
| M5 | Snake simulado y ajedrez, semillas 33 y 34, una vida, tope de 1000 latidos |
| M6 | Crafter sin manual, mapa nuevo en cada vida, 6 linajes (semillas 7000-7005), 40 vidas, tope de 1000 latidos. Sin IC calculado |
| M7 | Pradera, 40 linajes, 30 vidas, semilla 7030. En los 27 con alguna vida al tope, 10 hijos con cada herencia, en los mismos mapas |
| M8 | Pradera, 24 linajes, 30 vidas, semilla 7032. La herencia nueva es la vieja más una parte de lo que cambió el individuo: todo (hoy), 0,2 fijo, o 0,6 × pasos / 3000 |
| M9 | Como M8, con el sueño arreglado y sin el cansancio que pide A2 |
| M10 | Ablación `familiaridad`, semilla 7032. 20 linajes y 40 vidas (KeyCorridorS3R2, 16 linajes); cuenta la segunda mitad. Pradera, 24 linajes y 30 vidas; cuentan las 21-30 |
| M11 | Hoy, sin heredar el recuento y con tope de una vez. 20 linajes, 40 vidas, semilla 7037; cuentan las 21-40. Con tope menos hoy: KeyCorridorS3R2 +13,2 [8,0; 18,8]; Room-Monster −5,0 [−12,0; 1,5] |
| M12 | Pradera, semilla 7032. 24 linajes: el arreglo da −197 [−392; −19] frente al congelado; no heredar la novedad no lo recupera (−35 [−265; 183]). 12 linajes, recompensa media de cada sueño: −0,022 sin el cambio 4 y −0,041 con él; negativa en el 23 % y el 40 % |
| M13 | Pradera, 24 linajes, 30 vidas, semilla 7032, sobre los cambios 1, 2 y 4 del 82; cuentan las 21-30 |
| M14 | Pradera, 24 linajes, 30 vidas, semilla 7046, código del 84 |
| M15 | Código del 84, 20-40 linajes, 40 vidas, semillas 7045 y 7047; cuentan las 21-40. Exploratorio |
