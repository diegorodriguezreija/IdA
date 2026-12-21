# Pradera 2: especificación (cambio sobre la pradera 1)

21 dic 2026 · @Diego

## Qué es y para qué sirve

La pradera 2 es la pradera 1 con un solo cambio: IdA nace en su hogar, junto al río y a una mancha de bayas madura que no se repone. Sirve para medir dos cosas a la vez: que la memoria la lleva de vuelta al agua y a la comida que conoce, y que la exploración le descubre manchas nuevas antes de que la del hogar se agote.

- **Regla ecológica:** una cría no nace sola lejos del agua. Nace en el territorio natal, junto a recursos, y amplía su mundo a partir de ahí con excursiones de ida y vuelta (forrajeo desde un lugar central).
- **Por qué no se repone la mancha del hogar:** en la naturaleza, cada mancha da fruto durante una temporada. La vida de IdA dura unos días, mucho menos que una estación, así que la mancha del hogar está al final de su temporada: alimenta los primeros días y después obliga a buscar.
- **Relación con la pradera 1:** la pradera 2 sustituye a la 1 como la pradera del proyecto, para la memoria, la exploración y la anticipación (paso 4 de la fase 3: esconder comida). La pradera 1 queda congelada como registro: conserva sus resultados, la puerta del paso 1 de la fase 3 se juzga en ella como está escrito, y después no se mide nada nuevo en ella. Las pruebas de la búsqueda fuera de la pradera van a mundos que no hemos diseñado (FourRooms, KeyCorridor).

## Lo que cambia: el nacimiento y el hogar

Solo cambian el punto de partida y la mancha del hogar; todo lo demás es la pradera 1 congelada.

1. **La mancha del hogar.** La generación la coloca primero, en la orilla fértil: 5 arbustos (el máximo de la especificación), cada uno lleno (5 bayas), 25 bayas en total. No se repone nunca: un arbusto vacío queda sin bayas el resto de la vida. Se ve igual que cualquier otra mancha; nada le dice a IdA que es su hogar.
2. **Las demás manchas.** Después se colocan las otras, con las reglas de la pradera 1 (en total, contando la del hogar, entre 16 y 24; el 75 % en la orilla), y se reponen como siempre (1 baya cada 60 pasos). Ninguna a menos de 8 casillas de la mancha del hogar: si se vieran desde casa, no haría falta explorar.
3. **El nacimiento.** IdA nace de día (paso 0), en una casilla de orilla a 4 casillas o menos del agua y de un arbusto de la mancha del hogar, de modo que los dos quedan dentro de su vista diurna (radio 4).
4. **El agua** sigue sin agotarse: la sed nunca obliga a explorar. Lo que obliga es la comida.

## Por qué estos números

Con la mancha del hogar, IdA tiene comida para unos 4 días sin salir, tiempo para 6 u 8 excursiones antes de que el hambre apriete.

- **Gasto de comida por día:** con unos 220 pasos despierta y 80 dormida (lo que pide la energía de la pradera 1), la alimentación baja unas 220/30 + 80/60 ≈ 8,7 unidades al día.
- **Reserva:** 25 bayas del hogar más las 9 unidades con que nace = 34 unidades, unos 4 días (≈ 1170 pasos), y después unos 90 pasos de salud.
- **Excursiones:** con 180 pasos de luz al día, caben una o dos excursiones de ida y vuelta de unos 100 pasos (hasta unas 40 casillas siguiendo el río, barriendo una franja de 9 casillas de ancho con la vista). En 3 días, de 6 a 8 excursiones.
- **Probabilidad de encontrar otra mancha:** quedan entre 15 y 23 manchas, unas tres cuartas partes en la orilla. Con uno o dos ríos de unas 100 casillas y dos orillas, la separación media a lo largo de la orilla es de unas 15 casillas: siguiendo el río, lo normal es dar con una en la primera o la segunda excursión. La validación del mundo (más abajo) lo comprueba antes de medir IdA.
- **Por qué 5 arbustos:** es el máximo que ya permite la especificación; no se inventa un tamaño nuevo. Con 3, el margen bajaría a unos 2,5 días.

## Lo que no cambia

Todo lo demás es la pradera 1 tal como quedó congelada (especificación `3467b9cb`, Perfil `a1dc35cb`, manual `517ecb5a`):

- el mapa de 96 × 96, los ríos con sus vados, la orilla fértil y las zonas áridas;
- los lobos: 3, con su conducta crepuscular, la persecución, el rechazo de lo árido y el mordisco;
- el día de 300 pasos (180 de luz), la vista de 4 casillas de día y 2 de noche, y el sueño;
- las necesidades con sus escalas, la observación y las acciones;
- el Perfil, sin cambios;
- con manual por defecto, y sin manual como variante (para la prueba de la búsqueda cuando toque).

## Medidas

La medida principal es si IdA encuentra comida nueva antes de que se agote el hogar; las puertas y las predicciones se fijan en el diseño de cada paso que use este mundo.

| Medida | Qué es | Qué refleja |
| --- | --- | --- |
| Segunda mancha a tiempo | Proporción de vidas que comen de otra mancha antes de que la del hogar quede vacía | La exploración |
| Duración de la vida | En pasos (mediana y media) | El conjunto |
| Vuelta a casa | Llegadas al río o a una mancha conocida que empezaron con ellos fuera de la vista (la definición de «vuelta a lo recordado» de la pradera 1, ampliada al agua) | La memoria |
| Visitas en vano a lo recordado | Llegadas a un arbusto recordado que lo encuentran vacío, por cada vuelta | La memoria del «cuándo» |
| Excursiones | Número, alcance máximo, casillas nuevas por excursión y repetición de lo ya visitado | La calidad de la búsqueda |
| Causas de muerte | Hambre, sed, agotamiento, lobo | Información |

El registro guarda además, por vida, el paso en que se vacía la mancha del hogar y el paso del primer bocado en otra mancha.

## Validación del mundo antes de medir IdA

Antes de ejecutar IdA, un agente guionizado comprueba que el mundo da tiempo de sobra: si no, se corrige el mundo y no se mide nada.

- **El agente:** nace en el hogar, come y bebe allí, y cada día hace excursiones de ida y vuelta siguiendo la orilla, alternando dirección, sin repetir tramos; vuelve al hogar antes de que oscurezca; cuando encuentra otra mancha, la recuerda y la usa.
- **La regla, fijada ahora:** en al menos el 90 % de las vidas (semillas 31–33, 30 vidas por semilla) come de otra mancha antes de que la del hogar quede vacía, y su vida mediana es de al menos 600 pasos.
- **Si no la cumple:** se para y decide el autor (por ejemplo, la distancia mínima de 8 casillas o el tamaño del hogar). No se calibra nada con IdA.
- **También, como suelo:** el agente aleatorio de la pradera 1, naciendo en el hogar.

## Implementación y semillas

Una sola opción nueva en el entorno de la pradera, sin tocar la base ni la pradera 1.

- **Opción `hogar` en `ida/mundos/pradera/`:** encendida por defecto desde la congelación, porque la pradera 2 es la pradera del proyecto. Apagada reproduce la pradera 1 con vidas idénticas (comprobado con el hash de las semillas 31–33 antes y después), solo para poder repetir sus resultados.
- **Congelación:** esta especificación se sube al repositorio en su propio commit, con su hash en la HOJA, antes de escribir el código; la validación del mundo se ejecuta antes de la primera vida de IdA.
- **Tests:** la mancha del hogar (5 arbustos llenos, sin reposición), la distancia mínima de 8 casillas, el nacimiento (agua y hogar a la vista) y la identidad de la pradera 1 con la opción apagada.
- **Semillas:** desarrollo, 31–33; el bloque reservado para la primera medición con mecanismo se fija en el diseño del paso que la use, el siguiente libre desde 6020.
- **Quién y cuándo:** un agente en su propio worktree, sin medir nada pesado (solo los tests y la validación con el agente guionizado, de segundos).
