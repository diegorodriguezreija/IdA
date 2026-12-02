### Medición secuencial D17 (limpieza, 350 episodios pareados, 2000 réplicas)

Pares: g3amp_b_31 frente a g2_31 (semilla 31, 350 pareados).
Avance: 100,000 / 200,000 pasos (50,0 %) → Mirada: **50 % (z = 2,86)**
Score en los episodios pareados: 20,73 % frente a 17,52 %.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | 3,20 pp |
| EE (bootstrap estratificado) | 0,85 pp |
| IC secuencial (Δ ± z·EE) | [0,78, 5,63] pp |
| **Veredicto** | **CUMPLE** |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 350 |
| `core.amplitud_agotada` | % latidos despiertos | 36,210 | 39,740 | -3,530 | [-4,822, -2,294] | **Sí** | 350 |
| `core.uso_plazo` | % del plazo | 0,463 | 0,452 | 0,011 | [0,009, 0,014] | **Sí** | 350 |
| `s1.confort` | % latidos | 0,210 | 0,186 | 0,024 | [-0,060, 0,112] | No | 350 |
| `s1.deficit_max` | % | 51,029 | 50,891 | 0,138 | [-1,533, 1,837] | No | 350 |
| `s1.dano_100` | vitalidad / 100 latidos | 50,136 | 50,310 | -0,174 | [-1,845, 1,555] | No | 350 |
| `s1.muerte_necesidad` | % vidas | 38,000 | 36,000 | 2,000 | [-4,857, 8,857] | No | 350 |
| `s2.rpe_medio` | balance | 2,894 | 3,842 | -0,947 | [-1,378, -0,525] | **Sí** | 328 |
| `s2.rpe_tendencia` | balance | 1,869 | 1,791 | 0,079 | [-0,564, 0,800] | No | 214 |
| `s2.signo_primera` | % clases | 63,451 | 70,189 | -6,739 | [-10,201, -3,299] | **Sí** | 341 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,954 | 83,445 | 1,509 | [0,335, 2,721] | **Sí** | 330 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 183 |
| `s3.demostradas` | proposiciones | 1,914 | 1,806 | 0,109 | [-0,040, 0,263] | No | 350 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 350 |

