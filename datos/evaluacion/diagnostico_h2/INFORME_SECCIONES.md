# Encargo 72, segundo paso · Qué parte del legado hunde a los linajes

- **Fecha y rama:** 24/12/2026, `diagnostico/miedo-y-herencia`.
- **Predicciones:** commit `92e29dee`, antes de medir ([PREDICCIONES_SECCIONES.md](PREDICCIONES_SECCIONES.md)).
- **Configuración:** pradera, núcleo v2, plazo lógico 40, semilla 38; 0 latidos cortados en los 27 trabajos.
- **Ejecución:** dos procesos en Windows, de 12:58 a 13:15:
  - `… diagnostico_h2 secciones --grupo hundidos|sanos --lista … --legados <tmp>/medida_pradera/legados`;
  - las familias, con `--condiciones todo,sin_comer,… --hijos 10`.
- **Linajes** (los de la parte A, punto 1):
  - hundidos: 1, 3, 4, 7, 9, 15, 16, 17 y 24;
  - sanos: 2, 5, 6, 8, 10, 11, 12, 13 y 14.
- **Legado:** el de la vida 30.
- **Semillas:** las de B2. `todo` y `sin` repiten B2 exactamente en los 24 casos comparables (12 linajes, con y sin legado), así que contar no cambió la conducta.
- **Datos:** `secciones_*.jsonl`, `familias_hundidos.jsonl`, `resumen_secciones.json` y `resumen_familias.json`.

## 1 · Trasplante por secciones (20 hijas por condición; pasos, IC 95 %)

| Condición | Hundidos | Dif. con `todo` | Sanos | Dif. con `todo` |
| --- | ---: | ---: | ---: | ---: |
| `todo` | 294 [271; 318] | — | 900 [524; 1275] | — |
| `sin` | 396 [305; 487] | +101 [+19; +183] | 397 [334; 460] | −503 [−890; −115] |
| `pesos` | 293 [268; 318] | **−1 [−12; +10]** | 902 [480; 1324] | **+2 [−115; +119]** |
| `peligro` | 376 [324; 428] | +82 [+25; +138] | 386 [343; 430] | −513 [−884; −143] |

**Son los pesos, en los dos sentidos.** Solo con los pesos se vive lo mismo que con todo el legado. Solo con el peligro, lo mismo que sin legado: −20 [−118; +79] en los hundidos y −10 [−61; +40] en los sanos. Las otras secciones (`previos`, `proposiciones`, `registros`) no pesan.

## 2 · Hundidos: quitar una familia de pesos (10 hijas; dif. con `todo` de las mismas hijas)

| Sin la familia | Pasos | Dif. [IC 95 %] | Vidas que beben |
| --- | ---: | ---: | ---: |
| ninguna (`todo`) | 301 | — | 50 % |
| `recorrer` | 447 | **+146 [−33; +325]** | 47 % |
| `ir` | 305 | +4 [−29; +36] | 36 % |
| `tocar` | 299 | −2 [−4; +1] | 49 % |
| `resto` | 295 | −6 [−38; +26] | 53 % |
| `dormir` | 286 | −15 [−35; +5] | 49 % |
| `alejarse` | 283 | −18 [−33; −2] | 47 % |
| `comer` | 261 | −40 [−67; −13] | **0 %** |

- **La que más rescata es `recorrer`,** pero el IC incluye 0. El rescate viene de 3 linajes de 9: el 7 (de 353 a 582), el 9 (de 265 a 845) y el 16 (de 344 a 826).
- **Sin los pesos de `comer`, ningún hijo bebe nunca.** La novedad sola no lleva a probar `comer:rio`: hoy beber depende de los pesos heredados.

## 3 y 4 · Recuentos (hijas con `todo`; sin legado, como control)

**Remedios hallados** (el acto con más subida de su constante):
- sed: `comer:rio`;
- hambre: `comer:arbusto_con_bayas`;
- cansancio: `esperar` (o `dormir` en las familias).

El de cansancio no es fiable: el sueño se aprende como un solo acto.

| Con sed | Hundidos | Sanos |
| --- | ---: | ---: |
| Peso de `comer:rio` (sesgo + siento:sed + junto:rio), media; linajes con ≤ 0 | 0,62; 0 de 9 | 0,86; 0 de 9 |
| Miedo al río > 0; `d` máximo | 8 de 9; 0,093 (linaje 4) | 9 de 9; 0,001 |
| `comer:rio` elegido / ofrecido (lo prueba teniendo el río al lado) | **98 / 746 = 13 %** | **213 / 429 = 50 %** |
| ídem, sin legado | 25 % | 26 % |
| `ir:rio` elegido / ofrecido (va hacia él) | 16 % | 23 % |
| Con hambre: `comer:arbusto_con_bayas` elegido / ofrecido | 2 % | 24 % |

**Puesto de `comer:rio` entre los actos con sed y junto al río,** con los pesos del legado (sesgo + siento:sed + junto:rio + veo:rio):
- **Sanos:** primero en los 9, con margen 0,07–0,46 sobre `recorrer`.
- **Hundidos:**
  - primero en 6 de 9, pero por poco (0,07–0,26 sobre `recorrer`);
  - segundo en el 17, que pierde frente a `recorrer` por 0,02;
  - en el 4 y el 15, puesto 13 y 10, con valor 0,00 y 0,09.

**Contraste de la predicción de A2:**
- **La parte de «casi no se prueba» se cumple.** Los hundidos llegan junto al río con sed más veces que los sanos (746 frente a 429), pero beben en el 13 % de esas ocasiones, frente al 50 %: el 26 % de la tasa de los sanos, por debajo del 75 % que la refutaría. Sin legado, las dos tasas son iguales (25 % y 26 %): la diferencia es heredada.
- **La parte de «peso ≤ 0 o miedo > 0» no se cumple como estaba escrita.**
  - El peso medido es positivo en todos.
  - El miedo al río es despreciable salvo en el linaje 4.
  - Lo que falla es la **ventaja relativa**: en los hundidos, `comer:rio` vale casi lo mismo que `recorrer` (o menos), y en los sanos le saca ventaja.

## Predicciones que fallaron

- **El peso de `comer:rio`:** preví 0,10 y 4 de 9 ≤ 0; salió 0,62 y 0 de 9.
- **La familia que más rescata:** preví `comer` (+60); salió `recorrer` (+146), y quitar `comer` hunde más (−40).
- **Las tasas de prueba con sed:** acerté el orden (hundidos 13 %, sanos 50 %; preví 10 % y 30 %), pero no la cifra de los sanos.
- **`ir:rio`:** preví 15 % y 30 %; salió 16 % y 23 %.
- **Acertaron:**
  - `pesos` ≈ `todo` y `peligro` ≈ `sin`, en los dos grupos;
  - las medias de los hundidos con `todo` y `sin`.

## Teoría que queda en pie, y dudas

- **Qué queda:** los linajes se hunden por los pesos heredados. Junto al río con sed, beber vale apenas más que seguir recorriendo, o menos.
  - Lo heredado fija esa poca ventaja: los hijos casi no beben y el error no se corrige.
  - La ventaja de los sanos también es heredada: sin legado, beben como los hundidos.
- **Dudas:**
  - el rescate de quitar `recorrer` lo dan 3 linajes, y su IC incluye 0;
  - no he medido el efecto de la novedad ni de la temperatura en esa elección;
  - los remedios de cansancio y salud que da el recuento no tienen sentido (`esperar`, `recorrer`) y no se usan;
  - el «peso» del punto 3 no incluye `veo:rio`; el puesto del acto sí.
