# Encargo 96: diagnóstico de S3, predicciones fijadas antes de medir

Escrito el 30/12/2026, antes de usar las semillas 7111 y 7112. Solo se mide: `ida/` no cambia. Guiones: `medir_96.py` y `resumir_96.py`. Pradera 2 con manual y el cuerpo de `main` (el «cuerpo simple»). Plazo lógico 40, 0 latidos cortados. IC del 95 %: 10 000 remuestreos de linajes, pareados por sorteo.

- «base»: D24 y D26. «S3»: base más D25. Entre vidas pasan las pistas y, con S3, `valor_actos` y sus veces.

## Qué se mide

1. **Efecto.** Semilla 7111, 48 linajes de 10 vidas, cuentan las 6-10. Pasos, causas de muerte y cuánto varían los linajes: la desviación típica de sus medias y la que queda al quitar el azar de cada vida.
2. **Acercarse al peligro.** En las mismas vidas.
   - *Lo que pide el encargo:* peligro de la alarma de S1 mayor que 0 y ningún candidato de `huir`, `quieto_o_huir` ni `sobresalto`. El cambio de distancia se da por el paso propio (con la cosa quieta) y total (con lo que se mueve la cosa).
   - *Añadido:* sin peligro percibido y con un susto recordado (D26), el cambio de distancia a aquel sitio y cuántas decisiones van seguidas de un encuentro en 5 pasos. En el ensayo, casi siempre que se percibe el lobo alguien propone huir, y S3 elige a menudo `ir:lobo` hacia el que recuerda.
   - *Comparación:* con S3 casi no se explora, así que «explorar» sale del grupo base; «buscar», de los dos.
3. **Legado envenenado.** Semilla 7112, 24 linajes de 15 vidas; la primera hereda `esperar|sesgo` = +1. *Añadido:* un control igual sin veneno, porque «esperar» también sale por azar y novedad.

## Predicciones

| | A2 | Implementador |
| --- | --- | --- |
| 1. Diferencia de pasos | — | Entre −900 y +300; el intervalo incluye el 0. Más muertes por lobo con S3 |
| 1. Variación entre linajes | — | Con S3, la desviación entre linajes es de 0,8 a 1,4 veces la de base; no se distinguen |
| 2. Peligro sin huida | — | Menos del 0,3 % de las decisiones de S3: hay pocos casos y la sospecha, tal como está escrita, no explica el resultado |
| 2. Peligro recordado | — | `ir:lobo` acerca en más del 65 % de las veces. El conjunto de S3 va seguido de más encuentros que explorar |
| 3. Parte de «esperar» | Menos del 10 % antes de la vida 5 | Menos del 10 % ya en la vida 1, por el cansancio de lo inútil |
| 3. El peso heredado | — | Baja despacio: entre 0,2 y 0,6 tras 15 vidas. El valor pasa a otros actos, como recorrer, y se vive menos que en el control |

**Cómo se lee.** Si la parte de «esperar» sigue en el 10 % o más después de la vida 10, el linaje no sale de la mala costumbre (criterio del encargo). Una diferencia solo se afirma si su intervalo no incluye el 0.

**Ensayo** (semilla de desarrollo 31, 4 linajes de 3 vidas): S3 frente a base, −504 pasos [−1517; +577]. 9 casos de peligro sin huida en 13 428 decisiones de S3. Con veneno, «esperar» es el 7,5 % en la vida 1 (control, 5,7 %) y su peso baja de 1 a 0,77 en 3 vidas. Las 12 vidas de base son iguales a las del encargo 93 con la misma semilla: medir no cambia la conducta.
