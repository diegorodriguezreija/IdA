# Encargo 72 · Predicciones (fijadas antes de medir)

**Fecha:** 24/12/2026. **Rama:** `diagnostico/miedo-y-herencia` (desde `origin/nucleo/v2-h2`, `dbe7bb32`). Ninguna vida con la semilla 38 se ha ejecutado al escribir esto.

Núcleo v2, `contrato=2`, sin manual, plazo lógico 40, 0 latidos cortados, semilla 38, 24 linajes. Room-Monster-15x15: 60 vidas, cuentan 41–60. Pradera 1: 50 vidas, cuentan 31–50. Semilla de la vida `g` del linaje `i`: `Azar(38).derivar(10000·i + g)`, como el arnés. Diferencias emparejadas por linaje, IC 95 % de la t.

## La teoría que se prueba

Hoy un agente a distancia 2 o menos cuenta un contacto **en cada paso** que sigue cerca. Casi todos esos pasos son inofensivos, así que `d` (la media del daño por contacto) queda en unas centésimas, y `n` (que se hereda) crece a miles: la ganancia 1/(n+1) deja el miedo congelado y pequeño. Lo que el miedo resta al valor de un acto (2 · neuroticismo · `d` = `d`) queda muy por debajo de la novedad de ese acto (0,25/√(1+veces)), y el miedo apenas pesa al elegir. Contar por **encuentro** hace de `d` el daño medio de un encuentro, mayor, con `n` mucho menor.

## Regla exacta de la variante 2 (contacto por encuentro)

Se aplica en memoria desde `herramientas/diagnostico_h2.py` (`_paso_encuentro`, `_aprender_encuentro`, `_aprender_ultimo_encuentro`); `ida/` no cambia.

1. **Cuándo es un paso:** los mismos de hoy. En cada llamada a `ValorPresente.aprender` con un `previo`, despierto y sin necesidad propia agotada. Dormido o agotado, no se aprende nada (los encuentros abiertos siguen abiertos).
2. **`cerca`:** el de hoy, del `previo` (antes del paso): las clases agente recordadas a distancia de Chebyshev 2 o menos.
3. **Cierre:** primero, cada clase con encuentro abierto que ya no está en `cerca` lo cierra: **un contacto** de Rescorla y Wagner con ganancia 1/n, solo esa clase (`contacto([clase], daño acumulado)`; `d` += (acumulado − `d`)/(n+1), `n` += 1).
4. **Apertura y daño:** cada clase en `cerca` abre un encuentro si no lo tenía (acumulado 0), y el daño de este paso (lo que bajó la vitalidad, sobre 100) se suma al acumulado de cada clase en `cerca`.
5. **Las cosas que no son agentes** (la de la casilla hacia la que dio el paso y la de debajo después) aprenden por paso como hoy (`contacto(cosas, daño)`), **solo en los pasos sin ningún agente en `cerca`**. Con un agente en `cerca`, el daño de ese paso es del encuentro y las cosas no aprenden en él (ni `d` ni `n`).
6. **Muere a mitad:** si al morir hay un agente en el `cerca` del paso fatal, la vitalidad que quedaba (sobre 100) se suma al acumulado de su encuentro (abierto ya o que se abre en ese paso), y se cierra. Si no hay ninguno, la vitalidad que quedaba va a las cosas, como hoy. Si la necesidad propia estaba agotada, el paso fatal no se aprende, pero los encuentros abiertos se cierran con lo acumulado.
7. **Fin sin morir** (meta o tiempo): los encuentros abiertos se cierran con lo acumulado.
8. **Herencia:** igual que hoy (`d` y `n` juntos); en esta variante `n` de un agente cuenta encuentros.

## Variante 3 (pasos al azar con cuidado)

`Repertorio._al_azar`: primer sorteo como hoy. Si la casilla es `mala` o está en las 8 vecinas (o es la casilla) de un agente recordado, se sortea entre las vecinas que no son ni lo uno ni lo otro; si no hay ninguna, se aplica la regla de hoy (solo evitar las `malas`). Todos los agentes, hayan hecho daño o no.

## Parte B: reglas fijadas

- **Hundido:** media de las vidas 31–50 de la pradera de `base` (A1) por debajo de 400 pasos.
- **Trasplante:** los 6 hundidos y los 6 sanos **de índice de linaje más bajo** (no los extremos, para no seleccionar por el azar de la ventana). Si hay menos de 6 hundidos, todos. Legado: el que sale de la vida 30 (el que recibe la 31). Hijo `k` (1–20) del linaje `i`: semilla `Azar(38).derivar(10000·i + 1000 + k)`, la misma con legado y sin legado.

## Predicciones en cifras

### Parte A

| Medida | `base` | `encuentro` | `azar` | `ambos` |
| --- | ---: | ---: | ---: | ---: |
| Room-Monster, % éxito 41–60 | 60 [52; 68] | dif. +3 [−4; +10] | dif. +2 [−5; +9] | dif. +5 [−2; +12] |
| Pradera, pasos 31–50 | 620 [480; 760] | dif. +30 [−120; +180] | dif. +10 [−130; +150] | dif. +40 [−110; +190] |
| `d(monstruo)` al final de la vida 60 | 0,03 (0,01–0,08) | 0,15 (0,08–0,30) | 0,03 | 0,15 |
| `n(monstruo)` al final de la vida 60 | 3000 (1000–8000) | 300 (100–900) | 3000 | 300 |
| `d(lobo)` al final de la vida 50 | 0,03 (0,01–0,07) | 0,10 (0,05–0,25) | 0,03 | 0,10 |
| `n(lobo)` al final de la vida 50 | 3000 (1000–8000) | 300 (100–900) | 3000 | 300 |
| Muertes con un agente a ≤ 2, Room-Monster | 90 % (≥ 75 %) | 90 % | 85 % | 85 % |
| Muertes con un agente a ≤ 2, pradera | 35 % (20–50 %) | 30 % | 30 % | 30 % |
| Actos sobre el agente: miedo medio / novedad media | 0,03 / 0,12 | 0,15 / 0,12 | — | — |
| Decisiones en que el miedo pasa a la novedad (actos sobre el agente) | < 15 % | 40 % | — | — |

**Veredicto previsto:** no concluye. Alguna variante pasa de +3 puntos en Room-Monster (`ambos`), pero ninguna con el IC 95 % por encima de 0. Motivo: el camino ya evita las casillas contiguas a un agente con cualquier `d` > 0 (`rodean`), así que el tamaño de `d` solo cambia el valor de los actos sobre el agente; el miedo crece, pero pesa en pocas decisiones.

### Parte B

| Medida | Predicción |
| --- | --- |
| Linajes hundidos (de 24) | 8 (5–12) |
| B1, vidas 1–10 | hundidos y sanos parecidos (diferencia < 80 pasos, los dos ~330): **se hunden**, no nacen hundidos |
| B1, vidas 31–50 | hundidos ~300, sanos ~800 |
| Vidas 31–50 que beben al menos una vez | hundidos 45 %, sanos 85 % |
| Vidas 31–50 que llegan al tope (3000) | hundidos 0 %, sanos 15 % |
| B2, hijos de hundidos | con legado 320, sin legado 380: sin − con = +60 [−20; +140] |
| B2, hijos de sanos | con legado 750, sin legado 380: sin − con = −370 [−550; −190] |
| B2, sin legado | hundidos y sanos parecidos (diferencia < 60 pasos): sin legado solo cambia el sorteo |

**Lectura prevista:** «la herencia fija los errores» en su forma débil: el legado ayuda mucho a los sanos y, a los hundidos, les quita algo o nada.
