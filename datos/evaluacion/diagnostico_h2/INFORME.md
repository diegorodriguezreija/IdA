# Encargo 72 · El miedo diluido y los linajes hundidos

**Estado:** parcial. Room-Monster, completo; la pradera y la parte B, en curso.

- **Fecha y rama:** 24/12/2026, rama `diagnostico/miedo-y-herencia`, desde `origin/nucleo/v2-h2` (`dbe7bb32`).
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, semilla 38, 24 linajes.
- **Predicciones:** commit `f8fc498b`, subido antes de medir ([PREDICCIONES.md](PREDICCIONES.md)).

## Parte A · Room-Monster-15x15 (60 vidas, cuentan 41–60)

- **Comando:** `~/ida-venv/bin/python -m herramientas.diagnostico_h2 a --salida <tmp>/medida --semilla 38 --procesos 1`, en WSL, de 10:59 a 11:28. Al acabar Room-Monster se paró el lanzador, antes de que escribiera nada de la pradera; la pradera se mide en Windows.
- **Latidos cortados:** 0 en las 5760 vidas.
- **Datos:** [room_monster.jsonl](room_monster.jsonl) y [room_monster_resumen.json](room_monster_resumen.json).

| Variante | % éxito [IC 95 %] | Dif. emparejada con `base` [IC 95 %] | `d(monstruo)` vida 60 | `n(monstruo)` vida 60 | Muertes (con un agente a ≤ 2) |
| --- | ---: | ---: | ---: | ---: | ---: |
| `base` | 61,5 [55,4; 67,5] | — | 0,021 | 1606 | 153 (151) |
| `encuentro` | 55,4 [51,3; 59,5] | −6,0 [−13,4; +1,4] | 0,346 | 121 | 213 (212) |
| `azar` | 59,4 [52,5; 66,3] | −2,1 [−11,0; +6,8] | 0,019 | 1727 | 145 (145) |
| `ambos` | 52,5 [49,1; 55,9] | **−9,0 [−16,4; −1,6]** | 0,374 | 116 | 219 (219) |

Muertes de 480 vidas. Los contactos con el monstruo que gana cada vida pasan de 26,9 (`base`) a 2,0 (`encuentro`).

**Lo que el miedo resta frente a la novedad, en los actos sobre el monstruo (vidas 41–60):**

| Variante | Actos valorados | Miedo medio | Novedad media | Decisiones con más miedo que novedad |
| --- | ---: | ---: | ---: | ---: |
| `base` | 37 238 | 0,020 | 0,172 | 0 % |
| `encuentro` | 41 456 | 0,336 | 0,248 | 90 % |
| `ambos` | 48 476 | 0,369 | 0,247 | 92 % |

**Otras clases temidas al final** (linajes con `d` > 0,01, de 24):

| Clase | `base` | `encuentro` |
| --- | --- | --- |
| `escalera` (la meta) | 3 linajes; `d` máximo 0,39; en sus actos, el miedo pasa a la novedad en el 84 % de las decisiones | 0 linajes |
| `cadaver` | 12 | 0 |
| `arma` | 11 | 3 |

**Lectura:**
- **El diagnóstico se confirma.** En `base` el miedo al monstruo está diluido: `d` vale 0,021 tras 1606 contactos, y en ninguna decisión pesa más que la novedad. Contar por encuentro lo multiplica por 16, hasta 0,35, y entonces pesa más que la novedad en el 90 % de las decisiones.
- **Pero no sube Room-Monster: lo baja.** La puerta de A dice «se descarta si ninguna variante pasa de +3 puntos». En Room-Monster no pasa ninguna (−6,0, −2,1 y −9,0), así que **A se descarta, sea cual sea el resultado de la pradera**. `ambos` baja con el IC entero por debajo de 0.
- **Cómo baja: muere más** (213 frente a 153 muertes, casi todas con el monstruo cerca).
  - **Hipótesis, no verificada:** el miedo resta valor a todos los actos sobre el monstruo menos `alejarse`, también a golpearlo. Si deja de pelear con el monstruo que lo persigue, muere antes. No he contado los actos elegidos por variante.
- **Lo que sí parece hacer la regla de encuentro:** deja de culpar a la meta. En `base`, 3 linajes temen `escalera` (en un caso con `d` 0,39). Con un monstruo cerca, las cosas dejan de aprender, y ese miedo desaparece. Es el mismo efecto que, en la pradera, quita el miedo al río.
- **Límite de la regla** (nota del director): un daño de una cosa con un agente cerca (por ejemplo, la lava) se atribuye al agente.

**Predicciones que fallaron:**
- el signo de `encuentro` (+3) y de `ambos` (+5): salieron −6,0 y −9,0;
- `d(monstruo)` con encuentro: 0,346, fuera del rango previsto (0,08–0,30);
- las decisiones con más miedo que novedad: 90 %, no el 40 % previsto;
- el veredicto previsto, «no concluye»: sale «se descarta».

**Predicciones que acertaron:** la media de `base`; `d` y `n` de `base`; `n` con encuentro (121, dentro de 100–900); las muertes con un agente a ≤ 2 (99 %); y que en `base` el miedo pesa menos que la novedad (0 % de las decisiones, menos del 15 % previsto).

**Margen de las tres variantes:**
- Ninguna supera a `base`. La mejor es `azar`: −2,1 [−11,0; +6,8], compatible con 0.
- Son tres comparaciones. La caída de `ambos` (límite superior −1,6) queda cerca del 0, y con una corrección por tres comparaciones podría no ser significativa. La de `encuentro` sola no lo es.
