# Encargo 72 · El miedo diluido y los linajes hundidos

- **Fecha y rama:** 24/12/2026, rama `diagnostico/miedo-y-herencia`, desde `origin/nucleo/v2-h2` (`dbe7bb32`).
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, semilla 38, 24 linajes. Room-Monster: 60 vidas, cuentan 41–60. Pradera: 50 vidas, cuentan 31–50.
- **Latidos cortados:** 0 en todas las vidas.
- **Predicciones:** commit `f8fc498b`, subido antes de medir ([PREDICCIONES.md](PREDICCIONES.md)).
- **Herramienta:** `herramientas/diagnostico_h2.py`; las variantes se aplican en memoria y no se toca `ida/`.
- **Dónde se midió:**
  - Room-Monster, en WSL: `… a --salida <tmp>/medida --semilla 38 --procesos 1`. Se paró el lanzador al acabar Room-Monster, sin que escribiera nada de la pradera.
  - Pradera A, en Windows: `… a --tareas pradera --salida <tmp>/medida_pradera`.
  - Parte B, en Windows: `… b2 --salida <tmp>/medida_b2`.
  - Antes, 12 vidas de pradera encadenadas (semilla 33, variantes `base` y `ambos`, con lobos) salieron idénticas en Windows y en WSL: mismos pasos, latidos y legado.
- **Datos:** `room_monster.jsonl`, `pradera.jsonl`, `trasplante.jsonl`, `legados_v30/`, `resumen_A.json` y `resumen_B.json`.

## Parte A · El miedo

| Variante | Room-Monster, % éxito | Dif. [IC 95 %] | Pradera, pasos | Dif. [IC 95 %] |
| --- | ---: | ---: | ---: | ---: |
| `base` | 61,5 [55,4; 67,5] | — | 717 [568; 866] | — |
| `encuentro` | 55,4 | −6,0 [−13,4; +1,4] | 782 | +65 [−110; +240] |
| `azar` | 59,4 | −2,1 [−11,0; +6,8] | 645 | −72 [−233; +89] |
| `ambos` | 52,5 | **−9,0 [−16,4; −1,6]** | 667 | −50 [−218; +118] |

**El miedo al agente, sin cambios (`base`) y por encuentro (`encuentro`):**

| Medida | Room-Monster, `base` | Room-Monster, `encuentro` | Pradera, `base` | Pradera, `encuentro` |
| --- | ---: | ---: | ---: | ---: |
| `d` del agente al final de la vida 60 / 50 | 0,021 | 0,346 | 0,028 | 0,379 |
| `n` del agente al final | 1606 | 121 | 448 | 40 |
| Contactos con el agente ganados por vida | 26,9 | 2,0 | 9,4 | 0,8 |
| Muertes en la ventana (con un agente a ≤ 2) | 153 (151) | 213 (212) | 421 (124) | 407 (124) |
| Muertes por lobo | — | — | 121 | 124 |
| Actos sobre el agente: miedo / novedad | 0,020 / 0,172 | 0,336 / 0,248 | 0,028 / 0,247 | 0,406 / 0,248 |
| Decisiones con más miedo que novedad | 0 % | 90 % | 0 % | 90 % |

**Miedo al río, por variante** (para separar los dos efectos de la regla de encuentro):

| Variante | Linajes con `d(rio)` > 0,01 alguna vez (máximo) | Vidas 31–50 con miedo al río | Linajes con miedo al río al final |
| --- | --- | ---: | ---: |
| `base` | 2: el 4 (0,274) y el 18 (0,011) | 20 | 1 (`d` máximo 0,045) |
| `encuentro` | 0 | 0 | 0 |
| `azar` | 3: el 4 (0,06), el 17 (0,299) y el 18 (0,021) | 0 | 0 |
| `ambos` | 0 | 0 | 0 |

**Veredicto: se descarta.** Ninguna variante pasa de +3 puntos en Room-Monster.
- **Margen:** la mejor de las tres es `azar`, con −2,1 [−11,0; +6,8].
- **Son tres comparaciones:** la caída de `ambos` (límite superior −1,6) podría no resistir una corrección por comparaciones múltiples.
- **En la pradera,** ninguna diferencia excluye el cero.

**Lectura:**
- **El miedo está diluido, como se suponía.** `d` vale 0,02–0,03 y nunca pesa más que la novedad. Contarlo por encuentro lo multiplica por 13–16, y entonces pesa más en el 90 % de las decisiones.
- **Pero un miedo mayor no salva a nadie.**
  - En la pradera, las muertes por lobo no cambian (121 y 124).
  - En Room-Monster muere más (213 frente a 153).
  - **Hipótesis, no verificada:** el miedo resta valor a todos los actos sobre el agente menos `alejarse`, también a golpearlo. No he contado los actos elegidos.
  - El camino ya evitaba lo contiguo a un agente con cualquier `d` > 0 (`rodean`).
- **La regla de encuentro quita el miedo al río y a la meta** (`escalera`: 3 linajes en `base` de Room-Monster, 0 con `encuentro`). Pero quitarlo no rescata a los hundidos:
  - con `encuentro` sigue habiendo 9 linajes hundidos de 24;
  - el linaje 4, el que más teme al río en `base`, pasa de 275 a 371 pasos, todavía hundido.
- **Las medias por linaje de la pradera cambian mucho entre variantes.** El linaje 18 da 1030 pasos en `base` y 316 en `encuentro`; el 17, 298 en `base` y 1223 en `ambos`. Con 24 linajes, el IC de la pradera es de unos ±170 pasos.
- **Límite de la regla:** un daño de una cosa con un agente cerca (por ejemplo, la lava) se atribuiría al agente.

## Parte B · ¿Azar o herencia? (pradera, linajes de `base`, semilla 38)

Hundidos (media de las vidas 31–50 por debajo de 400 pasos): 9 de 24, los linajes 1, 3, 4, 7, 9, 15, 16, 17 y 24.

**B1 · Media por bloques de 10 vidas.** «Beben»: vidas que beben al menos una vez. «Tope»: vidas que llegan a 3000 pasos.

| Vidas | Hundidos (9) | Sanos (15) |
| --- | --- | --- |
| 1–10 | 302 [249; 355] · beben 43 % · tope 0 % | 457 [299; 615] · beben 57 % · tope 3 % |
| 11–20 | 278 · 41 % · 0 % | 473 · 60 % · 5 % |
| 21–30 | 278 · 43 % · 0 % | 677 · 63 % · 11 % |
| 31–40 | 297 · 50 % · 0 % | 942 · 64 % · 19 % |
| 41–50 | 345 · 56 % · 0 % | 967 · 60 % · 20 % |

Los hundidos no se hunden: se quedan en unos 300 pasos desde el principio. Los sanos suben de unos 460 a unos 970. Comparar los dos grupos está sujeto a la regresión a la media, porque se eligieron por las vidas 31–50.

**B2 · Trasplante.** Los 6 hundidos y los 6 sanos de índice más bajo; 20 hijos con el legado de la vida 30 y 20 sin legado, con las mismas semillas.

| Grupo | Con legado | Sin legado | Sin − con [IC 95 %] |
| --- | ---: | ---: | ---: |
| Hundidos (1, 3, 4, 7, 9, 15) | 285 | 357 | **+72 [+14; +131]** |
| Sanos (2, 5, 6, 8, 10, 11) | 845 | 388 | −458 [−964; +49] |

**Lectura:**
- **De las tres filas del encargo, la que mejor encaja es «la herencia fija los errores».** Es firme en los hundidos, cuyo legado les quita pasos. En los sanos es solo en media: los 10 y 11 viven peor con su legado (285 y 289 pasos frente a 379 y 395).
- **Linaje 4:** su legado trae miedo al río (`d` 0,093 tras solo 5 contactos), y sus hijos beben en el 0 % de las vidas con legado y en el 60 % sin él.
- **Linaje 15:** tampoco beben con legado (10 % frente a 60 %), sin miedo al río (0,002). La causa no está aislada; los pesos de `ir:rio` heredados son más bajos que en los demás (0,26).

## Predicciones que fallaron

- **A:**
  - el signo de `encuentro` (preví +3) y de `ambos` (+5) en Room-Monster;
  - `d` del agente con encuentro: 0,35–0,38, fuera del rango previsto (0,08–0,30);
  - `n(lobo)` en `base`: 448, por debajo del rango previsto (1000–8000);
  - las decisiones con más miedo que novedad con encuentro: 90 %, no el 40 %;
  - el veredicto: preví «no concluye».
- **B:**
  - la diferencia de las vidas 1–10 entre hundidos y sanos: 155 pasos, no menos de 80;
  - beber: 43–56 % frente a 57–64 %, una diferencia mucho menor que la prevista (45 % frente a 85 %);
  - el tope de los sanos: 20 % en las vidas 41–50; preví un 15 %, cerca pero por debajo.
- **Acertaron:**
  - **A:** la media de las dos tareas en `base`; `d` en `base`; las muertes con un agente cerca en Room-Monster (99 %);
  - **B:** el número de hundidos (9, frente a 8 previstos); el sentido y el tamaño de B2 (preví +60 y −370).

## Teorías que quedan en pie

1. **Que el miedo diluido explique Room-Monster o los linajes hundidos: descartada.** El miedo está diluido, pero hacerlo mayor no ayuda.
2. **Que la herencia fija los errores: en pie.** En los hundidos el legado resta 72 pasos. El miedo al río es una vía (linaje 4), pero no la única (linaje 15). Lo siguiente sería separar qué parte del legado estorba (miedo o pesos de `valor_actos`) con un trasplante por secciones.
3. **Que haya vidas que simplemente no aprenden a beber: en pie.** Aun sin legado, los hijos beben solo en el 35–75 % de las vidas.

## Dudas

- No he contado los actos elegidos sobre el agente; la caída de Room-Monster con encuentro (¿deja de golpear?) no está verificada.
- La regla de encuentro cambia dos cosas a la vez: el tamaño de `d` y que las cosas no aprendan con un agente cerca. La tabla del río separa en parte los dos efectos; Room-Monster no los separa.
- `cerca` usa posiciones recordadas, que pueden no ser las de ahora.
