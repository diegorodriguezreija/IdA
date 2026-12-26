# Encargo 79 · Predicciones y lectura fijada antes de medir la parte B

Opus, 26/12/2026. Escritas antes de medir la parte B con las semillas 48 y 49. Para probar el guion solo se usó la semilla 7 (6 vidas por tarea, sin interpretar). De ahí sale un dato de mecánica: en MiniGrid los compromisos de C duran 1 o 2 decisiones forzadas, porque la meta deja de lindar con lo no visto al acercarse.

## Cómo se mide (lo que el encargo deja abierto, fijado aquí)

- **Semilla 48:** azar de vida `Azar(48).derivar(10000 · linaje + vida)`, con los linajes 1–20 (la convención del arnés, `herramientas/arnes/medicion.py`). Plazo lógico 40 y herencia. MiniGrid y la pradera, en Windows. KeyRoom-S5 y Room-Monster-15x15, en WSL. Un proceso en cada sitio.
- **Vidas que cuentan:** por linaje, la media de las vidas 1–20 y 81–100 juntas (40 vidas). En la pradera, las 31–50. Cada ventana se informa también por separado.
- **IC 95 %:** t de Student de la diferencia emparejada por linaje (`ic95_emparejado` del arnés), con 20 linajes.
- **Mejora sobre R:** el límite inferior del IC de (variante − R) en éxito es mayor que 0. Si R pasa del 90 % de éxito en esa tarea, se mira en pasos: el límite superior de (variante − R) es menor que 0.
- **«Baja más de 5 puntos» o «más de 100 pasos de pradera»:** la media de la diferencia (variante − R) es menor que −5 puntos de éxito o que −100 pasos vividos. Se juzga con la estimación puntual, no con el límite del IC, y el IC se informa al lado.
- **Prueba de paciencia:** la media de (variante − R) en UnlockPickup o en KeyCorridorS4R3 es menor que −5. Si pasa, la variante no vale.
- **Frente a V (añadido):** si el límite inferior del IC de (variante − V) en éxito es menor que −5 en alguna tarea de desarrollo, la variante no vale.
- **Retornos inútiles (añadido):** son los actos «ir:<clase>» hacia una clase que ya estuvo contigua o debajo en un latido anterior de esa vida y que no sirvió de nada. No sirvió si en ningún latido en que estuvo contigua o debajo bajó el impulso ni cambió lo que se lleva. Se miden también las casillas que se mueve con esos actos y cuánto crece con ellos la distancia a la frontera. «Lo reduce a la mitad» en una tarea si la media por linaje del % de actos que son retornos inútiles es como mucho la mitad de la de R. Si I, C e IC no lo reducen a la mitad, se dice, aunque suba el éxito. V no tiene actos «ir:», así que en V no se mide.
- **Entre las que valgan,** se elige la más simple en el orden I, C, IC, salvo que otra la supere en alguna tarea de desarrollo con el IC de la diferencia emparejada entre las dos por encima de 0.
- **Semilla 49:** la elegida frente a R en las tres tareas de desarrollo y en Room-Monster. Se confirma si mejora a R en al menos 2 de las 3 de desarrollo, con la misma regla, y no baja más de 5 puntos (media) en Room-Monster.
- **Cómo leo las variantes** (detalle en el docstring de `herramientas/exploracion.py`):
  - **I:** la frontera alcanzable decide la novedad de «recorrer». Vale 0,25 (0,5 × apertura de 0,5) si hay frontera y 0 si no. No se divide por las veces ni se reduce a la mitad con el cansancio. El descuento `CANSANCIO × cuenta` sigue igual para todos los actos.
  - **C:** la frontera fijada es la más cercana del latido en que el Tribunal elige «recorrer». «Aparece una clase que no estaba a la vista» se compara con el latido anterior. «Recibe daño» es que baje la vitalidad. «Empieza a apretar» es una necesidad nueva entre las que pasan de `APRIETA`.

## Predicciones

| | Probabilidad |
| --- | ---: |
| **I** vale (con todas las reglas, también la de V) | 30 % |
| **C** vale | 15 % |
| **IC** vale | 25 % |
| Ninguna vale | 50 % |
| I mejora a R en FourRooms | 50 % |
| I mejora a R en MultiRoom-N2-S4 | 35 % |
| I mejora a R en KeyCorridorS4R3 | 25 % |
| I o IC bajan más de 5 puntos en KeyCorridorS4R3 (falla la paciencia) | 35 % |
| C, solo, mueve el éxito menos de 3 puntos (media) en las tres de desarrollo | 60 % |
| Alguna de I, C o IC reduce los retornos inútiles a la mitad en al menos 2 de las 3 de desarrollo | 25 % |
| La elegida, si la hay, queda más de 5 puntos por debajo de V (límite inferior) en alguna de desarrollo | 45 % |
| Si hay elegida, se confirma con la semilla 49 | 55 % |

**Por qué.**

- **I** mantiene a «recorrer» por encima de los demás actos mientras quede frontera, porque la novedad ya no se gasta. Eso ayuda donde la meta no está a la vista (FourRooms). En las cadenas largas puede distraer de la llave y la puerta.
- **C** apenas cambia nada si los compromisos son tan cortos como en la prueba de humo.
- **Los retornos inútiles** vienen de «ir:cosa», que gana por su Q aprendido y no por la novedad. Ni I ni C tocan ese Q, así que espero que bajen poco.
