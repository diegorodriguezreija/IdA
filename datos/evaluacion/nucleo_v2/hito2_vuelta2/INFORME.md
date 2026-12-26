# Medida formal del hito 2, vuelta 2 (F, W y B encendidas)

- **Fecha:** 25/12/2026, de 02:58:08 a 03:44:07 (46 min).
- **Commit:** `nucleo/v2-h2` en `647897d9`, sin cambios en ficheros seguidos. Sello `245da144135b`.
- **Configuración:** núcleo v2 con F (familiaridad heredada), W (trazas cortadas) y B (defensa innata) activas por defecto (`Perfil.nucleo_sin = ()`, `ida/nucleo/mundo.py:326`).
- **Orden** (WSL, `~/ida-venv`):
  ```
  python -m herramientas.arnes ejecutar hito2 --tipo mejora --procesos 3 \
    --hipotesis "Heredar lo ya conocido, cortar las trazas tras un desvio y la defensa innata suben Room-Monster sin danar lo demas" \
    --espera "Room-Monster 77-83 y entre 11 y 17 puntos sobre sin aprender; LavaGapS7, KeyRoom y DoorKey 90 o mas; UnlockPickup 85 o mas; la pradera cumple si se mide. Cerca de un 45 % de alcanzar el hito"
  ```
- **Diseño** (`herramientas/arnes/paradas.toml`): grupos 31 y 32, 30 linajes por grupo, 100 vidas, deciden las vidas 81–100, plazo lógico 40, 0 latidos cortados permitidos. Lo que se mide es el porcentaje de éxito.

## Comprobaciones previas, en el mismo commit

- **`herramientas/equivalencia.py`** (WSL): `EQUIVALENCIA: OK`.
- **Suite completa** (WSL): 2717 pasan, 1 omitido, 1 xfail (18 min 21 s).
- **`comprobar --completo` en WSL: falla en mypy.**
  - Error: `ida/mundos/minigrid/laboratorio/entornos.py:440: error: Need type annotation for "salida"`.
  - Causa: WSL tiene gymnasium 1.2.0 y Windows 1.4.0 (minigrid 3.3.0 en los dos); con los tipos de 1.2.0, mypy no deduce el tipo de `super().step`.
  - El fichero no cambia en esta rama. La anotación se corregirá en un commit aparte, fuera de esta medida.
- **`comprobar --completo` en Windows** (el `.venv` de la carpeta principal, como en la vuelta 1): pytest, ruff, mypy, equivalencia y determinismo OK. Sello completo `245da144135b`, el mismo sha que calculó WSL.

## Veredicto: ACEPTA (no alcanza el hito)

- **Motivo que da el arnés:** «Mejora significativa (IC 95 % > 0 y positiva en cada grupo)».
- **Por qué no llega al hito:** los umbrales del hito 2 se cumplen y no hay regresiones, pero falla la puerta de +15 sobre «sin aprender». Por eso el arnés no midió la pradera.

| Tarea | G31 | G32 | Total (IC 95 %) | Umbral | ≤25 % |
| --- | ---: | ---: | --- | ---: | ---: |
| MiniHack-KeyRoom-S5-v0 | 99,8 | 99,7 | 99,8 [99,5; 100,0] | 90 (hito 1) | 0/60 |
| MiniGrid-DoorKey-8x8-v0 | 100,0 | 100,0 | 100,0 [100,0; 100,0] | 95 (hito 1) | 0/60 |
| MiniGrid-UnlockPickup-v0 | 93,3 | 93,3 | 93,3 [91,8; 94,9] | 70 (hito 1) | 0/60 |
| MiniGrid-LavaGapS7-v0 | 100,0 | 100,0 | 100,0 [100,0; 100,0] | 90 | 0/60 |
| MiniHack-Room-Monster-15x15-v0 | 79,8 | 82,0 | 80,9 [76,5; 85,3] | 70 | 1/60 |

- **Diferencia del hito 2 respecto a la mejor vuelta anterior** (vuelta 1, `d901263cd185`, Room-Monster 64,0): +8,5 [+5,5; +11,4]; G31 +9,1, G32 +7,8.
- **Puerta de +15 sobre «sin aprender»** (Room-Monster): completo 80,9 %, sin aprender 67,4 %, diferencia **+13,5**. **No cumple.**
  - Se lee como diferencia de medias, igual que el código del arnés (`herramientas/arnes/cli.py:301-305`, `diff = comp_m - sin_m`, `cumple = diff >= diff_req`).
  - Un IC sería solo información, y no está disponible: el arnés no guarda los valores por linaje de la ablación.
- **Pradera 1:** no se midió; el arnés solo la mide si se cumplen umbrales y ablaciones (`cli.py:317-319`).
- **Regresiones:** ninguna.
- **Latidos cortados:** 0 en todas las medidas que cuentan; con más de 0 tras repetir, `medir_tarea` habría parado (`herramientas/arnes/medicion.py:334-348`). El arnés no registra si algún primer intento se repitió.
- **Vueltas:** gastadas 2 de 8, quedan 6. REVIERTE seguidos: 0.

### Contra lo esperado

| Lo esperado | Lo medido | ¿Se cumple? |
| --- | --- | --- |
| Room-Monster 77–83 | 80,9 | Sí |
| Entre 11 y 17 puntos sobre sin aprender | +13,5 | Sí |
| LavaGapS7, KeyRoom y DoorKey 90 o más | 100,0; 99,8; 100,0 | Sí |
| UnlockPickup 85 o más | 93,3 | Sí |
| La pradera cumple si se mide | No se midió | — |
| Cerca de un 45 % de alcanzar el hito | No se alcanzó | — |

### Trazas de la peor tarea (Room-Monster, semilla de orientación 33, 3 últimas vidas fallidas)

- vida 45: muerte; más repetido MOVER(celda_35_17).
- vida 53: muerte; más repetido MOVER(celda_43_9); en los últimos 5 actos hay un MOVER sobre el monstruo.
- vida 59: muerte; más repetido MOVER(celda_37_9); en los últimos 5 actos hay dos MOVER sobre el monstruo.

## Cómo se eligió la combinación

- La regla del encargo 75 no eligió ninguna combinación.
- Con la semilla 41, FWB dio +11,0; con la 43, +15,7.
- La decisión de medir FWB fue de Diego, A1 y A2.

## Lo que sigue

- No alcanza el hito, así que esta combinación no se vuelve a medir.
- No se ha ajustado nada después de la medida.

Salida literal en `salida_ejecutar.txt`; estado del arnés tras la vuelta en `ESTADO.md`; línea de bitácora en `docs/arnes/bitacora.jsonl`.
