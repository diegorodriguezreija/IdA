# Fase 2 · Panel de rendimiento (F2-12): informe de los pilotos de `main` en KeyCorridor

> **Encargo 41 · Parte B y Parte C.**
> **Fecha:** 20/12/2026.
> **Rama:** `datos/panel-pilotos` (desde `origin/main` `5dd8b485`, posterior a `f7afe4e1`).
> **Diseño previo (antes de medir):** [`DISENO_PILOTOS.md`](DISENO_PILOTOS.md) (commit `3dba6105`).
> **Aviso de alcance:** este piloto mide `main` (`5dd8b485`) **sin el arreglo del giro entre dos lugares (F2-19, aún sin fusionar)**. Es válido para evaluar techo, suelo, actuación de la fase 2 y variabilidad; **no** vale como línea base del cierre de fase. Tampoco fija aún las predicciones del cierre (quedan para el autor y el revisor con este informe delante).

---

## 1. Ejecución y comprobación de calidad

- **Configuración:** con manual (`docs/PROTOCOLO_MINIGRID.md`, líneas 11 y 69), sin herencia, arquetipo Equilibrado, tope de 20 latidos por paso (`max_steps = 270`), `--plazo-logico 40`. Para `KeyCorridorS3R3` se usó `--reservada`.
- **Semillas de desarrollo:** 31 (50 episodios) y 32 (200 episodios); **250 episodios pareados por tarea y versión**. No se tocó ninguna semilla de fin de fase (89–92) ni reservada.
- **Versiones comparadas:**
  - `main`: `origin/main` (`5dd8b485`), con `MemoriaTrabajo.ACTIVA = True` y `MemoriaEpisodica.ACTIVA = True`, instrumentado en solo lectura con los contadores combinados de los pasos 2 y 3 ([`ejecutar_piloto.py`](ejecutar_piloto.py)).
  - `apagado`: el mismo código con `MemoriaTrabajo.ACTIVA = False` y `MemoriaEpisodica.ACTIVA = False` fijados en memoria sin modificar `ida/`.
- **Comandos reproducibles (desde la raíz del worktree, con salida temporal fuera del repo copiada luego a `datos/`):**
  ```powershell
  python datos/evaluacion/fase2_panel/ejecutar_piloto.py --modo main --contadores datos/s3r2_contadores_31.json -- --entorno MiniGrid-KeyCorridorS3R2-v0 --episodios 50 --semilla 31 --plazo-logico 40 --quiet --salida datos/s3r2_main_31.json
  python datos/evaluacion/fase2_panel/ejecutar_piloto.py --modo apagado -- --entorno MiniGrid-KeyCorridorS3R2-v0 --episodios 50 --semilla 31 --plazo-logico 40 --quiet --salida datos/s3r2_apagado_31.json
  # Idem para semilla 32 (--episodios 200) y para MiniGrid-KeyCorridorS3R3-v0 (--reservada)
  python datos/evaluacion/fase2_panel/analizar_piloto.py datos/evaluacion/fase2_panel/datos --salida datos/evaluacion/fase2_panel/resumen_piloto.json
  ```
- **Integridad de las mediciones:** **0 latidos cortados** en los 8 recorridos (136 440 latidos en total: 61 212 en S3R2 y 75 228 en S3R3), error de posición máximo `0`, correcciones `0`, `p3_umbral = 0`. Datos brutos en [`datos/`](datos/) y resumen agregado en [`resumen_piloto.json`](resumen_piloto.json).

---

## 2. Techo y suelo por celda (`DISENO_PILOTOS.md`, §3.1)

Todas las cifras corresponden a `main` sobre los 250 episodios de desarrollo (semilla 31: 50 + semilla 32: 200):

| Celda | Medida | Sem. 31 (n=50) | Sem. 32 (n=200) | Total (n=250) | Veredicto §3.1 |
|---|---|---|---|---|---|
| **KeyCorridorS3R2** | `M1`: `revisita` (`pasos / casillas_visitadas`) | 50,62 ± 18,30 (med 54,0) | 54,85 ± 18,54 (med 54,0) | **54,00 ± 18,53** (med 54,0; IQR 42,8–54,0) | **OK** (casillas med 5,0; agotados 62,4 %; ≤2,5: 0 %) |
| | `M2`: `pasos_a_llave_cens` (pasos) | 221,94 ± 65,20 (llave 44,0 %) | 233,85 ± 54,41 (llave 38,5 %) | **231,46 ± 56,79** (llave 39,6 %, 99/250; cond. 172,69 ± 49,17) | **OK** |
| | `M2` comp.: `pasos_tras_llave` (pasos) | 21,68 ± 1,99 (n=22) | 21,34 ± 3,92 (n=77) | **21,41 ± 3,57** (n=99; en éxitos n=94: 21,91 ± 2,01) | **OK** |
| | Secundaria: `tasa_exito` (%) | 42,0 % [29,4; 55,8] | 36,5 % [30,1; 43,4] | **37,6 %** (94/250, IC 95 % [31,8; 43,8]) | **OK** |
| **KeyCorridorS3R3** | `M1`: `revisita` (`pasos / casillas_visitadas`) | 34,12 ± 9,20 (med 38,6) | 35,99 ± 8,70 (med 38,6) | **35,61 ± 8,81** (med 38,6; IQR 38,4–38,6) | **OK** (casillas med 7,0; agotados 74,8 %; ≤2,5: 0 %) |
| | `M2`: `pasos_a_llave_cens` (pasos) | 229,78 ± 70,40 (llave 30,0 %) | 239,17 ± 60,35 (llave 25,0 %) | **237,29 ± 62,46** (llave 26,0 %, 65/250; cond. 144,18 ± 57,26) | **OK** |
| | `M2` comp.: `pasos_tras_llave` (pasos) | 23,07 ± 1,98 (n=15) | 22,36 ± 4,84 (n=50) | **22,52 ± 4,35** (n=65; en éxitos n=63: 23,17 ± 2,32) | **OK** |
| | Secundaria: `tasa_exito` (%) | 30,0 % [19,1; 43,8] | 24,0 % [18,6; 30,4] | **25,2 %** (63/250, IC 95 % [20,2; 30,9]) | **OK** |

Ninguna medida está en el techo ni en el suelo en ninguna de las dos celdas. (Observación adicional: `casillas_ultimas_60` coincide con `casillas_visitadas` en ambos entornos —4,66 en S3R2 y 6,88 en S3R3— porque los mapas S3 son pequeños y el agente recorre las mismas casillas durante los últimos 60 pasos.)

---

## 3. Actuación de la fase 2 (`DISENO_PILOTOS.md`, §3.2)

Comparación de `main` frente a `apagado` (`MemoriaTrabajo.ACTIVA = False` y `MemoriaEpisodica.ACTIVA = False`) en los 250 episodios pareados de cada celda, junto con los contadores de solo lectura de los pasos 2 y 3:

| Indicador | KeyCorridorS3R2 (n=250) | KeyCorridorS3R3 (n=250) |
|---|---|---|
| Latidos totales (`main`) | 30 606 | 37 614 |
| Paso 2 (`MemoriaTrabajo`): `registros_mt` | 0 | 0 |
| Paso 2: `p2_comparacion`, `p2_orden_lugares`, `p2_destino_cambiado`, `p2_orden_cosa`, `p2_lector_gradiente`, `p2_lector_necesidad`, `p2_rc_ordena`, `p2_reaferente` | **0 en todos** | **0 en todos** |
| Paso 3 (`MemoriaEpisodica`): `suceso_valioso` / `suceso_danino` / `suceso_nulo` | 0 / 0 / 470 (máx. 3 guardados) | 0 / 0 / 400 (máx. 3 guardados) |
| Paso 3: `p3_lugares`, `p3_destino`, `p3_cosa`, `p3_recordadas`, `p3_compite_nulo`, `p3_umbral` | **0 en todos** | **0 en todos** |
| **`latidos_efecto` (`pct_latidos_efecto`)** | **0 (0,000 %)** | **0 (0,000 %)** |
| **`ep_distintos` frente a `apagado` (sobre 250 pareados)** | **0 / 250 (0,0 %)** | **0 / 250 (0,0 %)** |
| **Veredicto regla §3.2 (`< 0,1 %` latidos o `< 3` episodios)** | **Casi no actúa → pasa a «no inferior»** | **Casi no actúa → pasa a «no inferior»** |

**Causa mecánica:** en KeyCorridor, el único evento que produce efecto nutritivo positivo es coger la bola objetivo, lo que termina el episodio de inmediato (`ida/mundos/minigrid/adaptador.py:492–498`). Por ello, `MemoriaTrabajo` nunca registra ninguna entrada (`registros_mt = 0`) y `MemoriaEpisodica` solo registra sucesos nulos (`suceso_nulo`), que nunca generan activación en `Episodios.activaciones` (`ida/nucleo/memoria/episodios.py:104`, filtrado por `resultado == VALIOSO`). La fase 2 tiene **efecto exactamente nulo** en ambas celdas.

---

## 4. Variabilidad, MMD y tamaño propuesto para el cierre (`DISENO_PILOTOS.md`, §3.3)

Por aplicación literal de la regla §3.2 (y de la nota del panel en `docs/HOJA_MEDIO_PLAZO.md`, línea 123), **ambas celdas pasan de «mejora» a «no inferior»** para el cierre de la fase 2.

La tabla resume la variabilidad observada, la mejora mínima detectable (MMD, potencia 80 %, bilateral $\alpha = 0{,}05$) en las medidas continuas (que pasan a informativas) y la precisión para la prueba de no inferioridad de −5 pp en `tasa_exito` (`docs/PROTOCOLO_MINIGRID.md`, línea 81):

| Celda | Rol en el panel | Medida | `sd` en `main` | MMD / margen con `N = 400` | MMD / margen con `N = 800` | Tamaño propuesto para el cierre (semillas 89–92) |
|---|---|---|---|---|---|---|
| **KeyCorridorS3R2** | **No inferior** | `tasa_exito` (37,6 %, primaria de NI) | — | Semiamplitud IC 95 %: 6,71 pp ($\rho=0$) | Semiamplitud IC 95 %: 4,75 pp ($\rho=0$), 3,36 pp ($\rho=0{,}5$); $N_{\text{pot80}} = 737$ ($\rho=0{,}5$) | **4 semillas × 200 ep = 800 pareados** |
| | *(informativa)* | `M1`: `revisita` (54,00) | 18,53 | MMD 2,60 | MMD 1,84 ($N_{10\%} = 93$) | incluido en los 800 |
| | *(informativa)* | `M2`: `pasos_a_llave_cens` (231,46) | 56,79 | MMD 7,96 pasos | MMD 5,63 pasos ($N_{10\%} = 48$) | incluido en los 800 |
| **KeyCorridorS3R3** | **No inferior** | `tasa_exito` (25,2 %, primaria de NI) | — | Semiamplitud IC 95 %: 6,02 pp ($\rho=0$) | Semiamplitud IC 95 %: 4,25 pp ($\rho=0$), 3,01 pp ($\rho=0{,}5$); $N_{\text{pot80}} = 592$ ($\rho=0{,}5$) | **4 semillas × 200 ep = 800 pareados** |
| | *(informativa)* | `M1`: `revisita` (35,61) | 8,81 | MMD 1,23 | MMD 0,87 ($N_{10\%} = 49$) | incluido en los 800 |
| | *(informativa)* | `M2`: `pasos_a_llave_cens` (237,29) | 62,46 | MMD 8,75 pasos | MMD 6,19 pasos ($N_{10\%} = 55$) | incluido en los 800 |

- Con `N = 400` (2 semillas × 200), la semiamplitud del IC 95 % sin correlación supera el margen de 5 pp en ambas celdas (6,71 y 6,02 pp). Con **`N = 800`** (las 4 semillas de fin de fase 89–92 × 200 episodios, según `PROTOCOLO_MINIGRID.md:19`), la semiamplitud queda por debajo de 5 pp incluso en el caso más conservador ($\rho = 0$: 4,75 y 4,25 pp) y alcanza potencia ≥ 80 % bajo correlación pareada moderada ($\rho \ge 0{,}5$: $N = 737$ en S3R2 y $N = 592$ en S3R3).
- No se fijan todavía las predicciones del cierre: quedan pendientes de revisión y aprobación del autor y del revisor.
