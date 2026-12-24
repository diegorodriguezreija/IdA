# Informe · Encargo 73 · ¿Dosis de curiosidad, herencia o estabilidad?

- **Fecha:** 2026-12-24 · **Rama:** `medicion/dosis-herencia` (sobre `origin/medicion/generalidad`, `665ebb52`)
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, **0 latidos cortados** en las 28 condiciones medidas (15 003 s efectivos ≈ 4,17 h de cómputo con `procesos=1`, sin tocar `ida/` ni `herramientas/arnes/`). **Semilla 39**, 24 linajes. No se recortó ninguna fila ni condición.
- **Protocolo ciego de `C2`:** en cada tarea, `F` se midió con resultados ocultos y la proporción de empuje medio de la novedad sobre los actos elegidos (`empuje_F / empuje_R` en las vidas que cuentan) se fijó y subió en [`dosis_c2.json`](dosis_c2.json) antes de lanzar `C2` (`CURIOSIDAD = 0,5 × proporción`). En Pradera 1, la repetición de `R` para medir el empuje salió **idéntica** (`valores`, `latidos` y `vidas_beben_deciden`).
- **Comandos:** Windows (`.venv\Scripts\python.exe -u -m herramientas.dosis_herencia --procesos 1`) para Pradera 1, UnlockPickup y DoorKey-8x8 → UnlockPickup; WSL (`~/ida-venv/bin/python -u -m herramientas.dosis_herencia --procesos 1`) para Room-Monster-15x15 y Room-Monster → KeyRoom-S5. **Datos:** [`resultados.jsonl`](resultados.jsonl), [`dosis_c2.json`](dosis_c2.json), [`PREDICCIONES.md`](PREDICCIONES.md).

## Resultados por tarea y condición (24 linajes, semilla 39; diferencias emparejadas vs. R [IC 95 %])

Linajes hundidos: `< 400` pasos en Pradera 1; `≤ 25 %` de éxito en el resto. Se incluye la fila `LAMBDA=0,4` del encargo 71 (semilla 37, 10 linajes, ventanas `31–50` en Pradera 1 y `81–100` en MiniGrid/MiniHack) junto a `W` como referencia.

### 1. Pradera 1 (50 vidas; cuentan 31–50; pasos y fracción de vidas que beben ≥ 1 vez)

| Condición | Media | Mediana | Dif. vs. R [IC 95 %] | Hundidos | Frac. beben | Nota (empuje / cortes W) |
| --- | ---: | ---: | ---: | :---: | ---: | --- |
| R (ref.) | 594 | 511 | ref. | 12/24 | 0,598 | empuje 0,0583 |
| F (fam. heredada) | 575 | 352 | −19 [−225; +187] | 13/24 | 0,590 | empuje 0,0110 (prop. 0,188) |
| C2 (`CUR=0,094`) | 358 | 282 | −236 [−391; −82] | 21/24 | 0,537 | empuje 0,0120 |
| C (`CUR=0,25`, info) | 420 | 302 | −174 [−347; −2] | 19/24 | 0,554 | empuje 0,0312 |
| W (Watkins) | 986 | 1098 | +392 [+178; +606] | 4/24 | 0,627 | corta **69,3 %** (247 712 / 357 364 TD) |
| *`LAMBDA=0,4` (enc. 71)* | *662* | *336* | *+21 [−315; +357]* | *6/10* | *—* | *semilla 37, 10 linajes (ref. 641)* |
| N (sin herencia) | 423 | 414 | −171 [−301; −40] | 8/24 | 0,602 | empuje 0,0689 |

- **F − C2 (decide):** **+218 [+75; +360]** · F − C (info): +155 [−27; +338].

### 2. UnlockPickup (100 vidas; cuentan 41–60 y 81–100; % éxito)

| Condición | 41–60: Media / Med. | 41–60: Dif. vs. R [IC 95 %] | Hund. | 81–100: Media / Med. | 81–100: Dif. vs. R [IC 95 %] | Hund. | Nota |
| --- | ---: | ---: | :---: | ---: | ---: | :---: | --- |
| R (ref.) | 57,9 / 60,0 | ref. | 4/24 | 71,7 / 80,0 | ref. | 1/24 | emp. 0,135 |
| F | 79,8 / 80,0 | +21,9 [+11,9; +31,8] | 0/24 | 81,5 / 90,0 | +9,8 [−2,8; +22,4] | 1/24 | emp. 0,018 (0,136×) |
| C2 (`0,068`) | 86,2 / 90,0 | +28,3 [+17,2; +39,5] | 0/24 | 89,0 / 90,0 | +17,3 [+5,9; +28,7] | 0/24 | emp. 0,019 |
| C (`0,25`, info) | 81,0 / 85,0 | +23,1 [+10,0; +36,2] | 1/24 | 89,6 / 90,0 | +17,9 [+7,9; +27,9] | 0/24 | emp. 0,072 |
| W (Watkins) | 45,2 / 37,5 | −12,7 [−27,3; +1,9] | 7/24 | 84,6 / 90,0 | +12,9 [+1,3; +24,5] | 1/24 | corta **68,5 % / 69,3 %** |
| *`LAMBDA=0,4` (71)* | *—* | *—* | *—* | *83,5 / 90,0* | *+4,0 [−7,3; +15,3]* | *1/10* | *sem. 37, 10 lin. (ref. 79,5)* |
| N | 3,5 / 5,0 | −54,4 [−64,2; −44,5] | 24/24 | 7,7 / 5,0 | −64,0 [−73,8; −54,1] | 23/24 | emp. 0,125 |

- **F − C2 (decide):** `41–60` **−6,5 [−13,4; +0,5]**; `81–100` **−7,5 [−15,2; +0,2]** · F − C (info): `41–60` −1,2 [−9,2; +6,7]; `81–100` −8,1 [−15,8; −0,4].

### 3. Room-Monster-15x15 (60 vidas; cuentan 41–60; % éxito)

| Condición | Media / Mediana | Dif. vs. R [IC 95 %] | Hundidos | Nota |
| --- | ---: | ---: | :---: | --- |
| R (ref.) | 58,1 / 60,0 | ref. | 1/24 | empuje 0,110 |
| F | 72,5 / 72,5 | +14,4 [+5,4; +23,3] | 0/24 | empuje 0,028 (prop. 0,258) |
| C2 (`0,129`) | 65,4 / 70,0 | +7,3 [−1,8; +16,4] | 0/24 | empuje 0,032 |
| C (`0,25`, info) | 63,3 / 70,0 | +5,2 [−4,0; +14,4] | 1/24 | empuje 0,060 |
| W (Watkins) | 64,0 / 65,0 | +5,8 [−4,1; +15,8] | 1/24 | corta **70,6 %** (21 884 / 30 992 TD) |
| *`LAMBDA=0,4` (71)* | *56,0 / 62,5* | *−2,5 [−9,5; +4,5]* | *1/10* | *sem. 37, 10 lin., vidas 81–100 (ref. 58,5)* |
| N | 59,4 / 57,5 | +1,2 [−7,3; +9,8] | 0/24 | empuje 0,119 |

- **F − C2 (decide):** **+7,1 [−0,3; +14,4]** · F − C (info): +9,2 [+1,9; +16,4].

### 4. Transferencias (60 → 60 vidas; cuentan 1–20 y 41–60 de la segunda; % éxito)

| Tarea / Condición | 1–20: Media / Med. | 1–20: Dif. vs. R [IC 95 %] | Hund. | 41–60: Media / Med. | 41–60: Dif. vs. R [IC 95 %] | Hund. | Nota |
| --- | ---: | ---: | :---: | ---: | ---: | :---: | --- |
| **RM → KeyRoom** · R | 68,1 / 72,5 | ref. | 0/24 | 94,6 / 95,0 | ref. | 0/24 | emp. 0,152 |
| RM → KeyRoom · F | 84,4 / 85,0 | +16,2 [+9,5; +23,0] | 0/24 | 97,7 / 100,0 | +3,1 [+0,1; +6,2] | 0/24 | emp. 0,061 (0,401×) |
| RM → KeyRoom · C2 (`0,201`) | 80,6 / 85,0 | +12,5 [+3,6; +21,4] | 0/24 | 96,2 / 100,0 | +1,7 [−3,9; +7,3] | 0/24 | emp. 0,061 |
| RM → KeyRoom · C (`0,25`) | 77,3 / 80,0 | +9,2 [+2,6; +15,7] | 0/24 | 98,5 / 100,0 | +4,0 [+1,5; +6,4] | 0/24 | emp. 0,077 |
| RM → KeyRoom · W | 92,7 / 95,0 | +24,6 [+18,1; +31,0] | 0/24 | 98,8 / 100,0 | +4,2 [+1,6; +6,8] | 0/24 | corta **67,8 % / 63,0 %** |
| **DK → UnlockP.** · R | 22,9 / 7,5 | ref. | 14/24 | 49,6 / 67,5 | ref. | 10/24 | emp. 0,132 |
| DK → UnlockP. · F | 46,0 / 45,0 | +23,1 [+10,2; +36,0] | 4/24 | 80,8 / 85,0 | +31,2 [+11,9; +50,6] | 0/24 | emp. 0,027 (0,206×) |
| DK → UnlockP. · C2 (`0,103`) | 30,8 / 35,0 | +7,9 [−6,1; +22,0] | 9/24 | 58,5 / 77,5 | +9,0 [−14,0; +31,9] | 6/24 | emp. 0,025 |
| DK → UnlockP. · C (`0,25`) | 46,2 / 57,5 | +23,3 [+8,1; +38,6] | 6/24 | 72,7 / 80,0 | +23,1 [+3,0; +43,2] | 3/24 | emp. 0,068 |
| DK → UnlockP. · W | 19,0 / 15,0 | −4,0 [−17,6; +9,7] | 20/24 | 27,7 / 15,0 | −21,9 [−46,6; +2,9] | 15/24 | corta **72,2 % / 68,9 %** |

- **RM → KeyRoom (`F − C2`):** `1–20` +3,8 [−3,0; +10,5]; `41–60` +1,5 [−3,3; +6,2] (F − C: `1–20` +7,1 [+0,4; +13,8]; `41–60` −0,8 [−2,9; +1,2]). *En encargo 71, `LAMBDA=0,4` en KeyRoom de cero (`81–100`): 95,0 vs. 96,0 (−1,0 [−4,7; +2,7], 0/10).*
- **DK → UnlockPickup (`F − C2`):** `1–20` **+15,2 [+1,5; +28,9]**; `41–60` **+22,3 [+4,9; +39,7]** (F − C: `1–20` −0,2 [−12,5; +12,1]; `41–60` +8,1 [−7,3; +23,5]).

## Lectura de las preguntas y predicciones fallidas

1. **Dosis (`C2`) o familiaridad heredada (`F`):** **heredar la familiaridad sí aporta** frente a igualar la dosis global de curiosidad: `F` supera a `C2` con IC 95 % > 0 en **Pradera 1** (`+218 [+75; +360]` pasos; 13/24 vs. 21/24 hundidos) y en **DoorKey-8x8 → UnlockPickup** (`+15,2 [+1,5; +28,9]` en `1–20` y `+22,3 [+4,9; +39,7]` en `41–60`; 0/24 vs. 6/24 hundidos), porque mantiene la novedad completa en clases/actos aún no probados (`rio`, `caja`) mientras apaga lo ya repetido. Sin embargo, la respuesta no es uniforme: en **Room-Monster** (`+7,1 [−0,3; +14,4]`) queda en el límite sin cerrar; en **RM → KeyRoom** `C2` iguala a `F` (< 5 pp, 0 dentro); y en **UnlockPickup de cero** la señal se invierte sin excluir el cero (`F − C2 = −6,5 [−13,4; +0,5]` en `41–60` y `−7,5 [−15,2; +0,2]` en `81–100`; `F − C = −8,1 [−15,8; −0,4]` en `81–100`), donde las `veces` acumuladas sin olvido apagan demasiado la exploración en una sola tarea fija.
2. **Estabilidad (`W`, trazas cortadas de Watkins):** **no cumple el criterio fijado para UnlockPickup**: mantiene 1/24 hundidos en `81–100` (aunque sube a 84,6 %, `+12,9 [+1,3; +24,5]`), sube a 7/24 en `41–60` (`−12,7`) y empeora **DoorKey → UnlockPickup** (`27,7 %`, 15/24 hundidos). En cambio, en **Pradera 1** casi duplica los pasos (**986 vs. 594**, `+392 [+178; +606]`, 4/24 hundidos) y en **RM → KeyRoom (`1–20`)** elimina la interferencia inicial (**92,7 %**, `+24,6 [+18,1; +31,0]`). `W` corta entre **63 % y 72 %** de las actualizaciones TD en todas las tareas (tasa efectiva con traza previa prácticamente idéntica, 66–71 %); frente a `LAMBDA=0,4` del 71 (efecto neutro en todas las tareas), esto muestra que el efecto grande viene de cortar la contaminación **fuera de política** cuando la novedad elige actos no máximos, a costa de frenar la propagación en cadenas largas (`UnlockPickup` `41–60` y `DK → UnlockPickup`).
3. **Sin herencia (`N`) en la pradera:** `N` queda por debajo de `R` (`423 vs. 594`, `−171 [−301; −40]`): **en la pradera heredar sí ayuda en promedio**, aunque `R` sufre bimodalidad (12/24 < 400 pasos frente a 8/24 en `N`) por pesos negativos heredados. En Room-Monster-15x15 (`59,4 % vs. 58,1 %`), heredar en `R` no aporta sobre `N`.
4. **Predicciones que fallaron** (frente a [`PREDICCIONES.md`](PREDICCIONES.md)): (a) **W en Pradera 1 y transferencias:** predije `−40` en Pradera 1 (salió `+392`), `+3` en `RM → KeyRoom 1–20` (salió `+24,6`) y `+10` en `DK → UnlockPickup 41–60` (salió `−21,9` y 15/24 hundidos); (b) **F en Pradera 1 y UnlockPickup `81–100`:** predije `+150` y `0,68` beben en Pradera 1 (salió `−19` y `0,590`, aunque `F` sí venció a `C2`) y `94 %` en UnlockPickup `81–100` por encima de `C` (salió `81,5 %`, por debajo de `C` 89,6 % y `C2` 89,0 %).
