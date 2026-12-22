# Encargo 54, cola E · Salir seguro: la puerta del DISENO medida

22/12/2026. Rama `conducta/salir-seguro` (`4bb5c3c4`) con `origin/main` `a30787b6` fusionado (`4c0a7bf3`, sin conflictos).
«rama» = `SalirDelRecinto.SALIR_SEGURO = True`; «main» = `False` en el mismo código y proceso
([`con_salir.py`](con_salir.py)), las dos con `DiagnosticosCrafter.REGISTRAR_RECINTO = True`. Semillas de desarrollo;
nada está validado con semillas de validación. Tests de la rama tras la fusión: 2533 pasan, 1 omitido.

**Lote** ([`lote/`](lote/)): 70 órdenes y la repetición de los 6 Crafter, 3 procesos, plazo lógico 40, **0 latidos
cortados** en Crafter. 62 con salida 0; las 8 restantes son KeyCorridorS3R3 y BlockedUnlockPickup (semillas 31–32, rama y
main), que `evaluar_minigrid.py` rechaza por ser **tareas reservadas para G5** (`PROTOCOLO_MINIGRID.md`, apartado 4): no se
sorteó la reserva y quedan fuera de la identidad.

## Veredicto: la puerta se cumple; el defecto real no desaparece

| Puerta (DISENO §3) | Medido | ¿Cumple? |
|---|---|---|
| (1) Contador del defecto a 0 | `salidas_con_peligro_o_poca_luz`: **68 → 0** latidos (Crafter, 31–33) | Sí |
| (2) Crafter, Hodges–Lehmann ≥ 0,95 | **1,000** (mediana 250,5 → 250,5 pasos; 196 → 194 episodios) | Sí |
| (2) Crafter, ningún logro baja (D17, Holm) | Ninguno baja ni cambia; el mayor, `place_furnace` +1,0 pt (p 0,5) | Sí |
| (3) Identidad: MiniGrid (panel y peligro, sin las dos reservadas), laboratorio fases 1–2, cámara, pradera 1 y 2, ajedrez, Snake | **27 de 27 ficheros idénticos** | Sí |
| (3) Identidad: mundo mínimo y archivos | `invariancia.py` con el interruptor encendido: mínimo, archivos, Crafter, ajedrez y Snake OK | Sí |
| (3) `EQUIVALENCIA: OK` con `SALIR_SEGURO = False` | **OK** (con las referencias de la parte A) | Sí |

**Predicción (menos muertes por zombi en la mañana siguiente, pasos 271–360):** 15 → 14. Sin efecto medible.

**Lo que dice el registro del recinto.** `SalirDelRecinto` deja de abrir con poca luz o con peligro (el contador llega a
0), pero las salidas del recinto no cambian: **221 salidas en la rama, 206 con luz < 0,85 y 61 con peligro**, frente a
220, 203 y 62 en main; luz mediana al salir 0,206 en las dos. Es decir, casi todas las salidas con poca luz ocurren por
otro camino que esta estrategia. El contador cuenta solo cuándo `SalirDelRecinto` es elegible en las condiciones del
defecto; el registro, cuándo el organismo deja de estar dentro. Qué produce esas salidas no se ha diagnosticado aquí
(candidatos sin comprobar: otra estrategia que abre la pared, o el recinto que deja de contar como cerrado).

| Registro (Crafter, 31–33) | main | rama |
|---|---|---|
| Episodios con plan de recinto / primer plan (mediana) | 177 / paso 46 | 175 / paso 46 |
| Vidas con piedra al atardecer (paso 150) / piedras medias | 71 de 193 / 0,953 | 70 de 192 / 0,948 |
| Sitio a 15 pasos o menos al atardecer | 75 | 74 |
| Muertes con accesos por cerrar / media de accesos | 172 de 174 / 8,31 | 170 de 172 / 8,35 |
| Salidas del recinto / con luz < 0,85 / con peligro | 220 / 203 / 62 | 221 / 206 / 61 |
| Muertes por zombi en la mañana (271–360) / en la primera noche (150–270) | 15 / 104 | 14 / 104 |

**Defecto del registro, corregido solo en la medición.** El registro de la rama (`ae9eee2f`) lee `onda.ev("Recinto")`, pero
`Recinto` registra su pieza en el lado eferente (`ida/s1/comun.py`, `recinto`: `ctx.onda.ef(TIPO_RECINTO)`). Tal como está
escrito no ve nunca el recinto: la primera pasada de los 6 Crafter dio 0 planes, 0 sitios y 0 salidas en las dos
versiones. `con_salir.py` le pasa una vista de la onda que, para «Recinto», lee `ef` (sin tocar el código de la rama) y se
repitieron los 6 Crafter; la conducta de esas vidas es la misma en las dos pasadas (misma puerta, mismas cifras de vida y
logros). La corrección del registro en la rama queda para quien la mantenga. Además, el registro no guarda `deficit_max`
en cada salida, aunque el DISENO (§4) lo anuncia.

## Órdenes

`con_salir.py <rama|main> herramientas/evaluar_crafter.py --sin-herencia --semilla S --pasos 20000 --plazo-logico 40`
(31–33); MiniGrid (Dynamic-Obstacles-8x8, LavaGapS7, FourRooms, KeyCorridorS3R2, UnlockPickup; 31–32, 30 episodios);
laboratorio (extinción y respuesta demorada en MiniGrid y cámara, 31–32); pradera 1 y 2 (31–33, 10 vidas; la 2 en un
worktree temporal con `origin/mundo/pradera2`, sin commit, con su `entorno.py`); ajedrez (31–32, 50 partidas); Snake.
Análisis: `python datos/evaluacion/fase3_salir_seguro/analiza.py datos/evaluacion/fase3_salir_seguro/datos analisis.json`.
