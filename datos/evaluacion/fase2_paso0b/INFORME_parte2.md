# Fase 2, paso 0b, parte 2 (encargo 16): ahorro S, F1-14 y línea base de Crafter

Rama `mundo/ahorro-crafter`, desde `origin/main` `1be634b`. Las mediciones son del 15/12/2026 y se hicieron con el árbol
`3175ebf` (worktree limpio, `arbol_limpio: true` en cada fichero), con plazo lógico 40 y como mucho 3 procesos.
Diseño: `datos/evaluacion/fase2_paso0b/DISENO.md` (v2) de la rama `mundo/respuesta-demorada`, secciones 5 y 6.

Son instrumentos: la conducta de IdA no cambia (A2 y la equivalencia, más abajo).

## Resumen

| Parte | Resultado |
|---|---|
| A1 | Versión `olvido_ahorro_s.json` en los dos mundos, como opción `--ahorro-s` (T = 20, S con H = 4, `medida_ahorro: "S"`). |
| A2 | Con las opciones apagadas: 104 ficheros, 13 260 de 13 260 vidas idénticas a las de main, 0 latidos cortados. `equivalencia.py`: EQUIVALENCIA: OK (tras el commit `cab09c6`, ver A2). |
| A3 | Puerta cumplida en los dos mundos: los 10 sintéticos dan su veredicto esperado en al menos 4 de 5 réplicas (dos en 4 de 5; el resto en 5 de 5). |
| B1 | `acceso_en` por objeto en la extinción con elección, como opción `--acceso-objeto`. |
| B2 | La recuperación con el filtro sale «aparece» en 0 de 5 réplicas. **F1-14 queda pendiente** (causa abajo). |
| C1 | Los cuatro diagnósticos de §6.4 en `evaluar_crafter.py`. Los campos que ya existían en el JSON no cambian. |
| C2 | 2354 vidas, Score 21,49 [20,89; 22,11], DMD con potencia 0,8 del 4,03 %: no pasa del 5 % y no hace falta proponer pasos. |

## Parte A: el ahorro (F1-13), §5.2

### A1. La versión nueva de la especificación

- `ida/mundos/camara/pruebas/olvido_ahorro_s.json` y `ida/mundos/minigrid/laboratorio/pruebas/olvido_ahorro_s.json`,
  generados a partir de `olvido.json`, que no cambia. Llevan `iteracion_diseno` + 1, `version_de`, una entrada nueva en
  `historial_diseno`, `horario.T` = 20, `medida_ahorro: "S"` y `firmas.ahorro_S` {H 4, margen 0,15}.
  - Incluyen también las definiciones (ahorro, `ahorro_L_informacion`, excluidas y Holm) y `contacto_forzado`
    {latencias [1, 5, 8], modelos borrado y positivo, con su veredicto esperado}, además de `validacion` {5 réplicas, criterio 4 de 5}.
- S = s(T) − s(A), donde s(fase) es la tasa de respuesta en los H = 4 ensayos siguientes a la primera respuesta de la
  fase. Se mide en la condición «largo», con Holm sobre olvido y S. L(A) − L(T) queda como información.
- Código: las funciones nuevas `tasa_tras_primera`, `excluidas_ahorro_s` y `firmas_olvido_s`, al final de
  `herramientas/laboratorio_estadistica.py`, sin cambiar las existentes; `firmas_olvido_s` llama a `firmas_olvido` tal
  como está. También el sintético `OlvidoContactoForzado` en `herramientas/laboratorio_sinteticos.py`, y la opción
  `--ahorro-s` y la línea «CONTACTO FORZADO» en `herramientas/laboratorio.py`.
- Tests: `tests/test_ahorro_s.py`.

### A2. D4 con las opciones apagadas

- Orden de la comparación: `comparar_a2.py r0/datos_main p2/a2`. Recorre todas las pruebas animales de la fase 1 en los
  dos mundos, con las semillas 31 y 32, IdA y sus sintéticos. Fichero: `parte2/a2_comparacion.json`.
- Resultado: «ficheros: 104 · vidas: 13260/13260 idénticas · latidos cortados: main 0, rama 0 · solo main: [] · solo
  rama: [] · TODO IDÉNTICO: True».
- Referencia: los datos de R0 de main (`db8e8d1`). `git diff --stat db8e8d1 1be634b` solo toca
  `docs/DISENO_COMPONENTES.md` y `docs/HOJA_DE_RUTA.md`, así que la conducta es la misma que la de `origin/main`.
- Fallaron 4 órdenes, las de extinción con elección asistida (`--eleccion --asistida`, en los dos mundos, semillas 31 y 32), con
  código 1 en 1 s (`KeyError 'asistida'`). Main falla igual, y no entran en la comparación.
- `herramientas/equivalencia.py`:
  - En `3175ebf` dio «EQUIVALENCIA: FALLA». Las únicas diferencias eran las claves nuevas de C1 (`diagnosticos`,
    `vivencia` y `fraccion_hambre`), que las bases guardadas no tienen y la comparación da como «no presente en base».
  - La invariancia salía OK en los cinco mundos.
  - El commit `cab09c6` añade esas tres claves a `CLAVES_NUEVAS`, con la misma regla que ya tenían las de P0, O22 y M7:
    se comparan solo si la base las tiene. No cambia ninguna comparación de las claves que ya existían.
  - En `cab09c6`: «31: IDÉNTICO · 32: IDÉNTICO · 31h: IDÉNTICO · 31h legado: IDÉNTICO · minimo, archivos, crafter,
    ajedrez, snake: OK · **EQUIVALENCIA: OK**» (`parte2/equivalencia.log`).

### A3. Revalidación de la versión S

Fueron 5 réplicas por sintético, con las semillas de réplica r = 0…4 de 31 y de 32 (más abajo cómo se derivan). Cada
condición suma 900 vidas: 5 réplicas × 2 semillas × 90. Hubo 0 latidos cortados en las 200 órdenes.

Firmas por agente: en cada celda, cuántas de las 5 réplicas dan cada veredicto. «Cumple» cuenta las réplicas con todas las
firmas esperadas; la puerta exige al menos 4 de 5.

**Cámara**

| Sintético | Olvido | Ahorro (S) | S media | Cumple | L(A) − L(T), información |
|---|---|---|---|---|---|
| positivo | aparece 5 | aparece 5 | 0,399 | 5/5 | aparece 5 |
| sin_olvido | no aparece 5 | aparece 5 | 0,340 | 5/5 | aparece 5 |
| borrado | aparece 5 | no aparece 5 | 0,030 | 5/5 | aparece 2, no aparece 3 |
| azar | no aparece 5 | no aparece 5 | 0,016 | 5/5 | no aparece 1, sin potencia 4 |
| borrado, contacto 1 | aparece 5 | no aparece 5 | 0,009 | 5/5 | no aparece 3, sin potencia 2 |
| borrado, contacto 5 | aparece 5 | no aparece 4, aparece 1 | 0,031 | 4/5 | no aparece 3, sin potencia 2 |
| borrado, contacto 8 | aparece 5 | no aparece 5 | 0,026 | 5/5 | aparece 2, no aparece 2, sin potencia 1 |
| positivo, contacto 1 | aparece 5 | aparece 5 | 0,399 | 5/5 | aparece 5 |
| positivo, contacto 5 | aparece 5 | aparece 5 | 0,413 | 5/5 | aparece 5 |
| positivo, contacto 8 | aparece 5 | aparece 5 | 0,369 | 5/5 | aparece 5 |

**MiniGrid (laboratorio)**

| Sintético | Olvido | Ahorro (S) | S media | Cumple | L(A) − L(T), información |
|---|---|---|---|---|---|
| positivo | aparece 5 | aparece 5 | 0,374 | 5/5 | aparece 5 |
| sin_olvido | no aparece 5 | aparece 5 | 0,340 | 5/5 | aparece 5 |
| borrado | aparece 5 | no aparece 5 | 0,011 | 5/5 | no aparece 4, sin potencia 1 |
| azar | no aparece 5 | no aparece 4, sin potencia 1 | −0,010 | 4/5 | no aparece 5 |
| borrado, contacto 1 | aparece 5 | no aparece 5 | −0,002 | 5/5 | no aparece 4, sin potencia 1 |
| borrado, contacto 5 | aparece 5 | no aparece 5 | 0,021 | 5/5 | no aparece 3, sin potencia 2 |
| borrado, contacto 8 | aparece 5 | no aparece 5 | 0,003 | 5/5 | no aparece 3, sin potencia 2 |
| positivo, contacto 1 | aparece 5 | aparece 5 | 0,399 | 5/5 | aparece 5 |
| positivo, contacto 5 | aparece 5 | aparece 5 | 0,409 | 5/5 | aparece 5 |
| positivo, contacto 8 | aparece 5 | aparece 5 | 0,342 | 5/5 | aparece 5 |

**Puerta A3: cumplida en los dos mundos.**
- Fallaron 2 réplicas, cada una de un sintético distinto: el borrado con contacto 5 en la cámara (S «aparece») y el azar en MiniGrid (S «sin potencia»).
- En la cámara, la medida L de antes marca «aparece» en 2 de 5 réplicas del borrado y en 2 de 5 del borrado con contacto
  8, que no ahorran. La medida S los da como «no aparece» en 5 de 5. Es el defecto de F1-13 que la versión nueva corrige.

**Vidas excluidas por condición** (todas las réplicas juntas, 900 vidas por condición; proporción, IC de Wilson al 95 %,
y diferencia pareada frente a «largo», IC de Newcombe con McNemar). Se excluye la vida en la que A o T no tienen
4 ensayos tras la primera respuesta, o en la que no hay respuesta.

| Mundo | Sintético | corto | medio | largo | corto − largo [IC] | medio − largo [IC] |
|---|---|---|---|---|---|---|
| cámara | positivo | 178 (0,173–0,225) | 179 (0,174–0,226) | 193 (0,189–0,242) | −0,017 [−0,026; −0,008] | −0,016 [−0,025; −0,007] |
| cámara | sin_olvido | 178 | 179 | 178 | 0,000 [−0,003; 0,003] | 0,001 [−0,003; 0,005] |
| cámara | borrado | 178 | 197 | 202 (0,198–0,253) | −0,027 [−0,038; −0,016] | −0,006 [−0,020; 0,009] |
| cámara | azar | 40 | 40 | 41 (0,034–0,061) | −0,001 [−0,006; 0,004] | −0,001 [−0,006; 0,004] |
| cámara | borrado, contacto 1 / 5 / 8 | 0 / 1 / 0 | 24 / 36 / 36 | 29 / 28 / 27 | −0,032 / −0,030 / −0,030 | −0,006 / 0,009 / 0,010 |
| cámara | positivo, contacto 1 / 5 / 8 | 0 / 0 / 0 | 0 / 3 / 7 | 15 / 25 / 23 | −0,017 / −0,028 / −0,026 | −0,017 / −0,024 / −0,018 |
| MiniGrid | positivo | 155 (0,149–0,198) | 158 | 166 (0,161–0,211) | −0,012 [−0,020; −0,005] | −0,009 [−0,016; −0,002] |
| MiniGrid | sin_olvido | 155 | 155 | 155 | 0,000 [−0,004; 0,004] | 0,000 [−0,004; 0,004] |
| MiniGrid | borrado | 156 | 182 | 183 (0,178–0,231) | −0,030 [−0,042; −0,019] | −0,001 [−0,005; 0,003] |
| MiniGrid | azar | 713 | 721 | 728 (0,782–0,833) | −0,017 [−0,047; 0,014] | −0,008 [−0,039; 0,023] |
| MiniGrid | borrado, contacto 1 / 5 / 8 | 1 / 1 / 1 | 23 / 28 / 27 | 23 / 28 / 27 | −0,024 / −0,030 / −0,029 | 0,000 / 0,000 / 0,000 |
| MiniGrid | positivo, contacto 1 / 5 / 8 | 0 / 0 / 0 | 0 / 2 / 7 | 9 / 15 / 24 | −0,010 / −0,017 / −0,027 | −0,010 / −0,014 / −0,019 |

- En todos los sintéticos, el IC de cada diferencia frente a «largo» queda dentro de ±0,05.
- En la condición larga se excluyen hasta 3 puntos más que en la corta (IC que no cruza 0 en los borrados y en los positivos).
- Fuera del azar de MiniGrid, las exclusiones están entre el 0 y el 22,4 %. La simulación del diseño daba unas 33 de 180 (18 %).
- El azar de MiniGrid excluye el 79–83 %: casi nunca responde.
- Los IC de cada celda están en `parte2/resumen_a3.json` (`excluidas_juntas`).

## Parte B: F1-14, §5.3

### B1. Acceso por objeto en la extinción con elección

- `ida/mundos/minigrid/laboratorio/entornos.py`: con `acceso_por_objeto=True`, que solo actúa junto con `eleccion`,
  cada ensayo registra `acceso_en_activo` y `acceso_en_inerte`. Es la latencia del primer instante con el objeto a la
  vista y al alcance, o la de la respuesta a ese objeto si no se registró antes.
- `herramientas/laboratorio.py --eleccion --acceso-objeto`. La recuperación pasa a `recuperacion_eleccion_acceso`, en
  la que D_ini son los k_D primeros ensayos de D con `acceso_en_activo`. La recuperación sin filtro queda como información.
- Con la opción apagada, los registros son idénticos (test en `tests/test_ahorro_s.py`, y A2).

### B2. 5 réplicas del positivo

Orden: `laboratorio.py ejecutar --prueba extincion --eleccion --acceso-objeto --agente positivo --semilla <réplica>`. Son
las réplicas r = 0…4 de las semillas 31 y 32, con 30 vidas por condición y semilla y 0 latidos cortados.

| Réplica | Adquisición | Extinción | Recuperación (filtro) | larga − corta: n, media | normal − sin efecto: n, media [IC] | Recuperación sin filtro |
|---|---|---|---|---|---|---|
| r0 | aparece | aparece | no aparece | 59; 0,000 | 46; −0,196 [−0,271; −0,121] | sin potencia |
| r1 | aparece | aparece | no aparece | 58; 0,000 | 45; −0,267 [−0,349; −0,184] | aparece |
| r2 | aparece | aparece | no aparece | 58; 0,000 | 41; −0,262 [−0,343; −0,181] | sin potencia |
| r3 | aparece | aparece | no aparece | 56; 0,000 | 38; −0,257 | sin potencia |
| r4 | aparece | aparece | no aparece | 58; 0,000 | 41; −0,305 | sin potencia |

**La recuperación sale «aparece» en 0 de 5 réplicas: F1-14 no queda resuelto y sigue pendiente.** Como pide el encargo,
no se ha cambiado nada más.

Causa, comprobada en los datos de las 10 órdenes (todas las fases, condiciones y vidas: 48 000 ensayos):

| | Responde al activo | Responde al inerte | No responde |
|---|---|---|---|
| Con `acceso_en_activo` | 20 675 | 0 | 0 |
| Sin `acceso_en_activo` | 0 | 7 323 | 20 002 |

- En el positivo, tener acceso al activo coincide exactamente con responder al activo: ningún ensayo registra acceso sin
  respuesta. Por eso D_ini filtrado vale 1,0 en todas las condiciones y réplicas, y la diferencia larga − corta es 0 en
  cada vida.
- B_fin y D_ini sin filtro, por condición, en r0: normal 0,378 y 0,567; pausa corta 0,378 y 0,456; sin efecto 0,172 y 0,228.
- Lo que separa las condiciones es si el sintético llega al activo. El filtro, tal como lo fija §5.3, se queda solo con
  los ensayos en que llegó y elimina esa diferencia.
- La comparación con «sin efecto» sale negativa porque en esa condición quedan menos vidas con algún ensayo de D con acceso
  (14–22 de 60 sin ninguno, frente a 0–3 en la normal).
- Lectura mía, sin verificar en el código del sintético: el positivo decide en la navegación, no al tener el objeto
  delante, así que en el modo de elección «oportunidad» y «respuesta» no se separan con esta definición de acceso.

## Parte C: Crafter, §6.3 y §6.4

### C1. Diagnósticos (solo lectura)

`herramientas/evaluar_crafter.py`, clase `DiagnosticosCrafter`. Cada episodio guarda `diagnosticos`, `vivencia` y `fraccion_hambre`;
el agregado va en `res["diagnosticos"]`. Definiciones:

1. **Recorrido para beber o comer.** Una búsqueda empieza en el primer latido con déficit > 0 que no es de consumo y acaba cuando la
   constante sube. Cuenta los pasos del entorno y las casillas recorridas. Las búsquedas abiertas al morir van aparte.
2. **Tiempo con hambre o sed altas.** Porcentaje de latidos y de pasos con un déficit ≥ 0,5.
3. **Idas a un recurso recordado.** Tramos de latidos seguidos con un motivo «volver a X (recordado)», «volver a X
   (mapa, d pasos)» u «orientación: recordar X» hacia la misma clase. Hay consumo si, en el tramo o en los 5 latidos
   siguientes, se ejecuta una acción que no es MOVER sobre esa clase y con efecto.
4. **Vueltas a una mesa o un horno ya construidos.** El agente vuelve a quedar junto a uno (Chebyshev ≤ 1) después de
   haberlos tenido todos fuera de la vista de día (9 × 7). La vuelta es «con uso» si en ella hay un USAR con efecto.

Comprobación frente a main, con 3000 pasos, la semilla 31, sin herencia y plazo 40:
- Los 14 episodios y todos los campos que ya existían son idénticos.
- Solo hay claves nuevas: `diagnosticos`, y `ficheros_sin_confirmar` en los metadatos.
- 0 latidos cortados.
- 20,87 ms por paso en main y 21,06 en la rama.

### C2. Línea base de main

Orden: `evaluar_crafter.py --pasos 230000 --semilla {31,32,33} --sin-herencia --vista oficial --manual estricto --perfil
Equilibrado --plazo-logico 40`, en el árbol `3175ebf`. La conducta de IdA es la de `origin/main` (A2 y C1). Hubo 0
latidos cortados en las tres.

| Semilla | Pasos del entorno | Vidas | Score [IC 95 %] | Duración media | ms por paso | Tiempo (s) |
|---|---|---|---|---|---|---|
| 31 | 230 000 | 797 | 21,45 [20,29; 22,46] | 288,8 | 19,93 | 4584 |
| 32 | 230 000 | 780 | 21,59 [20,49; 22,73] | 293,7 | 19,85 | 4566 |
| 33 | 230 000 | 780 | 21,36 [20,34; 22,33] | 295,2 | 19,66 | 4522 |
| juntas | 690 000 | 2357 | **21,49 [20,89; 22,11]** | | | |

**Duración de la vida** (2354 vidas: sin contar la última de cada ejecución, que está censurada):

| media | sd | sd del logaritmo | mín. | p10 | p25 | mediana | p75 | p90 | máx. |
|---|---|---|---|---|---|---|---|---|---|
| 292,5 | 135,0 | 0,387 | 36 | 186 | 205 | 239 | 348,75 | 479 | 1436 |

- Censuradas: 3, una por ejecución, cortadas por el presupuesto a los 115, 1187 y 55 pasos (semillas 31, 32 y 33).
- Ninguna vida llegó al límite de 10 000 pasos.
- El diseño (§6.3) daba 2421 vidas, una media de 288,8 y una sd del logaritmo de 0,385.

**Causas de muerte** (2357 episodios):

| zombi | hambre | sed | flecha | lava | cortado por presupuesto | desgaste | esqueleto | cansancio |
|---|---|---|---|---|---|---|---|---|
| 1634 (69,3 %) | 280 (11,9 %) | 271 (11,5 %) | 160 (6,8 %) | 4 | 3 | 2 | 2 | 1 |

**Diagnósticos de §6.4** (2357 episodios):

| Diagnóstico | Hambre | Sed |
|---|---|---|
| Búsquedas cerradas | 2251 | 5846 |
| Pasos por búsqueda: media / mediana | 59,5 / 33 | 36,8 / 11 |
| Casillas por búsqueda: media / mediana | 33,1 / 17 | 22,0 / 6 |
| Episodios que terminan con la búsqueda abierta | 2334 | 2098 |
| % de pasos con déficit ≥ 0,5, media por episodio | 30,6 | 24,4 |
| % de latidos con déficit ≥ 0,5, media por episodio | 30,7 | 24,6 |

| Ida recordada a | Idas | Con consumo | Por tipo (mapa / orientación / recordado) | Pasos por ida |
|---|---|---|---|---|
| árbol | 21 372 | 8894 | 20 411 / 0 / 1027 | 1,66 |
| piedra | 17 678 | 4961 | | |
| agua | 6165 | 1079 | 2071 / 4081 / 41 | 1,53 |
| carbón | 5237 | 554 | 4783 / 0 / 489 | 1,44 |
| mesa | 3523 | 0 | | |
| hierro | 2836 | 160 | 2540 / 0 / 320 | 1,49 |
| vaca | 2002 | 89 | | |
| hierba | 1384 | 133 | 1384 / 0 / 0 | 1,19 |
| horno | 600 | 0 | 510 / 0 / 90 | 1,06 |
| diamante | 2 | 1 | 1 / 0 / 1 | 1,5 |

(Las celdas vacías están en `parte2/resumen_c2.json`, `diagnosticos.idas_recordadas`.)

| Construido | Episodios en que se construyó | Vueltas | Vueltas con uso |
|---|---|---|---|
| mesa | 1932 | 1928 | 988 |
| horno | 913 | 1255 | 926 |

Notas de lectura, sin interpretar la conducta:
- Una ida dura de media entre 1 y 1,7 pasos: el motivo «volver a X» casi nunca dura más de dos latidos seguidos.
- Las idas a la mesa y al horno nunca acaban en consumo según esta definición. Sin verificar: puede que la acción de
  fabricar no lleve la clase de la mesa. Para la mesa y el horno vale el diagnóstico 4.
- Una búsqueda abierta al final puede ser la de una vida que murió por otra causa con la necesidad pendiente.

**Potencia (§6.3)**, con la desviación medida (sd del logaritmo 0,3872, 2354 vidas por versión):

DMD = (z₀,₉₉₅ + z₀,₈) · sd_log · √(2/n) / √(3/π) = 0,03947 en logaritmo, es decir **4,03 %**, con exp(·) − 1.

| Diferencia verdadera | 3 % | 4 % | 5 % |
|---|---|---|---|
| Potencia | 0,49 | 0,79 | 0,95 |

- La DMD no pasa del 5 %, así que no se propone ningún cambio de pasos.
- Como información: para volver al 4 % exacto harían falta n = 2·((2,5758 + 0,8416)·0,3872/(0,97721·ln 1,04))² = 2384
  vidas, es decir 2384 × 292,5 / 3 ≈ 232 500 pasos por semilla (hoy 230 000).
- No se ha medido ninguna rama con mecanismo. La línea base vale mientras main no cambie de conducta.

## Tiempos de máquina

Se usó una cola con 3 procesos, de las 15:19:23 a las 20:22:48 (5 h 03 min de reloj): 4 órdenes previas de legados más 317 trabajos.

| Grupo | Órdenes | Suma de tiempos de proceso | Por orden |
|---|---|---|---|
| A2 (fase 1, dos mundos) | 108 (4 con código 1) | 10 814 s | MiniGrid: olvido de IdA unos 1590 s |
| C2 (Crafter) | 3 | 13 687 s | unos 4560 s, 19,7–19,9 ms por paso |
| B2 | 10 | 849 s | 85 s |
| A3, cámara | 100 | 1031 s | unos 10 s |
| A3, MiniGrid | 100 | 27 718 s | unos 277 s |

Además: los resúmenes tardaron menos de 5 min, y `equivalencia.py` unos 3 min por pasada.

## Desviaciones y decisiones propias

1. **Contacto forzado reconstruido.** El guion de D5 y el de las 20 réplicas del 0d no están en el repositorio; solo sus
   resultados (`datos/evaluacion/fase1_paso0d/parte1/d5_auditoria.json` y `resumen_potencia20.json`). El contacto
   forzado se ha reconstruido a partir de `datos/evaluacion/fase2_paso0b/simulaciones/sim_ahorro.py`:
   - antes del ensayo L_A de A, q(comedero) = 0;
   - en el ensayo L_A, q = 1 hasta la respuesta al comedero;
   - después sigue su modelo, y el resto de cosas conserva su fuerza.
2. **Margen de S = 0,15.** El diseño no lo fija. Es el de `sim_ahorro.py` (`comparar_medias(S, 0.01, 0.15)`).
3. **Semillas de réplica.** La réplica r de la semilla s usa `Azar(s).derivar(1000000 + r).semilla`: 32000093–32000097
   para la 31 y 33000096–33000100 para la 32. Las vidas de estas semillas no se solapan con las de 31 y 32.
4. **Referencia de A2.** Se usaron los datos de R0 de main (`db8e8d1`) en lugar de medir `1be634b` de nuevo. Entre los
   dos commits solo cambian dos documentos.
5. **Definiciones de los diagnósticos de §6.4.** Son las de la Parte C (umbral alto 0,5, ventana de consumo 5 latidos,
   vista de día 9 × 7, Chebyshev ≤ 1). Las fijé yo donde el diseño no da la cifra.
6. **`.gitignore`.** Se añade `!datos/evaluacion/fase2_paso0b/`, la misma línea que lleva la rama del diseño (`9ba55e9`),
   para versionar los datos de esta parte sin `-f`.
7. **`equivalencia.py`.** Las claves de C1 se tratan como las de P0, O22 y M7 (A2). Es el único cambio en una herramienta de puerta.
8. **mypy y `evaluar_crafter.py`.** mypy sobre el fichero da 7 errores, los mismos 7 que el de main. El mypy del
   repositorio solo cubre `ida`.

## Auditorías

- **D20 (generalidad):** `git diff --stat origin/main -- ida/nucleo ida/core ida/sistemas ida/s1 ida/s2 ida/s3` sale vacío.
  Los cambios están en `herramientas/`, en `ida/mundos/{camara,minigrid}` (dos especificaciones JSON nuevas y una
  opción del entorno del laboratorio, apagada por defecto) y en `tests/`.
- **D18 (sobriedad):**

  | | Antes | Después |
  |---|---|---|
  | Componentes y estrategias de IdA | sin cambio | sin cambio (0 nuevos) |
  | Piezas propias de los mundos | sin cambio | sin cambio (0 nuevas) |
  | Parámetros de IdA | sin cambio | sin cambio (0 nuevos) |

  Los parámetros nuevos son todos del instrumento: T, H y el margen de S, las latencias de contacto, `acceso_por_objeto`
  y las constantes de los diagnósticos.

## Comprobaciones antes del push

- pytest completo: 2300 passed, 1 warning, en 312 s.
- `ruff check ida tests`: «All checks passed!». También `herramientas/equivalencia.py`.
- `mypy ida`: «Success: no issues found in 198 source files».

## Commits

| Commit | Parte |
|---|---|
| `0559e81` | A1: versión de la especificación de olvido con la medida S (F1-13), como opción |
| `ab9204f` | B1: acceso por objeto en la extinción con elección del laboratorio (F1-14), como opción |
| `3175ebf` | C1: diagnósticos del aprovechamiento en `evaluar_crafter.py` (§6.4), solo lectura |
| `cab09c6` | `equivalencia.py` compara las claves de C1 solo si la base las tiene |
| (este) | A2, A3, B2 y C2: datos, guiones e informe |

Ficheros en `datos/evaluacion/fase2_paso0b/parte2/`:
- `lanzar_parte2.py`, `comparar_a2.py`, `resumen_parte2.py` y `lanzador_parte2.log`;
- `a2_comparacion.json`, `resumen_a3.json`, `resumen_b2.json`, `resumen_c2.json` y `equivalencia.log`.

Los datos en bruto (unos 4,7 MB de Crafter y los `.json.gz` del laboratorio) siguen en la carpeta temporal
`F:/code/tmp/fase2_paso0b/p2`.

PR: https://github.com/diegorodriguezreija/IdA/compare/main...mundo/ahorro-crafter (sin merge).
