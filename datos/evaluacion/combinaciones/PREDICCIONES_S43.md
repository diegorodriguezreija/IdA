# Predicciones previas · Room-Monster-15x15 con semilla 43 (60 linajes)

Fijadas y subidas **antes de medir** en WSL (`Room-Monster-15x15`, 100 vidas, semilla **43**, 60 linajes, 1 proceso, plazo lógico 40, 0 latidos cortados; orden: `XB`, `FWB`, `FB`). No cambia la regla del encargo 75 ni se mezcla con la semilla 41: estima con más precisión el margen sobre `XB` para decidir si merece la pena una vuelta formal.

## Hipótesis y efecto de regresión a la media

- En la semilla 41 (24 linajes), `FB` fue la mejor de siete candidatas en `81–100` (`79,6 %`, `+15,0` exacto sobre `XB` `64,6 %`) y `FWB` alcanzó `85,6 %` en `41–60` y `75,6 %` en `81–100` (`+11,0` sobre `XB`). Por sesgo de selección, espero que en la semilla 43 ambas regresen ligeramente hacia la media: `FB` unos 2–3 puntos por debajo de su `79,6 %` en `81–100`, y `FWB` unos 4–5 puntos por debajo de su `85,6 %` en `41–60`, pero manteniéndose similar o algo más estable en `81–100`.
- Con 60 linajes, el semi-ancho del IC 95 % emparejado se reduce de ~±9–10 puntos a ~±5–6 puntos.
- Los disparos de `B` por vida serán estables respecto a la semilla 41 (~7,5 en `XB`, ~6,5 en `FB` y ~6,2 en `FWB`).

## Predicciones en cifras (semilla 43 sola, 60 linajes)

| Ventana | Condición | Media (%) | Dif. vs. `XB` [IC 95 % esp.] | Disparos `B`/vida |
| --- | --- | ---: | ---: | ---: |
| `41–60` | `XB` | 66,0 | ref. | 7,4 |
| `41–60` | `FWB` | 81,0 | +15,0 [+9,5; +20,5] | 6,4 |
| `41–60` | `FB` | 78,5 | +12,5 [+7,0; +18,0] | 6,7 |
| `81–100` | `XB` | 64,5 | ref. | 7,5 |
| `81–100` | `FWB` | 77,0 | +12,5 [+7,0; +18,0] | 6,2 |
| `81–100` | `FB` | 77,5 | +13,0 [+7,5; +18,5] | 6,6 |

- **Diferencia `FB − FWB` predicha:** `41–60`: **−2,5** [−7,5; +2,5]; `81–100`: **+0,5** [−4,5; +5,5] (muy cerca entre sí, IC 95 % incluyendo el 0).
- **Lectura esperada para la vuelta formal:** ambas superan con claridad el 70 %, pero su margen verdadero sobre `XB` en `81–100` queda alrededor de `+12` a `+13` puntos (por debajo o al borde de la puerta de `+15`), por lo que una vuelta formal con solo estas piezas tendría riesgo alto de quedar por debajo del `+15`.
