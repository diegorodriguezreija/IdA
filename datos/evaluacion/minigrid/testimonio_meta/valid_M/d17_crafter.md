### D17 de conducta por paso (PUERTAS_CONDUCTA.md, apartado 4; 1008 episodios pareados, 2000 réplicas estratificadas por semilla)

Pares: crafter_M_116 frente a crafter_T_116 (semilla 116, 336 pareados); crafter_M_117 frente a crafter_T_117 (semilla 117, 333 pareados); crafter_M_118 frente a crafter_T_118 (semilla 118, 339 pareados).
Score en los episodios pareados: 20,98 % (nueva) frente a 21,14 % (ref).
Regla: Δ ≥ -0,3 pp y límite inferior del IC 95 % pareado ≥ -1,5 pp.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | -0,16 pp |
| EE (bootstrap estratificado) | 0,12 pp |
| IC 95 % pareado (percentiles) | [-0,40, 0,05] pp |
| **Veredicto** | **CUMPLE** |

Logros (informan, no deciden): diferencia nueva − ref con el IC del mismo bootstrap; p de McNemar exacta sobre los episodios emparejados, corregida por Holm entre los 22. Solo se cita como cambio un logro con p de Holm < 0,05.

| Logro | Ref (%) | Nueva (%) | Diferencia (pp) | IC 95 % pareado (pp) | b (solo nueva) | c (solo ref.) | p | p de Holm | ¿Cambio? |
|---|---|---|---|---|---|---|---|---|---|
| `collect_coal` | 24,1 | 24,2 | 0,10 | [-0,60, 0,79] | 7 | 6 | 1,0000 | 1,0000 | No |
| `collect_diamond` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `collect_drink` | 81,2 | 81,2 | 0,00 | [-0,40, 0,40] | 2 | 2 | 1,0000 | 1,0000 | No |
| `collect_iron` | 3,0 | 2,8 | -0,20 | [-0,60, 0,20] | 1 | 3 | 0,6250 | 1,0000 | No |
| `collect_sapling` | 65,8 | 65,6 | -0,20 | [-0,79, 0,30] | 3 | 5 | 0,7266 | 1,0000 | No |
| `collect_stone` | 59,7 | 59,6 | -0,10 | [-0,79, 0,60] | 6 | 7 | 1,0000 | 1,0000 | No |
| `collect_wood` | 91,3 | 91,2 | -0,10 | [-0,30, 0,00] | 0 | 1 | 1,0000 | 1,0000 | No |
| `defeat_skeleton` | 10,8 | 11,1 | 0,30 | [-0,30, 0,99] | 7 | 4 | 0,5488 | 1,0000 | No |
| `defeat_zombie` | 47,5 | 47,7 | 0,20 | [-0,79, 1,29] | 14 | 12 | 0,8450 | 1,0000 | No |
| `eat_cow` | 70,1 | 70,1 | 0,00 | [-0,40, 0,40] | 2 | 2 | 1,0000 | 1,0000 | No |
| `eat_plant` | 0,7 | 0,7 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_iron_pickaxe` | 0,3 | 0,2 | -0,10 | [-0,30, 0,00] | 0 | 1 | 1,0000 | 1,0000 | No |
| `make_iron_sword` | 0,0 | 0,0 | 0,00 | [0,00, 0,00] | 0 | 0 | 1,0000 | 1,0000 | No |
| `make_stone_pickaxe` | 29,8 | 29,3 | -0,50 | [-0,99, 0,00] | 1 | 6 | 0,1250 | 1,0000 | No |
| `make_stone_sword` | 26,1 | 25,7 | -0,40 | [-0,99, 0,10] | 2 | 6 | 0,2891 | 1,0000 | No |
| `make_wood_pickaxe` | 72,9 | 72,5 | -0,40 | [-0,79, -0,10] | 0 | 4 | 0,1250 | 1,0000 | No |
| `make_wood_sword` | 62,0 | 61,7 | -0,30 | [-0,69, 0,10] | 1 | 4 | 0,3750 | 1,0000 | No |
| `place_furnace` | 36,8 | 36,7 | -0,10 | [-0,79, 0,69] | 7 | 8 | 1,0000 | 1,0000 | No |
| `place_plant` | 64,9 | 64,7 | -0,20 | [-0,79, 0,30] | 3 | 5 | 0,7266 | 1,0000 | No |
| `place_stone` | 56,6 | 56,4 | -0,20 | [-0,99, 0,60] | 7 | 9 | 0,8036 | 1,0000 | No |
| `place_table` | 82,0 | 81,6 | -0,40 | [-0,79, -0,10] | 0 | 4 | 0,1250 | 1,0000 | No |
| `wake_up` | 29,8 | 29,8 | 0,00 | [-0,89, 0,89] | 10 | 10 | 1,0000 | 1,0000 | No |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 1008 |
| `core.amplitud_agotada` | % latidos despiertos | 38,305 | 38,223 | 0,081 | [-0,057, 0,238] | No | 1008 |
| `core.uso_plazo` | % del plazo | 0,466 | 0,466 | -0,000 | [-0,000, 0,000] | No | 1008 |
| `s1.confort` | % latidos | 0,211 | 0,213 | -0,002 | [-0,008, 0,003] | No | 1008 |
| `s1.deficit_max` | % | 51,389 | 51,225 | 0,164 | [-0,092, 0,463] | No | 1008 |
| `s1.dano_100` | vitalidad / 100 latidos | 48,940 | 49,152 | -0,212 | [-0,561, 0,095] | No | 1008 |
| `s1.muerte_necesidad` | % vidas | 35,913 | 36,111 | -0,198 | [-1,290, 0,992] | No | 1008 |
| `s2.rpe_medio` | balance | 2,510 | 2,515 | -0,005 | [-0,042, 0,031] | No | 966 |
| `s2.rpe_tendencia` | balance | 1,176 | 1,151 | 0,026 | [-0,054, 0,102] | No | 817 |
| `s2.signo_primera` | % clases | 59,727 | 59,606 | 0,121 | [-0,281, 0,490] | No | 992 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,077 | 84,192 | -0,116 | [-0,242, -0,003] | **Sí** | 956 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 299 |
| `s3.demostradas` | proposiciones | 2,044 | 2,047 | -0,003 | [-0,026, 0,017] | No | 1008 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 1008 |

