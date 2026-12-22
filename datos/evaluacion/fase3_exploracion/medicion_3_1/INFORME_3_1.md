# Encargo 61, parte A · Puerta del subpaso 3.1 (modos de exploración), medida

> Rama `conducta/exploracion-modos` con `origin/main` (`daa8f4b5`) fusionado (`fb309cf8`). Fecha: 22/12/2026.
> Puerta: `DISENO_3_1.md` §3, sin cambios; cómo se aplica cada criterio que el DISENO deja abierto, en
> `APLICACION_PUERTA_3_1.md` (escrito antes de medir). Los seis parámetros quedan como estaban.
> Datos: `medicion_3_1/datos/`; análisis: `medicion_3_1/analisis.json` (`analiza_a.py`); órdenes y tiempos:
> `medicion_3_1/lote/`. Plazo lógico 40 en todas las mediciones; **0 latidos cortados** en todo el lote.

## Veredicto

**El 3.1 no pasa su puerta.** Las firmas de laboratorio aparecen y desaparecen con el interruptor apagado, pero
FourRooms cae (con y sin manual), la pradera 2 no cumple ninguna de sus dos medidas escritas y hay regresión en
Dynamic-Obstacles, LavaGap y en la tasa de respuesta del laboratorio de extinción en MiniGrid. Crafter cumple la no
inferioridad. Por la regla del DISENO (§1.2), los parámetros no se retocan; cambiarlos sería la segunda y última
iteración, con su diseño escrito antes.

Como información fuera de la puerta: en la pradera 2 la rama vive bastante más (mediana 854,5 frente a 359,5 pasos).

## Predicho y medido, por mundo

| Mundo | Predicho (DISENO_3_1 §3) | Medido: rama frente a main | ¿Cumple? |
|---|---|---|---|
| Celda M (31–33, 90 vidas por condición) | alta − moderada > 3,0 y moderada − saciado > 3,0 casillas (IC 99 %); desaparecen con `False` | rama: +39,2 [36,8; 41,6] y +10,1 [7,8; 12,4]. Apagado: +1,6 [0,6; 2,5] y +4,0 [2,6; 5,3] | Sí, con un matiz: con apagado, moderada − saciado vale +4,0 en el punto (por encima de 3,0) y solo deja de cumplir porque el límite inferior de su IC 99 % es 2,6; la firma no desaparece del todo |
| Celda ARS (aparato corregido) | 100 % de hallazgos; sin − con > 2,0 casillas y giros con − sin > 0,10 (IC 99 %); desaparecen con `False` | hallazgos 90 de 90; +4,33 [3,05; 5,62] y +0,253 [0,205; 0,302]. Apagado: +0,86 [0,00; 1,71] y +0,088 [0,056; 0,121] | Sí |
| FourRooms con manual (31–32, 60 ep.) | éxitos no inferiores a main | 33 frente a 55 (−22; IC 95 % [−30,5; −13,4]; McNemar b/c 2/24) | **No** |
| FourRooms sin manual | éxitos no inferiores a main | 23 frente a 50 (−27; [−36,2; −17,8]; b/c 3/30) | **No** |
| KeyCorridor S3R2 (31–32, 60 ep.) | más casillas nuevas / menos pasos repetidos tras abrir puerta; éxitos no inferiores | éxitos 24 frente a 24 (b/c 10/10). Tras la primera puerta: casillas nuevas 102 frente a 94, pasos repetidos 3246 frente a 2935 (más pasos tras la puerta: 3348 frente a 3029; repetidos por paso 0,970 frente a 0,969). Tras la puerta con llave: nuevas 24 frente a 25. Casillas visitadas 282 frente a 274 (pareada +0,13 [−0,08; +0,34]) | En parte: más nuevas y éxitos iguales; **no** menos repetidos |
| Pradera 2 (31–33, 30 vidas) | más vidas que comen de una segunda mancha; fuerte caída de `noop` con necesidad (número absoluto y por tiempo vivido) | segunda mancha: 15 frente a 17 vidas (IC de la diferencia [−10; +5]). `noop` con necesidad: 944 frente a 1157 (−18 %; IC [−787; +298]); por 100 pasos despierta con necesidad: 12,6 frente a 14,2 | **No** (la caída por tiempo existe pero no es «fuerte» con la regla fijada antes de medir) |
| Crafter (31–33, 20 000 pasos, 212 y 202 vidas) | vida HL ≥ 0,95; ningún logro baja; Score con IC | HL 0,968 [0,913; 1,020] (p 0,21); ningún logro cambia (D17, Holm); Score 22,96 [20,36; 25,31] frente a 22,70 [20,35; 24,90]; diferencia pareada +0,44 [−2,59; +3,46] | Sí |
| Dynamic-Obstacles-8x8 (31–32, 60 ep.) | sin regresión | 36 frente a 57 (−21; [−28,4; −13,6]) | **No** |
| LavaGapS7 | sin regresión | 54 frente a 60 (−6; [−10,7; −1,3]) | **No** |
| UnlockPickup | sin regresión | 60 frente a 60 | Sí |
| Laboratorio, respuesta demorada, MiniGrid (31–32) | sin regresión | mismos veredictos: c «aparece», pi «aparece»; pendiente −0,036 frente a −0,035 | Sí |
| Laboratorio, extinción, MiniGrid (31–32, 60 vidas por condición) | sin regresión | tasa de respuesta más baja: fase A 0,622 frente a 0,686 ([−0,158; +0,030]); fase B normal 0,511 frente a 0,627 ([−0,201; −0,031]); B con efecto continuo 0,750 frente a 0,883 ([−0,254; −0,012]). El contraste de extinción en B (efecto continuo − normal) se parece: 0,24 frente a 0,26. Veredicto formal de las firmas no calculado: el resumen de la herramienta exige las vidas del agente al azar, que no se midieron | **No** en la tasa de respuesta; firmas sin veredicto |
| Laboratorio, cámara (extinción y respuesta demorada) | identidad | idéntico (31 y 32) | Sí |
| Ajedrez (31–32, 50 partidas), Snake | identidad | idéntico | Sí |
| Mínimo, archivos (y ajedrez y Snake) | identidad | `invariancia.py` con el 3.1 encendido: OK en los cuatro; Crafter cambia desde el latido 1 (previsto) | Sí |
| Equivalencia | `EQUIVALENCIA: OK` con `MODOS_EXPLORACION = False` | `EQUIVALENCIA: OK` (crafter, ajedrez, snake) | Sí |
| Pradera 1 (información; 31–33, 30 vidas) | — | vida mediana 529 frente a 299,5; media 1077,6 frente a 533,4; muertes por sed 9 frente a 14; vivas al final 4 frente a 1 | — |

### KeyCorridor S3R3 y BlockedUnlockPickup (reservadas para G5)

Medidas con semillas de desarrollo y el procedimiento de los pilotos del encargo 41 (`fase2_panel/DISENO_PILOTOS.md`:
`--reservada`, semilla 31 con 50 episodios y 32 con 200). `evaluar_minigrid.py` no las bloquea con `--reservada`
(`herramientas/evaluar_minigrid.py:397-399`): la reserva bloquea las tareas sin esa opción, que es la que usó el
encargo 41; no se usó ninguna semilla reservada. Información, sin criterio en el DISENO:

- **KeyCorridor S3R3** (250 episodios): 61 frente a 66 éxitos (−5; IC 95 % [−23,5; +13,5]). Tras la primera puerta:
  casillas nuevas 455 frente a 471, pasos repetidos 21 031 frente a 21 726.
- **BlockedUnlockPickup** (250 episodios): 0 frente a 0 éxitos.

### Pradera 2, más allá de la puerta (información)

| | rama | main |
|---|---|---|
| Vida mediana (pasos) | 854,5 | 359,5 |
| Vida media | 974,0 | 708,8 |
| Bayas comidas (30 vidas) | 659 | 419 |
| Causas: hambre / lobo / sed / viva | 13 / 10 / 3 / 4 | 10 / 6 / 12 / 2 |
| Pasos despierta con necesidad | 7 515 | 8 146 |

La rama vive más y muere menos de sed, pero no por la vía que predijo el diseño (comer en una segunda mancha y dejar de
esperar): las vidas con segunda mancha no suben y la caída de `noop` no llega a la regla. No se ha diagnosticado por
qué; queda como pregunta para el diseño.

### Crafter, muertes (información)

Rama: zombi 167, hambre 16, flecha 15, sed 11, sin causa 3 (212 vidas). Main: zombi 137, sed 24, hambre 23, flecha 15,
sin causa 3 (202 vidas).

## Tests de la rama (antes de medir)

`python -m pytest -q` en la rama con main fusionado: **4 fallos**, 2540 pasan. Los cuatro fallan igual en la punta de la
rama antes de fusionar (`31fd0888`), así que vienen de la rama, no de la fusión. No se han tocado los tests.

- `tests/test_conceptos.py::test_sin_conceptos_de_cuerpo[sistemas\exploracion.py]`: la palabra «manhattan» en código
  general (`ida/sistemas/exploracion.py:75` y 9 usos de `_manhattan`). Es un fallo de pureza (D20).
- `tests/test_buscar_por_necesidad.py::test_integracion_las_caras_actuan_en_el_laboratorio` y
  `::test_integracion_b1_sin_propuestas_de_la_cara_i_con_peligro`: con los modos encendidos, la cara `ii_b` de
  `conducta/buscar` deja de actuar en el laboratorio (`{'i': 5}`).
- `tests/test_proteger.py::test_proteger_elige_el_sitio_mas_barato_y_lo_completa`: `(2, 5)` frente a `>= 9`.

## Contabilidad D18 y auditoría de generalidad (D20)

- Componentes 0 → 0 nuevos; estrategias 0 nuevas; piezas propias de mundo 0 nuevas; parámetros nuevos 6 (`W_ARS`,
  `L_BUCLE`, `P_GIRO_M1..M4`, fijados antes de medir, sin cambios); 1 interruptor (`MODOS_EXPLORACION`).
- La rama toca la base (`ida/sistemas/exploracion.py`, `ida/s2/.../explorar.py`, `ida/s1/.../seguir_en_movimiento.py`).
  Generalidad: la identidad prevista se cumple en mínimo, archivos, ajedrez, Snake y cámara; la conducta cambia en los
  mundos 2D, como prevé la lista de identidad. El test de pureza `test_conceptos` falla por un concepto de cuerpo
  («manhattan») en `ida/sistemas/`.

## Desviaciones y avisos

1. **Aparato ARS.** El encargo dice que la celda ARS está arreglada en `diseno/exploracion`. En `origin/diseno/exploracion`
   (`130b9839`) no lo está: el arreglo (`intervalo = 0`, `ventana = 2`, `MANUAL_ARS`) está en el commit local
   `f76d1349` (encargo 58), **sin subir** a origin. Se midió con ese `piloto_main.py` (copia en `medicion_3_1/`).
2. **Pradera 2 combinada.** La fusión automática de la rama (y de main) con `origin/mundo/pradera2` dio conflicto en
   `ida/mundos/pradera/entorno.py` y además perdió en silencio código de la pradera 2 (`_paso_mancha_agotada`,
   `_mancha_agotada`): las seis primeras ejecuciones de la pradera 2 fallaron al arrancar (1–5 s) y se repitieron. En la
   medición válida, `ida/mundos/pradera/` es idéntico a `origin/mundo/pradera2` (`089d51c0`) en los dos árboles
   (comprobado con `git diff --quiet`); main solo había cambiado en ese fichero contadores de registro que el organismo no
   lee. Sin commit de la combinación.
3. **Medidas nuevas de solo lectura** (`envoltorio.py`): la trayectoria tras abrir la puerta en MiniGrid y los pasos
   `noop` con necesidad en la pradera. No cambian ningún valor que lea el organismo; main se midió con el mismo envoltorio.
4. **Laboratorio de extinción sin veredicto formal** (ver tabla).

## Reproducir

Desde la raíz de cada árbol (`<tmp>` = carpeta temporal fuera del repositorio):
`P=3 bash medicion_3_1/lote/lote.sh medicion_3_1/lote/ordenes.txt <logs>` (en `ordenes.txt`, `<tmp>/scripts/` es la
carpeta con los guiones de `medicion_3_1/`; `wt_a` = la rama, `wt_main` = `origin/main`, `wt_ap2`/`wt_mp2` = las
combinaciones con la pradera 2). Análisis, desde un árbol de `origin/main`:
`python medicion_3_1/analiza_a.py medicion_3_1/datos medicion_3_1/datos/crafter_main <salida.json>`
(`datos/a_on` = rama, `datos/main` = main, `datos/celdas` = celdas M y ARS con `a_on` y `a_off`).
Semillas: 31–33 (celdas, pradera, Crafter) y 31–32 (MiniGrid, laboratorio, ajedrez), todas de desarrollo.

## Cola de reserva

- **C (confirmación con 67–68):** no se hace. Su condición era que el 3.1 mejorase KeyCorridor o FourRooms: FourRooms
  empeora y KeyCorridor S3R2 queda igual en éxitos (24 frente a 24). Las semillas 67–68 siguen sin gastar.
- **D (subpaso 3.2):** no se hace. Su condición era que el 3.1 pasara su puerta.
