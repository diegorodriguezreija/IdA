### Medición secuencial D17 (limpieza, 350 episodios pareados, 2000 réplicas)

Pares: g3amp_a_31 frente a g2_31 (semilla 31, 350 pareados).
Avance: 100,000 / 200,000 pasos (50,0 %) → Mirada: **50 % (z = 2,86)**
Score en los episodios pareados: 21,44 % frente a 17,52 %.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | 3,92 pp |
| EE (bootstrap estratificado) | 0,93 pp |
| IC secuencial (Δ ± z·EE) | [1,28, 6,57] pp |
| **Veredicto** | **CUMPLE** |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 350 |
| `core.amplitud_agotada` | % latidos despiertos | 35,975 | 39,740 | -3,764 | [-5,062, -2,556] | **Sí** | 350 |
| `core.uso_plazo` | % del plazo | 0,453 | 0,452 | 0,001 | [-0,001, 0,003] | No | 350 |
| `s1.confort` | % latidos | 0,213 | 0,186 | 0,027 | [-0,060, 0,116] | No | 350 |
| `s1.deficit_max` | % | 51,024 | 50,891 | 0,133 | [-1,587, 1,874] | No | 350 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,802 | 50,310 | -0,508 | [-2,214, 1,266] | No | 350 |
| `s1.muerte_necesidad` | % vidas | 38,286 | 36,000 | 2,286 | [-4,286, 9,143] | No | 350 |
| `s2.rpe_medio` | balance | 2,921 | 3,842 | -0,921 | [-1,341, -0,510] | **Sí** | 328 |
| `s2.rpe_tendencia` | balance | 1,923 | 1,741 | 0,181 | [-0,473, 0,908] | No | 212 |
| `s2.signo_primera` | % clases | 64,430 | 70,276 | -5,847 | [-9,209, -2,557] | **Sí** | 342 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 84,995 | 83,425 | 1,570 | [0,411, 2,763] | **Sí** | 329 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 184 |
| `s3.demostradas` | proposiciones | 1,923 | 1,806 | 0,117 | [-0,029, 0,277] | No | 350 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 350 |

