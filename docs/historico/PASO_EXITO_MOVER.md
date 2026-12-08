# Éxito en MemoryS7 sin mecanismo de memoria

Rama `mundo/minigrid-exito-mover`, desde `mundo/g4a-peligro` (`733ac4b`), 6/12/2026. Objetivo: que `MiniGrid-MemoryS7-v0` cuente bien el éxito, para tener la línea base del futuro paso de memoria. Antes de este cambio no se contaba: la misión de MemoryS7 no casaba con ninguna plantilla, y sin misión reconocida `MundoMiniGrid._cumple_objetivo` no da nada por cumplido (todo episodio terminaba en «otra» o «tiempo»).

## 1. Camino elegido: plantilla M10, sin `emparejar`

**El éxito solo se puede contar con la misión reconocida.** En `MundoMiniGrid` el éxito se juzga contra el objetivo de la misión (G3, docstring del módulo: «una misión que no casa con ninguna plantilla [...] el episodio cuenta como fallo»), y ese mismo juicio fija `saciado`, que llega al organismo como el efecto de la última acción. Contar el éxito sin plantilla habría pedido separar el éxito medido del `saciado` solo para esta tarea, una excepción a la regla de G3 que no está en ningún diseño aprobado. Por eso se toma el otro camino que permite el encargo:

- **Plantilla M10** en `ida/mundos/minigrid/minigrid_manual.json`: la cita literal de *Mission Space* («go to the matching object at the end of the hallway»), verbo `MOVER` y objetivo `igual`, **sin el campo `emparejar`**. Ninguna lógica del organismo trata el objetivo `igual` de forma especial en esta rama (`grep` de `igual` y `emparejar` en `ida/`: solo el manual y la etiqueta i18n).
- **Reconocimiento del éxito MOVER** en `MundoMiniGrid._cumple_objetivo` (tomado de `mundo/g4b-memoria`, `93c3283`): en una misión `MOVER`, el objetivo se cumple al avanzar (`forward`) a la casilla que el entorno da por buena (`success_pos`). La comprobación de `delante` pasa después, porque esa casilla es suelo (no hay objeto delante). La otra casilla del final del pasillo (`failure_pos`) termina el episodio como «otra».
- **Etiqueta i18n** de la clase `igual` en `ida/telemetria/web/i18n/clases/minigrid.json` (la exige la cobertura de `tests/test_frases_web.py`, porque el manual nombra la clase en sus hechos).
- **No se trae** de `mundo/g4b-memoria`: `_resolver_emparejar`, el campo `emparejar` (ni en `Meta` ni en el manual ni en la meta del episodio), `recordados` ni el parámetro `evitar`. Esa rama no se toca.

**Qué hace el organismo con esa meta.** Con manual recibe una meta del episodio `MOVER igual` con la necesidad de MiniGrid. Ninguna cosa percibida es de la clase `igual`, así que `PerseguirMetas` no encuentra plan para ella; sin plan para la necesidad, el balbuceo de G3-b es elegible y prueba COGER y USAR sobre lo que tiene al alcance (`ida/s3/reaccionar/estrategias/perseguir_metas.py`, docstring). Lo confirman los orígenes de acción que guarda cada episodio (suma de las 8 más frecuentes por episodio, semillas 31 y 32, 400 episodios):

| Configuración | `explorar · MOVER` | `seguir_en_movimiento · MOVER` | `perseguir_metas · COGER` | `perseguir_metas · USAR` |
|---|---|---|---|---|
| Con manual | 3327 | 1736 | 112 | 30 |
| Sin manual | 2047 | 150 | 40 | 0 |

Sin manual no hay metas; el COGER que queda es el balbuceo de curiosidad de M6b. El organismo no tiene ningún mecanismo para recordar la muestra del principio del pasillo: la línea base mide lo que consigue sin él.

## 2. Comprobación de que el resto no cambia

- `herramientas/equivalencia.py`: **`EQUIVALENCIA: OK`**.
- MiniGrid, niveles 1, 2 y 3, semillas 31 y 32, 50 episodios, con y sin manual, plazo lógico 40: `comparar_episodios.py` frente a la rama de la parte 1 (`733ac4b`) da **firmas idénticas en 60 de 60 combinaciones** (15 tareas × 2 configuraciones × 2 semillas; 50 de 50 episodios en cada una). 0 latidos cortados.

## 3. Línea base de MemoryS7 (referencia del paso de memoria)

Comando: `evaluar_minigrid.py --entorno MiniGrid-MemoryS7-v0 --episodios 200 --semilla S --plazo-logico 40` (más `--sin-manual` o `--azar`), `S` = 31 y 32, código `733ac4b` + este cambio (sin confirmar al medir; `arbol_limpio: false`), 6/12/2026. 200 episodios por semilla y configuración. Latidos cortados: **0** en los 6 ficheros. Misiones no reconocidas: 0. Datos: `datos/evaluacion/minigrid/exito_mover/mem_{con,sin,azar}_{31,32}.json`.

| Configuración | Semilla 31 | Semilla 32 | Agregado (400) | IC 95 % Wilson | Causas de fin (agregado) |
|---|---|---|---|---|---|
| Con manual | 94/200 (47,0 %) | 111/200 (55,5 %) | **205/400 (51,2 %)** | [46,4; 56,1] | objetivo 205, otra 195 |
| Sin manual | 47/200 (23,5 %) | 55/200 (27,5 %) | **102/400 (25,5 %)** | [21,5; 30,0] | objetivo 102, otra 298 |
| Azar | 40/200 (20,0 %) | 52/200 (26,0 %) | **92/400 (23,0 %)** | [19,1; 27,4] | objetivo 92, otra 98, tiempo 210 |

IC de Wilson por semilla: con manual [40,2; 53,9] y [48,6; 62,2]; sin manual [18,2; 29,8] y [21,8; 34,1]; azar [15,0; 26,1] y [20,4; 32,5]. Pasos medios por episodio: con manual 23,3 y 22,6; sin manual 9,9 y 10,1; azar 171,6 y 161,7. Solo semillas de desarrollo: no es una cifra validada.

### 3.1. Efecto de M10 en la conducta con manual y referencia del paso de memoria

- **M10 cambia la conducta con manual en MemoryS7.** Con manual, la meta del episodio `MOVER igual` deja sin plan a `PerseguirMetas` y activa el balbuceo de G3-b: 112 COGER y 30 USAR de `perseguir_metas` en 400 episodios (semillas 31 y 32), frente a 40 COGER y 0 USAR sin manual (tabla del apartado 1).
- **Referencia del futuro paso de memoria:** esta versión, con M10: **51,2 % [46,4; 56,1]** con manual y sin memoria (400 episodios, semillas 31 y 32), que es el nivel de elegir al azar entre las dos ramas del final del pasillo. El listón del paso de memoria es superar claramente el 50 %.

## 4. Sobriedad (D18)

| Elemento | Antes | Después | Cambio |
|---|---|---|---|
| Componentes y estrategias | sin cambios | sin cambios | **0** |
| Piezas propias de MiniGrid | 0 | 0 | **0** |
| Parámetros nuevos | — | — | **0** |
| Hechos del manual | M01–M09 | M01–M10 | +1 plantilla de misión (con cita literal, D19) |

## 5. Auditoría de generalidad (D20)

El cambio está todo en `ida/mundos/minigrid/` (adaptador y manual) y en la etiqueta i18n del mundo. No toca `ida/nucleo/`, `ida/core/`, `ida/sistemas/` ni `ida/s1/`–`ida/s3/`. `success_pos` lo lee el adaptador para juzgar el fin del episodio; no llega al organismo.
