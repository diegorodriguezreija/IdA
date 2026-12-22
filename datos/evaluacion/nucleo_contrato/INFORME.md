# Encargo 65 · Contrato de adaptadores: informe

Rama `nucleo/contrato`, creada desde `origin/mundo/minihack` en f36c51d0. Código medido: 31cc089c. Fecha: 22/12/2026. Opción `contrato` en MiniHack y MiniGrid (1 por defecto, 2 con las reglas nuevas), `--contrato` en `evaluar_minihack.py` y `tests/test_contrato_adaptadores.py`.

## Puerta, punto por punto

| # | Puerta | Resultado |
| --- | --- | --- |
| 1 | `EQUIVALENCIA: OK` (Windows) | **OK**, en las dos últimas ejecuciones. La primera dio `FALLA` en `minimo` («semilla 3, latido 195: decisión 'MOVER' -> 'ESPERAR'»); ver la duda 1. |
| 2 | Cinco vidas con `contrato=1` (WSL; Room-Monster, manual, 5 episodios, semilla 31, plazo lógico 40) | **Idénticas**: atasco 35, meta 26, meta 8, muerte 22, meta 12. 0 latidos cortados. También con el código sin cambios, antes de empezar. |
| 3a | Tests nuevos, `test_pureza` y `test_trinquete_mundos` (Windows) | **272 pasan**, 14 se saltan (los de MiniHack, que no corre en Windows) y 1 `xfail` (Snake). |
| 3b | Tests nuevos y `test_minihack` (WSL) | **36 pasan** y 1 `xfail` (Snake). |
| 3c | Suite completa (Windows) | **7 fallan, 2558 pasan**, 16 se saltan y 1 `xfail`. Los 7 fallos son exactamente los siete admitidos que arregla el 64-D. |
| 4 | `ruff` y `mypy` | `ruff`: sin errores. `mypy ida`: «Success: no issues found in 213 source files». El error conocido de `laboratorio/entornos.py` no aparece en esta rama. |
| 5 | `git diff --stat f36c51d0 HEAD` en `ida/nucleo`, `core`, `sistemas`, `s1`–`s3` y `cuerpos` | **Vacío.** |

Componentes: 0 antes y 0 después. Piezas propias: 0 antes y 0 después. Parámetros nuevos: la opción `contrato` y dos constantes de mundo en MiniHack (`LEJOS` = 0,89 y `SACIEDAD_INICIAL` = 50) y una en MiniGrid (`SACIEDAD_INICIAL` = 50). Auditoría de generalidad (D20): no se toca la base; las reglas viven en `ida/mundos/minihack` y `ida/mundos/minigrid`, y ningún rasgo del arquetipo las modula.

## Medida informativa (sin puerta)

`evaluar_minihack.py --condicion manual --episodios 100 --semilla 31 --plazo-logico 40 --contrato {1,2}`, en WSL, con 4 lotes en paralelo y 0 latidos cortados en todo el lote. Datos: `*.json.gz` en esta carpeta.

| Tarea | Contrato | Éxito (IC 95 % de Wilson) | Causas del fin | Pasos medios |
| --- | --- | --- | --- | --- |
| Room-Monster-15x15 | 1 | 17 % [10,9; 25,5] | atasco 49, meta 17, muerte 34 | 19,6 |
| Room-Monster-15x15 | 2 | **55 %** [45,2; 64,4] | atasco 10, meta 55, muerte 35 | 19,4 |
| KeyRoom-S5 | 1 | 0 % [0,0; 3,7] | tiempo 100 | 200,0 |
| KeyRoom-S5 | 2 | 8 % [4,1; 15,0] | meta 8, tiempo 92 | 188,5 |

Diferencias del contrato 2 frente al 1 (Newcombe, IC 95 %): Room-Monster, +38,0 puntos [25,0; 49,2]; KeyRoom, +8,0 puntos [2,6; 15,0]. **Se cumple la predicción** (Room-Monster pasa de cerca del 17 % a más del 40 %). Las muertes no bajan (34 → 35): lo que baja son los atascos (49 → 10). Medido solo con la semilla 31 (desarrollo), no con semillas de validación.

## Dudas

1. **Fallo aislado de la equivalencia: coincide con el pendiente «Invariancia con carga»** (`docs/PENDIENTES.md`: resultados no reproducibles en mínimo y archivos con la máquina cargada, incluso en main). La diferencia exacta, tal como la imprimió `invariancia.py` (que solo da la primera diferencia de cada semilla, así que es toda la salida de `minimo`): `minimo: semilla 3, latido 195: decisión 'MOVER' -> 'ESPERAR'`. Las demás líneas de esa ejecución: `31h legado: IDÉNTICO`, `laboratorio: IDÉNTICO`, `archivos: OK`, `crafter: OK`, `ajedrez: OK`, `snake: OK`. Las líneas anteriores a `31h legado` no las conservo (corté la salida con `tail -8`). Después dio OK en f36c51d0, d8302772 y dos veces más en esta rama, sin cambiar nada.
   **¿Había algo más en marcha?** Mío, nada: la espera ya había terminado y no había otra orden. Del 64-D, actividad confirmada: mi espera vio desaparecer su `OCUPADO.txt` a las 22:21:25, y lancé la equivalencia justo después. El 64-D hizo dos commits a las 22:21:32 (0b878e3b y d8302772) y el push a las 22:21:44 (reflog de `origin/mundo/minihack`), es decir, mientras arrancaba la equivalencia. No sé si tenía además otros procesos en marcha (tests o una medición) después de liberar el turno: no lo comprobé entonces y ahora no se puede saber.
2. **La rama base se movió.** Durante el trabajo, `origin/mundo/minihack` pasó de f36c51d0 a d8302772 (commits del 64-D, que no tocan los adaptadores). Esta rama sale de f36c51d0 y no lleva esos commits.
3. **MiniGrid, regla 5.** Solo he quitado las paredes como entidades, que es lo que dice la tabla. `cuerpo["delante"]` sigue dando `{"clase": "pared"}` y `"vacio"` (a diferencia de MiniHack, donde es None). ¿Debe ser también None?
4. **MiniHack, regla 3.** Lo de debajo es lo último que se vio en esa casilla antes de pisarla. Solo se olvida al coger una llave (como con el contrato 1), así que otro objeto ya cogido seguiría percibiéndose debajo mientras no se salga de la casilla.
5. **MiniHack, regla 4.** Ni Room-Monster ni KeyRoom tienen buscar ni esperar. Con el contrato 2, `noop` sigue sin gastar paso en las dos tareas medidas; el camino con buscar solo se prueba con un stub.
6. **Room-Monster no dibuja paredes** (la sala se ve rodeada de casillas sin dibujar), así que la regla 5 de MiniHack se prueba en KeyRoom.
7. **Procedimiento.** La orden de WSL del encargo falló por las comillas (`cd: ... No such file or directory`); usé un script `.sh` con la misma orden. Una ejecución de 28 s de los tests nuevos coincidió con el `OCUPADO.txt` del 64-D porque comprobé el fichero en la misma orden que lancé los tests, en vez de antes. Los JSON llevan `commit: null` porque se generaron desde WSL, sin git; el código medido es 31cc089c.
