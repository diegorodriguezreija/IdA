# Encargo 77 · El cuerpo suelta donde hay sitio: medida de diagnóstico

- **Fecha:** 25/12/2026, Windows, 1 proceso, plazo lógico 40, 0 latidos cortados en los cuatro lotes.
- **Cambio:** `nucleo/v2-h2` `1cad9095` (código y tests) y `a6da3bb0` (D23). Medido en `diagnostico/h3` `249679fb` (merge de `nucleo/v2-h2`), árbol limpio.
- **Predicciones:** `e01c4f4f`, escritas antes de medir.
- **Comando:** `python -m herramientas.diagnostico_h3 --procesos 1 --semilla 42 --linajes 20 --vidas 100 --tareas <tarea> [--bucle]`. Comparación: `python comparar_e77.py antes.jsonl despues.jsonl` (bootstrap emparejado por linaje, 10 000 réplicas, semilla 0, IC 95 % por percentiles). Tablas completas: `COMPARACION_s3r2.md` y `COMPARACION_unlock.md`.
- **Antes:** KeyCorridorS3R2, `s3r2_con_fw_bucle` (`aee6a39a`); UnlockPickup, `unlock_antes` (`e01c4f4f`, mismo `ida/` que `cc8b3d89`).
- **Semilla 42 = desarrollo.** Son cifras de diagnóstico, sin semillas de validación.

## KeyCorridorS3R2, vidas 81–100 (400 vidas)

| Cantidad | Antes | Después | Diferencia [IC 95 %] | Predicción |
| --- | ---: | ---: | --- | --- |
| Éxito | 153/400 (38,2 %) | 368/400 (92,0 %) | +53,8 pp [+49,2; +58,2] | yo 46 [38; 54]; A2 58 [50; 66] |
| ve la llave | 0,950 | 0,943 | −0,7 [−3,3; +2,0] | |
| la coge | 0,982 | 0,995 | +1,3 [−0,2; +2,7] | |
| ve la puerta con llave llevándola | 0,976 | 1,000 | +2,4 [+0,8; +4,3] | 0,93 (bajaba) |
| la abre | 0,959 | 0,989 | +3,1 [+0,6; +5,9] | |
| suelta la llave | 0,728 | 0,995 | +26,7 [+21,6; +31,9] | 0,85 |
| ve el objeto de la meta | 1,000 | 1,000 | 0 | |
| lo coge | 0,602 | 0,997 | +39,5 [+35,2; +44,3] | 0,58 |
| Intentos de soltar sin efecto tras abrir | 1523 en 349 vidas (1135 en las 196 que fallan) | 0 en 371 | −4,36 por vida [−4,68; −4,03] | menos de 60 |
| Vuelven a coger la llave (de las que abren) | 134/349 (38,4 %) | 2/371 (0,5 %) | −37,9 [−45,0; −30,9] | |
| Vuelven a coger la llave (de las que abren y fallan) | 91/196 (46,4 %) | 1/3 | −13,1 [−44,7; +11,5] | 50 [35; 65] |
| Sueltan la llave antes de abrir | 262/400 | 121/400 | −35,2 [−46,5; −24,0] | |

Vidas 1–20: éxito 69/400 → 154/400 (+21,3 pp [+16,8; +25,5]). Ahí «la abre» baja de 0,803 a 0,539 (−26,4 [−31,4; −21,8]) y soltar la llave antes de abrir sube de 300 a 344 vidas: al principio del linaje, soltar sale de verdad también antes de llegar a la puerta. En las 81–100 ya no ocurre (0,989).

Las 3 vidas 81–100 que abren y fallan: una coge y suelta la llave 83 veces (84 `drop`, 84 `pickup`); las otras dos acaban con la llave. Todas, por el límite de 270 pasos.

## UnlockPickup (puerta: no bajar más de 5 puntos)

| Ventana | Antes | Después | Diferencia [IC 95 %] |
| --- | ---: | ---: | --- |
| Vidas 81–100 | 373/400 (93,2 %) | 400/400 (100 %) | +6,8 pp [+4,7; +8,8] |
| Vidas 1–20 | 71/400 (17,8 %) | 250/400 (62,5 %) | +44,8 pp [+37,0; +52,5] |

No baja. Predicción: +3 [−4; +10].

## Lectura

El cambio quita los intentos de soltar sin efecto (de 1523 a 0 tras abrir) y, con ellos, casi todo el bucle de volver a coger la llave (de 134 a 2 vidas). El eslabón que más sube después de soltar es «lo coge» (0,60 → 0,997): antes, la llave en la mano impedía coger el objeto, y cada «soltar» frente a una pelota, una puerta o una pared seguía dejándola en la mano. Las dos predicciones quedaron por debajo, la mía (46 %) más que la de A2 (58 %): supuse que el fallo de «lo coge» era independiente de soltar, y no lo era.

## Límites y pendientes

- Una sola semilla de grupo (42, de desarrollo) y una sola condición (F, W y B encendidas). Sin validación.
- No comprobado: v2 idéntico en MiniHack (solo instalado en WSL, ocupado por Neon); `equivalencia.py`, la suite completa y «comprobar» esperan al aviso de Diego. Comprobado: núcleo actual en KeyCorridorS3R2 y UnlockPickup y v2 en la pradera, idénticos acto a acto y en el legado frente a `cc8b3d89` (semilla 42, 2 linajes × 3 vidas).
- Sobriedad (D18): 0 Componentes, 0 piezas propias y 0 parámetros nuevos; métodos nuevos en `MotorCuadricula` (`suelta_donde_mira`, `cabe_en_un_acto`, `_hacia`) y `Repertorio` (`sabe_libre`, `donde_soltar`). Rasgo del arquetipo que lo modula: ninguno.
- No se ha ajustado nada tras medir.
