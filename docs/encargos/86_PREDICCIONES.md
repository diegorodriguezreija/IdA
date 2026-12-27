# Encargo 86 · Predicciones antes de medir

**Fecha:** 27/12/2026. **Quién:** Claude Code (Opus 5.5), que construye y mide. Comparte modelo con A1, A2 y Opus. Escritas y subidas antes de lanzar ninguna medida con la semilla 7060, después de pasar la batería completa: pytest 2737 bien, 22 saltados y 0 fallos (`ab64c268`); trinquete y pureza también en el WSL, con MiniHack (275 bien); ruff, mypy y `equivalencia.py` en verde.

## Protocolo

- Estados del código (rama `nucleo/arreglos-86`), cada uno en su worktree sin rama:
  - **base:** `5b5897d6` (`origin/nucleo/sueno-ineludible` con el arreglo de la CI).
  - **con 1:** `e671949d`.
  - **con 1 y 2:** `a41b6505`.
  - **todo:** `c8babd34` (arreglos 1-4, D23 y el test sin cierres en el bucle). El commit siguiente, `ab64c268`, solo mueve citas de líneas en documentos, `biologia.js` y un test: el código de `ida/` en Python es el mismo.
- Condición `v2` (todo encendido), sin manual, mismos sorteos (`Azar(7060).derivar(10000 * linaje + vida)`), plazo lógico 40, 0 latidos cortados, 2 procesos (3 si no hay latidos cortados).
- `minimo` (40 × 40, cuentan 21-40) y Crafter (16 × 40, cuentan 21-40): `herramientas/mapa/medir.py` (versión de `medicion/sueno-ineludible`, que guarda la huella del mapa), tope de 1000 latidos.
- Pradera (40 × 50, cuentan 31-50): `datos/evaluacion/arreglos_86/medir_86_pradera.py` (derivado del guion del 84), tope de 3000 pasos.
- Diferencias emparejadas por linaje, con IC 95 % t de Student.

## Regla del encargo (copiada)

Son errores, así que los arreglos se quedan salvo que A2 decida otra cosa. Si la pradera baja más de 100 pasos, o `minimo` o Crafter más de un 10 %, se dice en la primera línea del informe.

## Qué cambia cada arreglo, según el código

- **1:** solo donde el mundo no informa del sueño (`obs.dormido` None). De los tres, solo `minimo`: la pradera y Crafter lo informan.
- **2:** donde hay daño al dormirse o dormida, en los tres.
- **3:** solo en cuerpos de cuadrícula cuyo inventario lleva constantes: Crafter. `minimo` usa el repertorio general, y la pradera mide `objetos=[]` con el inventario vacío.
- **4:** donde se despierta y actúa en el mismo latido: sobre todo `minimo` (despertar en `_dormir`); en la pradera y Crafter, cuando el mundo despierta al cuerpo.

## Predicciones

| # | Qué | Predicción |
| --- | --- | --- |
| P1 | `minimo`, base, latidos 21-40 | 65-85 |
| P2 | `minimo`, con 1 − base | +5 a +20, IC por encima de 0 (A1: +12,4 [3,1; 21,1] con la 7049) |
| P3 | `minimo`, con 1 y 2 − con 1 | entre −5 y +10, IC incluye el 0 |
| P4 | `minimo`, todo − con 1 y 2 | entre −3 y +3 (el arreglo 3 no actúa ahí; el 4, poco) |
| P5 | `minimo`, todo − base | +5 a +25 |
| P6 | Pradera, base, pasos 31-50 | 900-1200 |
| P7 | Pradera, todo − base | entre −100 y +150, IC incluye el 0 |
| P8 | Pradera, muertes por lobo con el cuerpo dormido | bajan con todo (aprende a temer lo que le muerde dormida) |
| P9 | Crafter, base, latidos 21-40 | 170-200 |
| P10 | Crafter, todo − base, latidos | cambio menor del 5 %, IC incluye el 0 (A1: −1,5 [−7,9; 5,8] limpiando el inventario) |
| P11 | Crafter, logros por vida, todo − base | entre −0,3 y +0,3 |
| P12 | Alertas de la regla (pradera −100, `minimo` o Crafter −10 %) | ninguna |
| P13 | Latidos cortados | 0 |
