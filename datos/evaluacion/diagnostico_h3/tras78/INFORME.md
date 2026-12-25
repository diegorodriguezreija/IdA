# Tras el encargo 78 · ¿Muere más que el azar? y ¿se repite la caída del cambio retirado?

- **Fecha:** 25/12/2026. Semilla **45** (sin usar antes) en todo; 100 vidas, cuentan 81–100; plazo lógico 40; 1 proceso
  por máquina; **0 latidos cortados en los 13 lotes**. Solo diagnóstico.
- **Código:** candidato `nucleo/v2-h2` `dec63319` (`ida/` = `a6da3bb0`), medido en `diagnostico/h3` `bd06f29a`, árbol
  limpio. El cambio retirado del 78 (`e15c8c2c`), en un worktree aparte en `8b48ae5c`. Sin cambios en `ida/` ni en el arnés.
- **Predicciones:** `bd06f29a`, antes de medir. Diferencias emparejadas por linaje, bootstrap (10 000), IC 95 %.

## 1. ¿Muere más que el azar? (WSL, 24 linajes, vidas 81–100)

Condiciones: a) núcleo completo; b) sin aprender; c) el Tribunal elige uniformemente entre los actos del repertorio;
d) primitivas del mundo al azar uniforme (`mundo.primitivas()`). c) y d) no aprenden ni heredan
(`herramientas/exito_linajes.py --politica`; c) sustituye la elección del Tribunal solo en el proceso de la herramienta).

| Room-Monster-15x15 | Éxito | Mueren | Por tiempo | Pasos (media) | Muertes / 1000 pasos |
| --- | ---: | ---: | ---: | ---: | ---: |
| a) núcleo completo | 81,2 % | **13,5 %** (65/480) | 5,2 % | 48,6 | 2,78 |
| b) sin aprender | 66,5 % | 18,8 % | 14,8 % | 114,4 | 1,64 |
| c) azar de actos | 65,4 % | 24,4 % | 10,2 % | 100,4 | 2,43 |
| d) azar de primitivas | 24,8 % | 52,5 % | 22,7 % | 111,6 | 4,70 |

Muertes a) − c): **−10,8 puntos [−15,6; −5,8]**; a) − d): **−39,0 [−43,3; −34,6]**; a) − b): −5,2 [−9,2; −1,7].

| KeyRoom-S5 | Éxito | Mueren | Por tiempo | Pasos (media) | Muertes / 1000 pasos |
| --- | ---: | ---: | ---: | ---: | ---: |
| a) núcleo completo | 99,8 % | 0 | 0,2 % | 30,2 | 0 |
| b) sin aprender | 85,6 % | 0 | 14,4 % | 95,6 | 0 |
| c) azar de actos | 84,0 % | 0 | 16,0 % | 102,9 | 0 |
| d) azar de primitivas | 23,3 % | 0 | 76,7 % | 184,6 | 0 |

**Criterio del examen (IdA no debe morir en más vidas que el azar): se cumple en las dos tareas.** En Room-Monster
muere en menos vidas que los dos azares, con el IC por debajo de 0. En KeyRoom-S5 nadie muere en ninguna condición, así
que la comparación no discrimina.

Para interpretar: por paso vivido, a) muere algo más que c) en Room-Monster (2,78 frente a 2,43 por 1000 pasos) y más que
b) (1,64). Sus vidas son mucho más cortas (48,6 pasos, la mayoría acaban en la meta), así que no lo leo como que arriesgue
más por paso; no lo he comprobado.

Predicciones (muertes 81–100): Room-Monster a) 10 [4; 18] (13,5), b) 14 [6; 25] (18,8), c) 25 [12; 40] (24,4),
d) 30 [15; 50] (52,5, fuera); a) − c) −15 [−28; −4] (−10,8). KeyRoom-S5: 1–3 % (0 en todas).

## 2. ¿Se repite la caída del cambio retirado? (Windows, 20 linajes)

| KeyCorridorS4R3, 81–100 | Candidato | Cambio retirado (`e15c8c2c`) | Diferencia [IC 95 %] |
| --- | ---: | ---: | --- |
| Éxito | 49,5 % | 35,0 % | **−14,5 [−21,5; −8,2]** |
| «la abre» (P · anterior) | 0,860 | 0,677 | −18,3 [−26,9; −9,4] |
| No ven la llave | 92/400 | 100/400 | — |

**Se repite:** con la semilla 42 fue −16,3 [−25,2; −6,8], también por «la abre». No dependía de la semilla. Predije −5
[−15; +5]: fallé. El cambio sigue retirado.

Candidato con y sin aprender (éxito 81–100): KeyCorridorS4R3 49,5 % frente a 6,0 % (+43,5 [+35,2; +51,7]);
KeyCorridorS3R2 89,2 % frente a 28,0 % (+61,2 [+55,5; +67,0]). Predicciones: 50 / 6 % y 90 / 15 %.

## Datos y límites

`azar/` (8 condiciones, `TABLAS.md`, `resumir_azar.py`), `s4r3_candidato/`, `s4r3_retirado/`, `s4r3_sin_aprender/`,
`s3r2_candidato/`, `s3r2_sin_aprender/`, `COMPARACION_*.md`, `comparar.py`. Una sola semilla de grupo (45) por pregunta.
