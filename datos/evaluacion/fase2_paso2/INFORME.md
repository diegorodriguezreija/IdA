# Fase 2, paso 2 (encargo 27): la memoria de trabajo. Informe de la parada en el hito

> Rama `conducta/memoria-trabajo`. 17/12/2026. Diseño: [`DISENO.md`](DISENO.md), partes C y F, aprobado con cambios por el director el 17/12/2026.
> **Resultado: el hito falla (b) en el laboratorio** (ΔK_R = +1,008 frente a U = 1,25). Por la regla del director («parar en el primer fallo»), no se han ejecutado la variante reservada (5090–5099, sin gastar), la regresión de la fase 1 ni los controles de humo. No se ha fusionado.

## 1. Lo hecho, en el orden del encargo

| Paso | Qué | Resultado | Tiempo |
|---|---|---|---|
| 1 | Código: sección `activo` (`ida/nucleo/memoria/activo.py`), `MemoriaTrabajo` (`ida/core/memoria/memoria_trabajo.py`, `ACTIVA = True`), juicio anotado en `Aprendizaje`, lectura en `Valoracion`; D7 en `DISENO_COMPONENTES.md`; `componentes.toml`; tests | pytest 2385 passed; ruff OK; mypy 2.5.0 OK (sin mediciones en marcha) | pytest 5 min 3 s |
| 2 | P1: equivalencia con el interruptor apagado | `EQUIVALENCIA: OK` | 3 min 54 s |
| 3 | Inventario por ejecución (regla a) | ver §2 | arnés 3 min 46 s; pruebas animales 7 min 56 s (`main`) + 8 min 2 s (rama) |
| — | Ablación por identidad (D7) y registro de solo lectura (D6, punto 5) | idénticos (ver §3) | 3 min 48 s |
| 4 | Hito en el laboratorio, 120 vidas pareadas con B1 | **(b) falla**; (a), (c), (e) y D6 cumplen (ver §4) | 5 min 36 s (con la cámara) |
| 5 | Cámara, 120 vidas (información) | ver §5 | incluido arriba |
| — | Diagnóstico de solo lectura del fallo | ver §6 | 16 s |
| 4 (f), 6, 7, 8 | Variante reservada, regresión, humo, HOJA | **no ejecutados** (parada) | — |

Commits: `b4f86af` (D7 y PENDIENTES F2-3), `e966a14` (mecanismo y tests), `9d8f723` (registro de solo lectura del aparato), y el de este informe.

## 2. Inventario de lo que cambia (paso 3)

**Arnés con el interruptor encendido** (`herramientas/equivalencia.py`, plazo lógico 40; registro en `p1/equivalencia_encendida.log`):
- Cambian Crafter 31, 32 y 31h y el humo de Crafter (semilla 2, diverge en el latido 97). Es lo que predice D8: Crafter no declara `nutritivo`.
- No cambian mínimo, archivos, ajedrez ni snake: declaran `nutritivo` (`Perfil.rasgos_declarados`).

**Pruebas animales de la fase 1** (`laboratorio.py ejecutar --plazo-logico 40`, semillas 31 y 32, 10 vidas, rama frente a `main` en un worktree de `38412e0`; hash SHA-256 de cada fila de vida sin `t_segundos`; `inventario/identidad_lab.py`; datos en `inventario/datos/`):

| Prueba | Semilla 31 (iguales / vidas) | Semilla 32 |
|---|---|---|
| Cámara, extinción | 16/40 | 11/40 |
| Cámara, extinción con elección | 16/40 | 12/40 |
| Cámara, olvido | 18/30 | 3/30 |
| Cámara, apetito específico | 1/10 | 1/10 |
| Cámara, instinto | 22/30 | 14/30 |
| MiniGrid, extinción | 10/40 | 11/40 |
| MiniGrid, extinción con elección | 10/40 | 10/40 |
| MiniGrid, olvido | 0/30 | 4/30 |
| MiniGrid, instinto | **40/40 (idéntico)** | **40/40 (idéntico)** |

0 latidos cortados en todas. En la extinción, la condición `sin_efecto` no cambia en ninguna. Todo lo que cambia (todo salvo el instinto de MiniGrid) habría entrado en la regresión con 60 vidas.

## 3. Ablación por identidad (D7) y registro de solo lectura (D6, punto 5)

- Envoltorio `inventario/apagada.py`: apaga `MemoriaTrabajo.ACTIVA` en el proceso, sin cambiar el código.
- **Respuesta demorada, ablación frente a B1** (`inventario/identidad_rd.py`, hash de `ensayos` sin `valor_W_muestra` ni `entrada_viva_muestra`, y de `pasos`; 10 vidas): laboratorio 10/10 y 10/10, cámara 10/10 y 10/10 (semillas 31 y 32). La rama registra los campos nuevos (320 y 211 por fichero); B1 no.
- **`main` de hoy (`38412e0`) frente a B1, cámara:** 10/10 y 10/10. Con la identidad del laboratorio de la parte B (20/20), B1 vale como `main` en los dos mundos (regla d).
- **Extinción con elección, ablación frente a `main`** (10 vidas): 40/40 en los dos mundos y las dos semillas.
- **(e) se cumple por identidad.**

## 4. El hito en el laboratorio (paso 4)

Orden: `herramientas/laboratorio_rd.py ejecutar --mundo minigrid --agente ida --semilla {31,32} --vidas 60 --plazo-logico 40` (rama, `9d8f723`). `main`: B1 (`rd_minigrid_ida_b1_{31,32}`, `c6ad37b`, 60 vidas por semilla). Análisis: `hito/analiza_hito.py` (escrito antes de medir; `laboratorio_estadistica.rd_resumen`, pareado por semilla y vida). 120 vidas; 0 latidos cortados en la rama y en `main`.

| Puerta | Predicción (D5) | Rama | `main` (B1) | Veredicto |
|---|---|---|---|---|
| (a) K̄_R(1, 0), margen 0,15 | 1,00 | 1,00 (Δ +1,012) | −0,012 | aparece |
| **(b) ΔK_R > 1,25** (Wilcoxon sobre ΔK_R − 1,25, p < 0,01, media > 0) | +2,68 | **ΔK_R +1,008** (media − U = −0,242) | — | **falla** |
| (c) C_carga y C_demora, margen 0,10 | +0,19 y +0,33 | +0,555 y +0,794; demora efectiva interpretable | — | aparece |
| (e) ablación | identidad | identidad (§3) | — | cumple |
| M_A = 0,0333, M_O = 0,049 por celda (D6) | — | todas las celdas dentro | — | cumple |

K_R,med: rama 1,010; `main` 0,003. Secundaria con K: ΔK +1,243, (b) no pasa.

**K_R por celda (rama / `main`):** (1,0) 1,00 / −0,01 · (1,4) 1,00 / 0,00 · (1,48) 1,00 / 0,00 · (2,4) 1,05 / −0,01 · (4,4) 0,99 / 0,02 · (6,4) 1,00 / −0,01. D5 predecía 1,00 · 1,00 · 1,00 · 1,44 · 2,82 · 3,75.

**Información (no son puerta):**
- Curva de demora: plana, K_R(1, 0) = K_R(1, 4) = K_R(1, 48) = 1,00, como predice D3.
- PI: −0,006, no aparece (predicción +0,08).
- m por carga: siempre m = k.
- Carga 6, elegida según el orden de recogida (1.ª…6.ª): rama 0,35 · 0,45 · 0,75 · 0,90 · 0,96 · 1,00; `main` 0,93 · 0,86 · 0,73 · 0,61 · 0,45 · 0,43.
- Anulados medios: rama 0,016; `main` 0,016. D6.3: anulados con alguna W cebada con entrada viva 7/1868 (0,4 %), sin ella 39/1012 (3,9 %).
- Valor de W al abrir la respuesta: rama 0,640; `main` 0,666.

## 5. La cámara (paso 5, información)

Misma orden con `--mundo camara`; `main`: B1 de la cámara. 120 vidas; 0 latidos cortados.

- (a) aparece (+1,004). **(b) pasa: ΔK_R +3,376** (predicción +3,60). (c) aparece: C_carga +0,160, C_demora +0,160 (predicción +0,10).
- K_R por celda: 1,00 · 1,00 · 1,00 · 2,00 · 4,00 · 4,09. Curva de demora plana; PI +0,017, no aparece.
- **Anulados:** rama 0,033, `main` 0,255. Valor de W al abrir la respuesta: rama 0,718, `main` 0,413. Es la dirección que predecía D5 (se equivoca menos, devalúa menos, anula menos).
- D6 en la cámara (no es puerta): 9 celdas fuera de M_A y M_O, todas con menos anulados u omisiones en la rama. La estandarización no se puede calcular para los anulados: B1 no registra `valor_W_muestra`. Con las omisiones de la celda (2,4) da −0,153, fuera de M_O.

## 6. Diagnóstico del fallo (solo lectura; lo interpreto, no está decidido)

1. **La rama acierta la primera elección siempre y se equivoca en la segunda.** Con los datos del hito (§4), cargas 2–6: 487 ensayos con las dos primeras acertadas y 950 con la primera acertada y la segunda errada. En 948 de esos 950, la segunda elección es la posición vecina de la primera (índice ±1 en el semidiamante); después recorre el semidiamante en orden (ejemplo: recogidas 5, 6, 1, 2, 3, 8; elecciones 8, 7, 6, 5, 3, 4).
2. **Las W recordadas no se ven tras la primera elección** (`hito/traza_segunda.py`, semilla 31, 3 vidas, 36 ensayos de prueba, 16 s; `hito/datos/traza_segunda_31.json`):
   - en el latido de la primera elección, IdA ve 2–5 de las 9 W (2,89 de media; 2 en 16 ensayos, 3 en 14, 5 en 6);
   - las entradas de las W cebadas restantes están en la sección `activo`. Ejemplo (vida 1, ensayo 11, carga 6): entradas `caja_-1_-3` (0,75), `caja_-2_-2` (0,5) y `caja_-3_-1` (0,25); a la vista solo `caja_4_0` (la que come) y `caja_3_-1`, su vecina.
3. **Lectura:** la vista de MiniGrid es egocéntrica y parcial. Al ir a la primera W, las demás recordadas quedan fuera de la vista, y la memoria solo actúa sobre piezas percibidas (D4: «en el valor de cada pieza percibida»). La segunda elección va a la vecina visible.
   - D4 y D5 suponían todas las W a la vista durante la respuesta. Es lo que pasa en la cámara, donde (b) pasa.
   - Es un error del diseño (D4), no de la implementación: el mecanismo guarda los ids correctos y `Valoracion` los aplica a lo que se ve.
4. **Lo que no he comprobado:** si con la vista entera del laboratorio (sin girar) el resultado cambiaría; cuántas W se ven en los latidos siguientes de la respuesta; el comportamiento en las otras semillas de la traza.

## 7. D18 y D20

**D18 (antes → después):**
- Componentes generales: +1 (`MemoriaTrabajo`, `CORE.Memoria`). Modificado: `Valoracion`.
- Secciones de la Memoria: +1 (`activo`).
- Estrategias: 0. Piezas propias de cada mundo: sin cambios.
- Parámetros: `MemoriaTrabajo.CAPACIDAD` = `Regulacion.AMPLITUD_ACCION` (ningún número nuevo) y el interruptor `ACTIVA`.

**D20, auditoría de generalidad:**
- Base: 6 ficheros, +185 / −4 (`git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3`).
- Ningún nombre de mundo en el código nuevo (`grep -iE "minigrid|camara|crafter|caja|cuenco"` sobre los dos ficheros nuevos: vacío). `tests/test_pureza.py` pasa.
- El mecanismo actúa en todo mundo que no declara `nutritivo`.

## 8. Cambios fuera del mecanismo que conviene revisar

- `tests/test_valoracion.py`: la comparación con la valoración antigua de Crafter recibe ahora lo activo antes de cada latido y espera v + (1 − v)·a. La igualdad sigue siendo exacta.
- `tests/test_laboratorio.py`: el recuento del catálogo pasa de 77 a 78 (y el nombre del test).
- `tests/test_duenos_memoria.py`: la sección `activo` se vigila con su fichero dueño.
- Citas desplazadas una línea por la línea nueva de `latido.py` (291, 373, 388 → 292, 374, 389) en `tests/test_t5b.py`, `docs/DISENO_OBSERVABILIDAD.md` e `ida/telemetria/web/lab/biologia.js`.
- `herramientas/laboratorio_rd.py`: registro de solo lectura (D6, punto 5).

## 9. Preguntas para el director

1. ¿Cómo sigue el paso? (b) falla en el laboratorio por la vista parcial (§6). En la cámara pasa.
2. La variante reservada 5090–5099 sigue sin gastar.
