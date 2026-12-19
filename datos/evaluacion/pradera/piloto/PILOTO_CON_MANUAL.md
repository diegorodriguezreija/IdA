# La pradera: piloto de `main` (`371c77ec`) con manual — parada en calibración de reposición

- **Fecha:** 19/12/2026
- **Rama y base:** `mundo/pradera`, sobre `main` `371c77ec` (sin fusionar `main`)
- **Manual:** [`ida/mundos/pradera/pradera_manual.json`](../../../../ida/mundos/pradera/pradera_manual.json) (commit `517ecb5a`, 3 proposiciones citadas: `rio` NUTRITIVO sed, `arbusto_con_bayas` NUTRITIVO hambre, `lobo` PELIGROSO).
- **Configuración:** `lobos=3`, reposición `30 / 60 / 120`, semillas `31–33`, 10 vidas por semilla (30 vidas por configuración), máx. `3 000` pasos, plazo lógico `40`, **0 latidos cortados** (`guillotinas = 0`), un solo proceso.
- **Suelo del agente aleatorio:** media de eficiencia `0,1317` (90 vidas, 31–33, `lobos=3`, `reposicion=60`).
- **Script y datos brutos:** [`piloto_pradera_manual.py`](piloto_pradera_manual.py), [`manual_l3_r30.json`](manual_l3_r30.json), [`manual_l3_r60.json`](manual_l3_r60.json), [`manual_l3_r120.json`](manual_l3_r120.json).

## Tabla de calibración de reposición (`lobos=3`, 30 vidas por configuración)

| Config. (`lobos`, `rep.`) | Guillotinas | Vida med. (media ± sd) | Eficiencia media (med.) | Gasto alim. media (90 %) | Causas (% lobo s/ muertes) | Regla reposición |
|---|---|---|---|---|---|---|
| `3`, `30` | 0 | **289,0** (393,4 ± 276,8) | 1,3423 (0,5887) | 3,4947 (3,1452) | sed 17, hambre 10, lobo 3 (10,0 %) | **NO CUMPLE** (vida med. < 600) |
| `3`, `60` | 0 | **289,0** (402,0 ± 304,3) | 1,3309 (0,5887) | 3,4933 (3,1440) | sed 17, hambre 10, lobo 3 (10,0 %) | **NO CUMPLE** (vida med. < 600) |
| `3`, `120` | 0 | **289,0** (438,7 ± 386,7) | 1,3145 (0,5887) | 3,4797 (3,1318) | sed 17, hambre 10, lobo 3 (10,0 %) | **NO CUMPLE** (vida med. < 600) |

*(Las tres cumplen la eficiencia `> 0,1317` y `≤ 90 %` del gasto, y la presión de lobos `10,0 % ≤ 25 %`, pero ninguna alcanza la mediana de vida `≥ 600` pasos. Parada según la regla; no se ejecuta la calibración de lobos ni las 30 vidas/semilla ni la Parte E.)*

## Diagnóstico de `lobos=3, reposicion=60` con manual (30 vidas)

- **Agua:** vio el agua (`rio` o `vado`) en **21/30** vidas; `rio` fue candidato en `onda.acc("Accion")` en **18/30** vidas; bebió ≥ 1 vez en **18/30** vidas.
- **Bayas:** comió ≥ 1 vez en **17/30** vidas (llegadas totales: 130; vueltas: 27, descubrimientos: 41, a la vista: 62).
- **Reparto de acciones:** `noop` **42,8 %**, `moverse` **42,3 %**, `dormir` **11,4 %**, `interactuar` **3,5 %**.
- **Causas de muerte:** `sed` **17**, `hambre` **10**, `lobo` **3** (`10,0 %` de las muertes). Vidas con ≥ 600 pasos: **5/30** (máxima: `1 269` pasos).
- **Cruce con las 8 vidas que morían de sed sin ver el agua sin manual** (`31002, 31003, 31005, 32000, 32002, 32004, 33003, 33008`): **8 de las 8** siguen sin ver el agua con manual (total de vidas con manual que nunca ven el agua: **9/30**, las 8 anteriores más `31000`).

## Muertes por una necesidad ya satisfecha (`manual_l3_r60.json`; idéntico en `r30` y `r120`)

| Categoría (sobre 30 vidas) | Vidas | Detalle (`sem_vida`: pasos, tragos o bayas) |
|---|---|---|
| Bebió ≥ 1 vez y murió de `sed` | **5** | `31007` (289, 1), `32006` (759, 21), `33004` (659, 16), `33006` (289, 1), `33009` (1269, 43) |
| Comió ≥ 1 vez y murió de `hambre` | **5** | `31008` (954, 19), `31009` (384, 1), `32005` (544, 6), `32008` (484, 3), `33005` (699, 9) |
| Unión (al menos una de las dos) | **10** | 5 de sed + 5 de hambre (disjuntas) |
| Otras muertes por `sed`: nunca vio el agua | **9** | `31000, 31002, 31003, 31005, 32000, 32002, 32004, 33003, 33008` |
| Otras muertes por `sed`: vio el agua, no bebió | **3** | `32003, 32009, 33007` (las tres en paso 269, `rio_candidato=False`) |
| Otras muertes por `hambre`: no comió nunca | **5** | `31001` (319), `31004` (394), `31006` (298), `32001` (394), `33000` (394) |
| Pasos desde último trago/baya hasta muerte y re-vista en el intervalo | **No disponible** | No registrado en `manual_l3_r{30,60,120}.json` (solo totales acumulados; no se han ejecutado vidas nuevas) |
