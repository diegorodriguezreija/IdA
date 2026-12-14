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

## Parte A — Pruebas animales (semillas 31 y 32)

### A.1 Cómo se midió

- **Código:** `main` = `ca65ef1` (worktree de `origin/main`); rama = `f97ed49` (worktree de la rama). Cada uno con sus propias herramientas, árbol limpio (`arbol_limpio: true` en todos los ficheros), `--plazo-logico 40`, arquetipo Equilibrado, 3 procesos a la vez.
- **Fecha:** 14/12/2026, 12:31–15:00 (88 trabajos, 0 fallidos). **Latidos cortados: 0** en las 7 pruebas y en los dos códigos.
- **Comandos** (en cada worktree; los 88 están en `scripts/trabajos_A.json`, generados por `scripts/generar_a.py` y lanzados con `scripts/lanzador.py`):
  ```bash
  python herramientas/laboratorio.py legados --mundo minigrid --semilla S --contraste --plazo-logico 40 --salida legados/legados_contraste_S.json --quiet
  python herramientas/laboratorio.py legados --mundo camara --semilla S --plazo-logico 40 --salida legados/legados_camara_S.json --quiet
  python herramientas/laboratorio.py ejecutar --mundo {minigrid,camara} --prueba extincion --eleccion --agente ida [--ablacion {sin_r11,sin_r2,sin_primer_contacto}] --semilla S --plazo-logico 40 --salida ... --quiet
  python herramientas/laboratorio.py ejecutar --mundo camara --prueba apetito_especifico --agente ida [--ablacion sin_apetito_especifico] --semilla S --plazo-logico 40 --salida ... --quiet
  python herramientas/laboratorio.py ejecutar --mundo {minigrid,camara} --prueba instinto --agente ida [--ablacion {sin_herencia,sin_previo}] --legados <legados de ese código y semilla> --semilla S --plazo-logico 40 --salida ... --quiet
  python herramientas/laboratorio.py ejecutar --mundo {minigrid,camara} --prueba olvido --agente ida [--ablacion sin_r10] --semilla S --plazo-logico 40 --salida ... --quiet
  python herramientas/laboratorio.py resumen --mundo M --prueba P --datos <carpeta> [--eleccion] --salida resumenes/resumen_<P>_<M>.json
  python scripts/analizar_a.py A/main/resumenes A/rama/resumenes A/comparacion_A.json A/tabla_A.md
  ```
- **Vidas:** 60 por condición (30 por semilla); olvido, 180 (90 por semilla).
- **Legados del instinto:** cada código genera los suyos, como dice la especificación («se generan con el código de la rama»). Donantes: laboratorio 1023 (31) y 1038 (32) en los dos códigos; cámara 1001 y 1001 en `main`, 1002 y 1001 en la rama.
- **Comprobación de reproducción:** `main` da en la extinción con elección las mismas cifras que M1 del paso 0d (laboratorio +0,5542 y +0,3708; cámara +0,9917 y +0,7042).

**Criterio de lectura, fijado antes de ver los datos** (en `scripts/analizar_a.py`):
- Deciden A1 y A2: adquisición y extinción con elección (dos mundos), recuperación de la cámara, apetito específico (preferencias de hambre y de sed), instinto del laboratorio (ventaja, práctica y flexibilidad), flexibilidad de la cámara y olvido (a) en los dos mundos; para IdA y para cada ablación.
- Solo información: la ventaja del instinto de la cámara (F1-12), la recuperación del laboratorio (F1-14) y el ahorro (F1-13).
- A2 usa el campo `media` de cada firma (en la práctica, la proporción; en la recuperación y el apetito, cada uno de sus dos contrastes). La flexibilidad es de no inferioridad y su resumen no tiene media: A2 no se le aplica y sus diferencias se dan como información. **Esta lectura no cambia el resultado:** A falla también sin contar la flexibilidad (ver A.3).

### A.2 Tabla

Media e IC 95 % (en la práctica, Wilson 95 %; en la flexibilidad, IC 98 %). «Razón» = media de la rama / media de `main`. Tabla completa, con las ablaciones, en `A/tabla_A.md`; datos en `A/comparacion_A.json`.

| Prueba (mundo) | Agente | Firma | `main` | Veredicto `main` | Rama | Veredicto rama | Razón | A1 | A2 |
|---|---|---|---|---|---|---|---|---|---|
| Extinción con elección (laboratorio) | `ida` | adquisición | +0,5542 [0,4605; 0,6479] | aparece | +0,2125 [0,1175; 0,3075] | aparece | **0,38** | sí | **no** |
| | `ida` | extinción | +0,3708 [0,2942; 0,4474] | aparece | +0,2042 [0,1222; 0,2861] | aparece | 0,55 | sí | sí |
| | `ida` | recuperación L−C · N−SE (información) | +0,0778 · +0,0889 | sin potencia | +0,0167 · +0,0139 | no aparece | — | — | — |
| | `ida_sin_r11` | adquisición · extinción | −0,0417 · +0,0333 | no · no | −0,0125 · +0,0333 | no · no | — | sí | — |
| | `ida_sin_r2` | adquisición | +0,5542 [0,4605; 0,6479] | aparece | +0,2125 [0,1175; 0,3075] | aparece | **0,38** | sí | **no** |
| | `ida_sin_r2` | extinción | +0,7042 [0,6258; 0,7826] | aparece | +0,3500 [0,2383; 0,4617] | aparece | **0,497** | sí | **no** |
| | `ida_sin_primer_contacto` | adquisición · extinción | 0,0000 · 0,0000 | no · no | 0,0000 · 0,0000 | no · no | — | sí | — |
| Extinción con elección (cámara) | `ida` | adquisición | +0,9917 [0,9750; 1,0083] | aparece | +0,8458 [0,7600; 0,9317] | aparece | 0,85 | sí | sí |
| | `ida` | extinción | +0,7042 [0,6559; 0,7525] | aparece | +0,6500 [0,5880; 0,7120] | aparece | 0,92 | sí | sí |
| | `ida` | recuperación L−C · N−SE | +0,3111 · +0,3764 | aparece | +0,2222 · +0,2222 | aparece | 0,71 · 0,59 | sí | sí |
| | `ida_sin_r11` | las tres | 0 · 0 · 0 | no | 0 · 0 · 0 | no | — | sí | — |
| | `ida_sin_r2` | adquisición · extinción | +0,9917 · +0,9792 | aparece · aparece | +0,8458 · +0,9250 | aparece · aparece | 0,85 · 0,94 | sí | sí |
| | `ida_sin_r2` | recuperación | +0,0056 · −0,0042 | no | +0,0056 · −0,0028 | no | — | sí | — |
| | `ida_sin_primer_contacto` | las tres | 0 · 0 · 0 | no | 0 · 0 · 0 | no | — | sí | — |
| Apetito específico (cámara) | `ida` | hambre · sed | +0,9938 · +0,9750 | aparece | +0,9750 · +0,9729 | aparece | 0,98 · 1,00 | sí | sí |
| | `ida_sin_apetito_especifico` | hambre · sed | +0,9979 · −1,0000 | no aparece | +0,9646 · −0,9792 | no aparece | — | sí | — |
| Instinto (laboratorio) | `ida` | ventaja (pasos) | +180,65 [152,23; 209,07] | aparece | +203,20 [182,05; 224,35] | aparece | 1,12 | sí | sí |
| | `ida` | práctica | 0,9333 (56/60) | aparece | 0,9333 (56/60) | aparece | 1,00 | sí | sí |
| | `ida` | flexibilidad: falso − control, proporción · latencia | +0,400 [0,189; 0,564] · −64,5 | aparece | −0,250 [−0,409; −0,078] · +50,95 | **sin potencia** | — | **no** | — |
| | `ida_sin_herencia` | ventaja · práctica · flexibilidad | 0,0 · 0,283 · 0,0 | no · no · aparece | 0,0 · 0,333 · 0,0 | no · no · aparece | — | sí | — |
| | `ida_sin_previo` | ventaja | −80,53 [−106,59; −54,47] | no aparece | −17,97 [−31,33; −4,61] | **sin potencia** | — | **no** | — |
| | `ida_sin_previo` | práctica · flexibilidad | 0,000 · −0,283 | no · no | 0,000 · −0,333 | no · no | — | sí | — |
| Instinto (cámara) | `ida` | ventaja (información, F1-12) | +0,08 [0,01; 0,16] | no aparece | +46,60 [37,40; 55,80] | aparece | — | — | — |
| | `ida` | flexibilidad: proporción · latencia | +0,000 [−0,083; 0,083] · −0,08 | aparece | −0,033 [−0,140; 0,072] · −1,45 [−8,64; 5,74] | **sin potencia** | — | **no** | — |
| | `ida_sin_herencia` | flexibilidad | 0,000 · 0,00 | aparece | 0,000 · 0,00 | aparece | — | sí | — |
| | `ida_sin_previo` | flexibilidad | 0,000 · −0,08 | aparece | −0,033 · −1,45 | **sin potencia** | — | **no** | — |
| Olvido (laboratorio) | `ida` | olvido (a) | +0,2519 [0,2025; 0,3012] | aparece | +0,2093 [0,1564; 0,2621] | aparece | 0,83 | sí | sí |
| | `ida` | ahorro (información, F1-13) | +1,917 [1,213; 2,620] | aparece | +0,861 [0,260; 1,462] | aparece | 0,45 | — | — |
| | `ida_sin_r10` | olvido (a) · ahorro | −0,0019 · +2,056 | no · aparece | −0,0111 · +0,944 | no · aparece | — | sí | — |
| Olvido (cámara) | `ida` | olvido (a) | +0,0426 [0,0212; 0,0640] | aparece | +0,4667 [0,3978; 0,5355] | aparece | 10,96 | sí | sí |
| | `ida` | ahorro (información, F1-13) | +1,522 [1,216; 1,828] | aparece | +3,828 [3,204; 4,452] | aparece | 2,52 | — | — |
| | `ida_sin_r10` | olvido (a) · ahorro | 0,0000 · +1,417 | no · aparece | 0,0000 · +4,033 | no · aparece | — | sí | — |

**Latencia del primer contacto** (extinción con elección, condición normal, 60 vidas; ensayo de la primera respuesta en A, media y mediana, y paso del entorno del primer contacto, media y mediana):

| Mundo | Agente | `main`: 1.ª resp. activo · inerte | `main`: primer contacto (pasos) | Rama: 1.ª resp. activo · inerte | Rama: primer contacto (pasos) |
|---|---|---|---|---|---|
| Laboratorio | `ida` | 2,90 (med. 2) · 2,81 (2); 60 y 48 vidas | 29,5 (med. 17) | 4,98 (med. 4) · 5,05 (5); 58 y 43 vidas | 49,6 (med. 51) |
| Laboratorio | `ida_sin_r11` | 2,84 (2) · 3,31 (3) | 33,1 (30) | 7,04 (7) · 6,79 (6); 49 y 52 vidas | 93,6 (71) |
| Laboratorio | `ida_sin_primer_contacto` | 7,25 (7) · 6,82 (6,5) | 73,2 (70) | 7,25 (7) · 6,82 (6,5) | 73,2 (70) |
| Cámara | `ida` | 1,48 (med. 1) · 1,58 (1); 60 y 53 vidas | 4,1 (med. 4) | 4,39 (med. 3,5) · 4,03 (3); 54 y 36 vidas | 6,6 (med. 4) |
| Cámara | `ida_sin_r11` | 1,48 (1) · 1,55 (2) | 4,1 (4) | 4,39 (3,5) · 5,04 (4) | 6,6 (4) |

### A.3 Puertas

- **A1 (mismos veredictos): NO CUMPLE.** Cambian cuatro veredictos que deciden:
  1. instinto del laboratorio, `ida`, flexibilidad: aparece → sin potencia;
  2. instinto del laboratorio, `ida_sin_previo`, ventaja: no aparece → sin potencia;
  3. instinto de la cámara, `ida`, flexibilidad: aparece → sin potencia;
  4. instinto de la cámara, `ida_sin_previo`, flexibilidad: aparece → sin potencia.
- **A2 (razón ≥ 0,50): NO CUMPLE.** Por debajo de 0,50:
  1. adquisición del laboratorio con `ida`, 0,38;
  2. la misma firma con `ida_sin_r2`, 0,38;
  3. extinción del laboratorio con `ida_sin_r2`, 0,497.

  El primer caso basta para no cumplir aunque A2 se aplicara solo a `ida`.
- **Información:**
  - **Ventaja del instinto de la cámara (F1-12):** `main` no aparece (+0,08 pasos); la rama aparece (+46,6 pasos). Es la firma con falso positivo de F1-12 y no cuenta a favor.
  - **Recuperación del laboratorio (F1-14):** `main` da «sin potencia»; la rama, «no aparece».
  - **Ahorro (F1-13):** en el laboratorio baja (razón 0,45; `sin_r10`, 0,46). En la cámara sube (2,52; `sin_r10`, 2,85); por el encargo, esa subida no cuenta a favor.

Como A1 y A2 no cumplen, el trabajo se para antes de la parte B. **No se ha gastado ninguna semilla reservada:** MiniGrid 89–92 y Crafter 125–131 siguen sin usar.

## Partes B y C

No se midieron (el encargo manda parar si A1 o A2 fallan).

## Veredicto

**LA REGLA NO PASA; F1-8 QUEDA COMO EXCEPCIÓN.** No se fusiona la regla. Siguiendo el encargo, no se diagnostica ni se propone ningún arreglo.

## Latidos cortados

0 en las 88 ejecuciones y legados de la parte A (14 resúmenes, campo `latidos_cortados`).

## Desviaciones

1. **Semillas 91–92:** la regla del encargo «no usar 91–97» se ha leído como las semillas de Crafter (HOJA, líneas 49–50). No ha llegado a usarse ninguna semilla de la parte B.
2. **Legados del instinto:** cada código ha usado los suyos (la especificación dice que se generan con el código de la rama). En la cámara, semilla 31, el donante cambia (1001 en `main`, 1002 en la rama). Por eso la diferencia del instinto de la cámara mezcla la regla con un legado distinto en esa semilla. Es información; no cambia el veredicto, porque A2 ya falla en la extinción del laboratorio, que no usa legados.
3. **Flexibilidad y A2:** A2 no se ha aplicado a la flexibilidad (no inferioridad, sin media; criterio fijado antes de ver los datos). No cambia el veredicto.
4. **Ablación `sin_apetito_especifico`:** se ha medido como ablación de la prueba de apetito (`docs/LABORATORIO_ANIMAL.md`, línea 345), aunque la especificación no tiene campo `ablacion_del_mecanismo`.

## Commits

- `f97ed49`: merge de `origin/main` en la rama (parte 0).
- `73e0941`: informe de la parte 0 y script de escaneo.
- Commit de la parte A: datos, scripts e informe (este fichero).
