# V1 · Validación de Crafter con las semillas 41 y 42

- **Fecha:** 29/11/2026
- **Hash de partida (`main`):** `09502a6`
- **Hash de la herramienta (`medicion/v1-validacion`):** `5536eb1` (`herramientas/comparar_grupos.py`)
- **PC:** `Windows-10-10.0.19045-SP0` · `Intel64 Family 6 Model 158 Stepping 9, GenuineIntel` (4 núcleos)

## Comandos ejecutados

Mediciones de validación (100 000 pasos del entorno cada una, secuenciales):

```powershell
.venv\Scripts\python.exe herramientas\evaluar_crafter.py --pasos 100000 --semilla 41 --vista oficial --sin-herencia --manual estricto --plazo-logico 40 --salida datos\evaluacion\v52_41.json
.venv\Scripts\python.exe herramientas\evaluar_crafter.py --pasos 100000 --semilla 42 --vista oficial --sin-herencia --manual estricto --plazo-logico 40 --salida datos\evaluacion\v52_42.json
.venv\Scripts\python.exe herramientas\evaluar_crafter.py --pasos 100000 --semilla 41 --vista oficial --sin-herencia --manual estricto --plazo-logico 40 --sin-piezas-de-mundo --salida datos\evaluacion\v52_41_sin_mundo.json
.venv\Scripts\python.exe herramientas\evaluar_crafter.py --pasos 100000 --semilla 42 --vista oficial --sin-herencia --manual estricto --plazo-logico 40 --sin-piezas-de-mundo --salida datos\evaluacion\v52_42_sin_mundo.json
```

Comparación 4a (desarrollo frente a validación, configuración completa):

```powershell
.venv\Scripts\python.exe herramientas\comparar_grupos.py --a datos\evaluacion\v52_31.json datos\evaluacion\v52_32.json --b datos\evaluacion\v52_41.json datos\evaluacion\v52_42.json
```

Comparación 4b (aportación de lo escrito para Crafter en validación, pareada conjunta `completa − sin piezas de mundo`):

```powershell
.venv\Scripts\python.exe herramientas\resumen_evaluacion.py --pareada-conjunta datos\evaluacion\v52_41.json datos\evaluacion\v52_41_sin_mundo.json datos\evaluacion\v52_42.json datos\evaluacion\v52_42_sin_mundo.json
```

*(Nota sobre el orden de argumentos en 4b: `--pareada-conjunta A1 B1 A2 B2` calcula `A − B`, por lo que se pasaron los ficheros completos como `A` y los `_sin_mundo` como `B` para obtener `completa − sin piezas de mundo`.)*

## Mediciones (validación 41–42 y desarrollo 31–32)

| Fichero | Grupo / Config. | Semilla | Score (%) | IC 95 % (%) | Episodios | Longitud media (pasos entorno) | Latidos | Latidos cortados | Causas de muerte principales |
|---|---|---:|---:|---|---:|---:|---:|---:|---|
| `v52_31.json` | Desarrollo · Completa | 31 | 15,97 | [14,69; 17,22] | 365 | 273,97 | 97 199 | 0 | zombi 260 (71,2 %), sed 41 (11,2 %), hambre 32 (8,8 %), flecha 31 (8,5 %) |
| `v52_32.json` | Desarrollo · Completa | 32 | 17,31 | [15,90; 18,40] | 349 | 286,53 | 96 999 | 0 | zombi 242 (69,3 %), sed 35 (10,0 %), hambre 35 (10,0 %), flecha 33 (9,5 %) |
| `v52_31_sin_mundo.json` | Desarrollo · Sin mundo | 31 | 12,69 | [11,53; 13,64] | 421 | 237,53 | 98 005 | 0 | zombi 334 (79,3 %), sed 57 (13,5 %), flecha 23 (5,5 %), hambre 4 (1,0 %) |
| `v52_32_sin_mundo.json` | Desarrollo · Sin mundo | 32 | 12,09 | [11,02; 12,96] | 438 | 228,31 | 97 955 | 0 | zombi 354 (80,8 %), sed 54 (12,3 %), flecha 25 (5,7 %), hambre 4 (0,9 %) |
| `v52_41.json` | Validación · Completa | 41 | 15,57 | [14,29; 16,70] | 369 | 271,00 | 97 172 | 0 | zombi 268 (72,6 %), sed 36 (9,8 %), flecha 33 (8,9 %), hambre 30 (8,1 %) |
| `v52_42.json` | Validación · Completa | 42 | 17,25 | [15,76; 18,63] | 361 | 277,01 | 97 142 | 0 | zombi 272 (75,3 %), sed 39 (10,8 %), hambre 31 (8,6 %), flecha 17 (4,7 %) |
| `v52_41_sin_mundo.json` | Validación · Sin mundo | 41 | 12,61 | [11,51; 13,54] | 427 | 234,19 | 97 895 | 0 | zombi 330 (77,3 %), sed 65 (15,2 %), flecha 22 (5,2 %), hambre 4 (0,9 %) |
| `v52_42_sin_mundo.json` | Validación · Sin mundo | 42 | 12,24 | [11,22; 13,10] | 426 | 234,74 | 97 974 | 0 | zombi 351 (82,4 %), sed 52 (12,2 %), flecha 16 (3,8 %), hambre 5 (1,2 %) |

## Salida literal de 4a

```text
Grupo A (2 semillas, 714 episodios): Score 16.64 % IC 95 % [15.74; 17.50]
Grupo B (2 semillas, 730 episodios): Score 16.44 % IC 95 % [15.47; 17.29]
Diferencia B − A: -0.20 puntos, IC 95 % [-1.54; 1.10]
```

## Salida literal de 4b

```markdown
### Comparación pareada conjunta (730 episodios pareados, 2000 réplicas estratificadas por semilla)

Pares: v52_41 frente a v52_41_sin_mundo (semilla base 41, 369 pareados de 369 y 427); v52_42 frente a v52_42_sin_mundo (semilla base 42, 361 pareados de 361 y 426).

Score en los episodios pareados: 16,44 % frente a 12,24 %.

| Medida | Diferencia (pp) | IC 95 % pareado (pp) | ¿Excluye el 0? |
|---|---|---|---|
| **Score** | 4,20 | [3,09, 5,35] | **Sí** |
| `collect_coal` | 2,33 | [-0,82, 5,62] | No |
| `collect_diamond` | 0,00 | [0,00, 0,00] | No |
| `collect_drink` | 21,10 | [17,26, 24,79] | **Sí** |
| `collect_iron` | -0,14 | [-1,23, 0,96] | No |
| `collect_sapling` | -11,10 | [-14,93, -6,99] | **Sí** |
| `collect_stone` | 17,40 | [12,74, 22,05] | **Sí** |
| `collect_wood` | 12,74 | [9,73, 15,75] | **Sí** |
| `defeat_skeleton` | 5,07 | [3,01, 7,40] | **Sí** |
| `defeat_zombie` | -1,51 | [-6,44, 3,70] | No |
| `eat_cow` | 14,38 | [9,86, 18,90] | **Sí** |
| `eat_plant` | 0,14 | [-0,41, 0,68] | No |
| `make_iron_pickaxe` | 0,14 | [0,00, 0,41] | No |
| `make_iron_sword` | 0,00 | [0,00, 0,00] | No |
| `make_stone_pickaxe` | 0,82 | [-2,05, 3,70] | No |
| `make_stone_sword` | 0,68 | [-1,92, 3,29] | No |
| `make_wood_pickaxe` | 14,93 | [10,55, 19,32] | **Sí** |
| `make_wood_sword` | 9,04 | [4,38, 13,70] | **Sí** |
| `place_furnace` | 3,15 | [-0,68, 6,85] | No |
| `place_plant` | -12,19 | [-16,03, -8,08] | **Sí** |
| `place_stone` | 14,93 | [10,55, 19,32] | **Sí** |
| `place_table` | 19,04 | [14,93, 23,01] | **Sí** |
| `wake_up` | 22,60 | [19,59, 25,62] | **Sí** |
```

## Criterio y veredicto

**Criterio fijado de antemano:**
- «SIN INDICIO DE SOBREAJUSTE» si la diferencia B − A de 4a es ≥ −1,5 puntos, o si su IC 95 % incluye el 0.
- «INDICIO DE SOBREAJUSTE» si B − A < −1,5 puntos Y el límite superior de su IC 95 % es < 0.

**Veredicto:** **SIN INDICIO DE SOBREAJUSTE** (diferencia B − A = −0,20 puntos ≥ −1,5; IC 95 % [−1,54; 1,10] incluye el 0).
