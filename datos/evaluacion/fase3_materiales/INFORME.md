# Encargo 54, cola F · Materiales a tiempo: la puerta del DISENO medida

22/12/2026. Rama `conducta/materiales-a-tiempo` (`e0fbbeda`) con `origin/main` `a30787b6` fusionado (`7d3a8e79`, sin
conflictos) y, antes de medir, la línea del DISENO sobre por qué (a) y (b) excluyen la necesidad de seguridad
(`bfab673f`). «rama» = `SIN_INERCIA_TENDENCIA`, `TENDENCIA_RAPIDA_SUBIDA` y `ANTICIPAR_COBIJO` en True; «main» = los tres
en False, en el mismo código y proceso ([`con_materiales.py`](con_materiales.py)), las dos con
`REGISTRAR_RECINTO = True`. Semillas de desarrollo; nada está validado. Tests de la rama tras la fusión: 2531 pasan,
1 omitido.

**Lote** ([`lote/`](lote/)): 62 órdenes, 3 procesos, plazo lógico 40, **0 latidos cortados** en Crafter, salida 0 en 61.
La que no: `invariancia.py` con los interruptores encendidos, que da OK en mínimo, archivos, ajedrez y Snake y difiere en
Crafter (esperado: el paso cambia Crafter). KeyCorridorS3R3 y BlockedUnlockPickup no se midieron: son tareas reservadas
para G5 (`PROTOCOLO_MINIGRID.md`, apartado 4).

## Veredicto: la no inferioridad se cumple; la medida de mecanismo NO

| Puerta (DISENO §3) | Medido (main → rama) | ¿Cumple? |
|---|---|---|
| (1) Mecanismo: más vidas con piedra al atardecer (paso 150) | **71 de 193 → 68 de 195**; piedras medias 0,953 → 0,764 | **No** |
| (1) Mecanismo: `primer_plan_paso` más temprano | Mediana **46 → 46** (177 y 177 episodios con plan) | **No** |
| (1) Predicción: menos muertes por zombi en la primera noche (150–270) | **104 de 196 → 111 de 199** episodios | **No** (sube) |
| (1) Predicción de riesgo: pueden subir las muertes por sed o hambre | Sed 22 → 16, hambre 21 → 20: bajan | Signo contrario al riesgo previsto |
| (1) Hodges–Lehmann ≥ 0,95 | **0,988** (mediana 250,5 → 244 pasos; 196 → 199 episodios) | Sí |
| (1) Ningún logro baja (D17, Holm) | Ninguno baja ni pasa Holm; mayores: `make_stone_pickaxe` +5,2 pts (p 0,13), `collect_coal` −3,7 (p 0,31), `eat_cow` −3,1 (p 0,26) | Sí |
| (2) Identidad: pradera 1 y 2, MiniGrid, laboratorio fases 1–2, cámara, ajedrez, Snake | **27 de 27 ficheros idénticos** | Sí |
| (2) Identidad: mundo mínimo y archivos | `invariancia.py` con los interruptores encendidos: OK | Sí |
| (3) `EQUIVALENCIA: OK` con los tres interruptores apagados | **OK** (con las referencias de la parte A) | Sí |

Muertes totales (main → rama): zombi 135 → 146, sed 22 → 16, hambre 21 → 20, flecha 15 → 14. Score por semilla (31, 32,
33): 21,38 / 24,48 / 19,73 → 21,52 / 24,62 / 20,82.

**Lo que dice el registro del recinto** (con el mismo defecto de lectura que en E, corregido solo en la medición: el
registro lee `onda.ev("Recinto")` y la pieza está en `ef`):

| Registro (Crafter, 31–33) | main | rama |
|---|---|---|
| Episodios con plan / primer plan (mediana) | 177 / paso 46 | 177 / paso 46 |
| Vidas con piedra al atardecer / piedras medias | 71 de 193 / 0,953 | 68 de 195 / 0,764 |
| Sitio a 15 pasos o menos al atardecer | 75 | 71 |
| Muertes con accesos por cerrar / media de accesos | 172 de 174 / 8,31 | 174 de 175 / 8,47 |
| Salidas del recinto / con luz < 0,85 / con peligro / luz mediana | 220 / 203 / 62 / 0,206 | 185 / 170 / 54 / 0,227 |
| Muertes por zombi en la mañana (271–360) | 15 | 16 |

El plan de recinto empieza igual (paso 46 de mediana) en las dos versiones: anticipar el cobijo no adelanta cuándo
`Recinto` emite plan, y no llegan más vidas con piedra al atardecer. La lectura del implementador (§0) atribuía la llegada
sin piedra a que la señal empieza tarde; con estos datos esa causa no queda confirmada.

## Órdenes

`con_materiales.py <rama|main> herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`
(31–33) y la misma lista de identidad que E (`fase3_salir_seguro/INFORME.md`). Análisis:
`python datos/evaluacion/fase3_materiales/analiza.py datos/evaluacion/fase3_materiales/datos analisis.json`.
