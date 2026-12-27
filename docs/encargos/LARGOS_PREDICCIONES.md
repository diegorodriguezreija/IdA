# Linajes largos · Predicciones antes de medir

**Fecha:** 27/12/2026. **Quién:** Claude Code (Opus 5.5), por encargo de Diego para la noche del 26 al 27, después del 86. Comparte modelo con A1, A2 y Opus. Escritas antes de lanzar ninguna medida con la semilla 7063. Antes de subirlas se hizo solo una prueba de humo de los guiones (1 linaje × 10 vidas en Snake y en KeyCorridorS4R3, que no cuentan); las predicciones no se tocaron después.

**Pregunta:** ¿el linaje sigue mejorando o se estanca?

## Protocolo

- Código: `origin/nucleo/sueno-ineludible` tal como está (`5b5897d6`, que solo añade a `17714b5a` un salto de test sin numpy). Sin cambios en `ida/`.
- Medidor del 81 (`herramientas/mapa/`, de `origin/medicion/mapa-cobertura`), con una sola adición en esta rama: cada 10 vidas guarda el tamaño de lo heredado (`tamano_legado`: número de pesos de `valor_actos`, el mayor en valor absoluto y la suma de los recuentos de novedad de `valor_actos_veces`).
- Mundos, por este orden, y condiciones `v2` y `v2_sin_aprender` (las dos con herencia, como en el medidor):
  1. Snake (`simulado=1`), 20 linajes × 200 vidas, tope de 1000 latidos (el del medidor).
  2. Pradera, 20 × 150, tope de 3000 pasos (`--tope-latidos 60000`).
  3. KeyCorridorS4R3, 20 × 150, por el camino del arnés (`crear_mundo` con `contrato=2` y sin manual, `preparar_perfil`, `_ejecutar_vida_real`): `datos/evaluacion/linajes_largos/medir_minigrid_largo.py`.
  4. Crafter, 12 × 120, tope de 1000 latidos.
- Semilla 7063, mismos sorteos en las dos condiciones, plazo lógico 40, 0 latidos cortados. Dos procesos: las dos condiciones a la vez.
- Ningún mundo empieza después de las 8:30. Si no da tiempo a todos, se informa de los que se midieron.
- Métrica por vida: Snake, puntos; pradera, pasos; KeyCorridorS4R3, éxito (en %); Crafter, latidos (y logros por vida, aparte).

## Análisis (fijado antes de medir: `datos/evaluacion/linajes_largos/analizar_largos.py`)

- Media cada 10 vidas, con IC 95 % t entre linajes.
- Vidas 31-50 frente a las 50 últimas: diferencia emparejada por linaje, IC 95 % t.
- Cada linaje: diferencia de medias (50 últimas − 31-50) con IC 95 % normal sobre las vidas. **Sube** si el IC queda por encima de 0, **empeora** si queda por debajo y, si no, **se estanca**.
- Tamaño de lo heredado cada 10 vidas, media de los linajes.

## Predicciones

| # | Mundo | Qué | Predicción |
| --- | --- | --- | --- |
| L1 | Snake | v2, 50 últimas − 31-50 (puntos) | entre +0,0 y +2,0 |
| L2 | Snake | v2, linajes que suben / se estancan / empeoran | 3-10 / 8-16 / 0-4 |
| L3 | Snake | sin aprender, diferencia | entre −0,1 y +0,1; ningún linaje sube |
| L4 | Pradera | v2, vidas 31-50 | 950-1200 pasos |
| L5 | Pradera | v2, 50 últimas − 31-50 | entre −150 y +200, IC incluye el 0 |
| L6 | Pradera | v2, linajes | la mayoría se estanca (12 o más) |
| L7 | Pradera | sin aprender, diferencia | entre −80 y +80 |
| L8 | KeyCorridorS4R3 | v2, vidas 31-50 | 10-40 % |
| L9 | KeyCorridorS4R3 | v2, 50 últimas − 31-50 | entre −15 y +10 puntos, IC incluye el 0 |
| L10 | KeyCorridorS4R3 | sin aprender, diferencia | entre −8 y +8 puntos |
| L11 | Crafter | v2, 50 últimas − 31-50, latidos | entre −10 y +15 |
| L12 | Crafter | v2, 50 últimas − 31-50, logros por vida | entre −0,4 y +0,1 |
| L13 | Todos | v2, suma de recuentos de novedad heredados | crece sin parar, casi en línea recta con las vidas |
| L14 | Todos | v2, número de pesos heredados | crece deprisa al principio y luego se frena |
| L15 | Todos | v2, mayor peso en valor absoluto | llega al tope (2,0) antes de la vida 50 en al menos dos mundos |
| L16 | Todos | sin aprender, lo heredado | 0 pesos y 0 recuentos |
| L17 | Todos | En conjunto | el linaje de la v2 no sigue mejorando de forma demostrable después de la vida 50 en ningún mundo: en todos, el IC de la diferencia incluye el 0 o es negativo |
