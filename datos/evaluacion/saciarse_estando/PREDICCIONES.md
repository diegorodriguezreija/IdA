# Encargo 101: puertas y predicciones, antes de medir

01/01/2027. Rama `nucleo/saciarse-estando`. Se sube antes de gastar la semilla 7125.

## Puertas (fijadas en el encargo)

- **A. Apagado:** conducta idéntica en los mundos actuales y pytest completo en verde. **Encendido:** idéntica también en la pradera, la pradera 2 y Crafter.
- **B. Prado solar** con manual, D24 y S3 apagado. Semilla 7125, 24 linajes de 10 vidas, cuentan las 6-10, apagado («base») contra encendido («estando»), los dos con el adaptador nuevo. Pasa si el límite inferior del IC del 95 % de la diferencia en pasos es > 0 **y** la media encendida supera 850 pasos.

Plazo lógico 40, 0 latidos cortados, linajes pareados, 10 000 remuestreos por linaje. Cada paso es un `env.step`. Entre vidas pasan solo las pistas.

Además, sin puerta: parte del tiempo al sol con la batería por debajo de 50, comparada con la parte del mapa que está al sol en esos mismos pasos (de las casillas pisables y de todo el mapa), con todos los pasos y solo con los de día.

## Lo que ya se sabe (ensayo de desarrollo, semilla 31, 6 linajes de 4 vidas, cuentan las 3-4)

463 → 565 pasos, +102 [66; 138]. Con la batería por debajo de 50, al sol el 39 % → 59 % del tiempo (solo de día, 74 % → 94 %). Todas mueren sin batería.

Techos calculados con las reglas del mundo, con la batería a 100 al nacer: quieta y siempre al sol, sin suspenderse, 1118 pasos; lo mismo pero andando toda la noche, 557.

## Predicciones

- **Autor:** encendido pasa de 1000 pasos.
- **Implementador:** B **no pasa**. La diferencia será positiva (límite inferior > 0, en torno a +100), pero la media encendida quedará en torno a 565. De noche, `RecordarComida` la lleva hacia el sol que recuerda y que ya no está, y andar gasta más del doble que estar parada. Olvidar lo que se mueve y dormir para ahorrar quedan fuera de este encargo.
