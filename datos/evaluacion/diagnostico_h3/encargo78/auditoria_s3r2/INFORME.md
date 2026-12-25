# Auditoría del cuerpo · ¿qué actos elegidos no hacen nada?

- **Fecha:** 2026-12-25 · **Commit:** `8b48ae5cf3590cf05027acafbd3ee71d6a279c33` · **Comando:** `python -m herramientas.auditoria_cuerpo --mundos MiniGrid-KeyCorridorS3R2-v0 --dir C:/Users/aline/Documents/diego/IdA/tmp/auditoria_cuerpo_e78 --destino datos/evaluacion/diagnostico_h3/encargo78/auditoria_s3r2`
- 4 linajes × 40 vidas por mundo, semilla 42, plazo lógico 40.0, núcleo v2 completo.
- a) sin primitivas; b) primitivas que no podían funcionar (postura, orientación, casilla ocupada); c) el mundo no responde porque la cosa no sirve para eso. Porcentajes sobre las veces que se eligió el acto (sin «fin»).

## MiniGrid-KeyCorridorS3R2-v0

Latidos cortados: 0.

| Acto | Verbo | Elegido | Ocurre | a | b | (b con el mundo dormido) | c | Fin |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| recorrer | MOVER | 3360 | 2753 (82.0 %) | 0 (0.0 %) | 604 (18.0 %) | 0 | 0 (0.0 %) | 3 |
| ir:puerta | MOVER | 2951 | 2306 (78.4 %) | 0 (0.0 %) | 30 (1.0 %) | 0 | 604 (20.5 %) | 11 |
| ir:puerta_con_llave | MOVER | 2894 | 1988 (68.8 %) | 0 (0.0 %) | 145 (5.0 %) | 0 | 756 (26.2 %) | 5 |
| ir:llave | MOVER | 1498 | 998 (66.9 %) | 0 (0.0 %) | 130 (8.7 %) | 0 | 363 (24.3 %) | 7 |
| soltar | SOLTAR | 1059 | 985 (93.1 %) | 0 (0.0 %) | 73 (6.9 %) | 0 | 0 (0.0 %) | 1 |
| comer:puerta | COMER | 1039 | 484 (46.7 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 553 (53.3 %) | 2 |
| coger:llave | COGER | 1011 | 1011 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| usar:puerta | USAR | 911 | 911 (100.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 0 (0.0 %) | 0 |
| tocar:puerta | MOVER | 876 | 376 (43.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 498 (57.0 %) | 2 |
| coger:puerta | COGER | 779 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 778 (100.0 %) | 1 |
| usar:puerta_con_llave | USAR | 729 | 72 (9.9 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 657 (90.1 %) | 0 |
| coger:puerta_con_llave | COGER | 608 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 607 (100.0 %) | 1 |
| comer:puerta_con_llave | COMER | 605 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 604 (100.0 %) | 1 |
| tocar:puerta_con_llave | MOVER | 566 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 565 (100.0 %) | 1 |
| comer:llave | COMER | 340 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 339 (100.0 %) | 1 |
| usar:llave | USAR | 321 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 321 (100.0 %) | 0 |
| tocar:llave | MOVER | 294 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 294 (100.0 %) | 0 |
| ir:bola | MOVER | 169 | 96 (56.8 %) | 0 (0.0 %) | 3 (1.8 %) | 0 | 70 (41.4 %) | 0 |
| coger:bola | COGER | 159 | 65 (40.9 %) | 0 (0.0 %) | 94 (59.1 %) | 0 | 0 (0.0 %) | 0 |
| usar:bola | USAR | 45 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 45 (100.0 %) | 0 |
| comer:bola | COMER | 37 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 37 (100.0 %) | 0 |
| tocar:bola | MOVER | 36 | 0 (0.0 %) | 0 (0.0 %) | 0 (0.0 %) | 0 | 36 (100.0 %) | 0 |

Actos con más del 20 % en a) o b): `coger:bola`.

