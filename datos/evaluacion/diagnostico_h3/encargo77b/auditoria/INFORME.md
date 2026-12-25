# Auditoría del cuerpo · ¿qué actos elegidos no hacen nada?

- **Fecha:** 2026-12-25 · **Commit:** `acdb95b9a9f79b8487c90a41735d888b8eabc600` · **Comando:** `python -m herramientas.auditoria_cuerpo --dir C:/Users/aline/Documents/diego/IdA/tmp/auditoria_cuerpo_e77b --destino datos/evaluacion/diagnostico_h3/encargo77b/auditoria`
- 4 linajes × 40 vidas por mundo, semilla 42, plazo lógico 40.0, núcleo v2 completo.
- a) sin primitivas; b) primitivas que no podían funcionar (postura, orientación, casilla ocupada); c) el mundo no responde porque la cosa no sirve para eso. Porcentajes sobre las veces que se eligió el acto (sin «fin»).

## pradera

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recorrer | MOVER | 23494 | 22517 (95.8 %) | 0 (0.0 %) | 977 (4.2 %) | 412 | 0 (0.0 %) | 0 |
| ir:arbusto_con_bayas | MOVER | 11423 | 9425 (82.5 %) | 0 (0.0 %) | 222 (1.9 %) | 174 | 1776 (15.5 %) | 0 |
| ir:rio | MOVER | 9739 | 7521 (77.2 %) | 0 (0.0 %) | 155 (1.6 %) | 126 | 2063 (21.2 %) | 0 |
| comer:rio | COMER | 4176 | 2120 (50.8 %) | 0 (0.0 %) | 2 (0.0 %) | 2 | 2052 (49.2 %) | 2 |
| dormir | DORMIR | 3419 | 1597 (46.7 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 1822 (53.3 %) | 0 |
| comer:arbusto_con_bayas | COMER | 3361 | 1731 (51.5 %) | 0 (0.0 %) | 2 (0.1 %) | 2 | 1627 (48.4 %) | 1 |
| esperar | ESPERAR | 2251 | — (esperar 2251) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| ir:arbusto_sin_bayas | MOVER | 1733 | 1315 (75.9 %) | 0 (0.0 %) | 90 (5.2 %) | 86 | 328 (18.9 %) | 0 |
| alejarse:lobo | MOVER | 534 | 517 (96.8 %) | 0 (0.0 %) | 17 (3.2 %) | 16 | 0 (0.0 %) | 0 |
| tocar:arbusto_con_bayas | MOVER | 357 | 1 (0.3 %) | 0 (0.0 %) | 4 (1.1 %) | 4 | 352 (98.6 %) | 0 |
| ir:lobo | MOVER | 189 | 157 (83.1 %) | 0 (0.0 %) | 22 (11.6 %) | 18 | 10 (5.3 %) | 0 |
| comer:arbusto_sin_bayas | COMER | 47 | 4 (8.5 %) | 0 (0.0 %) | 7 (14.9 %) | 7 | 36 (76.6 %) | 0 |
| tocar:arbusto_sin_bayas | MOVER | 44 | 0 (0.0 %) | 0 (0.0 %) | 11 (25.0 %) | 11 | 33 (75.0 %) | 0 |
| tocar:rio | MOVER | 35 | 0 (0.0 %) | 0 (0.0 %) | 10 (28.6 %) | 10 | 25 (71.4 %) | 0 |
| comer:lobo | COMER | 13 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 10 (100.0 %) | 3 |
| tocar:lobo | MOVER | 8 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 8 (100.0 %) | 0 |

Actos con más del 20 % en a) o b): `tocar:arbusto_sin_bayas`, `tocar:rio`.

## MiniGrid-KeyCorridorS3R2-v0

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ir:puerta_con_llave | MOVER | 2897 | 1849 (64.0 %) | 0 (0.0 %) | 198 (6.9 %) | 0 | 843 (29.2 %) | 7 |
| ir:puerta | MOVER | 2835 | 2089 (73.8 %) | 0 (0.0 %) | 74 (2.6 %) | 0 | 668 (23.6 %) | 4 |
| recorrer | MOVER | 2396 | 1462 (61.0 %) | 0 (0.0 %) | 933 (39.0 %) | 0 | 0 (0.0 %) | 1 |
| ir:llave | MOVER | 1303 | 774 (59.5 %) | 0 (0.0 %) | 147 (11.3 %) | 0 | 380 (29.2 %) | 2 |
| soltar | SOLTAR | 1155 | 1095 (95.1 %) | 0 (0.0 %) | 57 (4.9 %) | 0 | 0 (0.0 %) | 3 |
| coger:llave | COGER | 1121 | 1119 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 2 |
| comer:puerta | COMER | 953 | 409 (43.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 543 (57.0 %) | 1 |
| usar:puerta | USAR | 853 | 853 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| tocar:puerta | MOVER | 846 | 375 (44.4 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 470 (55.6 %) | 1 |
| usar:puerta_con_llave | USAR | 777 | 95 (12.2 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 682 (87.8 %) | 0 |
| coger:puerta | COGER | 727 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 725 (100.0 %) | 2 |
| comer:puerta_con_llave | COMER | 629 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 628 (100.0 %) | 1 |
| coger:puerta_con_llave | COGER | 614 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 614 (100.0 %) | 0 |
| tocar:puerta_con_llave | MOVER | 595 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 595 (100.0 %) | 0 |
| usar:llave | USAR | 312 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 312 (100.0 %) | 0 |
| comer:llave | COMER | 311 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 311 (100.0 %) | 0 |
| tocar:llave | MOVER | 285 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 285 (100.0 %) | 0 |
| ir:bola | MOVER | 218 | 134 (61.5 %) | 0 (0.0 %) | 3 (1.4 %) | 0 | 81 (37.2 %) | 0 |
| coger:bola | COGER | 194 | 91 (46.9 %) | 0 (0.0 %) | 103 (53.1 %) | 0 | 0 (0.0 %) | 0 |
| tocar:bola | MOVER | 43 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 43 (100.0 %) | 0 |
| comer:bola | COMER | 36 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 36 (100.0 %) | 0 |
| usar:bola | USAR | 36 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 36 (100.0 %) | 0 |

Actos con más del 20 % en a) o b): `recorrer`, `coger:bola`.

## MiniGrid-UnlockPickup-v0

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recorrer | MOVER | 2682 | 2461 (91.9 %) | 0 (0.0 %) | 218 (8.1 %) | 0 | 0 (0.0 %) | 3 |
| ir:puerta_con_llave | MOVER | 1899 | 1498 (78.9 %) | 0 (0.0 %) | 30 (1.6 %) | 0 | 370 (19.5 %) | 1 |
| coger:llave | COGER | 1635 | 1633 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 2 |
| soltar | SOLTAR | 1622 | 1622 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| ir:llave | MOVER | 1522 | 1037 (68.2 %) | 0 (0.0 %) | 4 (0.3 %) | 0 | 480 (31.6 %) | 1 |
| ir:caja | MOVER | 865 | 712 (82.4 %) | 0 (0.0 %) | 82 (9.5 %) | 0 | 70 (8.1 %) | 1 |
| ir:puerta | MOVER | 462 | 382 (83.4 %) | 0 (0.0 %) | 15 (3.3 %) | 0 | 61 (13.3 %) | 4 |
| usar:puerta_con_llave | USAR | 434 | 155 (35.7 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 279 (64.3 %) | 0 |
| comer:llave | COMER | 388 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 388 (100.0 %) | 0 |
| usar:llave | USAR | 373 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 373 (100.0 %) | 0 |
| tocar:llave | MOVER | 361 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 361 (100.0 %) | 0 |
| comer:puerta_con_llave | COMER | 281 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 281 (100.0 %) | 0 |
| tocar:puerta_con_llave | MOVER | 266 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 266 (100.0 %) | 0 |
| coger:puerta_con_llave | COGER | 251 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 251 (100.0 %) | 0 |
| coger:caja | COGER | 222 | 122 (55.0 %) | 0 (0.0 %) | 100 (45.0 %) | 0 | 0 (0.0 %) | 0 |
| tocar:puerta | MOVER | 86 | 37 (43.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 49 (57.0 %) | 0 |
| comer:puerta | COMER | 78 | 31 (39.7 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 47 (60.3 %) | 0 |
| usar:puerta | USAR | 72 | 72 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| coger:puerta | COGER | 71 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 71 (100.0 %) | 0 |
| comer:caja | COMER | 40 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 40 (100.0 %) | 0 |
| tocar:caja | MOVER | 36 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 36 (100.0 %) | 0 |
| usar:caja | USAR | 28 | 28 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |

Actos con más del 20 % en a) o b): `coger:caja`.

## MiniGrid-DoorKey-8x8-v0

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recorrer | MOVER | 2145 | 1902 (88.7 %) | 0 (0.0 %) | 243 (11.3 %) | 0 | 0 (0.0 %) | 0 |
| ir:puerta_con_llave | MOVER | 1667 | 1278 (76.7 %) | 0 (0.0 %) | 60 (3.6 %) | 0 | 328 (19.7 %) | 1 |
| coger:llave | COGER | 1260 | 1260 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| soltar | SOLTAR | 1125 | 1125 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| ir:llave | MOVER | 1078 | 741 (68.7 %) | 0 (0.0 %) | 1 (0.1 %) | 0 | 336 (31.2 %) | 0 |
| ir:meta | MOVER | 919 | 894 (97.3 %) | 0 (0.0 %) | 25 (2.7 %) | 0 | 0 (0.0 %) | 0 |
| usar:puerta_con_llave | USAR | 398 | 159 (39.9 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 239 (60.1 %) | 0 |
| comer:llave | COMER | 274 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 274 (100.0 %) | 0 |
| tocar:llave | MOVER | 264 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 264 (100.0 %) | 0 |
| usar:llave | USAR | 255 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 255 (100.0 %) | 0 |
| coger:puerta_con_llave | COGER | 238 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 238 (100.0 %) | 0 |
| comer:puerta_con_llave | COMER | 220 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 220 (100.0 %) | 0 |
| tocar:puerta_con_llave | MOVER | 215 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 215 (100.0 %) | 0 |
| ir:puerta | MOVER | 132 | 108 (81.8 %) | 0 (0.0 %) | 1 (0.8 %) | 0 | 23 (17.4 %) | 0 |
| tocar:meta | MOVER | 41 | 41 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| comer:meta | COMER | 39 | 39 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| tocar:puerta | MOVER | 37 | 14 (37.8 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 23 (62.2 %) | 0 |
| comer:puerta | COMER | 31 | 16 (51.6 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 15 (48.4 %) | 0 |
| coger:puerta | COGER | 28 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 28 (100.0 %) | 0 |
| usar:puerta | USAR | 25 | 25 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| usar:meta | USAR | 2 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 2 (100.0 %) | 0 |

Actos con más del 20 % en a) o b): ninguno.

## MiniGrid-LavaGapS7-v0

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| ir:meta | MOVER | 798 | 798 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| recorrer | MOVER | 725 | 683 (94.2 %) | 0 (0.0 %) | 42 (5.8 %) | 0 | 0 (0.0 %) | 0 |
| comer:meta | COMER | 40 | 40 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| tocar:meta | MOVER | 37 | 37 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| ir:lava | MOVER | 4 | 4 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| coger:meta | COGER | 1 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 1 (100.0 %) | 0 |
| tocar:lava | MOVER | 1 | 1 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| usar:lava | USAR | 1 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 1 (100.0 %) | 0 |
| comer:lava | COMER | 1 | 1 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| usar:meta | USAR | 1 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 1 (100.0 %) | 0 |

Actos con más del 20 % en a) o b): ninguno.

