# Predicciones previas · Pradera 1 (protocolo hito 2, semilla 44, 40 linajes)

Fijadas y subidas **antes de medir** en Windows (`procesos=1`, Pradera 1, 40 linajes × 50 vidas, cuentan `31–50`, sin manual, `contrato=2`, plazo lógico 40, 0 latidos cortados, **semilla 44**). Código base: `a6da3bb0` (`nucleo/v2-h2`, con F, W y B integradas; idéntico a `cc8b3d89` en la pradera). No gasta vuelta y no es un veredicto.

## Predicciones en cifras (40 linajes, vidas 31–50 = 800 vidas por condición)

| Condición | Media (pasos) | Mediana | Linajes < 400 | Vidas beben | Vidas al tope (3000) | Causa de muerte dominante |
| --- | ---: | ---: | :---: | ---: | ---: | --- |
| `v2` (`a6da3bb0`) | 850 | 860 | 6/40 | 0,58 (464/800) | 12 % (96/800) | sed (~35 %), lobo (~30 %), agotamiento (~15 %) |
| `actual` con herencia | 460 | 380 | 22/40 | 0,40 (320/800) | 2 % (16/800) | sed (~65 %), lobo (~20 %), hambre (~10 %) |
| `actual` sin herencia | 490 | 450 | 18/40 | 0,45 (360/800) | 2 % (16/800) | sed (~60 %), lobo (~20 %), hambre (~12 %) |

- **Mejor IdA actual esperada:** `actual` sin herencia (~490 pasos frente a ~460 con herencia).
- **Diferencia emparejada `v2 − mejor actual`:** **+360 [+220; +500] pasos**.
- **Criterio fijado (`LI del IC 95 % > −100` pasos):** predigo que **se cumple** con amplio margen (LI esperado ~+220 pasos > −100).
