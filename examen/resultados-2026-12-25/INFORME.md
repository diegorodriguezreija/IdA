# IdA · Prueba final en MiniHack (2026-12-25)

**Candidato congelado:** etiqueta `congelado-2026-12-25` (`c77a6d26`), sello `fc98c3026e87` (`ida/`, `herramientas/` y `tests/` de `dec63319`).  
**Entorno WSL:** Python `3.12.16`, `minihack 1.0.2`, `nle 1.3.0`, `gymnasium 1.2.0`, `numpy 2.5.5` (2 procesos, plazo lógico 40).  
**Tareas sorteadas (orden de extracción):** `MiniHack-River-Narrow-v0`, `MiniHack-MazeWalk-9x9-v0`, `MiniHack-LockedDoor-v0`, `MiniHack-Corridor-R3-v0`.  
**Muestra e integridad:** 7 condiciones (`--omitir-manual`), 20 linajes emparejados (semillas `6200–6219`), 100 vidas por linaje (56 000 vidas; cuentan las vidas 81–100). Ejecución continua de 6 h 12 min 41 s (`22 343,473 s`). `examen.integridad`: **OK** (560/560 linajes, 56 000/56 000 vidas, 0 latidos cortados, 0 procesos abortados, sello `fc98c3026e87 -> fc98c3026e87`).

## Veredictos y predicciones previas al sorteo

| Pregunta | Resultado | A2 (25/12) | A1 (antes retenidas) | A1 (tras retenidas) | Neon (antes sorteo) |
| --- | --- | --- | --- | --- | --- |
| **A.** ¿Supera claramente al azar? | **cumplida** (3/4, req. ≥ 3) | 50 % | 45 % | 45 % | 45 % |
| **B.** ¿Es porque aprende? | **cumplida** (3/4, req. ≥ 2) | 55 % | 60 % | 45 % | 40 % |
| **C.** ¿Sobrevive? (no inferioridad) | **cumplida** (4/4, req. 4) | 55 % *(70 % antes)* | 65 % *(75 % antes)* | 65 % | 65 % |
| **D.** ¿El manual no estorba? | **no evaluable** | — | — | — | — |
| **E.** ¿Supera a la IdA anterior? | **no cumplida** (2 mejor, 2 peor) | — | 75 % | 75 % | 70 % |
| **A, B y C a la vez** | **cumplidas las 3** | 30–35 % | 25 % *(30 % antes)* | 20 % | 20 % |

## Contrastes por tarea (vidas 81–100, IC 95 % bootstrap 10 000 réplicas semilla 0)

| Tarea | A: vs mejor azar (LI > +10) | B: vs sin aprender (≥ +10 y p_holm < 0,05) | C: muertes vs ref. (LS < +5) | E: vs mejor anterior (LI > 0 / LS < 0) |
| --- | --- | --- | --- | --- |
| `River-Narrow` | **+24,00** `[19,25; 28,50]` (`azar_cuerpo`) ✓ | **+17,50** `[12,25; 23,00]` `p_holm=0,00040` ✓ | **+0,00** `[0,00; 0,00]` (`azar_cuerpo`) ✓ | **+33,50** `[30,00; 37,00]` (`ant_con`) mejor |
| `MazeWalk-9x9` | **+16,75** `[11,75; 22,25]` (`azar_cuerpo`) ✓ | **+37,25** `[31,50; 42,75]` `p_holm=0,00040` ✓ | **+0,00** `[0,00; 0,00]` (`azar_cuerpo`) ✓ | **-13,50** `[-17,50; -9,75]` (`ant_con`) peor |
| `LockedDoor` | **+37,50** `[35,25; 39,75]` (`azar_cuerpo`) ✓ | **+30,75** `[25,00; 36,75]` `p_holm=0,00040` ✓ | **-0,50** `[-1,25; 0,00]` (`azar_nativo`) ✓ | **+98,75** `[97,50; 99,75]` (`ant_con`) mejor |
| `Corridor-R3` | **+1,50** `[-0,75; 3,75]` (`azar_nativo`) ✗ | **-3,00** `[-5,75; 0,00]` `p_holm=0,07979` ✗ | **-74,00** `[-78,75; -69,25]` (`azar_nativo`) ✓ | **-20,50** `[-25,50; -15,75]` (`ant_sin`) peor |

## Medias por condición (20 linajes, vidas 81–100; ventanas 1, 16–25 y 41–50 informativas)

| Condición | River-Narrow (éx / mu / pasos) | MazeWalk-9x9 (éx / mu / pasos) | LockedDoor (éx / mu / pasos) | Corridor-R3 (éx / mu / mu/1000p / pasos) |
| --- | --- | --- | --- | --- |
| `ida_sin_manual` | 39,25 % / 0,00 % / 269,3 | 86,50 % / 0,00 % / 52,7 | 98,75 % / 0,00 % / 48,6 | 3,75 % / 0,25 % / 0,003 / 975,6 |
| `sin_aprender` | 21,75 % / 0,00 % / 308,6 | 49,25 % / 0,00 % / 121,8 | 68,00 % / 0,00 % / 156,5 | 6,75 % / 20,25 % / 0,248 / 854,0 |
| `sin_herencia` | 27,25 % / 0,00 % / 299,1 | 48,25 % / 0,00 % / 122,3 | 64,25 % / 0,00 % / 150,6 | 9,25 % / 1,25 % / 0,014 / 919,9 |
| `anterior_con_herencia` | 5,75 % / 0,00 % / 336,8 | 100,00 % / 0,00 % / 22,3 | 0,00 % / 0,00 % / 250,0 | 23,75 % / 0,00 % / 0,000 / 839,4 |
| `anterior_sin_herencia` | 3,75 % / 0,00 % / 341,1 | 100,00 % / 0,00 % / 21,8 | 0,00 % / 0,00 % / 250,0 | 24,25 % / 0,00 % / 0,000 / 837,4 |
| `azar_cuerpo` | 15,25 % / 0,00 % / 320,0 | 69,75 % / 0,00 % / 95,5 | 61,25 % / 7,25 % / 169,1 | 1,25 % / 74,75 % / 1,716 / 449,4 |
| `azar_nativo` | 6,50 % / 0,00 % / 339,8 | 49,25 % / 0,00 % / 137,6 | 0,00 % / 0,50 % / 249,4 | 2,25 % / 74,25 % / 1,354 / 560,4 |

Ventanas informativas de `ida_sin_manual` (vida 1 / 16–25 / 41–50): `River-Narrow` 30,0 % / 32,0 % / 41,0 %; `MazeWalk-9x9` 45,0 % / 74,5 % / 83,5 %; `LockedDoor` 50,0 % / 98,5 % / 100,0 %; `Corridor-R3` 15,0 % / 3,5 % / 6,5 %. El desglose completo por ventana y linaje está en `analisis.json` y `datos/`.

## Límites declarados

1. **Sin tareas con criaturas:** al salir `MiniHack-River-Narrow-v0` en la primera extracción, `MiniHack-River-Monster-v0` quedó excluida por pertenecer a la misma familia `River` (regla fijada antes del sorteo). Esta prueba no evalúa la respuesta ante criaturas en tareas nuevas.
2. **D no evaluable:** el núcleo `v2` no lee el manual en MiniHack (verificado acto a acto antes del sorteo), por lo que la condición `ida_con_manual` no se midió.
3. **Tareas y semillas gastadas:** `MiniHack-River-Narrow-v0`, `MiniHack-MazeWalk-9x9-v0`, `MiniHack-LockedDoor-v0`, `MiniHack-Corridor-R3-v0` y las semillas `6200–6219` quedan gastadas y no vuelven a servir como prueba final.
