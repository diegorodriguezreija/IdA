# Encargo 54, parte C · Memoria por necesidad: la puerta del DISENO medida

22/12/2026. Rama `conducta/memoria-necesidad` (Neon, `8e4b8dc7`) con `origin/main` `a30787b6` fusionado (`1d2d49f6`, sin
conflictos). «rama» = `MemoriaEpisodica.MEMORIA_POR_NECESIDAD = True`; «main» = `False` en el mismo código y proceso
([`con_interruptor.py`](con_interruptor.py)). Semillas de desarrollo; nada está validado con semillas de validación.

**Lote.** 80 órdenes ([`lote/`](lote/)), 3 procesos, salida 0 en las 80 (las 3 `main_pradera2` fallaron al primer intento
por un defecto de la combinación, ver «Pradera 2», y se relanzaron), plazo lógico 40, **0 latidos cortados** en pradera 1,
pradera 2 y Crafter. pytest no corrió a la vez que ninguna medición.

**Nota de transición.** La puerta en la pradera 1 es una excepción: la pradera 1 está congelada como registro desde la
pradera 2, pero esta puerta se escribió antes. Después de esta medición no se medirá nada nuevo en la pradera 1.

## Veredicto: la puerta NO se cumple entera

| Puerta (DISENO §3) | Medido | ¿Cumple? |
|---|---|---|
| (1) Los 3 tests de los defectos fallan en `main` y pasan con el arreglo | Fallan en `origin/main` (con el fichero copiado, sin commit) y pasan en la rama; la suite entera de la rama: 2532 pasan, 1 omitido | Sí |
| (2) Pradera 1: contadores > 0 | `rc_desbloqueadas_otra_necesidad` 912 latidos (31 de 90 vidas); `valoracion_recordadas_multinecesidad` 4432 (40 vidas) | Sí |
| (2) Pradera 1: vida, rama − main, LI del IC 95 % > −25 pasos | **+194,4 pasos [+62,8; +326,1]** (90 pares) | Sí |
| (2) Pradera 1: proporción de vueltas a lo recordado, LI > −0,05 | **−0,028 [−0,095; +0,039]** (50 vidas con llegadas en las dos versiones) | **No** |
| (3) Crafter: Hodges–Lehmann ≥ 0,95 | **0,983** | Sí |
| (3) Crafter: ningún logro baja (D17, Holm, α 0,05) | Ninguno baja; ningún cambio pasa Holm | Sí |
| (4) Identidad 100 % en MiniGrid, laboratorio, cámara, Snake y ajedrez | **31 de 31 ficheros idénticos** | Sí |
| (4) `EQUIVALENCIA: OK` con el interruptor apagado | **OK** (con las referencias de la parte A, `0a3d106f`) | Sí |

Falla una condición: la proporción de vueltas a lo recordado en la pradera 1. Su estimación es negativa y el IC llega a
−0,095. En valor absoluto las vueltas suben (117 → 199), pero las llegadas a arbustos con bayas suben más (319 → 555): la
rama vive más y llega más veces a todo, y la proporción no mejora.

## Predicciones del DISENO (§4) frente a lo medido

| Mundo | Predicción | Medido (main → rama) |
|---|---|---|
| Pradera 1 | Mejora en vueltas al río y a las bayas | Vueltas 117 → 199; proporción global 0,367 → 0,359; pareada −0,028 [−0,095; +0,039]. **No mejora la proporción.** |
| Pradera 1 | Menos muertes por una necesidad ya conocida | 26 → 27. **No se cumple.** Causas: sed 50 → 49, hambre 22 → 19, lobo 16 → 16, vivas al final 2 → 6. Vida media 474,0 → 668,4; mediana 289 → 289. |
| Pradera 2 (información) | Mejora en vueltas y menos muertes por una necesidad conocida | Proporción de vueltas +0,063 [+0,001; +0,125] (46 vidas); vida +121,7 pasos [+1,2; +242,2]; muertes por necesidad conocida 31 → 30. Vueltas a casa 498 → 526 (pareada +0,31 [−1,55; +2,18]); segunda mancha a tiempo 46,67 % → 46,67 % (3 vidas solo en la rama, 3 solo en main). Causas: sed 42 → 41, hambre 30 → 28, lobo 15 → 15, vivas 3 → 6. |
| Crafter | Mejora pequeña o neutro; menos muertes por sed o hambre | Neutro: HL 0,983; score por semilla (31, 32, 33) 21,38 / 24,48 / 19,73 → 23,15 / 24,72 / 19,64; muertes por sed 22 → 24 y por hambre 21 → 23 (no bajan). Mayor bajada: `collect_stone` −3,1 pts [−6,1; −0,5], p 0,07, Holm 1,0. Contadores: 915 y 757 latidos. |
| MiniGrid, laboratorio, cámara, ajedrez, Snake | Identidad | Identidad en los 31 ficheros |

**Definiciones que no estaban escritas** (el DISENO nombra los contadores, pero no existían en el código; se cuentan aquí
con envolturas de solo lectura, sin cambiar la conducta, como lo demuestran la identidad y la equivalencia):
- `rc_desbloqueadas_otra_necesidad`: latidos en que `RecordarComida._plan` o `_candidatos_plan` dan candidato por la ruta
  por necesidad mientras hay a la vista un objeto con `nutritivo` ≥ 0,3 (lo que en main la habría bloqueado).
- `valoracion_recordadas_multinecesidad`: latidos en que `Valoracion.recordadas` con `necesidad` devuelve al menos una
  pieza con v > DESEABLE.
- «Vueltas» en la pradera 1: `vueltas_a_lo_recordado` del entorno (llegada a un arbusto fuera de vista al partir y visto
  antes); la proporción es vueltas / llegadas por vida. La pradera 1 sin hogar no tiene «vuelta a casa».
- «Muerte por una necesidad conocida»: por sed o hambre tras haber satisfecho antes esa necesidad
  (`muerte_necesidad.pasos_desde_ultimo` distinto de «nunca»).
- IC 95 %: normal sobre las diferencias pareadas por vida, como `fase3_huir/medir_huir._ic95_pareado_pp`.

## Pradera 2: la combinación (sin commit)

Worktree temporal con esta rama y `origin/mundo/pradera2` (`089d51c0`). Conflictos en `.gitignore` (se conservaron las dos
listas) y en `ida/mundos/pradera/entorno.py`, en el registro de diagnóstico `tiempos_siguiente_comida`, que ningún paquete
de `ida` lee. La primera resolución tomó el bloque de la pradera 2, pero git había fusionado las inicializaciones con la
versión de main y faltaba `_paso_mancha_agotada`: las 3 vidas de main fallaron al primer bocado. Se tomó entonces el
`entorno.py` entero de `mundo/pradera2` y se midieron las 6 órdenes con él (las de la rama arrancaron después del arreglo:
con el defecto habrían fallado igual). 30 vidas por semilla (31–33), `hogar=True`, con manual, lobos 3, reposición 60,
3000 pasos.

## Sobriedad y generalidad

Este paso no añade código a la rama: solo los guiones de medición de esta carpeta. Componentes, estrategias, piezas
propias y parámetros, según el DISENO de Neon: 0 nuevos (1 interruptor de ablación). No se revisó de nuevo la auditoría
D20 del código de Neon.

## Órdenes

`con_interruptor.py <rama|main> pradera S 30 <salida> [--hogar]`; `... herramientas/evaluar_crafter.py --sin-herencia
--semilla S --pasos 20000 --plazo-logico 40`; MiniGrid (DoorKey-8x8, Unlock, LavaGapS7, DistShift1 y FourRooms con
manual, FourRooms sin manual; 31–32, 30 episodios); laboratorio (extinción con y sin elección, en MiniGrid y cámara;
respuesta demorada en los dos; respuesta demorada con sucesos en MiniGrid; apetito específico en cámara; 31–32); ajedrez
(31–32, 50 partidas); Snake (1, 2, 3, 31, 32). Análisis: `python datos/evaluacion/fase3_memoria_necesidad/analiza.py
datos/evaluacion/fase3_memoria_necesidad/datos analisis.json` → [`analisis.json`](analisis.json). Datos en [`datos/`](datos/).
