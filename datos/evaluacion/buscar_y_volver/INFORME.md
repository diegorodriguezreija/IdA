# Encargo 88: buscar y volver en el núcleo actual (D24)

29/12/2026. Rama `nucleo/v1-buscar-y-volver`, desde `origin/main` (`b5684893`). Medido en `aabda600`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

## Resultado

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Interruptores apagados | `EQUIVALENCIA: OK`. Idéntico a `main` acción a acción y en el legado en pradera, Crafter, `minimo`, MiniGrid, cámara y Snake simulado (semillas 31 y 32). pytest: 2788 en verde, 0 fallos, 22 saltados, 1 fallo esperado (xfail) | Sí |
| B. Pruebas nuevas | `tests/test_buscar_y_volver.py`: 39 en verde | Sí |
| C. Pradera, semilla 7088, 24 linajes × 16 vidas, cuentan las 9-16 | 768 → 1227 pasos: **+459 [314; 605]**. Mejoran 20 de 24 linajes | Sí |
| D. Crafter, semilla 7089, 16 linajes × 10 vidas, cuentan las 6-10 | Score 21,52 [17,34; 24,77] → 21,38 [17,52; 24,56]: **−0,14 [−1,04; +0,89]** | Sí |

0 latidos cortados en los dos lotes (plazo lógico 40, 3 procesos). La predicción de C era de +150 a +450: sale 9 pasos por encima.

## Lo que se ve en los datos

**Pradera** (192 vidas por grupo):

| | v1 | Las cuatro mejoras |
| --- | ---: | ---: |
| Mediana de pasos | 394 | 681 |
| Vidas que llegan al tope de 3000 pasos | 20 | 40 |
| Muertes por sed | 98 | 49 |
| Muertes por hambre | 44 | 51 |
| Muertes por lobo | 29 | 49 |
| Muertes por agotamiento | 1 | 3 |
| Pasos por tramos de 4 vidas | 924, 892, 677, 859 | 1121, 1359, 1197, 1256 |

- Las muertes por sed bajan a la mitad. Las de lobo suben; no se ha analizado si es solo porque las vidas son más largas.
- Buscan 147 de las 192 vidas: frontera 8518 latidos, recto 6110, pista 862.

**Crafter** (80 vidas por grupo):

- 53 de las 80 vidas son idénticas con y sin las mejoras. Solo 12 llegan a buscar, y siempre con `buscar_frontera` (81 latidos). **`recto` y `pista` no se han usado nunca en las vidas que cuentan: la puerta D dice que no estorban, no que funcionen allí.**
- Los pasos bajan de 310 a 294, −16 [−46; +13]. No era la puerta y el intervalo incluye el 0.

## Límites

- Solo se ha medido el conjunto. No se sabe cuánto aporta cada mejora.
- Una sola semilla por mundo, ya gastada.
- La pradera corta a 3000 pasos, así que la diferencia de medias es, si acaso, menor que la real.
- La v2 no entra en la comparación.

## Diferencias con el prototipo de A1

1. **Mérito.** El prototipo daba 1 también si la búsqueda paraba ante algo sin probar. En un recuento con la semilla 31 (14 vidas de pradera y 10 de Crafter) eran 9 de los 21 «hallazgos». El autor decidió el 29/12/2026 que solo cuenta ver lo que sacia; lo demás no enseña.
2. **El rumbo nuevo de `recto` ya no se pierde** tras un bloqueo.
3. **Otro error de `recto`:** el lado por el que rodeaba se conservaba al cambiar de rumbo, y podía mandarlo hacia atrás. Ahora se olvida.
4. Los pasos de rodeo se cuentan cuando el cuerpo los da, no cada vez que se proponen.
5. Una búsqueda sustituida por otra no enseña; en el prototipo valía 0. No se dio ningún caso en el recuento.

## Sobriedad (D18) y generalidad (D20)

- **Componentes:** ninguno nuevo; `Localizacion` pasa a ser dueño de la sección «pistas». **Estrategias:** 3 nuevas, montadas solo con su interruptor. **Piezas propias de un mundo:** 0 antes y 0 después.
- **Interruptores:** 4. **Constantes nuevas:** 9, con los valores del prototipo y sin ajustar. En `mapa.py`: `MAX_RUTA_VISTO` 200, `MAX_RODEO` 4, `RUMBOS_RECIENTES` 2 y `FRANJA_RUMBO`. En `Pistas`: `CADA` 5, `RADIO` 3, `MIN_VISTOS` 10, `MIN_FRACCION` 0,3 y `SOBRE_BASE` 2.
- **Generalidad:** nada nombra clases de un mundo (`test_pureza` en verde y las pruebas nuevas usan clases inventadas). El espacio se lo pregunta todo al cuerpo; sin posiciones, `recto` y `pista` no son elegibles y queda la frontera.
- **Las tres preguntas de D18:** la mejora no busca Score. Sirve a S2 (qué hacer cuando una necesidad aprieta).

## Cómo repetirlo

```
python datos/evaluacion/buscar_y_volver/medir_88.py --puerta C --salida CARPETA_TEMPORAL
python datos/evaluacion/buscar_y_volver/medir_88.py --puerta C --resumir datos/evaluacion/buscar_y_volver/pradera_7088
```

Con `D` y `crafter_7089` para Crafter. Los resúmenes completos están en `resumen_C.json` y `resumen_D.json`.
