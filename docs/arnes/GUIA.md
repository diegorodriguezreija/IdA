# Guía del arnés para el constructor

El arnés (`python -m herramientas.arnes`) comprueba el código, mide cada hito en WSL y decide si una iteración se acepta, se revierte, cierra el hito o se detiene. Los umbrales y parámetros viven en `herramientas/arnes/paradas.toml` (protegido).

## Dónde corre cada orden

- **En Windows** (con el `.venv` de la carpeta principal): `comprobar` y `comprobar --completo`.
- **En WSL** (con `~/ida-venv/bin/python`, desde la raíz de tu worktree): `probar`, `ejecutar` y `estado`.
- Usa `--procesos N` (máximo 3) para repartir linajes; el resultado es idéntico al de 1 proceso.

## Ciclo de trabajo

1. **Orientarse (sin gastar vuelta):**
   ```bash
   ~/ida-venv/bin/python -m herramientas.arnes probar hito1 --procesos 3
   ```
   Ejecuta 4 linajes de 60 vidas con la semilla 33. No da veredicto y nunca toca los grupos de decisión (31 y 32).

2. **Sellar el código en Windows:**
   ```powershell
   ..\IdA\.venv\Scripts\python.exe -m herramientas.arnes comprobar
   ```
   Pasa pureza, trinquete, contrato, `tests/test_nucleo_v2*.py` (si existen), `ruff` y `mypy ida`, y guarda `sello.json` (en `../tmp/arnes/`) con el SHA-256 de `ida/`, `herramientas/` y `tests/`. Si editas cualquier fichero después, el sello caduca y `ejecutar` saldrá con código 2 sin medir ni gastar vuelta.

3. **Medir y decidir en WSL (gasta 1 vuelta):**
   ```bash
   ~/ida-venv/bin/python -m herramientas.arnes ejecutar hito1 --tipo mejora --hipotesis "..." --espera "..." --procesos 3
   ```
   - `--tipo mejora`: requiere que la media de las tareas del hito suba con IC 95 % > 0 (grupos 31 y 32 juntos, 30 linajes por grupo) y diferencia positiva en cada grupo.
   - `--tipo pieza`: requiere que el límite inferior del IC 95 % quede por encima de −5 puntos.
   - Si una tarea de un hito anterior cae más de 5 puntos respecto a la versión confirmada de ese hito (con IC 95 % que excluya el cero), el veredicto es `REVIERTE` (también en la primera medida).
   - El resumen muestra las cifras por tarea y grupo, cuántos linajes acaban en ≤ 25 % y las 3 últimas vidas fallidas de un linaje de 60 vidas (con herencia) de la peor tarea en la semilla 33.

4. **Cerrar un hito:**
   Si se cumplen todos los umbrales del hito pero falta el sello completo, `ejecutar` guarda `HITO PENDIENTE`. Ejecuta en Windows:
   ```powershell
   ..\IdA\.venv\Scripts\python.exe -m herramientas.arnes comprobar --completo
   ```
   y luego `python -m herramientas.arnes estado` (sin volver a medir ni gastar vuelta): `HITO PENDIENTE` pasa a `HITO`. Con el hito cerrado, se solicita la confirmación final (`aceptar`). Tras `aceptar`, tanto A1 como el constructor reciben solo las dos líneas públicas; el informe privado queda solo para Diego.

## Códigos de salida y paradas

| Veredicto | Salida | Qué ocurre |
| --- | :---: | --- |
| `REFERENCIA`, `ACEPTA`, `HITO`, `HITO PENDIENTE` | 0 | Actualiza la mejor versión y reinicia la racha de `REVIERTE` |
| `REVIERTE` | 1 | No actualiza la mejor versión; el arnés no revierte en git |
| `PARA` | 2 | 8 vueltas gastadas, 3 `REVIERTE` seguidos, protegido modificado, sello ausente/caducado o 2 lotes con latidos cortados |

## Reglas de máquina e integridad

- El estado vivo (`estado.json`, `ESTADO.md`, `sello.json`, `bitacora.jsonl`) se guarda por defecto en `../tmp/arnes/`, común a todos los worktrees. Al confirmar un hito, `bitacora.jsonl` se copia a `docs/arnes/`.
- Cada hito conserva sus propios contadores y su mejor versión; no se puede ejecutar `hitoN` hasta que el hito anterior esté confirmado.
- Todas las órdenes que miden (`probar`, `ejecutar` con sus trazas y `comprobar --completo`) toman y liberan `OCUPADO.txt` en `../tmp/`.
- No modifiques ficheros protegidos (`herramientas/arnes/`, `paradas.toml`, `ida/mundos/`, tests existentes). Puedes actualizar `tests/test_nucleo_v2*.py` y añadir tests nuevos.
- En `comprobar --completo`, el determinismo se comprueba en MiniGrid (hito 1, `contrato=2`) y, si `equivalencia.py` falla solo en `minimo` o `archivos` por carga, el arnés lo anota en `bitacora.jsonl` y repite hasta obtener dos OK seguidos.
- En Pradera 1 (hito 2 y `aceptar` de hitos 2 y 3), la IdA actual se mide con herencia y sin herencia, y el núcleo nuevo se compara emparejado por linaje contra la de mayor media (límite inferior del IC 95 % > −100 pasos); la estimación de tiempo y la reserva cuentan las tres medidas.

## Referencia de sensibilidad (50 % → 60 %, 200 simulaciones, semilla 12345)

Con 2 grupos × 30 linajes y 20 vidas de decisión por linaje (`--tipo mejora`), sin cambio (50 % → 50 %) acepta en el 0,5 % de las simulaciones. Con un cambio real de 50 % → 60 %:

| Desviación entre linajes | ACEPTA (efecto independiente) | ACEPTA (efecto compartido por linaje) |
| --- | ---: | ---: |
| 0 puntos (linajes iguales) | 100,0 % | 100,0 % |
| 10 puntos | 95,5 % | 100,0 % |
| 20 puntos | 66,5 % | 100,0 % |
