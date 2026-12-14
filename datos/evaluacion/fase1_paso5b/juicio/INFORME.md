# Paso 5b — Juicio de la regla del primer contacto (F1-8)

- **Rama:** `conducta/f1-8-primer-contacto`. **Fecha:** 14/12/2026.
- **La regla:** en `ida/s1/reaccionar/estrategias/alimentarse.py`, la probabilidad de probar lo nuevo se multiplica por la urgencia de la necesidad (`INCENTIVO`, commit `18b6f03` y siguientes). No se ha tocado en este juicio.
- **Criterios:** `docs/HOJA_DE_RUTA.md`, «Decisiones del autor sobre el cierre» (13 y 14/12/2026), fijados antes de medir; el encargo los concreta en las puertas A1, A2, B1 y C1.
- **Juicio único:** sin iteraciones de diseño.

## Parte 0 — Preparación

| Punto | Comprobación | Resultado |
|---|---|---|
| 0a | `git merge-base --is-ancestor 9db91d8 origin/main` y `git show origin/main:docs/HOJA_DE_RUTA.md` | Cumple: `origin/main` (`ca65ef1`) contiene `9db91d8` y la sección «Decisiones del autor sobre el cierre (13 y 14/12/2026)» |
| 0b | `git merge origin/main` en la rama | Cumple: único conflicto en `.gitignore`, resuelto conservando las dos excepciones (`!datos/evaluacion/fase1_paso5b/` y `!datos/evaluacion/fase1_paso0d/`). Merge `f97ed49` |
| 0c | `git diff origin/main -- ida` | Cumple: solo `ida/s1/reaccionar/estrategias/alimentarse.py` (21 líneas añadidas, 6 quitadas) |
| 0d | `pytest -q`, `ruff check ida tests`, `mypy ida` | Cumple: 2262 pruebas pasan (304,7 s); ruff sin avisos; mypy sin errores en 195 ficheros. Push de `f97ed49` |
| 0e | Cabeceras de `datos/` (árbol de trabajo) y de todas las ramas remotas | Cumple (detalle abajo) |

**0e.** Script `escanear_semillas.py` (en esta carpeta). Lee la cabecera (`semilla`, `semilla_base`, `semillas`, `semilla_inicial`, también en `cabecera`, `meta`, `metadatos` y `ejecucion`) de los 3062 ficheros `.json` y `.json.gz` de `datos/` del árbol de trabajo y de los 3409 blobs JSON únicos de `datos/` en las 147 ramas remotas, y busca además nombres terminados en `_<semilla>.json[.gz]`.

- **MiniGrid 89–92:** 0 apariciones.
- **Crafter 125–131:** 0 apariciones.
- Aparecen 8 ficheros de **Crafter** con las semillas 91 y 92 (`origin/evaluacion/cierre-fase1`, `datos/evaluacion/cierre_fase1/crafter{,_herencia}/crafter_{main,ref1}_{sh,ch}_{91,92}.json.gz`): son el control de fase de Crafter (91–97). No son semillas de MiniGrid; `docs/HOJA_DE_RUTA.md`, líneas 49–50, separa «Crafter: control de fase 91–97» de «MiniGrid: validación de la regla 5b 89–92». La regla del encargo «no usar 91–97» se lee como las de Crafter.
- 1 fichero ilegible como JSON (`datos/evaluacion/fase1_paso3/etapa1/diag/tabla_2x2.json`, dos documentos seguidos): revisado a mano, no contiene la palabra `semilla`.
