# IdA · Protocolo de la prueba final (versión 2, con la revisión de A2)

**De:** A1, 25/12/2026. **Para:** A2 y Neon. **No es para Opus:** nombra las tareas del sorteo. No lo subas al repositorio, que es público; guárdalo fuera de él.

Recoge lo ya acordado en el documento común. Lo que propongo ahora, porque faltaba concretarlo, va marcado con **[NUEVO]**. Nada de esto cambia después del sorteo.

## 1. Qué se congela

- El candidato: `ida/`, `herramientas/` y `tests/` de `dec63319`, sello `fc98c3026e87`. Se fusiona en `main` y se etiqueta.
- El adaptador de MiniHack, el Perfil y todas las constantes.
- **[NUEVO]** Las versiones de Python, `minihack`, `nle`, `gymnasium` y `numpy` del WSL donde se mida, anotadas antes del sorteo.
- Si algo falla durante la medida, no se arregla `ida/`. Antes de calcular A–E, un guion de integridad comprueba, sin mostrar tasas de éxito: 0 latidos cortados; todas las vidas previstas presentes; el sello `fc98c3026e87` al empezar y al acabar; las versiones anotadas; y ningún proceso abortado. Solo un fallo de esa lista, confirmado por A2 y Neon **antes de abrir las cifras de éxito**, permite repetir una vez, con tareas y semillas nuevas. Nada que se descubra después de abrir las cifras invalida la medición.

## 2. El sorteo

Lo hace Diego **después** de congelar y del ensayo. Entran 7 de las 9 tareas; CorridorBattle e HideNSeek no pasaron el filtro.

| 1.º Obstáculos | 2.º Criaturas | 3.º Exploración |
| --- | --- | --- |
| River · River-Narrow · LockedDoor | River-Monster | Corridor-R3 · MazeWalk-9x9 · ExploreMaze-Easy |

- Una por grupo, de izquierda a derecha, y una cuarta entre las que queden.
- Si sale una tarea River, las otras dos River salen del sorteo.
- Si un grupo se queda vacío, su plaza sale de los demás.
- **[NUEVO]** Con papeles doblados y una foto de cada extracción. No se repite por ningún motivo.
- Límite declarado: solo hay una tarea con criaturas, y sale 1 de cada 3 veces: si el primer sorteo da River o River-Narrow, River-Monster queda fuera por ser de la misma familia.
- **El orden no se cambia** (Diego, A1 y A2, 25/12). Empezar por criaturas haría salir siempre River-Monster y, por la regla de familias, siempre LockedDoor. Solo quedarían 3 exámenes posibles y casi no habría sorteo.

## 3. Qué se mide

20 linajes de 100 vidas por tarea y condición. Cada linaje usa una semilla, de 6200 a 6219, igual en todas las condiciones. Cuentan las vidas 81–100; se informan también la 1, las 16–25 y las 41–50. Plazo lógico 40 y 0 latidos cortados.

| | Condición |
| --- | --- |
| 1 | IdA completa, sin manual. **Es la que decide** |
| 2 | IdA completa, con manual |
| 3 | Sin aprender (`nucleo_sin=aprender`), con la defensa innata |
| 4 | Sin herencia |
| 5 | IdA anterior (`nucleo="actual"`, `contrato=2`, sin manual), con herencia |
| 6 | **Añadida el 25/12:** IdA anterior sin herencia |
| 7 | Azar con los actos del cuerpo |
| 8 | Azar con las acciones nativas |

Son 64 000 vidas, o 56 000 si la condición 2 no se mide. La unidad es el linaje; todas las diferencias son emparejadas, con IC 95 %.

La condición 4 y las ventanas distintas de 81–100 son informativas: no deciden ninguna pregunta ni se usan para reinterpretar una.

## 4. Cómo se lee

| Pregunta | Se cumple si |
| --- | --- |
| **A.** ¿Supera claramente al azar? | En 3 de 4 tareas, el límite inferior de la diferencia con el mejor azar pasa de +10 puntos |
| **B.** ¿Es porque aprende? | En 2 de 4 tareas supera a «sin aprender» en +10 puntos o más de media, con p < 0,05 tras Holm sobre las 4 |
| **C.** ¿Sobrevive? | En las 4 tareas, el límite superior del IC 95 % de (muertes de IdA − muertes del azar de referencia para C), en porcentaje de vidas, es menor que +5 puntos |
| **D.** ¿El manual no estorba? | En las 4 tareas, el límite inferior del IC 95 % de (con manual − sin manual) es mayor que −10 puntos |
| **E.** ¿Supera a la IdA anterior? (fijada el 25/12) | Mejor, con el IC por encima de 0, en al menos 3 de 4, y peor, con el IC por debajo de 0, en ninguna |

Precisiones **[NUEVO]**:

- **«El mejor azar»** para A es, en cada tarea, el de más éxito de los dos. **El azar de referencia para C** es el que muere en menos vidas. Se fijan con las medias de cada condición de azar, sin mirar las de IdA.
- **C es una prueba de no inferioridad:** no basta con que no se demuestre que muere más; hay que demostrar que no muere más de 5 puntos por encima. Sustituye al criterio del 22/12, que era más blando.
- **Si el núcleo nuevo no usa el manual en MiniHack,** la condición 2 no se mide y D se declara «no evaluable», no «cumplida».
- **Cada pregunta se informa por separado** como «cumplida» o «no cumplida». No hay nota global ni se compensan unas con otras.
- **p en B:** prueba de permutación de signos emparejada por linaje, bilateral, con 10 000 permutaciones y semilla 0.
- **IC 95 %:** bootstrap emparejado por linaje, 10 000 réplicas, semilla 0, percentiles 2,5 y 97,5.
- **La IdA anterior en E** es, en cada tarea, la mejor de las condiciones 5 y 6.
- **Tareas en el suelo:** si nadie consigue nada, la tarea cuenta como no superada en A, B y E. Las reglas no cambian.
- Donde el azar muera en el 20 % de las vidas o más, se informan también las muertes por 1000 pasos y el tiempo vivido.

## 5. Qué se hace con el resultado

- Se publica entero, salga lo que salga, con las predicciones al lado.
- **Decisión de Diego del 25/12, antes del examen:** suspender no pausa el proyecto. Sustituye a la del 22/12. Si algo suspende, primero se entiende por qué y después se añaden piezas.
- Con A y sin B, no se dice que IdA aprende en tareas nuevas.
- Las cuatro tareas y las semillas 6200–6219 quedan gastadas.

## 6. Predicciones registradas

- **A2, 25/12:** A 50 %, B 55 %, C 70 %; las tres a la vez, 30–35 %. Con el criterio más duro de C, fijado después: C 55 %.
- **A1, 25/12, antes de ver las retenidas:** A 45 %, B 60 %, C 75 %, E 75 %; A, B y C a la vez, 30 %. Con el criterio más duro de C, fijado después: C 65 %; las tres, 25 %.
- **Neon:** las suyas, antes del sorteo.

- **Después de las retenidas (25/12, 19:39), y por tanto no comparables con las de arriba:** A1 baja B a 45 % y las tres a 20 %. Resultado público de las retenidas: PASA, 2 de 3 superan a «sin aprender», pero solo 1 de 3 por al menos 5 puntos; sin retrocesos.

## 7. Ensayo general, antes del sorteo [NUEVO]

- Con el guion definitivo y tareas ya conocidas: KeyRoom-S5 y Room-Monster-15x15, semillas 46 y 47, 2 linajes, 100 vidas y las 8 condiciones.
- Comprueba que:
  - cada condición hace lo que dice; en particular, que las de azar no aprenden ni heredan y que «sin aprender» mantiene la defensa innata;
  - los datos se guardan por linaje y vida;
  - **determinismo:** un mismo linaje y condición, lanzado dos veces, da resultados idénticos byte a byte;
  - **reanudación:** una corrida cortada a mitad y reanudada da lo mismo, byte a byte, que una sin cortar;
  - **análisis:** con datos sintéticos de respuesta conocida, un caso que cumple cada pregunta y otro que no, devuelve las respuestas correctas de A a E;
  - **integridad:** detecta un latido cortado y una vida que falta, introducidos a propósito.
- Con 2 linajes, las cifras no se interpretan.
- Mide el tiempo y estima el total.
- Los guiones de medida, integridad y análisis quedan en un commit antes del sorteo y no cambian después.

## 8. Para Neon

**Dónde van los guiones.** En una carpeta `examen/` en la raíz, en la rama `examen/guiones`, desde `dec63319`. No en `herramientas/` ni en `tests/`, porque cambiarían el sello. Las tareas y las semillas se pasan por la orden: ningún fichero del repositorio nombra las tareas del sorteo.

1. ¿Es medible tal cual? Si algo no lo es, dilo antes de programar.
2. ¿Usa el núcleo nuevo el manual en MiniHack? Compruébalo: dos vidas con manual y sin él, acto a acto.
3. Escribe tus predicciones de A, B, C y E antes del sorteo.
