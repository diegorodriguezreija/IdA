# Informe · Room-Monster-15x15 con semilla 43 (60 linajes)

- **Fecha:** 2026-12-24 · **Rama:** `medicion/dosis-herencia` (en `wt-73`, sin tocar `ida/` ni `herramientas/arnes/`)
- **Configuración:** núcleo v2, `contrato=2`, sin manual, plazo lógico 40, **0 latidos cortados** (4927 s ≈ 1,37 h en WSL con `procesos=1`). **Semilla 43 sola** (sin mezclar con la 41), **60 linajes × 100 vidas**, orden ejecutado: `XB`, `FWB`, `FB`.
- **Comando:** `~/ida-venv/bin/python -u -m herramientas.combinaciones --bloque wsl --semilla 43 --linajes 60 --procesos 1 --condicion XB --condicion FWB --condicion FB --salida ../tmp/combinaciones_75_s43/resultados_s43.jsonl`
- **Datos:** [`resultados_s43.jsonl`](resultados_s43.jsonl), [`PREDICCIONES_S43.md`](PREDICCIONES_S43.md). No es un veredicto ni cambia la regla del encargo 75: informa sobre si merece la pena gastar una vuelta formal.

## Resultados (semilla 43 sola, 60 linajes; % éxito; diferencias emparejadas [IC 95 %])

### Vidas 41–60

| Condición | Media [IC 95 %] | Mediana | Dif. vs. `XB` [IC 95 %] | Hundidos (≤25 %) | Disparos `B`/vida | Notas |
| --- | ---: | ---: | ---: | :---: | ---: | --- |
| `XB` | 67,0 [63,4; 70,6] | 67,5 | ref. | 1/60 | 7,53 (todas: 7,67) | sin aprender |
| `FWB` | 83,5 [80,4; 86,6] | 85,0 | **+16,5** [+11,8; +21,2] | 0/60 | 6,78 (todas: 7,02) | corta W 55,4 % |
| `FB` | 79,4 [75,1; 83,7] | 85,0 | **+12,4** [+6,4; +18,4] | 1/60 | 6,56 (todas: 7,03) | — |

- **`FB − FWB` (`41–60`):** **−4,1 [−9,5; +1,3]**

### Vidas 81–100

| Condición | Media [IC 95 %] | Mediana | Dif. vs. `XB` [IC 95 %] | Hundidos (≤25 %) | Disparos `B`/vida | Notas |
| --- | ---: | ---: | ---: | :---: | ---: | --- |
| `XB` | 66,5 [63,1; 69,9] | 67,5 | ref. | 2/60 | 7,59 (todas: 7,67) | sin aprender |
| `FWB` | 82,2 [78,0; 86,3] | 85,0 | **+15,7** [+10,6; +20,7] | 0/60 | 6,69 (todas: 7,02) | corta W 60,1 % |
| `FB` | 80,0 [75,6; 84,4] | 85,0 | **+13,5** [+7,7; +19,3] | 0/60 | 7,03 (todas: 7,03) | rachas: med. 1,20, 82,0 % sueltos, 71,3 % desap. |

- **`FB − FWB` (`81–100`):** **−2,2 [−8,3; +3,9]**

## Lectura y predicciones

- **Margen sobre `XB` (`81–100`):** `FWB` alcanza **82,2 %** (`0/60` hundidos) y **+15,7 [+10,6; +20,7]** sobre `XB` (`66,5 %`); `FB` alcanza **80,0 %** (`0/60` hundidos) y **+13,5 [+7,7; +19,3]** sobre `XB`. En las dos ventanas, `FB − FWB` es negativa con el 0 dentro del IC 95 % (`−4,1` en `41–60` y `−2,2` en `81–100`).
- **Disparos de `B`:** estables en las tres condiciones (`7,59` en `XB`, `6,69` en `FWB`, `7,03` en `FB` en `81–100`), confirmando que la comparación frente a `XB` es válida.
- **Para valorar la vuelta formal:** `FWB` supera holgadamente el 70 % (`82,2 %`) y queda ligeramente por encima de `+15` sobre `XB` (`+15,7`), aunque el IC 95 % (`[+10,6; +20,7]`) abarca valores por debajo y por encima de `+15`, por lo que el paso de la segunda puerta en una vuelta formal de 60 linajes no está asegurado con holgura (depende de un margen estrecho en torno a `+15`).
- **Predicciones que fallaron** (frente a [`PREDICCIONES_S43.md`](PREDICCIONES_S43.md)): subestimé a `FWB` en `81–100` (predije `77,0 %`, `+12,5` vs. `XB`, y `FB − FWB = +0,5`; salió `82,2 %`, `+15,7` vs. `XB`, y `FB − FWB = −2,2`). `XB` (`66,5 %` vs. `64,5 %`), `FB` (`80,0 %` vs. `77,5 %`, `+13,5` vs. `+13,0`) y los disparos de `B`/vida quedaron cerca de lo previsto.
