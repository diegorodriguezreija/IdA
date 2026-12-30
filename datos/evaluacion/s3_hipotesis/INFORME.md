# Encargo 90: S3 prueba cadenas de actos en el núcleo actual (D25)

30/12/2026. Rama `nucleo/s3-hipotesis`, desde `origin/main` (`5ae46191`). Medido en `61ab6570`. Las puertas y las predicciones se subieron antes de medir ([`PREDICCIONES.md`](PREDICCIONES.md)).

«base»: el núcleo actual con las cuatro mejoras de D24. «S3»: base más `probar_hipotesis`.

## Resultado

| Puerta | Resultado | Pasa |
| --- | --- | --- |
| A. Interruptor apagado | `EQUIVALENCIA: OK`. Idéntico a `main` acción a acción y en el legado en pradera, Crafter, MiniGrid, `minimo` y cámara (semilla 31) y Snake simulado (32), en tres modos: actual, con D24 y v2. pytest: 2834 en verde, 0 fallos, 22 saltados, 1 fallo esperado (xfail). En WSL, `test_hipotesis`, `test_minihack` y `test_nucleo_v2`: 124 en verde | Sí |
| B. Cinco tareas sin manual (se piden cuatro) | Mejoran las cinco; tabla siguiente | Sí |
| C. Pradera con manual, semilla 7096, 16 vidas, cuentan las 9-16 | 1191 → 1349 pasos: **+158 [−48; +356]**. Mejoran 15 de 24 linajes. Límite exigido: −100 | Sí |
| D. Crafter con manual, semilla 7097, 12 vidas, cuentan las 7-12 | Score 22,04 [19,64; 24,06] → 21,07 [18,73; 22,96]: **−0,96 [−3,68; +1,66]**. Decide la estimación puntual (−2 como mucho) | Sí |

Puerta B, éxito en % de las vidas 21-40 de 40, semilla 7095:

| Tarea | base | S3 | Diferencia [IC 95 %] | Predicción de S3 |
| --- | ---: | ---: | --- | --- |
| UnlockPickup | 0,0 | 96,2 | +96,2 [93,5; 98,3] | 60-85: por encima |
| KeyCorridorS3R2 | 0,0 | 52,7 | +52,7 [47,1; 58,5] | 30-45: por encima |
| MultiRoom-N2-S4 | 0,2 | 98,5 | +98,3 [97,3; 99,4] | 85-97: por encima |
| MiniHack LockedDoor | 0,0 | 77,7 | +77,7 [69,2; 85,4] | 95-100: por debajo |
| MiniHack Room-Monster-15x15 | 26,9 | 53,5 | +26,7 [22,7; 30,6] | 50-62: dentro |

En las cinco tareas mejoran los 24 linajes. 24 linajes por grupo, plazo lógico 40, 0 latidos cortados en los siete lotes.

## Lo que se ve en los datos

**Sin manual.** Éxito de S3 por tramos de 10 vidas (de la 1 a la 40):

| Tarea | 1-10 | 11-20 | 21-30 | 31-40 |
| --- | ---: | ---: | ---: | ---: |
| UnlockPickup | 34,6 | 77,1 | 94,6 | 97,9 |
| KeyCorridorS3R2 | 23,8 | 37,1 | 46,7 | 58,8 |
| LockedDoor | 26,2 | 47,1 | 68,8 | 86,7 |
| MultiRoom-N2-S4 | 99,2 | 98,8 | 98,8 | 98,3 |
| Room-Monster-15x15 | 51,7 | 51,2 | 52,5 | 54,6 |

- En las tres primeras el éxito sube de una vida a otra. LockedDoor y KeyCorridor seguían subiendo al acabar.
- En MultiRoom y Room-Monster está casi igual desde el primer tramo: ahí la ganancia no viene de acumular vidas.

**Pradera** (192 vidas por grupo). S3 decide en el 45 % de los latidos.

- La puerta dice que S3 no estorba. **No demuestra que mejore:** el intervalo incluye el 0.
- Muertes por sed, de 63 a 41; por lobo, de 45 a 62; por hambre, 44 y 45. Por cada 1000 pasos vividos, las de lobo pasan de 0,20 a 0,24 y las de sed de 0,28 a 0,16. S3 valora aquí sin miedo; no se ha comprobado si es la causa.
- Llegan al tope de 3000 pasos 38 vidas con base y 44 con S3.

**Crafter** (144 vidas por grupo).

- S3 decide en el 0,57 % de los latidos (231, en 34 vidas): casi siempre hay metas del manual pendientes y alguien que propone. **La puerta D casi no pone a prueba la regla.**
- Aun así, solo 8 de las 144 vidas son iguales en los dos grupos. En el ensayo con la semilla 31, S3 no decidió nunca y las vidas también cambiaban, porque montar el `Repertorio` gasta sorteos.
- Todo apunta hacia abajo, sin salir del ruido: la Score, los pasos (317 → 292, −25 [−64; +14]) y 16 de los 19 logros conseguidos por algún grupo. **El intervalo de la Score llega a −3,7: no descarta una bajada mayor que la tolerada.**

## La operación «0» influye

El encargo pedía comprobar si la operación «0» de `esencia.py` influye en la regla. **Influye, y no es una temperatura:** pone a 0 la valoración `ValorLlevado`, es decir, quita la novedad y el cansancio. Medido con el prototipo, semilla de desarrollo 31, 8 linajes, vidas 16-30 de 30, éxito en %:

| Tarea | base | S3 con «0» | S3 sin «0» |
| --- | ---: | ---: | ---: |
| UnlockPickup | 0 | 64 | 91 |
| MultiRoom-N2-S4 | 0,8 | 97 | 99 |
| LockedDoor | 0 | 78 | 48 |
| Room-Monster-15x15 | 19 | 50 | 53 |

Ayuda en LockedDoor y estorba en UnlockPickup. El autor decidió el 30/12/2026 no traerla. Con esto se corresponden las dos desviaciones mayores de la predicción (LockedDoor por debajo, UnlockPickup por encima). KeyCorridor no se midió con el prototipo.

## Diferencias con el prototipo de A1

1. Sin la operación «0» (decisión del autor).
2. Vive en un Componente de S3 que inhibe a los demás candidatos; el Tribunal no se toca.
3. La acción de una estrategia se traduce a acto al aprender, en `ValorActos`.
4. El sueño ineludible corta la cadena, como dice el encargo; en el prototipo solo la interrumpía.
5. Lo que S1 prueba sin saber si alimenta no corta la cadena, como en el prototipo (decisión del autor).

## Límites

- Solo se ha medido el conjunto. No se sabe cuánto aportan por separado la hipótesis, la herencia de los pesos y no soltar la cadena.
- Una sola semilla por puerta, ya gastada: 7095, 7096 y 7097.
- «base» está casi a 0 en cuatro de las cinco tareas; la v2 no entra en la comparación.
- En B no hay manual y en C y D sí: no se ha medido S3 en la pradera ni en Crafter sin manual.

## Sobriedad (D18) y generalidad (D20)

- **Componentes:** uno nuevo, `Hipotesis`, montado solo con el interruptor (el mapa pasa de 89 a 90 elementos). `Repertorio`, `ValorActos` y las tres valoraciones ya existían. **Estrategias:** ninguna nueva. **Piezas propias de un mundo:** 0 antes y 0 después.
- **Interruptores:** 1. **Constantes en `Hipotesis`:** 4, sin ajustar. Dos son nuevas, con el valor del prototipo (`PROGRESO_MINIMO` 0,001 y `AROUSAL` 0,5); `TEMPERATURA` 0,03 y `URGENTE` 0,35 repiten valores que ya se usaban.
- **Generalidad:** nada nombra clases de un mundo (`test_pureza` en verde y las pruebas nuevas usan clases inventadas). La misma regla se ha medido en MiniGrid, MiniHack, pradera y Crafter; solo en los dos primeros hay mejora demostrada.
- **Las tres preguntas de D18:** la mejora no busca Score. Sirve a S3: qué hacer cuando no hay nada sabido.

## Cómo repetirlo

```
python datos/evaluacion/s3_hipotesis/medir_90.py --puerta C --salida CARPETA_TEMPORAL --procesos 1
python datos/evaluacion/s3_hipotesis/medir_90.py --puerta C --resumir datos/evaluacion/s3_hipotesis/C
```

Las demás puertas: `D`, `B_UnlockPickup`, `B_KeyCorridor`, `B_MultiRoom`, `B_LockedDoor` y `B_RoomMonster`; las dos últimas, en WSL. Los resúmenes están en `resumen_*.json`.
