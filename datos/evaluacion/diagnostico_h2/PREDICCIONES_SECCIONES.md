# Encargo 72, segundo paso · Qué parte del legado hunde a los linajes · Predicciones (fijadas antes de medir)

**Fecha:** 24/12/2026. **Rama:** `diagnostico/miedo-y-herencia`. Al escribir esto no se ha vivido ninguna vida de este paso.

## Diseño

Pradera 1, núcleo v2, `contrato=2`, sin manual, plazo lógico 40. Se exigen 0 latidos cortados.

- **Linajes:** los de la parte A, punto 1, con la semilla 38.
  - Hundidos, los 9: 1, 3, 4, 7, 9, 15, 16, 17 y 24.
  - Sanos, los 9 de índice más bajo: 2, 5, 6, 8, 10, 11, 12, 13 y 14.
- **Legado:** el que sale de la vida 30 (`legados_v30/`).
- **Hijas:** el hijo `k` del linaje `i` usa la semilla `Azar(38).derivar(10000·i + 1000 + k)`, la misma en todas las condiciones (las de B2). Por eso `todo` y `sin` de los 12 linajes de B2 deben repetir B2 exactamente, y lo compruebo.

**Condiciones:**

1. **Secciones:** 20 hijas por condición.
   - `todo`: el legado entero.
   - `sin`: nada.
   - `pesos`: solo `valor_actos`.
   - `peligro`: solo `peligro` y `peligro_n`.
   - `todo` lleva además `previos`, `proposiciones` y `registros`; `pesos` + `peligro` no es `todo`.
2. **Familias de pesos,** solo en los hundidos: 10 hijas por condición (las semillas `k` = 1–10). Cada condición es `sin_<familia>`: el legado entero menos los pesos `acto|rasgo` de una familia.
   - Las familias son `comer`, `ir`, `tocar`, `dormir`, `recorrer`, `alejarse` y `resto` (lo demás, como `esperar`).
   - Se mide siempre. Se interpreta como «qué familia» solo si el punto 1 dice que son los pesos: en los hundidos, `pesos` más cerca de `todo` que de `sin`.
3. **Recuentos** de las hijas `todo`, con `sin` como control.
   - **Remedio de una necesidad:** el acto con más subida total de su constante en el latido siguiente, contando todas las hijas `todo` y `sin` de los dos grupos.
   - **Peso total del remedio cuando la necesidad aprieta:** en el legado de la vida 30, `w(acto|sesgo) + w(acto|siento:N) + w(acto|junto:clase)`; en `dormir`, sin `junto`.
   - **Lo prueba teniendo el remedio al lado:** con «siento:N», veces que se elige el remedio, sobre veces que se ofrece. `comer:<clase>` solo se ofrece con la clase contigua.
   - **Va hacia él:** con «siento:N», veces que se elige `ir:<clase>`, sobre veces que se ofrece.
4. **Contraste de la predicción de A2** («el acto vital tiene peso ≤ 0 o miedo > 0 y casi no se prueba»). Se equivoca si los hundidos lo prueban tanto como los sanos, en la tasa del punto 3 con la sed (el remedio, previsiblemente, beber del río). «Tanto como»: la tasa de los hundidos llega al 75 % de la de los sanos o más.

## Predicciones en cifras

**Punto 1** (media de pasos de las hijas, por grupo; «sin − todo» emparejado por linaje):

| Condición | Hundidos | Sanos |
| --- | ---: | ---: |
| `todo` | 290 | 800 |
| `sin` | 360 (sin − todo = +70) | 380 (−420) |
| `pesos` | 300 (como `todo`) | 760 (como `todo`) |
| `peligro` | 355 (como `sin`) | 385 (como `sin`) |

**Lectura prevista:** son los pesos. El peligro solo pesa en el linaje 4, por el miedo al río.

**Punto 2** (hundidos, dif. con `todo` en las hijas 1–10):

| Condición | Predicción |
| --- | --- |
| `sin_comer` | la que más rescata: +60 |
| `sin_ir` | segunda: +30 |
| `sin_tocar` y `sin_recorrer` | ±20 |
| `sin_dormir`, `sin_alejarse` y `sin_resto` | ±15 |

**Punto 3:**

| Medida | Hundidos | Sanos |
| --- | ---: | ---: |
| Remedios | sed: `comer:rio`; hambre: `comer:arbusto_con_bayas`; cansancio: `dormir` | igual |
| Peso total de `comer:rio` con sed, junto al río (media; linajes con ≤ 0) | 0,10 (4 de 9) | 0,50 (0 de 9) |
| `comer:rio` elegido / ofrecido con sed | 10 % | 30 % |
| `ir:rio` elegido / ofrecido con sed | 15 % | 30 % |
| Peso total de `comer:arbusto_con_bayas` con hambre | 0,2 | 0,4 |

**Punto 4:** la predicción de A2 se sostiene. Los hundidos prueban `comer:rio` con sed a menos de la mitad de la tasa de los sanos, y el peso es ≤ 0 en algunos linajes hundidos y en ningún sano.
