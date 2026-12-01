### Medición secuencial D17 (limpieza, 704 episodios pareados, 2000 réplicas)

Pares: g2_31 frente a f1c_31 (semilla 31, 352 pareados); g2_32 frente a f1c_32 (semilla 32, 352 pareados).
Avance: 200,000 / 200,000 pasos (100,0 %) → Mirada: **100 % (z = 2,02)**
Score en los episodios pareados: 17,84 % frente a 17,69 %.

| Medida | Valor |
|---|---|
| Δ (nueva − ref) | 0,15 pp |
| EE (bootstrap estratificado) | 0,15 pp |
| IC secuencial (Δ ± z·EE) | [-0,15, 0,44] pp |
| IC 95 % percentil (comparación) | [-0,12, 0,45] pp |
| **Veredicto** | **CUMPLE** |

Constantes por sistema (O22; nueva − ref, media por episodio en los pares con dato; informativo, no entra en el veredicto de D17):

| Constante | Unidad | nueva | ref | Diferencia | IC 95 % pareado | ¿Excluye el 0? | Pares con dato |
|---|---|---|---|---|---|---|---|
| `core.cortados` | % latidos despiertos | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 704 |
| `core.amplitud_agotada` | % latidos despiertos | 39,626 | 39,611 | 0,016 | [-0,150, 0,180] | No | 704 |
| `core.uso_plazo` | % del plazo | 0,449 | 0,449 | 0,000 | [-0,000, 0,000] | No | 704 |
| `s1.confort` | % latidos | 0,177 | 0,179 | -0,003 | [-0,016, 0,005] | No | 704 |
| `s1.deficit_max` | % | 50,643 | 50,652 | -0,009 | [-0,286, 0,304] | No | 704 |
| `s1.dano_100` | vitalidad / 100 latidos | 49,883 | 49,881 | 0,001 | [-0,390, 0,402] | No | 704 |
| `s1.muerte_necesidad` | % vidas | 33,949 | 34,659 | -0,710 | [-2,131, 0,568] | No | 704 |
| `s2.rpe_medio` | balance | 3,429 | 3,409 | 0,019 | [-0,033, 0,083] | No | 681 |
| `s2.rpe_tendencia` | balance | 1,692 | 1,714 | -0,022 | [-0,126, 0,080] | No | 509 |
| `s2.signo_primera` | % clases | 70,424 | 70,281 | 0,143 | [-0,488, 0,794] | No | 699 |
| `s3.acierto_modelo` | % | — | — | sin pares con dato (episodios con dato: 0 y 0) | — | — | 0 |
| `s3.acierto_requisitos` | % | 83,723 | 83,975 | -0,252 | [-0,443, -0,075] | **Sí** | 685 |
| `s3.estrategias_completadas` | % | 100,000 | 100,000 | 0,000 | [0,000, 0,000] | No | 516 |
| `s3.demostradas` | proposiciones | 1,878 | 1,866 | 0,011 | [-0,011, 0,034] | No | 704 |
| `s3.refutadas` | proposiciones | 0,000 | 0,000 | 0,000 | [0,000, 0,000] | No | 704 |
