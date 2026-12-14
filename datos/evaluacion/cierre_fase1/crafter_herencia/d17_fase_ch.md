### Control de fase (PUERTAS_CONDUCTA.md, apartado 4; 2733 episodios pareados, 2000 réplicas estratificadas por semilla)

Pares: crafter_main_ch_91 frente a crafter_ref1_ch_91 (semilla 91, 399 pareados); crafter_main_ch_92 frente a crafter_ref1_ch_92 (semilla 92, 402 pareados); crafter_main_ch_93 frente a crafter_ref1_ch_93 (semilla 93, 401 pareados); crafter_main_ch_94 frente a crafter_ref1_ch_94 (semilla 94, 422 pareados); crafter_main_ch_95 frente a crafter_ref1_ch_95 (semilla 95, 347 pareados); crafter_main_ch_96 frente a crafter_ref1_ch_96 (semilla 96, 385 pareados); crafter_main_ch_97 frente a crafter_ref1_ch_97 (semilla 97, 377 pareados).
Score en los episodios pareados: 6,78 % (nueva) frente a 5,14 % (ref).
Regla: Δ ≥ -0,3 pp y límite inferior del IC 95 % pareado ≥ -1,0 pp.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | 1,63 pp |
| EE (bootstrap estratificado) | 0,21 pp |
| IC 95 % pareado (percentiles) | [1,22, 2,03] pp |
| **Veredicto** | **CUMPLE** |

Logros (informan, no deciden): diferencia nueva − ref con el IC del mismo bootstrap; p de McNemar exacta sobre los episodios emparejados, corregida por Holm entre los 22. Solo se cita como cambio un logro con p de Holm < 0,05.

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 0,8 | 2,0 | 1,24 | [0,66, 1,87] | 54 | 20 | 0,0001 | 0,0013 | **Sí, sube** |
| `collect_diamond` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 52,8 | 68,1 | 15,29 | [13,47, 17,31] | 669 | 251 | 0,0000 | 0,0000 | **Sí, sube** |
| `collect_iron` | 0,2 | 0,1 | -0,11 | [-0,29, 0,07] | 2 | 5 | 0,4531 | 1,0000 | No |
| `collect_sapling` | 14,3 | 53,8 | 39,44 | [37,14, 41,64] | 1250 | 172 | 0,0000 | 0,0000 | **Sí, sube** |
| `collect_stone` | 5,2 | 7,9 | 2,74 | [1,50, 3,99] | 184 | 109 | 0,0000 | 0,0002 | **Sí, sube** |
| `collect_wood` | 78,5 | 85,4 | 6,92 | [5,12, 8,67] | 414 | 225 | 0,0000 | 0,0000 | **Sí, sube** |
| `defeat_skeleton` | 8,7 | 12,4 | 3,66 | [2,16, 5,16] | 287 | 187 | 0,0000 | 0,0001 | **Sí, sube** |
| `defeat_zombie` | 75,4 | 74,8 | -0,59 | [-2,71, 1,57] | 465 | 481 | 0,6258 | 1,0000 | No |
| `eat_cow` | 55,3 | 68,5 | 13,25 | [10,87, 15,55] | 724 | 362 | 0,0000 | 0,0000 | **Sí, sube** |
| `eat_plant` | 0,0 | 0,1 | 0,11 | [0,00, 0,26] | 3 | 0 | 0,2500 | 1,0000 | No |
| `make_iron_pickaxe` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 1,4 | 2,3 | 0,95 | [0,29, 1,61] | 57 | 31 | 0,0073 | 0,0808 | No |
| `make_stone_sword` | 0,5 | 1,2 | 0,70 | [0,22, 1,17] | 30 | 11 | 0,0043 | 0,0519 | No |
| `make_wood_pickaxe` | 11,3 | 16,0 | 4,61 | [2,93, 6,26] | 352 | 226 | 0,0000 | 0,0000 | **Sí, sube** |
| `make_wood_sword` | 3,5 | 4,0 | 0,44 | [-0,51, 1,39] | 94 | 82 | 0,4071 | 1,0000 | No |
| `place_furnace` | 1,6 | 2,5 | 0,88 | [0,22, 1,50] | 57 | 33 | 0,0149 | 0,1467 | No |
| `place_plant` | 7,9 | 10,9 | 2,96 | [1,61, 4,39] | 251 | 170 | 0,0001 | 0,0013 | **Sí, sube** |
| `place_stone` | 4,0 | 4,5 | 0,55 | [-0,44, 1,57] | 108 | 93 | 0,3234 | 1,0000 | No |
| `place_table` | 28,6 | 33,7 | 5,09 | [2,89, 7,17] | 629 | 490 | 0,0000 | 0,0005 | **Sí, sube** |
| `wake_up` | 7,9 | 9,8 | 1,83 | [0,40, 3,29] | 227 | 177 | 0,0147 | 0,1467 | No |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 2733 |
| `core.amplitud_agotada` | % latidos despiertos | 37,690 | 34,417 | 3,273 | [2,696, 3,928] | **Sí** | 2733 |
| `core.uso_plazo` | % del plazo | 0,467 | 0,468 | -0,001 | [-0,003, 0,001] | No | 2733 |
| `s1.confort` | % latidos | 0,229 | 0,132 | 0,097 | [0,065, 0,130] | **Sí** | 2733 |
| `s1.deficit_max` | % | 48,045 | 49,767 | -1,722 | [-2,309, -1,163] | **Sí** | 2733 |
| `s1.dano_100` | vitalidad / 100 latidos | 57,940 | 58,471 | -0,532 | [-1,705, 0,670] | No | 2733 |
| `s1.muerte_necesidad` | % vidas | 26,857 | 32,309 | -5,452 | [-7,794, -3,037] | **Sí** | 2733 |
| `s2.rpe_medio` | balance | 4,091 | 4,872 | -0,781 | [-0,905, -0,660] | **Sí** | 2649 |
| `s2.rpe_tendencia` | balance | 2,918 | 2,573 | 0,344 | [0,120, 0,584] | **Sí** | 1675 |
| `s2.signo_primera` | % clases | 66,188 | 70,727 | -4,539 | [-6,134, -2,949] | **Sí** | 2569 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 66,921 | 80,331 | -13,410 | [-15,286, -11,489] | **Sí** | 2131 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 504 |
| `s3.demostradas` | proposiciones | 1,731 | 1,611 | 0,120 | [0,080, 0,163] | **Sí** | 2733 |
| `s3.refutadas` | proposiciones | 0,003 | 0,000 | 0,003 | [0,001, 0,005] | **Sí** | 2733 |
