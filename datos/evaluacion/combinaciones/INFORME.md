# Informe · Encargo 75 · Qué combinación va al hito 2

- **Fecha:** 2026-12-24 · **Rama:** `medicion/dosis-herencia` (en `wt-73`, sin tocar `ida/` ni `herramientas/arnes/`)
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, **0 latidos cortados** en las 26 condiciones medidas (**semilla 41**, 24 linajes). Dos procesos en paralelo: WSL para `Room-Monster-15x15` (6968 s ≈ 1,94 h) y Windows para las cuatro tareas restantes (9238 s ≈ 2,57 h; reloj total ≈ 2,57 h).
- **Comandos:** WSL (`~/ida-venv/bin/python -u -m herramientas.combinaciones --bloque wsl --procesos 1`) y Windows (`.venv\Scripts\python.exe -u -m herramientas.combinaciones --bloque win --procesos 1`). **Datos:** [`resultados.jsonl`](resultados.jsonl), [`PREDICCIONES.md`](PREDICCIONES.md).
- **Verificación de `B` fuera de Room-Monster (`tests/test_combinaciones.py`):** en Pradera 1, UnlockPickup, DoorKey-8x8 y LavaGapS7, `B` no cambia ningún acto (`0` disparos, ejecución idéntica acto a acto), por lo que en esas tareas `RB = R`, `FB = F`, `WB = W` y `FWB = FW`.

## 1. Room-Monster-15x15 (100 vidas; % éxito; hundidos ≤ 25 %) y puertas

| Cond. | 41–60: Media / Med. | 41–60: Dif. vs. R [IC 95 %] | Hund. | 81–100: Media / Med. | 81–100: Dif. vs. R [IC 95 %] | Hund. | Notas (`81–100`) |
| --- | ---: | ---: | :---: | ---: | ---: | :---: | --- |
| R | 64,2 / 65,0 | ref. | 2/24 | 59,0 / 60,0 | ref. | 2/24 | — |
| X | 59,6 / 65,0 | −4,6 [−13,5; +4,4] | 1/24 | 55,6 / 62,5 | −3,3 [−14,4; +7,8] | 5/24 | sin aprender |
| XB | 66,9 / 70,0 | +2,7 [−7,6; +13,1] | 1/24 | 64,6 / 65,0 | +5,6 [−3,9; +15,2] | 1/24 | B = **7,66**/vida (válido) |
| F | 69,4 / 70,0 | +5,2 [−3,1; +13,5] | 0/24 | 67,7 / 70,0 | +8,8 [−1,1; +18,6] | 0/24 | — |
| W | 63,1 / 67,5 | −1,0 [−11,0; +9,0] | 1/24 | 57,1 / 60,0 | −1,9 [−11,6; +7,8] | 1/24 | corta 71,7 % |
| FW | 69,2 / 72,5 | +5,0 [−4,9; +14,9] | 1/24 | 65,2 / 70,0 | +6,2 [−2,8; +15,3] | 0/24 | corta 66,2 % |
| RB | 77,3 / 80,0 | +13,1 [+3,5; +22,8] | 0/24 | 72,7 / 75,0 | +13,8 [+5,1; +22,4] | 0/24 | B = 8,53/vida |
| FB | 80,6 / 82,5 | +16,5 [+6,6; +26,3] | 0/24 | 79,6 / 82,5 | +20,6 [+11,2; +30,1] | 0/24 | B = 6,57/vida |
| WB | 65,8 / 67,5 | +1,7 [−7,7; +11,0] | 0/24 | 67,5 / 72,5 | +8,5 [−1,4; +18,5] | 1/24 | corta 69,2 %, B = 8,46/vida |
| FWB | 85,6 / 90,0 | +21,5 [+11,2; +31,7] | 0/24 | 75,6 / 80,0 | +16,7 [+5,9; +27,4] | 0/24 | corta 66,6 %, B = 6,05/vida |

- **Puertas de Room-Monster (`81–100`: media ≥ 70 % y dif. de medias ≥ +15 sobre `X`/`XB`; IC 95 % como información):**
  - `F` vs `X`: 67,7 % · +12,1 [−1,1; +25,3] (**NO**) · `W` vs `X`: 57,1 % · +1,5 [−10,1; +13,0] (**NO**) · `FW` vs `X`: 65,2 % · +9,6 [+0,0; +19,1] (**NO**).
  - `RB` vs `XB`: 72,7 % · +8,1 [−0,9; +17,2] (**NO**) · **`FB` vs `XB`**: **79,6 %** · **+15,0** [+5,1; +24,9] (**SÍ**, exacto 15,0) · `WB` vs `XB`: 67,5 % · +2,9 [−5,8; +11,7] (**NO**) · `FWB` vs `XB`: 75,6 % · +11,0 [+1,8; +20,3] (**NO**).
- **Diagnóstico de A2 (rachas de golpes a agente contiguo en `81–100`):** en `R`, 1195 rachas (1356 golpes), media **1,14**, mediana 1,0, máx 3, **87,1 % golpes sueltos (len = 1)**, 66,9 % (799/1195) acaban con el agente desaparecido (`{1: 1041, 2: 147, 3: 7, 4+: 0}`). En `FB`, 1410 rachas (1697 golpes), media **1,20**, mediana 1,0, máx 5, **81,9 % sueltos**, 69,2 % (976/1410) acaban con el agente desaparecido (`{1: 1155, 2: 227, 3: 25, 4+: 3}`).

## 2. Pradera 1, UnlockPickup, DoorKey-8x8 → UnlockPickup y LavaGapS7

| Tarea (ventana) | R (= RB) | F (= FB) | W (= WB) | FW (= FWB) |
| --- | ---: | ---: | ---: | ---: |
| **Pradera 1** (`31–50`, pasos; hund. <400) | 694 / med. 574 · 9/24 · beb 0,604 | 490 / med. 322 · **−204 [−425; +17]** · 14/24 · beb 0,535 | 1034 / med. 1161 · +340 [+102; +578] · 5/24 · beb 0,621 · corta 69,4 % | 873 / med. 885 · +179 [−17; +374] · **3/24** · beb 0,577 · corta 66,8 % |
| **UnlockPickup** (`41–60`, %) | 69,6 / 75,0 · 1/24 | 81,5 / 87,5 · +11,9 [+2,3; +21,5] · 1/24 | 41,9 / 30,0 · **−27,7 [−41,7; −13,7]** · 11/24 · corta 68,4 % | 92,3 / 90,0 · +22,7 [+14,3; +31,1] · 0/24 · corta 64,9 % |
| **UnlockPickup** (`81–100`, %) | 71,0 / 75,0 · 1/24 | 85,4 / 90,0 · +14,4 [+3,8; +24,9] · 0/24 | 89,4 / 92,5 · +18,3 [+10,2; +26,5] · 0/24 · corta 69,7 % | 94,0 / 95,0 · +22,9 [+12,6; +33,3] · 0/24 · corta 66,1 % |
| **DK → UnlockP.** (`1–20`, %) | 21,2 / 15,0 · 15/24 | 50,0 / 50,0 · +28,8 [+15,5; +42,0] · 4/24 | 15,8 / 12,5 · **−5,4 [−17,5; +6,6]** · 19/24 · corta 72,9 % | 24,2 / 20,0 · +2,9 [−10,7; +16,5] · 16/24 · corta 70,3 % |
| **DK → UnlockP.** (`41–60`, %) | 46,5 / 55,0 · 8/24 | 77,5 / 80,0 · +31,0 [+16,3; +45,8] · 0/24 | 24,4 / 17,5 · **−22,1 [−41,2; −3,0]** · 15/24 · corta 69,7 % | 79,4 / 80,0 · +32,9 [+15,1; +50,7] · 0/24 · corta 67,3 % |
| **LavaGapS7** (`81–100`, %, puerta ≥90) | 100,0 / 100,0 · 0/24 | 100,0 / 100,0 · 0,0 · 0/24 | 100,0 / 100,0 · 0,0 · 0/24 · corta 19,5 % | 100,0 / 100,0 · 0,0 · 0/24 · corta 15,8 % |

## 3. Regla de elección, lectura y predicciones fallidas

- **Resultado de la regla fijada antes de medir:** **no se elige ninguna combinación** (regla 4: deciden Diego, A1 y A2). Ninguna de las siete candidatas cumple simultáneamente la regla 1 y todas las puertas:
  - **`FB`** es la única que supera ambas puertas de Room-Monster (`79,6 %` y `+15,0` sobre `XB`) y LavaGapS7 (`100 %`), pero queda descartada en regla 1 por la media de Pradera 1 (`490 vs. 694`, `−204` pasos; su IC `[−425; +17]` incluye el 0, por lo que no se confirma que `F` empeore la pradera, aunque su media supera el límite de `−100` pasos fijado en la regla).
  - **`FWB`** no tiene ningún descarte (supera a `R` en todas las tareas: Pradera 1 `873` con `3/24` hundidos, UnlockPickup `92,3 % / 94,0 %` sin hundidos, DK → UP `79,4 %` sin hundidos, LavaGapS7 `100 %`, Room-Monster `85,6 %` en `41–60` y `75,6 %` en `81–100`), pero en Room-Monster `81–100` se queda a 4 puntos de la segunda puerta (`+11,0 [+1,8; +20,3]` sobre `XB` 64,6 %).
  - **`FW`** tampoco tiene descartes y compensa las debilidades opuestas de `F` y `W` fuera de Room-Monster, pero queda en `65,2 %` (`+9,6` sobre `X`) en Room-Monster `81–100`.
  - **`RB`** no tiene descartes y supera el 70 % (`72,7 %`), pero falla `+15` sobre `XB` (`+8,1`); **`F`** falla regla 1 y ambas puertas de RM; **`W`** y **`WB`** fallan regla 1 (UnlockPickup `41–60` y DK → UP) y ambas puertas de RM.
- **Sesgo de selección:** elegir la mejor entre siete combinaciones infla a la candidata mejor situada (`FB` pasa `+15,0` exactos y `FWB` cae 10 pp entre `41–60` y `81–100`); cabe esperar que la medida formal dé cifras algo menores.
- **Predicciones que fallaron** (frente a [`PREDICCIONES.md`](PREDICCIONES.md)): (1) predije que `F`, `FW`, `FB` y `FWB` pasarían ambas puertas de Room-Monster y saldría elegida `FW`, pero `X` (`55,6 %`) y `XB` (`64,6 %`) fueron 6–7 puntos mayores y `FW`/`FWB` cayeron entre `41–60` y `81–100`, dejando la regla sin ganadora; (2) predije que `FW` bajaría los cortes de `W` al 25–45 %, pero `FW` siguió cortando el 65–70 % de las actualizaciones TD (salvo 15,8 % en LavaGapS7) y aun así mejoró a `F` y `W` por separado en UnlockPickup y DK → UP `41–60`; (3) predije `F` en Pradera 1 en `580` pasos (`−20` vs `R`), pero salió `490` (`−204 [−425; +17]`); (4) en el diagnóstico de A2, en `R` sí dominaron los golpes sueltos (87,1 %), pero en `FB` la longitud media solo subió de `1,14` a `1,20` (y sueltos bajaron de 87,1 % a 81,9 %) porque ~69 % de las rachas ya abaten al monstruo al primer golpe; `FB` aumentó sobre todo el número de rachas (+18 %) y de bajas (+22 %, 976 vs. 799).
