### Control de fase (PUERTAS_CONDUCTA.md, apartado 4; 2398 episodios pareados, 2000 réplicas estratificadas por semilla)

Pares: crafter_main_sh_91 frente a crafter_ref1_sh_91 (semilla 91, 340 pareados); crafter_main_sh_92 frente a crafter_ref1_sh_92 (semilla 92, 341 pareados); crafter_main_sh_93 frente a crafter_ref1_sh_93 (semilla 93, 353 pareados); crafter_main_sh_94 frente a crafter_ref1_sh_94 (semilla 94, 336 pareados); crafter_main_sh_95 frente a crafter_ref1_sh_95 (semilla 95, 328 pareados); crafter_main_sh_96 frente a crafter_ref1_sh_96 (semilla 96, 354 pareados); crafter_main_sh_97 frente a crafter_ref1_sh_97 (semilla 97, 346 pareados).
Score en los episodios pareados: 21,30 % (nueva) frente a 21,11 % (ref).
Regla: Δ ≥ -0,3 pp y límite inferior del IC 95 % pareado ≥ -1,0 pp.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | 0,19 pp |
| EE (bootstrap estratificado) | 0,22 pp |
| IC 95 % pareado (percentiles) | [-0,23, 0,64] pp |
| **Veredicto** | **CUMPLE** |

Logros (informan, no deciden): diferencia nueva − ref con el IC del mismo bootstrap; p de McNemar exacta sobre los episodios emparejados, corregida por Holm entre los 22. Solo se cita como cambio un logro con p de Holm < 0,05.

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 23,1 | 24,4 | 1,25 | [0,25, 2,25] | 92 | 62 | 0,0192 | 0,4022 | No |
| `collect_diamond` | 0,0 | 0,0 | 0,04 | [0,00, 0,13] | 1 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 80,2 | 80,8 | 0,54 | [-0,33, 1,46] | 62 | 49 | 0,2546 | 1,0000 | No |
| `collect_iron` | 3,7 | 4,2 | 0,46 | [-0,25, 1,25] | 45 | 34 | 0,2604 | 1,0000 | No |
| `collect_sapling` | 67,4 | 67,6 | 0,21 | [-0,63, 1,04] | 56 | 51 | 0,6992 | 1,0000 | No |
| `collect_stone` | 62,9 | 62,7 | -0,21 | [-1,00, 0,58] | 44 | 49 | 0,6785 | 1,0000 | No |
| `collect_wood` | 92,0 | 91,9 | -0,04 | [-0,38, 0,33] | 10 | 11 | 1,0000 | 1,0000 | No |
| `defeat_skeleton` | 10,0 | 10,0 | 0,00 | [-0,79, 0,88] | 54 | 54 | 1,0000 | 1,0000 | No |
| `defeat_zombie` | 49,2 | 47,0 | -2,25 | [-3,92, -0,63] | 186 | 240 | 0,0101 | 0,2233 | No |
| `eat_cow` | 68,6 | 69,2 | 0,67 | [-0,21, 1,58] | 69 | 53 | 0,1742 | 1,0000 | No |
| `eat_plant` | 0,3 | 0,5 | 0,13 | [-0,13, 0,38] | 6 | 3 | 0,5078 | 1,0000 | No |
| `make_iron_pickaxe` | 0,2 | 0,1 | -0,08 | [-0,29, 0,13] | 2 | 4 | 0,6875 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | -0,04 | [-0,13, 0,00] | 0 | 1 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 29,4 | 30,3 | 0,92 | [-0,13, 2,00] | 97 | 75 | 0,1091 | 1,0000 | No |
| `make_stone_sword` | 25,6 | 26,0 | 0,46 | [-0,67, 1,54] | 92 | 81 | 0,4472 | 1,0000 | No |
| `make_wood_pickaxe` | 76,3 | 76,4 | 0,04 | [-0,50, 0,58] | 22 | 21 | 1,0000 | 1,0000 | No |
| `make_wood_sword` | 64,6 | 64,8 | 0,21 | [-0,46, 0,88] | 36 | 31 | 0,6254 | 1,0000 | No |
| `place_furnace` | 37,7 | 37,7 | 0,04 | [-0,96, 1,00] | 80 | 79 | 1,0000 | 1,0000 | No |
| `place_plant` | 66,6 | 67,0 | 0,38 | [-0,46, 1,21] | 59 | 50 | 0,4437 | 1,0000 | No |
| `place_stone` | 60,3 | 60,6 | 0,21 | [-0,58, 1,04] | 51 | 46 | 0,6849 | 1,0000 | No |
| `place_table` | 83,5 | 83,5 | 0,00 | [-0,38, 0,42] | 13 | 13 | 1,0000 | 1,0000 | No |
| `wake_up` | 28,4 | 28,4 | 0,04 | [-1,25, 1,42] | 137 | 136 | 1,0000 | 1,0000 | No |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2398 |
| `core.amplitud_agotada` | % latidos despiertos | 37,741 | 37,317 | 0,424 | [0,203, 0,641] | **Sí** | 2398 |
| `core.uso_plazo` | % del plazo | 0,465 | 0,464 | 0,000 | [-0,000, 0,001] | No | 2398 |
| `s1.confort` | % latidos | 0,207 | 0,206 | 0,001 | [-0,004, 0,006] | No | 2398 |
| `s1.deficit_max` | % | 50,515 | 50,529 | -0,015 | [-0,391, 0,341] | No | 2398 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,887 | 49,690 | 0,197 | [-0,205, 0,603] | No | 2398 |
| `s1.muerte_necesidad` | % vidas | 34,737 | 33,987 | 0,751 | [-1,209, 2,460] | No | 2398 |
| `s2.rpe_medio` | balance | 2,588 | 2,576 | 0,012 | [-0,067, 0,087] | No | 2314 |
| `s2.rpe_tendencia` | balance | 1,354 | 1,371 | -0,017 | [-0,173, 0,139] | No | 1814 |
| `s2.signo_primera` | % clases | 60,346 | 60,374 | -0,028 | [-0,624, 0,593] | No | 2359 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,135 | 84,144 | -0,009 | [-0,191, 0,152] | No | 2273 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 621 |
| `s3.demostradas` | proposiciones | 1,741 | 2,015 | -0,273 | [-0,308, -0,238] | **Sí** | 2398 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2398 |
