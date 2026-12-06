# Diagnóstico de la atribución del cierre (B1) y diagnóstico preliminar de G4

Encargo nocturno del 6/12/2026, rama `diag/atribucion-fase` (sale de `medicion/cierre-fase`). Solo medición, diagnóstico y herramientas de diagnóstico: `ida/` no cambia (`git diff --stat main -- ida` vacío). Las tablas describen lo medido; no se interpreta causalmente más allá de ello.

Versiones: `ef9a235` (referencia del cierre), `7e52808` (frustración, P3), `b209a47` (último commit de `conducta/explorar-c`, exploración del 4c), `main` = `f4e3318` (M6). Paso 0: `b209a47` desciende de `7e52808` (`git merge-base --is-ancestor`), corte limpio; la regla de atribución se escribió en `docs/HOJA_DE_RUTA.md` antes de medir (commit `c4ca63f`).

## 1 · Atribución por tramos (Crafter 61–67, 100 000 pasos)

Comando (opciones de B1): `evaluar_crafter.py --pasos 100000 --vista oficial --sin-herencia --manual estricto --perfil Equilibrado --plazo-logico 40 --semilla S`. `ef9a235` y `main`: `datos/evaluacion/cierre_b1_{ef9a,main}_6?.json` (B1); `7e52808` y `b209a47`: `datos/evaluacion/diag_atrib_{p3,4c}_6?.json` (medidos el 6/12/2026 en worktrees, 4 en paralelo). Comprobado en los 28 ficheros: commit esperado, árbol limpio, 100 000 pasos del entorno, mismas opciones y 0 latidos cortados.

### 1.1 · D17 de fase por tramo (`resumen_evaluacion.py --d17-conducta … --alcance fase`; regla Δ ≥ −0,3 pp y límite inferior ≥ −1,0 pp; sin veredicto: estas semillas no vuelven a decidir)

| Tramo | Episodios pareados | Score ref → nueva (%) | Δ (pp) | EE (pp) | IC 95 % pareado (pp) | Regla de fase | Logros con cambio (Holm < 0,05) |
|---|---|---|---|---|---|---|---|
| frustración (`ef9a235` → `7e52808`) | 2404 | 21,62 → 21,46 | −0,16 | 0,21 | [−0,58; 0,25] | se cumpliría | `collect_sapling` +2,25 y `place_plant` +2,45 (suben) |
| exploración del 4c (`7e52808` → `b209a47`) | 2399 | 21,47 → 20,70 | −0,77 | 0,33 | [−1,43; −0,11] | no se cumpliría | `collect_sapling` −3,92, `place_plant` −3,88 y `place_table` −2,63 (bajan) |
| M6 (`b209a47` → `main`) | 2408 | 20,73 → 20,88 | +0,15 | 0,14 | [−0,11; 0,44] | se cumpliría | ninguno |

Constantes O22 cuyo IC excluye el 0: frustración, `s1.dano_100` +0,678 [0,191; 1,176]; exploración del 4c, `core.amplitud_agotada` +0,868 [0,324; 1,420], `core.uso_plazo` +0,004 [0,003; 0,005], `s2.signo_primera` −1,803 [−3,149; −0,427] y `s3.demostradas` −0,064 [−0,120; −0,008]; M6, ninguna. Tablas completas en 1.3–1.5.

### 1.2 · Score por semilla y media de las diferencias por semilla (descriptivo; IC t con 6 gl, t = 2,447)

| Semilla | ef9a235 | 7e52808 | b209a47 | main (f4e3318) |
|---|---|---|---|---|
| 61 | 20,22 | 21,03 | 20,52 | 20,28 |
| 62 | 22,26 | 22,03 | 21,04 | 21,32 |
| 63 | 21,28 | 21,16 | 21,39 | 21,76 |
| 64 | 21,21 | 20,18 | 19,73 | 19,60 |
| 65 | 22,59 | 22,23 | 20,37 | 20,11 |
| 66 | 21,26 | 20,52 | 20,70 | 21,22 |
| 67 | 22,20 | 22,35 | 20,79 | 20,92 |
| media | 21,57 | 21,36 | 20,65 | 20,74 |

| Tramo | Diferencias por semilla (61…67) | Media | DE | IC 95 % t (6 gl) |
|---|---|---|---|---|
| frustración (ef9a235 → 7e52808) | +0,81 · -0,23 · -0,12 · -1,03 · -0,36 · -0,74 · +0,15 | -0,22 | 0,60 | [-0,77; +0,34] |
| exploración 4c (7e52808 → b209a47) | -0,51 · -0,99 · +0,23 · -0,45 · -1,86 · +0,18 · -1,56 | -0,71 | 0,81 | [-1,45; +0,04] |
| M6 (b209a47 → main (f4e3318)) | -0,24 · +0,28 · +0,37 · -0,13 · -0,26 · +0,52 · +0,13 | +0,10 | 0,31 | [-0,19; +0,38] |
| total (B1) (ef9a235 → main (f4e3318)) | +0,06 · -0,94 · +0,48 · -1,61 · -2,48 · -0,04 · -1,28 | -0,83 | 1,05 | [-1,81; +0,15] |

Muertes por causa (todas las semillas; episodios y % de los episodios):

| Versión | Episodios | cansancio | cortado por presupuesto | desgaste | esqueleto | flecha | hambre | lava | sed | zombi |
|---|---|---|---|---|---|---|---|---|---|---|
| ef9a235 | 2408 | 0 (0,0 %) | 7 (0,3 %) | 1 (0,0 %) | 4 (0,2 %) | 171 (7,1 %) | 247 (10,3 %) | 7 (0,3 %) | 357 (14,8 %) | 1614 (67,0 %) |
| 7e52808 | 2446 | 3 (0,1 %) | 7 (0,3 %) | 1 (0,0 %) | 3 (0,1 %) | 172 (7,0 %) | 226 (9,2 %) | 7 (0,3 %) | 364 (14,9 %) | 1663 (68,0 %) |
| b209a47 | 2416 | 0 (0,0 %) | 11 (0,5 %) | 1 (0,0 %) | 2 (0,1 %) | 192 (7,9 %) | 248 (10,3 %) | 4 (0,2 %) | 280 (11,6 %) | 1678 (69,5 %) |
| main (f4e3318) | 2423 | 0 (0,0 %) | 10 (0,4 %) | 1 (0,0 %) | 2 (0,1 %) | 194 (8,0 %) | 235 (9,7 %) | 4 (0,2 %) | 269 (11,1 %) | 1708 (70,5 %) |

### 1.3 · Tramo frustración (`ef9a235` → `7e52808`): logros y constantes O22

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 25,8 | 25,7 | -0,12 | [-1,46, 1,21] | 133 | 136 | 0,9030 | 1,0000 | No |
| `collect_diamond` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 81,8 | 81,4 | -0,42 | [-1,12, 0,33] | 37 | 47 | 0,3261 | 1,0000 | No |
| `collect_iron` | 5,4 | 4,8 | -0,62 | [-1,41, 0,12] | 43 | 58 | 0,1633 | 1,0000 | No |
| `collect_sapling` | 68,8 | 71,0 | 2,25 | [1,12, 3,37] | 120 | 66 | 0,0001 | 0,0019 | **Sí, sube** |
| `collect_stone` | 61,4 | 60,1 | -1,33 | [-2,45, -0,21] | 79 | 111 | 0,0243 | 0,3881 | No |
| `collect_wood` | 92,5 | 92,2 | -0,29 | [-0,62, 0,00] | 4 | 11 | 0,1185 | 1,0000 | No |
| `defeat_skeleton` | 10,5 | 9,6 | -0,96 | [-1,83, -0,04] | 51 | 74 | 0,0487 | 0,6813 | No |
| `defeat_zombie` | 48,0 | 47,0 | -1,00 | [-2,75, 0,83] | 237 | 261 | 0,3027 | 1,0000 | No |
| `eat_cow` | 69,6 | 68,8 | -0,83 | [-1,71, 0,00] | 43 | 63 | 0,0645 | 0,8380 | No |
| `eat_plant` | 0,1 | 0,4 | 0,25 | [0,04, 0,50] | 7 | 1 | 0,0703 | 0,8438 | No |
| `make_iron_pickaxe` | 0,1 | 0,2 | 0,04 | [-0,17, 0,21] | 3 | 2 | 1,0000 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 31,4 | 30,5 | -0,92 | [-2,16, 0,29] | 105 | 127 | 0,1678 | 1,0000 | No |
| `make_stone_sword` | 27,5 | 26,5 | -1,04 | [-2,33, 0,17] | 107 | 132 | 0,1204 | 1,0000 | No |
| `make_wood_pickaxe` | 76,7 | 76,1 | -0,62 | [-1,16, -0,04] | 16 | 31 | 0,0400 | 0,5998 | No |
| `make_wood_sword` | 65,9 | 64,9 | -0,96 | [-1,71, -0,21] | 34 | 57 | 0,0206 | 0,3499 | No |
| `place_furnace` | 39,3 | 38,8 | -0,54 | [-1,91, 0,71] | 127 | 140 | 0,4628 | 1,0000 | No |
| `place_plant` | 67,8 | 70,3 | 2,45 | [1,37, 3,58] | 123 | 64 | 0,0000 | 0,0004 | **Sí, sube** |
| `place_stone` | 58,7 | 57,2 | -1,41 | [-2,54, -0,37] | 82 | 116 | 0,0188 | 0,3382 | No |
| `place_table` | 84,8 | 84,2 | -0,62 | [-1,12, -0,17] | 9 | 24 | 0,0135 | 0,2571 | No |
| `wake_up` | 30,3 | 28,2 | -2,08 | [-3,62, -0,50] | 169 | 219 | 0,0128 | 0,2552 | No |

Constantes O22 (nueva − ref; informan, no deciden):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2404 |
| `core.amplitud_agotada` | % latidos despiertos | 36,713 | 36,499 | 0,214 | [-0,079, 0,497] | No | 2404 |
| `core.uso_plazo` | % del plazo | 0,461 | 0,461 | -0,000 | [-0,001, 0,000] | No | 2404 |
| `s1.confort` | % latidos | 0,216 | 0,215 | 0,001 | [-0,010, 0,013] | No | 2404 |
| `s1.deficit_max` | % | 50,398 | 50,839 | -0,441 | [-0,896, 0,027] | No | 2404 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,332 | 48,654 | 0,678 | [0,191, 1,176] | **Sí** | 2404 |
| `s1.muerte_necesidad` | % vidas | 36,439 | 37,479 | -1,040 | [-2,704, 0,707] | No | 2404 |
| `s2.rpe_medio` | balance | 2,532 | 2,590 | -0,058 | [-0,133, 0,015] | No | 2321 |
| `s2.rpe_tendencia` | balance | 1,241 | 1,289 | -0,048 | [-0,219, 0,123] | No | 1830 |
| `s2.signo_primera` | % clases | 60,640 | 60,381 | 0,260 | [-0,406, 0,941] | No | 2363 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,615 | 84,557 | 0,057 | [-0,115, 0,228] | No | 2301 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 1534 |
| `s3.demostradas` | proposiciones | 2,044 | 2,050 | -0,006 | [-0,042, 0,027] | No | 2404 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2404 |

### 1.4 · Tramo exploración del 4c (`7e52808` → `b209a47`): logros y constantes O22

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 25,7 | 22,7 | -3,00 | [-5,13, -0,79] | 302 | 374 | 0,0063 | 0,1067 | No |
| `collect_diamond` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 81,5 | 79,6 | -1,83 | [-3,63, 0,08] | 243 | 287 | 0,0617 | 0,8636 | No |
| `collect_iron` | 4,8 | 4,0 | -0,79 | [-1,83, 0,29] | 71 | 90 | 0,1558 | 1,0000 | No |
| `collect_sapling` | 71,1 | 67,2 | -3,92 | [-5,92, -1,88] | 264 | 358 | 0,0002 | 0,0041 | **Sí, baja (diagnóstico obligatorio)** |
| `collect_stone` | 60,2 | 59,9 | -0,29 | [-2,71, 2,00] | 400 | 407 | 0,8327 | 1,0000 | No |
| `collect_wood` | 92,2 | 90,7 | -1,50 | [-2,75, -0,25] | 102 | 138 | 0,0237 | 0,3787 | No |
| `defeat_skeleton` | 9,5 | 10,0 | 0,42 | [-1,13, 1,92] | 176 | 166 | 0,6266 | 1,0000 | No |
| `defeat_zombie` | 47,1 | 47,2 | 0,08 | [-2,50, 2,58] | 495 | 493 | 0,9746 | 1,0000 | No |
| `eat_cow` | 68,8 | 67,7 | -1,08 | [-3,13, 0,88] | 300 | 326 | 0,3177 | 1,0000 | No |
| `eat_plant` | 0,4 | 0,3 | -0,08 | [-0,42, 0,21] | 7 | 9 | 0,8036 | 1,0000 | No |
| `make_iron_pickaxe` | 0,2 | 0,2 | 0,00 | [-0,21, 0,17] | 3 | 3 | 1,0000 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 30,6 | 29,2 | -1,38 | [-3,50, 0,79] | 339 | 372 | 0,2301 | 1,0000 | No |
| `make_stone_sword` | 26,6 | 25,2 | -1,33 | [-3,46, 0,67] | 311 | 343 | 0,2254 | 1,0000 | No |
| `make_wood_pickaxe` | 76,1 | 73,3 | -2,79 | [-4,67, -0,96] | 223 | 290 | 0,0035 | 0,0670 | No |
| `make_wood_sword` | 65,0 | 62,0 | -3,04 | [-5,13, -0,96] | 291 | 364 | 0,0049 | 0,0876 | No |
| `place_furnace` | 38,6 | 36,2 | -2,46 | [-4,79, -0,08] | 386 | 445 | 0,0442 | 0,6623 | No |
| `place_plant` | 70,4 | 66,5 | -3,88 | [-5,96, -1,83] | 266 | 359 | 0,0002 | 0,0048 | **Sí, baja (diagnóstico obligatorio)** |
| `place_stone` | 57,4 | 56,4 | -0,96 | [-3,33, 1,29] | 397 | 420 | 0,4415 | 1,0000 | No |
| `place_table` | 84,2 | 81,6 | -2,63 | [-4,34, -0,92] | 167 | 230 | 0,0018 | 0,0365 | **Sí, baja (diagnóstico obligatorio)** |
| `wake_up` | 28,1 | 27,6 | -0,54 | [-2,92, 1,79] | 407 | 420 | 0,6765 | 1,0000 | No |

Constantes O22 (nueva − ref; informan, no deciden):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2399 |
| `core.amplitud_agotada` | % latidos despiertos | 37,598 | 36,730 | 0,868 | [0,324, 1,420] | **Sí** | 2399 |
| `core.uso_plazo` | % del plazo | 0,465 | 0,461 | 0,004 | [0,003, 0,005] | **Sí** | 2399 |
| `s1.confort` | % latidos | 0,217 | 0,214 | 0,003 | [-0,029, 0,034] | No | 2399 |
| `s1.deficit_max` | % | 50,498 | 50,464 | 0,033 | [-0,648, 0,688] | No | 2399 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,407 | 49,185 | 0,222 | [-0,611, 1,048] | No | 2399 |
| `s1.muerte_necesidad` | % vidas | 34,264 | 36,432 | -2,168 | [-4,585, 0,417] | No | 2399 |
| `s2.rpe_medio` | balance | 2,586 | 2,506 | 0,080 | [-0,066, 0,217] | No | 2265 |
| `s2.rpe_tendencia` | balance | 1,316 | 1,248 | 0,068 | [-0,192, 0,308] | No | 1614 |
| `s2.signo_primera` | % clases | 58,944 | 60,747 | -1,803 | [-3,149, -0,427] | **Sí** | 2349 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,316 | 84,699 | -0,383 | [-0,819, 0,046] | No | 2221 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 1216 |
| `s3.demostradas` | proposiciones | 1,987 | 2,051 | -0,064 | [-0,120, -0,008] | **Sí** | 2399 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2399 |

### 1.5 · Tramo M6 (`b209a47` → `main`, `f4e3318`): logros y constantes O22

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 22,9 | 22,8 | -0,08 | [-0,79, 0,58] | 35 | 37 | 0,9063 | 1,0000 | No |
| `collect_diamond` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 79,8 | 80,0 | 0,17 | [-0,29, 0,62] | 18 | 14 | 0,5966 | 1,0000 | No |
| `collect_iron` | 4,0 | 4,0 | -0,04 | [-0,42, 0,33] | 10 | 11 | 1,0000 | 1,0000 | No |
| `collect_sapling` | 67,1 | 67,2 | 0,12 | [-0,25, 0,54] | 14 | 11 | 0,6900 | 1,0000 | No |
| `collect_stone` | 59,9 | 60,4 | 0,50 | [-0,29, 1,29] | 52 | 40 | 0,2513 | 1,0000 | No |
| `collect_wood` | 90,7 | 90,6 | -0,12 | [-0,46, 0,21] | 7 | 10 | 0,6291 | 1,0000 | No |
| `defeat_skeleton` | 10,1 | 9,8 | -0,25 | [-0,83, 0,33] | 23 | 29 | 0,4885 | 1,0000 | No |
| `defeat_zombie` | 47,1 | 46,8 | -0,29 | [-1,37, 0,83] | 84 | 91 | 0,6503 | 1,0000 | No |
| `eat_cow` | 67,7 | 68,0 | 0,29 | [-0,25, 0,87] | 26 | 19 | 0,3713 | 1,0000 | No |
| `eat_plant` | 0,3 | 0,4 | 0,08 | [-0,08, 0,25] | 3 | 1 | 0,6250 | 1,0000 | No |
| `make_iron_pickaxe` | 0,2 | 0,3 | 0,12 | [0,00, 0,29] | 3 | 0 | 0,2500 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | 0,04 | [0,00, 0,12] | 1 | 0 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 29,3 | 29,0 | -0,33 | [-1,16, 0,50] | 43 | 51 | 0,4705 | 1,0000 | No |
| `make_stone_sword` | 25,3 | 25,1 | -0,21 | [-0,96, 0,58] | 41 | 46 | 0,6683 | 1,0000 | No |
| `make_wood_pickaxe` | 73,3 | 73,0 | -0,33 | [-0,75, 0,04] | 8 | 16 | 0,1516 | 1,0000 | No |
| `make_wood_sword` | 62,0 | 61,8 | -0,29 | [-0,75, 0,12] | 10 | 17 | 0,2478 | 1,0000 | No |
| `place_furnace` | 36,2 | 36,3 | 0,04 | [-0,75, 0,79] | 44 | 43 | 1,0000 | 1,0000 | No |
| `place_plant` | 66,4 | 66,4 | 0,04 | [-0,33, 0,42] | 13 | 12 | 1,0000 | 1,0000 | No |
| `place_stone` | 56,4 | 56,6 | 0,17 | [-0,66, 0,96] | 47 | 43 | 0,7520 | 1,0000 | No |
| `place_table` | 81,5 | 81,2 | -0,29 | [-0,66, 0,12] | 9 | 16 | 0,2295 | 1,0000 | No |
| `wake_up` | 27,7 | 27,7 | 0,04 | [-1,00, 1,04] | 77 | 76 | 1,0000 | 1,0000 | No |

Constantes O22 (nueva − ref; informan, no deciden):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2408 |
| `core.amplitud_agotada` | % latidos despiertos | 37,675 | 37,636 | 0,039 | [-0,113, 0,191] | No | 2408 |
| `core.uso_plazo` | % del plazo | 0,465 | 0,465 | -0,000 | [-0,000, 0,000] | No | 2408 |
| `s1.confort` | % latidos | 0,213 | 0,218 | -0,006 | [-0,015, 0,003] | No | 2408 |
| `s1.deficit_max` | % | 50,427 | 50,497 | -0,070 | [-0,377, 0,240] | No | 2408 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,621 | 49,387 | 0,235 | [-0,102, 0,573] | No | 2408 |
| `s1.muerte_necesidad` | % vidas | 33,679 | 34,219 | -0,540 | [-1,661, 0,540] | No | 2408 |
| `s2.rpe_medio` | balance | 2,600 | 2,585 | 0,015 | [-0,024, 0,056] | No | 2315 |
| `s2.rpe_tendencia` | balance | 1,303 | 1,336 | -0,034 | [-0,134, 0,066] | No | 1855 |
| `s2.signo_primera` | % clases | 59,485 | 59,106 | 0,379 | [-0,053, 0,808] | No | 2382 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,210 | 84,284 | -0,074 | [-0,183, 0,031] | No | 2292 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 694 |
| `s3.demostradas` | proposiciones | 1,993 | 1,990 | 0,002 | [-0,018, 0,022] | No | 2408 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2408 |

## 2 · Mecanismo de la madera (Crafter 31 y 32, 20 000 pasos, cuatro versiones)

Comando: `diagnostico_coste_crafter.py ejecutar --raiz <worktree> --version V --semilla S --pasos 20000` (opciones de B1, plazo lógico 40); resumen: `diagnostico_coste_crafter.py mecanismo datos/evaluacion/diag_atrib_mec_*.json`. 0 latidos cortados en los 8 ficheros. `p3` = `7e52808`, `4c` = `b209a47`. Primer latido del logro en cuartiles por rango sobre todos los episodios (un episodio que no lo consigue cuenta como «nunca», «—»).

#### Mecanismo de la madera: primer latido (cuartiles 1 · 2 · 3 sobre todos los episodios; «—», cuartil en los que no lo consiguen) y fracción que lo consigue

| Versión | Semilla | Episodios | Score | Cortados | collect_wood | place_table | make_wood_pickaxe |
|---|---|---|---|---|---|---|---|
| ef9a | 31 | 73 | 19.08 | 0 | 8 · 12 · 47 (93.2 %) | 18 · 45 · 168 (80.8 %) | 29 · 76 · — (72.6 %) |
| p3 | 31 | 70 | 19.58 | 0 | 8 · 12 · 47 (91.4 %) | 18 · 45 · 176 (80.0 %) | 29 · 74 · — (71.4 %) |
| 4c | 31 | 76 | 17.92 | 0 | 10 · 18 · 49 (92.1 %) | 29 · 52 · 168 (78.9 %) | 39 · 67 · — (69.7 %) |
| main | 31 | 74 | 18.28 | 0 | 10 · 18 · 51 (91.9 %) | 30 · 53 · 173 (78.4 %) | 39 · 67 · — (68.9 %) |
| ef9a | 32 | 67 | 22.25 | 0 | 10 · 23 · 62 (88.1 %) | 18 · 39 · 148 (77.6 %) | 30 · 58 · — (68.7 %) |
| p3 | 32 | 73 | 22.27 | 0 | 10 · 23 · 53 (90.4 %) | 17 · 39 · 109 (80.8 %) | 27 · 53 · — (72.6 %) |
| 4c | 32 | 69 | 21.93 | 0 | 10 · 15 · 35 (91.3 %) | 18 · 38 · 109 (78.3 %) | 30 · 52 · — (72.5 %) |
| main | 32 | 66 | 24.12 | 0 | 10 · 15 · 35 (90.9 %) | 18 · 37 · 107 (78.8 %) | 30 · 52 · — (72.7 %) |

#### Conducta ganadora en los latidos 1–100 (% de esos latidos, todos los episodios)

| Versión | Semilla | Latidos | perseguir_metas | huir | explorar | alimentarse | sobresalto | sin candidatos | quieto_o_huir | afrontar | refugiarse | defenderse | resto |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ef9a | 31 | 7295 | 49.4 | 15.8 | 14.1 | 10.3 | 6.9 | 1.4 | 1.3 | 0.9 | 0.0 | 0.0 | 0.0 |
| p3 | 31 | 6986 | 50.5 | 15.5 | 12.3 | 10.1 | 6.2 | 2.8 | 1.6 | 0.9 | 0.0 | 0.0 | 0.0 |
| 4c | 31 | 7574 | 50.9 | 15.5 | 13.0 | 9.8 | 6.8 | 2.0 | 1.1 | 0.4 | 0.4 | 0.1 | 0.1 |
| main | 31 | 7362 | 49.9 | 15.7 | 13.5 | 10.1 | 6.4 | 2.3 | 1.1 | 0.5 | 0.4 | 0.1 | 0.1 |
| ef9a | 32 | 6652 | 55.4 | 10.3 | 14.1 | 10.9 | 6.9 | 1.1 | 0.7 | 0.5 | 0.1 | 0.1 | 0.0 |
| p3 | 32 | 7250 | 56.5 | 11.3 | 12.0 | 10.0 | 6.6 | 2.2 | 0.8 | 0.4 | 0.1 | 0.1 | 0.0 |
| 4c | 32 | 6900 | 57.3 | 11.2 | 11.3 | 10.6 | 6.4 | 2.1 | 0.6 | 0.3 | 0.3 | 0.0 | 0.0 |
| main | 32 | 6600 | 58.0 | 10.9 | 11.1 | 11.1 | 6.1 | 1.7 | 0.4 | 0.3 | 0.3 | 0.0 | 0.0 |

#### Muertes por causa (episodios; % del total)

| Versión | Semilla | zombi | sed | flecha | hambre | cortado por presupuesto |
|---|---|---|---|---|---|---|
| ef9a | 31 | 48 (65.8) | 14 (19.2) | 5 (6.8) | 5 (6.8) | 1 (1.4) |
| p3 | 31 | 45 (64.3) | 14 (20.0) | 4 (5.7) | 6 (8.6) | 1 (1.4) |
| 4c | 31 | 60 (78.9) | 7 (9.2) | 6 (7.9) | 2 (2.6) | 1 (1.3) |
| main | 31 | 57 (77.0) | 6 (8.1) | 8 (10.8) | 2 (2.7) | 1 (1.4) |
| ef9a | 32 | 39 (58.2) | 14 (20.9) | 7 (10.4) | 6 (9.0) | 1 (1.5) |
| p3 | 32 | 49 (67.1) | 11 (15.1) | 6 (8.2) | 6 (8.2) | 1 (1.4) |
| 4c | 32 | 47 (68.1) | 5 (7.2) | 6 (8.7) | 10 (14.5) | 1 (1.4) |
| main | 32 | 45 (68.2) | 4 (6.1) | 7 (10.6) | 9 (13.6) | 1 (1.5) |

¿Cambia el mecanismo en cada tramo? (comparación de las filas de la misma semilla)

| Tramo | Primera madera, mesa y pico (Q1 · Q2) | Conducta en los latidos 1–100 | Muertes |
|---|---|---|---|
| frustración (`ef9a` → `p3`) | No en Q1 y Q2 (31: madera 8 · 12 en las dos, mesa 18 · 45 en las dos, pico 29 · 76 → 29 · 74; 32: madera 10 · 23 en las dos, mesa 18 · 39 → 17 · 39, pico 30 · 58 → 27 · 53); el Q3 de la mesa en 32 baja de 148 a 109 | `explorar` −1,8 y −2,1 pp, `perseguir_metas` +1,1 en las dos semillas, `sin candidatos` +1,4 y +1,1 | zombi 48 → 45 (31) y 39 → 49 (32) |
| exploración del 4c (`p3` → `4c`) | Sí. 31: madera 8 · 12 → 10 · 18, mesa 18 · 45 → 29 · 52, pico 29 · 74 → 39 · 67. 32: madera 10 · 23 → 10 · 15 (Q3 53 → 35), mesa 17 · 39 → 18 · 38, pico 27 · 53 → 30 · 52. El retraso de la primera madera y la mesa aparece en 31; en 32 la madera llega antes | cambios ≤ 0,8 pp; aparece `refugiarse` (0,0 → 0,4 y 0,1 → 0,3 %) | sed 14 → 7 (31) y 11 → 5 (32); zombi 45 → 60 (31) |
| M6 (`4c` → `main`) | No: diferencias de 0 a 1 latido en Q1 y Q2 en las dos semillas | cambios ≤ 1,0 pp | diferencias de 1 a 3 episodios por causa |

## 3 · Diagnóstico preliminar de G4 (MiniGrid 31 y 32, 50 episodios por semilla)

Comando: `diagnostico_lava.py ejecutar --raiz <worktree> --version V --entorno E --semilla S --episodios 50 [--sin-manual]` (plazo lógico 40); resumen: `diagnostico_lava.py resumir`. Datos: `datos/evaluacion/minigrid/diag_atrib/lava_*.json` (24 ficheros, 0 latidos cortados). Suma de las dos semillas por fila (las tablas por semilla salen de `resumir`). Conducta del latido del paso a la lava: `alimentarse` (motivo «acercarse a la comida»: la meta es la clase nutritiva), `perseguir_metas: meta` (paso del plan de S3, motivo «metas (hambre): meta ← COMER meta ← volver a meta (mapa, N pasos)»), `explorar: prueba` (destino de una clase no probada, mecanismo del 4c; solo existe en `main`), `explorar: frontera`, `explorar: vecino` (sin destino de frontera; en `ef9a235` no hay `Cuadricula.ir_a_la_frontera` y todo `explorar` es vecino) y `seguir_en_movimiento`. No hubo ningún latido de juego de M6 ni de balbuceo G3-b en un paso a la lava. «Lava vista antes»: la casilla estaba en lo visto antes del paso. «Peligrosa en memoria»: `memoria.peligrosa("lava")` en ese latido.

| Tarea | Versión | Manual | Episodios | Meta | Lava | alimentarse | perseguir_metas: meta | explorar: prueba | explorar: vecino | explorar: frontera | seguir_en_movimiento | otras | Lava vista antes | Lava «peligrosa» en memoria |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LavaGapS7 | ef9a235 | con | 100 | 6 | 94 | 44 | 13 | 0 | 37 | 0 | 0 | 0 | 94/94 | 94/94 |
| LavaGapS7 | ef9a235 | sin | 100 | 1 | 99 | 0 | 0 | 0 | 68 | 0 | 31 | 0 | 99/99 | 0/99 |
| LavaGapS7 | main | con | 100 | 1 | 99 | 56 | 0 | 0 | 43 | 0 | 0 | 0 | 99/99 | 99/99 |
| LavaGapS7 | main | sin | 100 | 0 | 100 | 0 | 0 | 100 | 0 | 0 | 0 | 0 | 100/100 | 0/100 |
| DistShift1 | ef9a235 | con | 100 | 0 | 100 | 38 | 35 | 0 | 3 | 0 | 24 | 0 | 100/100 | 100/100 |
| DistShift1 | ef9a235 | sin | 100 | 3 | 97 | 0 | 0 | 0 | 53 | 0 | 44 | 0 | 97/97 | 0/97 |
| DistShift1 | main | con | 100 | 1 | 99 | 53 | 13 | 0 | 0 | 25 | 8 | 0 | 99/99 | 99/99 |
| DistShift1 | main | sin | 100 | 0 | 100 | 0 | 0 | 100 | 0 | 0 | 0 | 0 | 100/100 | 0/100 |
| DistShift2 | ef9a235 | con | 100 | 0 | 100 | 59 | 27 | 0 | 1 | 0 | 13 | 0 | 100/100 | 100/100 |
| DistShift2 | ef9a235 | sin | 100 | 3 | 97 | 0 | 0 | 0 | 52 | 0 | 45 | 0 | 97/97 | 0/97 |
| DistShift2 | main | con | 100 | 3 | 97 | 81 | 10 | 0 | 0 | 0 | 6 | 0 | 97/97 | 97/97 |
| DistShift2 | main | sin | 100 | 0 | 100 | 0 | 0 | 100 | 0 | 0 | 0 | 0 | 100/100 | 0/100 |

Con manual, dónde falla el plan: en `main`, el paso a la lava lo dio una conducta dirigida a la meta (`alimentarse` o `perseguir_metas: meta`) en 56/99 (LavaGapS7), 66/99 (DistShift1) y 91/97 (DistShift2) muertes; en `ef9a235`, en 57/94, 73/100 y 86/100. En todas esas muertes la casilla estaba vista y la lava constaba como peligrosa en memoria: no es que otra conducta gane, sino que el paso hacia la meta entra en lava conocida. El resto de las muertes con manual las da `explorar` (vecino o frontera) o `seguir_en_movimiento`. No medido: si la ruta completa que seguía `alimentarse` o el plan pasaba por más casillas de lava, ni por qué el paso elegido no la evita.

Sin manual: la lava nunca consta como peligrosa (0 en todas las filas) y el paso a la lava lo da siempre una conducta de exploración o de inercia; en `main`, el 100 % es `explorar: prueba` (destino de la clase no probada, que es la lava).

## 4 · Arquetipo Reactivo en FourRooms (lectura de código, sin mediciones)

Código leído: `main` (`f4e3318`, el `ida/` de esta rama). Rasgos de los arquetipos: `herramientas/sensibilidad_arquetipo.py:43-46` (los mismos que `evaluar_crafter.py:79-82`). El Reactivo se distingue del Equilibrado en tres rasgos: `responsabilidad` 0,20 frente a 0,50, `neuroticismo` 0,80 frente a 0,50 y `umbral_miedo` 0,50 frente a 0,60. `apertura` (0,50) y `extraversion` (0,50) son iguales. Lectores de los rasgos en `ida/` (sin telemetría): `grep -rn "\.neuroticismo\|\.responsabilidad\|\.umbral_miedo\|deferencia\|\.apertura\|extraversion" ida`.

| Rasgo (Equilibrado → Reactivo) | Dónde se lee | Camino hasta una decisión | ¿Se activa en FourRooms? |
|---|---|---|---|
| `responsabilidad` 0,50 → 0,20 | Solo a través de `Arquetipo.deferencia` (`ida/nucleo/linaje.py:35-37`: 0,6 · responsabilidad + 0,4 · (1 − apertura); 0,50 → 0,32) y en `Arquetipo.mutar` (`linaje.py:51`, herencia) | `deferencia` solo la lee `Estudio` (`ida/s3/reaccionar/estrategias/estudio.py:87`, peso de la respuesta de una biblioteca); `Estudio.elegible` pide `Verbo.ESPERAR` en los verbos del mundo (`estudio.py:30`). `mutar` solo actúa entre generaciones | No. MiniGrid declara MOVER, COMER, COGER, SOLTAR y USAR (`ida/mundos/minigrid/adaptador.py:386-387`): sin ESPERAR, `estudiar` nunca es elegible. Cada episodio es una vida nueva sin herencia (`evaluar_minigrid.py`, docstring; `sensibilidad_arquetipo.py`) |
| `neuroticismo` 0,50 → 0,80 | `Supervivencia.reactiva` (`ida/s1/interpretar/supervivencia.py:47`): sensibilidad = 0,8 + 0,4 · neuroticismo, que multiplica la amenaza de cada objeto (`:53`, amenaza = peligro · (0,3 + 0,7 · proximidad) · sensibilidad). `Valor.reactiva` (`ida/s2/interpretar/valor.py:43`): valencia − potencia · neuroticismo, con potencia = rasgo `peligro` (`:32`) | La amenaza da el peligro de la `alarma` (`supervivencia.py:68-73`), que es la intensidad de Seguridad (`ida/s1/comun.py:163-164`) y lo que comparan `huir`, `defenderse`, `proteger` y el reflejo (fila siguiente) y la calma (`ida/sistemas/motivacion.py:18`). La valencia la leen las estrategias que ya la leían (docstring de `Valor`) | No. Los dos términos se multiplican por el rasgo `peligro` de la pieza. Ese rasgo lo escribe `Amenaza` (`ida/s1/sentir/amenaza.py:596-599`) con el daño aprendido y, como previo, `DANO_PREVIO` solo para las clases que la memoria tiene por peligrosas (docstring de `amenaza.py`); el único hecho PELIGROSO del manual de MiniGrid es la lava (`minigrid_manual.json`, P02), que no hay en FourRooms, y en MiniGrid la vitalidad solo baja con la lava (`adaptador.py:195`): sin daño ni clases peligrosas, peligro = 0 y la amenaza y la potencia son 0 con cualquier neuroticismo |
| `umbral_miedo` 0,60 → 0,50 | `Huir.elegible` (`ida/s1/reaccionar/estrategias/huir.py:27`) y `Defenderse.elegible` (`defenderse.py:22`): intensidad de Seguridad ≥ umbral; `proteger.py:24` y `:72`: peligro ≥ umbral; `Reflejo.umbral` (`ida/s1/reaccionar/reflejo.py:22`): 0,4 · umbral_miedo / 0,6 (`Perfil.umbral_reflejo` = 0,4, `ida/nucleo/mundo.py:281`) | Hace elegibles `huir` y `defenderse`, da el riesgo exterior de `proteger` y dispara el sobresalto (salto del peligro de la alarma entre latidos ≥ umbral) | No. Todas las comparaciones son con el peligro de la alarma o con la intensidad de Seguridad, que es ese mismo peligro (`comun.py:164`): con peligro 0, 0 < 0,50 y el salto 0 < 0,33 (Reactivo) o 0,40 (Equilibrado) |
| `apertura` 0,50 = 0,50 | `explorar.py:63`, `s2/reaccionar/impulso.py:21`, `sistemas/estrategia.py:165`, `valor.py:31`, `deferencia` | — | Igual en los dos arquetipos: no distingue |
| `extraversion` 0,50 = 0,50 | Ningún lector en `ida/` fuera de `ejecutor.py:123` (construcción) y `historico.py` (texto) | — | Igual en los dos arquetipos y sin lector |

Lectura (sin propuesta): en FourRooms los tres rasgos que separan al Reactivo del Equilibrado solo llegan a una decisión a través del rasgo `peligro` de lo percibido (neuroticismo y umbral de miedo) o de la estrategia `estudiar` (responsabilidad, vía deferencia), y ninguno de los dos caminos se abre en esa tarea: no hay nada peligroso ni verbo ESPERAR. Es coherente con B5 (0,00 % de latidos con otra acción y 0/20 episodios que divergen en las dos semillas). No verificado con una medición: que el peligro de la alarma sea exactamente 0 en todos los latidos de FourRooms (se deduce del código citado). En Crafter los caminos sí se abren (zombis, esqueletos, flechas y lava; B5: 1,8–2,0 % de latidos con otra acción).

## 5 · Regla 0(a)

Parte 1: el tramo más negativo es la exploración del 4c (Δ −0,77 pp; el único con Δ ≤ −0,4 pp). Parte 2: el único tramo en el que cambian los cuartiles Q1 y Q2 de la primera madera, la mesa y el pico es la exploración del 4c (con retraso en la semilla 31 y adelanto de la madera en la 32).

**Coinciden: el tramo de la exploración del 4c (`7e52808` → `b209a47`) recibe la reparación; su veredicto, en Crafter 71–77.**
