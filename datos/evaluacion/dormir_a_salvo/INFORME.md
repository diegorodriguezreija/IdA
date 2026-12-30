# Encargo 93: dormir a salvo en el núcleo actual (D26)

30/12/2026. Rama `nucleo/dormir-a-salvo`, desde `origin/main` (`b6fb5e92`, con la pradera 2). Medido en `18c7cf82`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

«base»: el núcleo actual con las cuatro mejoras de D24 y sin hipótesis de S3. «salvo»: base más `dormir_a_salvo`.

## Resultado

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Interruptores apagados | `EQUIVALENCIA: OK`. Idéntico a `main` acción a acción y en el legado en 28 casos: pradera, pradera 2, Crafter, MiniGrid, `minimo` y cámara (semilla 31) y Snake simulado (32), en los modos actual, D24, D25 y v2. pytest: 2914 en verde (41 nuevas), 0 fallos, 22 saltados, 1 fallo esperado (xfail) | Sí |
| B. Pradera 2 con manual, semilla 7105, 10 vidas, cuentan las 6-10 | 3182 → 4041 pasos: **+860 [+454; +1290]**; mejoran 20 de 24 linajes. Mordiscos dormida: 84 → 30, **−64 % [−75; −49]** (se pedía −40 %) | Sí |
| C. Crafter con manual, semilla 7106, 12 vidas, cuentan las 7-12 | Score 23,67 [20,99; 25,96] → 23,73 [21,05; 25,99]: **+0,05 [−0,09; +0,24]** (−2 como mucho) | Sí |

Las dos cifras caen dentro de lo que predijo el autor (B, de +300 a +1200; C, ±1). 24 linajes por grupo, plazo lógico 40, 0 latidos cortados.

## Causas de muerte

| Pradera 2 (120 vidas por grupo) | base | salvo |
| --- | ---: | ---: |
| Lobo | 63 | 36 |
| Sed | 15 | 17 |
| Hambre | 6 | 12 |
| Llega viva al tope de 6000 pasos | 36 | 55 |

| Crafter (144 vidas por grupo) | base | salvo |
| --- | ---: | ---: |
| Zombi | 62 | 62 |
| Hambre | 26 | 29 |
| Desgaste | 27 | 29 |
| Sed | 16 | 16 |
| Flecha | 7 | 5 |
| Agotamiento («cansancio») | 4 | 1 |
| Agua | 1 | 1 |
| Esqueleto | 1 | 1 |

**Agotamiento.** En la pradera 2 no hay ninguna muerte con esa causa. Vidas que acaban con la energía a 0, sea cual sea la causa: pradera 2, 15 → 6 (una de ellas llegó viva al tope); Crafter, 8 → 9.

## Lo que se ve en los datos

**Pradera 2.**

- Las muertes por lobo bajan de 0,165 a 0,074 por cada 1000 pasos. Las de sed quedan casi igual (0,039 y 0,035) y las de hambre suben de 0,016 a 0,025; son pocas (6 y 12).
- Duerme la misma parte del tiempo (32 % de los latidos en los dos grupos), pero se acuesta más veces: 1604 → 2287. Los mordiscos dormida bajan de 0,22 a 0,06 por 1000 pasos.
- Los mordiscos despierta no bajan en total (100 → 113); por 1000 pasos, 0,26 y 0,23.
- Se aparta en 55 de las 120 vidas (1667 pasos) y retrasa el sueño ineludible en 33.
- El tope de 6000 pasos corta 55 vidas de «salvo» y 36 de «base»: la diferencia de pasos sin tope no se conoce.

**Crafter. La puerta C casi no pone a prueba la regla.** 126 de las 144 vidas son idénticas en los dos grupos. Duerme en menos del 5 % de los latidos, se aparta en 8 vidas y retrasa el sueño en 15. El resultado dice que no estorba con este uso; no dice qué pasaría en un mundo donde se duerme mucho y con otros peligros.

**El ensayo no anticipó los mordiscos.** Con la semilla 31 (8 linajes, 5 mordiscos en base) no bajaban, y así se avisó en las predicciones. Con 24 linajes y 84 mordiscos en base, sí. No se cambió nada entre el ensayo y la medida.

## Diferencias con el prototipo (`zeta.py`, versión F)

1. La cercanía al susto usa `Cuerpo.distancia` (Manhattan en la cuadrícula); el prototipo medía por ejes.
2. El susto se anota antes de decidir, en el mismo latido; en el prototipo, después. Con varias cosas peligrosas vale la más cercana, no la última recorrida.
3. Solo se aparta si el paso aleja de verdad. El prototipo podía acercarse.
4. Sin espacio, un susto reciente retrasa el sueño igualmente.
5. La regla del sueño ineludible está en un solo sitio (`Contexto.sueño_ineludible`), que leen el Core e `Hipotesis`.

## Límites

- Solo se ha medido el conjunto: no se sabe cuánto aporta cada parte (dormir antes, apartarse y retrasar el sueño).
- Una sola semilla por puerta, ya gastada: 7105 y 7106. La mejora está demostrada en un solo mundo.
- No se ha medido junto con las hipótesis de S3 (D25).
- `cansancio_de_descanso` solo tiene pruebas. La necesidad «cansancio» del Perfil y el despertar del Core siguen contando la energía: un cuerpo nuevo tendrá que resolverlo.
- MiniHack no se ha comprobado en este encargo (necesita WSL).

## Sobriedad (D18) y generalidad (D20)

- **Componentes y estrategias:** ninguno nuevo; se amplían `Supervivencia` y `Refugiarse`. **Piezas propias de un mundo:** 0 antes y 0 después.
- **Interruptores:** 2. **Sección de memoria:** 1 («susto»), con `Supervivencia` como dueña. **Constantes nuevas:** 3 (20 latidos, 8 de distancia, vitalidad 25), con los valores del prototipo y sin ajustar; el cansancio de 0,4 ya se usaba.
- **Generalidad:** nada nombra clases de un mundo (`test_pureza` en verde y las pruebas nuevas usan clases inventadas). «Peligroso» es lo que cree la memoria. Las constantes están en latidos y en distancia del cuerpo, y no se ha probado si valen para otras escalas.
- **Las tres preguntas de D18:** la mejora no busca Score. Sirve a la seguridad y al descanso.

## Cómo repetirlo

```
python datos/evaluacion/dormir_a_salvo/medir_93.py --puerta B --salida CARPETA_TEMPORAL --procesos 1
python datos/evaluacion/dormir_a_salvo/medir_93.py --puerta B --resumir datos/evaluacion/dormir_a_salvo/B
```

Igual con `C`. Los resúmenes están en `resumen_B.json` y `resumen_C.json`.
